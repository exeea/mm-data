"""Paved fortification, at the board's figure scale.

blender -b --factory-startup --python tools/board-models/military/build_sandbags.py [-- <out.glb>]
Run sandbag_atlas.py separately to rebake the cloth. The same courses locate exposed
sacks, openings and raked ends in the close mesh and the two distant silhouettes.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sandbag_atlas as atlas  # noqa: E402
import earthworks as ew  # noqa: E402
from glb_geometry import write_glb  # noqa: E402

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = ARGS[0] if ARGS else ew.MM / 'data/models/board/scenery/military/sandbags.glb'
M = ew.M
HEIGHT = 1.83  # six courses
BASE, TOP = 1.5, 1.15  # the walls' thickness at the ground and at the top
PITCH = 4.172 / 4
COURSES = (0, .319, .614, .923, 1.221, 1.529, HEIGHT)
LAST = len(COURSES) - 2
TURN = 1.1  # keep the inner face of the bend clear of its centre of curvature
RING = 10.5  # the perimeter wall's apothem
GAP = 5.0  # its ends either side of the entrance, off the +X axis
REVETMENT = 7.3  # the vehicle revetment's radius: its inner face clears a tank's corners (6.5 m)
PARK = 2.6
HIDE, HIDE_AT = 150, 12.5
SLOTS = [143, 37, 270, 215, 325, 90]
SANDBAG = {'id': atlas.NAME, 'textures': [
    {'type': role, 'filename': f'../../textures/scenery/{atlas.NAME}_{suffix}.png'}
    for role, suffix in (('DIFFUSE', 'albedo'), ('NORMAL', 'normal'), ('METALLIC_ROUGHNESS', 'orm'), ('AMBIENT', 'orm'))
]}
ATTRIBUTES = ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0']


def toward(a, b, y):
    """The point on a to b whose |y| is {@code y}."""
    t = (abs(a[1]) - y) / (abs(a[1]) - abs(b[1]))
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def arc(start, end, radius):
    """An arc of wall from bearing {@code start} to {@code end} (degrees): straight whole bags of its top course
    turning at their joints, each joint a corner of the line, as a curved sandbag wall is laid."""
    count = max(1, round(radius * math.radians(end - start) / PITCH))
    return [(radius * math.cos(a), radius * math.sin(a)) for a in np.radians(np.linspace(start, end, count + 1))]


corners = ew.hexagon(RING)[:6]
PERIMETER = [[toward(corners[1], corners[0], GAP), corners[1], corners[2]],
             [corners[3], corners[4], corners[5], toward(corners[5], corners[0], GAP)]]
REVETMENTS = [arc(35, 115, REVETMENT), arc(185, 325, REVETMENT)]


def slot(bearing):
    return SLOTS.index(min(SLOTS, key=lambda s: abs((bearing - s + 180) % 360 - 180)))


# The fire positions: the middle of each perimeter side, behind its notch, facing out.
POSITIONS = []
for line in PERIMETER:
    for a, b in zip(line, line[1:]):
        a, b = np.array(a), np.array(b)
        middle = (a + b) / 2
        along = (b - a) / np.linalg.norm(b - a)
        out = np.array([along[1], -along[0]])
        if out @ middle < 0:
            out = -out
        POSITIONS.append((middle, out))


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


class Mesh:
    def __init__(self):
        self.vertices, self.indices = [], []

    def add(self, points, normals, colours, uv):
        base = len(self.vertices) // 12
        data = np.concatenate((points * M, normals, colours, np.ones_like(points[..., :1]), uv), -1)
        self.vertices.extend(data.ravel().tolist())
        return base

    def grid(self, points, normals, colours, uv, reverse=False):
        base = self.add(points, normals, colours, uv)
        rows, cols = points.shape[:2]
        for i in range(rows - 1):
            for j in range(cols - 1):
                a = base + i * cols + j
                b, c, d = a + cols, a + cols + 1, a + 1
                self.indices.extend([a, c, b, a, d, c] if reverse else [a, b, c, a, c, d])

    def fan(self, points, normals, colours, uv, reverse, close=True):
        base = self.add(points, normals, colours, uv)
        for i in range(1, len(points) - 1 + close):
            j = 1 if i == len(points) - 1 else i + 1
            self.indices.extend([base, base + j, base + i] if reverse else [base, base + i, base + j])


def offsets(points):
    """Each polyline point's mitred unit normal (to the polyline's left) and its arc length."""
    points = [np.array(p, float) for p in points]
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + float(np.linalg.norm(b - a)))
    normals = []
    for i, p in enumerate(points):
        dirs = []
        if i > 0:
            dirs.append((p - points[i - 1]) / np.linalg.norm(p - points[i - 1]))
        if i < len(points) - 1:
            dirs.append((points[i + 1] - p) / np.linalg.norm(points[i + 1] - p))
        lefts = [np.array([-d[1], d[0]]) for d in dirs]
        mean = sum(lefts) / len(lefts)
        mean /= np.linalg.norm(mean)
        # Mitre: keep the wall's thickness through the bend.
        normals.append(mean / max(.5, float(mean @ lefts[0])))
    return points, normals, lengths


def half(z):
    """The wall's half thickness at height z: its faces' batter."""
    return BASE / 2 - (BASE - TOP) / 2 * z / HEIGHT


def rounded_corners(line):
    """A wall's line with each corner sharper than a bag's own give rounded off on TURN, as the bag crossing it turns;
    and where each corner's middle falls along it."""
    points = [np.array(p, float) for p in line]
    out, middles = [points[0]], []
    for a, v, b in zip(points, points[1:], points[2:]):
        d1, d2 = (v - a) / np.linalg.norm(v - a), (b - v) / np.linalg.norm(b - v)
        angle = math.acos(max(-1.0, min(1.0, float(d1 @ d2))))
        if angle < math.radians(20):
            out.append(v)
            continue
        reach = TURN * math.tan(angle / 2)
        p1, p2 = v - d1 * reach, v + d2 * reach
        for u in np.linspace(0, 1, 7):
            out.append((1 - u) ** 2 * p1 + 2 * u * (1 - u) * v + u * u * p2)
        middles.append(len(out) - 4)
    out.append(points[-1])
    return out, middles


