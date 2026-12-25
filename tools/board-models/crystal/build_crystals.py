"""Build the ruby crystal clusters, giants and single crystals. Plain Python, no Blender:

    python tools/board-models/crystal/build_crystals.py [--out FOLDER] [name ...]

Every shard is one closed convex part, cut out of space by planes: the shader traces light through those planes
(BoardCrystalOptics, at most 32 a part), so facets stay flat and edges sharp at every level. A shard is a tapering
six-sided column under a point of three broad and three narrow faces, as quartz and beryl grow. The near level adds
narrow bevels; a farther level leaves out the bevels, then the narrow faces and the small shards.
Prints the counts for tools/board-models/manifest.json.
"""
import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from glb_geometry import write_glb  # noqa: E402

# Name: seed, height, width and depth of the whole model, radius of the main shard.
FORMS = {
    'cover-low-fan': (811, 18, 28.0, 14.6, 5.4), 'cover-low-crown': (812, 18, 19.6, 19.3, 5.4),
    'cover-low-ridge': (813, 18, 27.5, 19.6, 5.4), 'cover-spire': (821, 36, 17.4, 16.0, 5.6),
    'cover-forked': (822, 36, 20.7, 21.0, 5.4), 'cover-fan': (823, 36, 31.1, 16.8, 5.8),
    'cover-crown': (824, 36, 19.6, 18.1, 5.6),
    'giant-level1': (841, 18, 67.8, 64.9, 9), 'giant-level2': (842, 36, 67.8, 60.8, 11),
    'giant-level3': (843, 54, 67.5, 64.2, 12.5), 'giant-level4': (844, 72, 70.5, 65.1, 13.5),
    'giant-level5': (845, 90, 72.2, 63.6, 14.5),
    'single-prism': (861, 90, 27.7, 26.1, 12.5), 'single-pointed': (862, 90, 22.3, 25.0, 11),
    'single-oblique': (863, 90, 33.2, 35.7, 15.5)}
MATERIALS = [dict(id='crystal', diffuse=[1, 1, 1], roughness=.23, metallic=0, textures=[
    dict(id='ruby', type='DIFFUSE', filename='../textures/crystal/ruby-crystal_albedo.png')])]
# The share of the shards a level keeps, tallest first; a shard on the edge of the cluster counts EDGE times its height,
# so the far levels stay as wide as the near one.
KEPT, EDGE = (1, .75, .5, .25), 3


def clip(faces, normal, distance):
    """Cut a closed convex solid, given as outward polygons, by one plane."""
    result, cut = [], []
    for face in faces:
        kept = []
        for a, b in zip(face, face[1:] + face[:1]):
            da, db = normal @ a - distance, normal @ b - distance
            if da <= 1e-6:
                kept.append(a)
            if (da < 0) != (db < 0):
                point = a + (b - a) * (da / (da - db))
                kept.append(point)
                cut.append(point)
        if len(kept) >= 3:
            result.append(kept)
    unique = []
    for p in cut:
        if all(np.linalg.norm(p - q) > 1e-5 for q in unique):
            unique.append(p)
    if len(unique) > 2:
        centre = sum(unique) / len(unique)
        axis = (unique[0] - centre) / np.linalg.norm(unique[0] - centre)
        across = np.cross(normal, axis)
        unique.sort(key=lambda p: math.atan2((p - centre) @ across, (p - centre) @ axis))
        result.append(unique)
    return result


def solid(planes, reach, height):
    corners = [np.array((x, y, z), float) for z in (0, height) for y in (-reach, reach) for x in (-reach, reach)]
    faces = [[corners[i] for i in f] for f in
             [(0, 2, 3, 1), (4, 5, 7), (0, 1, 5, 4), (2, 6, 7), (0, 4, 6), (1, 3, 7, 5)]]
    for normal, distance in planes:
        length = np.linalg.norm(normal)
        faces = clip(faces, normal / length, distance / length)
    return faces