class Wall:
    """One centre line, course layout and set of openings for all three levels."""

    def __init__(self, line, perimeter):
        rounded, corners = rounded_corners(line)
        points, left, lengths = offsets(rounded)
        self.points, self.left, self.lengths = np.array(points), np.array(left), np.array(lengths)
        self.corners = corners
        runs = [0.] + [lengths[i] for i in corners] + [lengths[-1]]
        joints = [0.]
        holes = []
        for start, end in zip(runs, runs[1:]):
            count = round((end - start) / PITCH)
            if perimeter:
                holes.append(len(joints) - 1 + count // 2)
            joints.extend(np.linspace(start, end, count + 1)[1:])
        self.joints = np.array(joints)
        staggered = (self.joints[:-1] + self.joints[1:]) / 2
        self.notches = [(staggered[i - 1], staggered[i]) for i in holes]
        self.courses = []
        for c in range(LAST + 1):
            ends = self.joints if c % 2 == 0 else staggered
            if c >= 4:
                ends = ends[1:-1]
            self.courses.append([(a, b) for a, b in zip(ends, ends[1:])
                                 if c != LAST or (a, b) not in self.notches])

    def frame(self, s):
        i = np.clip(np.searchsorted(self.lengths, s) - 1, 0, len(self.points) - 2)
        t = ((s - self.lengths[i]) / (self.lengths[i + 1] - self.lengths[i]))[..., None]
        return tuple(v[i] + (v[i + 1] - v[i]) * t for v in (self.points, self.left))


# Cross section from the outside underside, around the crown to the inside underside.
# Last column is the distance on the cloth from its crown. A buried face stops under
# the next course. Exposed surfaces turn all the way around and have a folded end.
EXPOSED = np.array([
    (.42, -.99, 309), (.745, -.97, 270), (1., -.1, 184), (.93, .49, 140),
    (.67, .88, 91), (0., 1., 0), (-.67, .88, -91), (-.93, .49, -140),
    (-1.06, .085, -165), (-.88, -.72, -239), (-.78, -.97, -266)])
BURIED = np.array([(.765, -.99, 269), (.985, -.47, 213), (.665, .98, 94)])


def sack(mesh, wall, rng, c, a, b, side, start, finish, exposed):
    """A loaded sack with a heavy belly, flatter upper surface and pinched shoulders."""
    q, z, cloth_v = (EXPOSED if exposed else BURIED).T
    # Neighbours meet just behind the pinched shoulders. Give exposed tips their own shorter turn.
    t = np.array([-.047, .023, .118, .46, .875, .974, 1.047] if exposed else [-.045, .09, .90, 1.045])
    if start:
        t[:2] = [-.01, .035]
    if finish:
        t[-2:] = [.965, 1.01]
    jitter = .09 if exposed else .025
    t[len(t) // 2] += rng.uniform(-jitter, jitter)
    draped = c == 2 and (start or finish)
    if draped:
        t = np.array([-.01, .04, .18, .30, .40, .51, .68, .85, .98, 1.047])
        if finish:
            t = 1 - t[::-1]
    s = a + (b - a) * t
    centre, left = wall.frame(s)
    z0, z1 = COURSES[c:c + 2]
    width = half((z0 + z1) / 2)
    # The spread at a loaded seam is a little wider than the joint. Keep the overlap
    # when the row above leans in or the bag turns on an outside corner.
    if exposed:
        taper = np.interp(np.minimum(t, 1 - t), [-.047, .025, .14], [.74, .89, 1.])
    else:
        taper = np.array([.885, 1., 1., .885])
    taper = taper[:, None]
    phase = rng.uniform(0, 2 * math.pi)
    u = t[:, None]
    wave = np.sin(phase + 4.8 * u)
    roll = rng.uniform(-.021, .021)
    bulk = rng.uniform(.955, 1.06)
    radius = (width * .5 + .022) * taper * bulk
    lateral = width * .5 - .013 + .016 * wave + q * radius * (1 - .048 * z)
    lateral += .008 * np.sin(phase + 10 * u + z * 2.2)
    # Pinch one end of the tied cloth and flatten its upper edge into a fold.
    gather = (1 - taper) * np.sin(9 * q + phase + 2 * z)
    lateral += .026 * gather
    fullness = .38 + .62 * taper
    height = (z0 + z1) / 2 + (.5 * (z1 - z0) + .025) * z * fullness
    height += .044 * gather + roll * q + .012 * wave + .011 * np.cos(6 * u + 3.1 * q - phase)
    if c == 0:
        height = np.maximum(0, height)
    if draped:
        # The underside is pressed against the step while the upper surface slopes
        # more gently. The fill spreads into the unsupported part of the fold.
        reach = (s - a if start else b - s)[:, None]
        d = np.clip((.58 - reach) / (.36 + .20 * z), 0, 1)
        height -= (COURSES[2] - COURSES[1]) * d * d * (3 - 2 * d)
    # Slight skew in the lay, and a gathered corner either side of the folded end.
    along = unit(left)[:, ::-1] * [1, -1]
    skew = rng.uniform(-.03, .03) * q + rng.uniform(-.012, .012) * z
    skew = skew + .033 * (1 - taper) * np.sin(4 * q + phase)
    xy = centre[:, None] + side * left[:, None] * lateral[..., None] + along[:, None] * skew[..., None]
    points = np.concatenate((xy, height[..., None]), -1)
    normals = -side * unit(np.cross(np.gradient(points, t, axis=0), np.gradient(points, axis=1)))
    if not exposed:
        # Keep the broad side of the sack facing out. The shoulder rolls up
        # to the next course and the hem turns into the contact shadow.
        normals[:, :, 2] = [-1.12, .015, .91]
        normals = unit(normals)
    # Natural dye variation and contact darkening at the footing, joints and compressed lower edge.
    dye = rng.uniform(.86, 1.) * np.array([rng.uniform(.972, 1.), rng.uniform(.982, 1.), rng.uniform(.93, 1.)])
    shade = (.72 + .28 * np.clip(height / .38, 0, 1)) * fullness
    shade *= 1 - (.27 if exposed else .16) * np.maximum(-z, 0) ** 2
    if c < LAST:
        # Under another course the upper shoulder gets very little sky. Fade
        # this occlusion over the exposed steps and openings, including their ends.
        covered = np.zeros_like(s)
        for lo, hi in wall.courses[c + 1]:
            covered = np.maximum(covered, np.clip(.5 + np.minimum(s - lo, hi - s) / .25, 0, 1))
        shade *= 1 - (.40 if exposed else .13) * covered[:, None] * np.maximum(z, 0) ** 3
    shade *= 1 - .20 * np.maximum(-q, 0) ** 3
    colours = shade[..., None] * dye
    x, y = atlas.origin(rng.integers(8))
    uv = np.empty_like(xy)
    uv[..., 0] = x + atlas.LEFT + (atlas.RIGHT - atlas.LEFT) * ((u - t[0]) / (t[-1] - t[0]))
    uv[..., 1] = y + atlas.CROWN + cloth_v
    if not exposed:
        # Two curved ribs and a tucked edge at each joint. In column order:
        #  1  4  7  9
        #     3  6
        #  0  2  5  8
        keep = np.ones_like(height, dtype=bool)
        keep[[0, -1], 1] = False
        base = mesh.add(points[keep], normals[keep], colours[keep], uv[keep] / atlas.SIZE)
        faces = np.array([(3, 4, 1), (3, 1, 0), (3, 0, 2), (3, 2, 5), (3, 5, 6),
                          (6, 5, 8), (6, 8, 9), (6, 9, 7), (6, 7, 4), (6, 4, 3)])
        mesh.indices.extend((base + (faces[:, ::-1] if side > 0 else faces)).ravel().tolist())
        return
    # Keep the smooth normals of the full wrap. Only sample the visible rings
    # for export. The fold over a step needs extra rings to follow the sag.
    cross = [1, 2, 3, 4, 5, 6, 8] if c >= LAST - 1 else [1, 2, 4, 5, 6, 8]
    if start or finish:
        cross.append(10)
    rows = [0, 2, 4, 6]
    if draped:
        rows = [0, 2, 3, 4, 6, 9] if start else [0, 3, 5, 6, 7, 9]
    ix = np.ix_(rows, cross)
    points, normals, colours, uv = points[ix], normals[ix], colours[ix], uv[ix]
    q, z = q[cross], z[cross]
    for at, sign, stop in ((0, -1, start), (-1, 1, finish)):
        if not stop:
            continue
        direction = np.array([*along[at], 0]) * sign
        normals[at] = unit(normals[at] + direction * .75)
        tip = points[at].mean(0) + direction * .044
        end_uv = np.column_stack((atlas.END_X + x + atlas.END_W * q, atlas.END_Y + y - atlas.END_H * z))
        mesh.fan(np.vstack((tip, points[at])), np.vstack((direction, normals[at])),
                 np.vstack((dye * .88, colours[at])),
                 np.vstack(([atlas.END_X + x, atlas.END_Y + y], end_uv)) / atlas.SIZE, side != sign)
    mesh.grid(points, normals, colours, uv / atlas.SIZE, side > 0)


def bags(mesh, wall, seed):
    rng = np.random.default_rng(seed + 50)
    for c, course in enumerate(wall.courses):
        # Adjacent bags share a joint. The two lanes are laid independently.
        offsets = rng.uniform(-.082, .082, (2, len(course) + 1))
        for i, (a, b) in enumerate(course):
            start = i == 0 or course[i - 1][1] != a
            finish = i == len(course) - 1 or course[i + 1][0] != b
            exposed = start or finish or c == LAST or (c == LAST - 1 and any(
                a < right and b > left for left, right in wall.notches))
            for side, shift in zip((-1, 1), offsets):
                # The shoulder underneath a draped sack projects a little into the fold.
                overlap = .085 if c == 1 else 0.
                left = a - overlap if start else a + shift[i]
                right = b + overlap if finish else b + shift[i + 1]
                sack(mesh, wall, rng, c, left, right, side, start, finish, exposed)


def shell(mesh, wall, lod):
    """One tapered shell. A sack is about three pixels long at LOD1, one at LOD2."""
    full = wall.courses[LAST]
    lo, hi = full[0][0], full[-1][1]
    # Keep the breaks in the parapet at both distances. Between them only bends
    # and the ends of the rake need vertices. The longer arc can span a few bags.
    # The close mesh reuses the shell just inside the stack to stop daylight
    # through the small gaps where four rounded shoulders meet.
    core = lod == 0
    inset = .27 if core else 0.
    feet = {inset, wall.lengths[-1] - inset}
    if core:
        # A long chord can break through the curved stack on its inside.
        feet.update(wall.lengths[1:-1])
    elif wall.corners:
        for i in wall.corners:
            feet.add(wall.lengths[i])
            if lod == 1:
                feet.update((wall.lengths[i - 3], wall.lengths[i + 3]))
    else:
        # Even chords keep the last span of an arc as short as the others.
        count = math.ceil((len(wall.lengths) - 1) / (2 if lod == 1 else 4))
        feet.update(np.linspace(0, wall.lengths[-1], count + 1)[1:-1])
    samples = {lo, hi}
    for a, b in wall.notches:
        feet.add((a + b) / 2)
        if lod == 1:
            samples.update((a - .12, a + .08, b - .08, b + .12))
        else:
            samples.update((a - .27, b + .27))
    samples |= feet
    s = np.array(sorted(samples))
    centre, left = wall.frame(s)
    h = np.interp(s, [0, lo, hi, s[-1]], [.65, HEIGHT, HEIGHT, .65])
    for a, b in wall.notches:
        h[(s >= a) & (s <= b)] = COURSES[LAST]
    if core:
        h -= .35
    edge = h - (.115 if lod == 1 else .055)
    base = BASE / 2 - .026 - inset
    radius = half(h) - inset
    # Only the top needs extra vertices at openings. A straight stretch between
    # bends can fan out to all those vertices from the same two feet.
    bends = np.searchsorted(s, sorted(feet))
    for side in (-1, 1):
        bottom = np.column_stack((centre + side * left * base, np.zeros_like(h)))
        upper = np.column_stack((centre + side * left * radius[:, None], edge))
        normal = unit(np.column_stack((left * side, np.full_like(h, .12))))
        for i, j in zip(bends, bends[1:]):
            run = [i, j, *range(j, i - 1, -1)]
            points = np.vstack((bottom[[i, j]], upper[i:j + 1][::-1]))
            # Fan from the foot under the notch to keep the triangles inside its lip.
            if any(a < s[j] < b for a, b in wall.notches):
                run = run[1:] + run[:1]
                points = np.roll(points, -1, axis=0)
            colours = np.full_like(points, .99)
            colours[points[:, 2] == 0] = .79
            if core:
                colours[:] = .31
            uv = np.column_stack((s[run] / (atlas.REPEAT * PITCH),
                                  1 - points[:, 2] / HEIGHT * (1 - atlas.WALL / atlas.SIZE)))
            mesh.fan(points, normal[run], colours, uv, side > 0, close=False)
    cross = np.array([-1, 0, 1] if lod == 1 else [-1, 1])
    xy = centre[:, None] + left[:, None] * (radius[:, None] * cross)[..., None]
    points = np.concatenate((xy, np.where(cross == 0, h[:, None], edge[:, None])[..., None]), -1)
    normals = np.ones_like(points)
    normals[..., :2] = unit(left)[:, None] * (.61 * cross[:, None])
    uv = np.empty_like(xy)
    uv[..., 0] = (np.interp(s, wall.joints, np.arange(len(wall.joints)))[:, None] + .5) / atlas.REPEAT
    uv[..., 1] = (atlas.PARAPET + (1 - cross) / 2 * (atlas.WALL - atlas.PARAPET)) / atlas.SIZE
    mesh.grid(points, unit(normals), np.full_like(points, .32 if core else .92), uv)
    for i in (0, -1):
        along = np.array([left[i, 1], -left[i, 0], 0.])
        foot = np.column_stack((centre[i] + np.outer([-base, base], left[i]), [0, 0]))
        end = np.vstack((foot[:1], points[i], foot[1:]))
        n = unit(along) * (1 if i else -1)
        uv = np.column_stack((np.linspace(0, .09, len(end)), 1 - end[:, 2] / HEIGHT * (1 - atlas.WALL / atlas.SIZE)))
        mesh.fan(end, np.broadcast_to(n, end.shape), np.full_like(end, .32 if core else .87), uv, i != 0, close=False)


walls = [Wall(line, True) for line in PERIMETER] + [Wall(line, False) for line in REVETMENTS]


def level(lod):
    mesh = Mesh()
    for seed, wall in enumerate(walls):
        if lod == 0:
            bags(mesh, wall, seed)
        shell(mesh, wall, lod)
    print('LEVEL', lod, len(mesh.indices) // 3, 'TRIS', len(mesh.vertices) // 12, 'VERTICES')
    return {'materials': [SANDBAG],
            'meshes': [{'attributes': ATTRIBUTES, 'vertices': mesh.vertices,
                        'parts': [{'id': 'sandbags', 'type': 'TRIANGLES', 'indices': mesh.indices}]}],
            'nodes': [{'id': 'sandbags', 'parts': [{'meshpartid': 'sandbags', 'materialid': SANDBAG['id']}]}]}


places = []
for middle, out in POSITIONS:
    bearing = math.degrees(math.atan2(out[1], out[0]))
    places.append((f'stand-{slot(bearing)}', (*(middle - out * (BASE / 2 + .75)), 0), out))
places += [(f'vehicle-{i}', (0, side * PARK, 0), (-1, 0)) for i, side in enumerate((-1, 1))]
hide = (math.cos(math.radians(HIDE)), math.sin(math.radians(HIDE)))
places.append(('hide-0', (hide[0] * HIDE_AT, hide[1] * HIDE_AT, 0), hide))
write_glb(OUT, levels={i: level(i) for i in range(3)}, groups={'stands': ew.stands(places)})
print('WROTE', OUT)