def shard(rng, lod, height, radius, base, lean, cut=None):
    """One crystal; every level draws the same numbers, so its outline holds while the small facets go."""
    turn = rng.uniform(0, math.tau)
    sides, points, bevels = [], [], []
    tip = radius * .3 * np.array((rng.uniform(-1, 1), rng.uniform(-1, 1)))
    steep = rng.uniform(1.25, 1.9)
    # Never the same six faces: some broad, some narrow, and all leaning in a little. A lone crystal grew evenly.
    uneven = 1 if cut in (None, 'broken') else .25
    reaches = [radius * math.cos(math.pi / 6) * (1 + uneven * rng.uniform(-.16, .06)) for _ in range(6)]
    angles = [turn + (i + uneven * rng.uniform(-.1, .1)) * math.tau / 6 for i in range(6)]
    taper = uneven * radius / height * rng.uniform(.1, .22)
    for i, (angle, reach) in enumerate(zip(angles, reaches)):
        nx, ny = math.cos(angle), math.sin(angle)
        sides.append((np.array((nx, ny, taper)), reach))
        # Three broad faces meet in the tip; the three between only take the shoulders off.
        slope = np.array((nx * steep, ny * steep, 1))
        points.append((slope, slope @ (*tip, height) + (0 if i % 2 == 0 else radius * rng.uniform(.16, .5))))
    for i in range(6):
        middle = (angles[i] + (angles[(i + 1) % 6] + (math.tau if i == 5 else 0))) / 2
        corner = (reaches[i] + reaches[(i + 1) % 6]) / 2 / math.cos(math.pi / 6)
        bevels.append((np.array((math.cos(middle), math.sin(middle), taper)), corner * rng.uniform(.975, .992)))
    # A growth face low on one shoulder, and one oblique cleavage.
    side = rng.randrange(6)
    middle = angles[side] + math.pi / 6
    knee = np.array((math.cos(middle), math.sin(middle), .42))
    bevels.append((knee, knee @ (math.cos(middle) * radius * .93, math.sin(middle) * radius * .93, height * rng.uniform(.55, .75))))
    table = rng.uniform(0, math.tau)
    if cut == 'prism':
        points = [(np.array((n[0] / steep * 2.2, n[1] / steep * 2.2, 1)),
                   reaches[i] * 2.2 * (.70 if i % 2 else .82) + height) for i, (n, _) in enumerate(points)]
        points.append((np.array((.03, -.05, 1)), height))
    elif cut == 'pointed':
        points = [(np.array((n[0] / steep * 2.9, n[1] / steep * 2.9, 1)), height + (0 if i % 2 == 0 else radius * .5))
                  for i, (n, _) in enumerate(points)]
    elif cut == 'oblique':
        points = [(np.array((.55 * math.cos(.65), .55 * math.sin(.65), 1)), height - radius * .55)] + points[1::2]
    elif cut == 'broken':
        points = [(np.array((.62 * math.cos(table), .62 * math.sin(table), 1)), height - radius * .45)] + points[1::2]
    elif cut == 'slab':
        # Broken straight across: one tilted end face with a worn shoulder, on a flat blade of a column.
        tilt = rng.uniform(.12, .38)
        points = [(np.array((tilt * math.cos(table), tilt * math.sin(table), 1)), height - radius * tilt), points[1]]
        flat = angles[0] + math.pi / 6
        sides = [(n, reach * (1 - .34 * abs(math.cos(math.atan2(n[1], n[0]) - flat)))) for n, reach in sides]
    if lod > 1 and cut in (None, 'pointed'):
        points = points[::2]
    faces = solid(sides + points + (bevels if lod == 0 else []), radius * 3, height * 2)
    top = max(p[2] for face in faces for p in face)
    for face in faces:
        face[:] = [np.array((*(p[:2] + base + np.array(lean) * p[2] / top), p[2] * height / top)) for p in face]
    return faces


def splay(at, height, degrees):
    """How far a shard at this place leans away from the middle of its cluster."""
    out = np.array(at) / max(1e-6, math.hypot(*at))
    return out * height * math.tan(math.radians(degrees))


def cluster(name, rng, height, width, depth, radius):
    """Each shard: place, height, radius, lean and how it ends, tallest shard first."""
    if name.startswith('single-'):
        # A lone crystal with a few young ones at its foot.
        shards = [((0, 0), height, radius, (0, 0), name.removeprefix('single-'))]
        for i in range(4):
            angle, h = .5 + i * 1.7 + rng.uniform(-.3, .3), height * (.24, .15, .19, .1)[i]
            at = (math.cos(angle) * radius * .58, math.sin(angle) * radius * .58)
            shards.append((at, h, radius * (.42, .32, .36, .28)[i], splay(at, h, 9), None))
        return shards
    shards = []

    def add(at, share, size, lean, cut=None):
        h = height * share
        shards.append((at, h, radius * size, lean, cut))

    if 'fan' in name or 'ridge' in name:
        # A fan opens in one plane; a ridge leans one way along its row.
        fan, step = 'fan' in name, width / 9
        for i, (place, share, size) in enumerate([(-.4, 1, 1), (.9, .76, .84), (-1.6, .66, .74), (2.1, .5, .66),
                                                  (-2.6, .38, .56), (.2, .34, .5), (3.1, .27, .46), (-1, .24, .42)]):
            at = (place * step * .8, (0, 1.1, -.9, -.6, .8, -3.2, .7, 3.1)[i] + (0 if fan else place * step * .42))
            degrees = place * 11 if fan else 13 + rng.uniform(-4, 4)
            h = height * share
            add(at, share, size, (h * math.tan(math.radians(degrees)), h * rng.uniform(-.06, .06)), 'broken' if i == 3 else None)
    elif 'forked' in name:
        add((-2.2, -.6), 1, 1, (-height * .1, height * .02))
        add((3.1, 1.2), .84, .86, (height * .13, height * .06))
        for i, (angle, share, size) in enumerate([(4.3, .5, .66), (1.9, .4, .6), (.3, .3, .5), (3.2, .27, .46), (5.4, .2, .42)]):
            at = (math.cos(angle) * radius * 1.15, math.sin(angle) * radius * 1.15)
            add(at, share, size, splay(at, height * share, 15), 'broken' if i == 1 else None)
    elif 'crown' in name or 'spire' in name:
        # A crown opens all round; a spire keeps its followers close and upright.
        crown = 'crown' in name
        add((0, 0), 1, .92 if crown else 1, (height * .03, -height * .02))
        for i, share in enumerate((.74, .62, .5, .38, .29, .22) if crown else (.62, .5, .4, .31, .24, .17)):
            angle = i * 2.35 + rng.uniform(-.25, .25)
            at = (math.cos(angle) * radius * .9, math.sin(angle) * radius * .9)
            add(at, share, (.8, .72, .66, .56, .5, .42)[i], splay(at, height * share, (17 if crown else 6) + 2 * i),
                'broken' if i == 2 else None)
    else:
        # A giant: long flat-ended slabs lean apart from one root, over a crust of young blocks. The taller it is, the
        # closer they stand at the foot, so each level keeps its footprint.
        slabs = [(.35, 1, 1, 7), (3.3, .8, .84, 9), (1.75, .66, .72, 17), (4.9, .56, .8, 21), (2.75, .46, .66, 33),
                 (5.95, .4, .7, 36), (4.15, .3, .6, 44), (1.05, .27, .62, 46)]
        for i, (angle, share, size, degrees) in enumerate(slabs):
            away, h = np.array((math.cos(angle), math.sin(angle))), height * share
            reach = min(24, h * math.tan(math.radians(degrees)))
            root = max(radius * .55, 27 - reach - radius * size) * (.45 if i < 2 else 1)
            add(tuple(away * root), share, size, tuple(away * reach), 'slab' if i != 2 else None)
        for i in range(9):
            angle = .7 + i * 2.4 + rng.uniform(-.3, .3)
            away, h = np.array((math.cos(angle), math.sin(angle))), min(16, height * .5) * rng.uniform(.35, .8)
            shards.append((tuple(away * (24 + 4 * (-1) ** i)), h, rng.uniform(3, 5), splay(away, h, rng.uniform(5, 30)),
                           'slab' if i % 3 else None))
    return shards


def model(name, lod, parts):
    phase = int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], 'little') / 2 ** 32
    vertices, records, refs = [], [], []
    for part, faces in parts:
        indices = []
        for face in faces:
            normal = sum(np.cross(b - face[0], c - face[0]) for b, c in zip(face[1:], face[2:]))
            size = np.linalg.norm(normal)
            if size < 1e-6:
                continue
            normal = normal / size
            up = np.array((0., 0., 1.)) - normal * normal[2]
            if np.linalg.norm(up) < .1:
                up = np.array((0., 1., 0.)) - normal * normal[1]
            up /= np.linalg.norm(up)
            across = np.cross(up, normal)
            first = len(vertices) // 12
            for p in face:
                vertices.extend([*p, *normal, 1, 1, 1, 1, p @ across * .045 + phase, 1 - (p @ up * .045 + phase * .73)])
            for i in range(1, len(face) - 1):
                ab, ac = face[i] - face[0], face[i + 1] - face[0]
                # The direction of a thinner sliver rounds so badly that the game no longer finds the shard convex.
                if np.linalg.norm(np.cross(ab, ac)) > .02 * math.sqrt(max(ab @ ab, ac @ ac)):
                    indices += [first, first + i, first + i + 1]
        part = f'{name}-lod{lod}-{part}'
        records.append(dict(id=part, type='TRIANGLES', indices=indices))
        refs.append(dict(meshpartid=part, materialid='crystal'))
    return dict(id=f'{name}-lod{lod}', materials=MATERIALS, nodes=[dict(id=f'{name}-lod{lod}', parts=refs)], meshes=[
        dict(attributes=['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], vertices=[float(v) for v in vertices], parts=records)])


def build(name):
    seed, height, width, depth, radius = FORMS[name]
    shards = cluster(name, random.Random(seed), height, width, depth, radius)
    order = list(range(len(shards)))
    levels, fit = {}, None
    for lod in range(4):
        kept = order[:max(1, round(len(shards) * KEPT[lod]))]
        parts = [(f'shard{i}', shard(random.Random(seed * 100 + i), lod, shards[i][1], shards[i][2], shards[i][0], *shards[i][3:]))
                 for i in sorted(kept)]
        if fit is None:
            # The cluster fills the width and depth of its form; every level shares that fit.
            points = np.array([p for _, faces in parts for face in faces for p in face])
            low, high = points.min(axis=0), points.max(axis=0)
            edge = {i for i, (_, faces) in enumerate(parts) for face in faces for p in face
                    if (p[:2] == low[:2]).any() or (p[:2] == high[:2]).any()}
            order.sort(key=lambda i: (i > 0, -shards[i][1] * (EDGE if i in edge else 1)))
            fit = np.array((width, depth, height)) / (high - low), (low + high) / 2 * (1, 1, 0)
        for _, faces in parts:
            for face in faces:
                face[:] = [(p - fit[1]) * fit[0] for p in face]
        levels[lod] = model(name, lod, parts)
    return levels


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=ROOT / 'data/models/board/crystal')
    parser.add_argument('names', nargs='*', default=list(FORMS))
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    for name in options.names or FORMS:
        levels = build(name)
        path = options.out / f'{name}.glb'
        path.unlink(missing_ok=True)
        write_glb(path, levels=levels)
        counts = [(sum(len(p['indices']) // 3 for p in m['meshes'][0]['parts']), len(m['meshes'][0]['vertices']) // 12)
                  for m in levels.values()]
        print(name, json.dumps(counts))
