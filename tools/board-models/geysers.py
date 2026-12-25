"""Run: python tools/board-models/geysers.py [names...]

The magma geysers, data/models/board/scenery/geysers/magma.glb and magma-b.glb, with their far levels: a rim of welded
spatter round a pit, the lava inside it below the rim's edge, dark plates of crust afloat on the lava, and an apron that
runs out in a ragged edge among loose stones and crumbs. The stones reach the outline that the ground decal
(decals/geysers) was made for. The far levels sample the same rim, the largest stones and fewer plates. The same names
always give the same geysers. Run tools/face_overlaps.py after it.
"""
import sys
from pathlib import Path

import numpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from glb_geometry import write_glb  # noqa: E402

FOLDER = HERE.parents[1] / 'data/models/board/scenery/geysers'
# The pit's radius, the lava's height in it, the rim's lowest share of the whole height, the outline's box (least and
# greatest x and y, the height) and the outline's radius every 12 degrees from due west, against the clock.
GEYSERS = {
    'magma': dict(seed=5, pit=5.6, lava=3.05, low=.74, texture='geyser-spatter',
                  box=(-22.1, 19.6, -23.4, 14.6, 4.907),
                  apron=(22.1, 18.5, 20.3, 20.3, 23.2, 22.9, 16.4, 18.7, 19.4, 25.1, 16.1, 16.2, 16.4, 16.2, 19.6,
                         19.6, 18.6, 17.4, 16, 15.9, 15.9, 14.6, 14.7, 14.4, 12.4, 12.3, 12.8, 14.5, 16.9, 18.2)),
    'magma-b': dict(seed=11, pit=6.3, lava=2.3, low=.76, texture='geyser-spatter-b',
                    box=(-12.13, 16.55, -17.84, 15.19, 3.781),
                    apron=(10.4, 10.6, 10.9, 10.9, 11, 11.3, 11.5, 12, 18.1, 15.6, 10.9, 10.5, 10.5, 10.1, 16.3,
                           16.5, 11.7, 11.9, 11.2, 11.2, 14, 15.5, 13.3, 13.3, 14.7, 15.2, 16.2, 14.2, 10.8, 10.4))}
# Per level: the rim's segments, the apron's rings (shares of the way from the rim to its edge), the largest stones kept
# of each kind (STONES), the plates of crust on the lava and how much of its cell each covers: far away the gaps widen,
# or their glow would be lost.
LEVELS = (dict(segments=40, rings=(.06, .16, .28, .42, .57, .74), stones=(22, 20, 30, 44), plates=24, cover=.9),
          dict(segments=20, rings=(.1, .32, .64), stones=(10, 6, 9, 0), plates=14, cover=.86),
          dict(segments=11, rings=(.3,), stones=(0, 0, 5, 0), plates=7, cover=.7))
# Clots welded on the rim, others on the cone, stones where the apron runs out and crumbs beyond it: how many, between
# which shares of the way from the rim to the edge, their sizes and their corners.
STONES = ((22, (-.06, .07), (.6, 1.35), 5), (20, (.08, .6), (.45, 1.1), 4), (30, (.62, 1.06), (.3, .95), 4),
          (44, (.66, 1.12), (.12, .3), 3))
CRUST, BURNT, OXIDE, GLOW = (.42, .36, .35), (.78, .72, .7), (1, .7, .56), (1, .52, .34)


def noise(x, y, seed):
    """Smooth noise from -1 to 1 with features about one unit wide."""
    def corner(i, j):
        value = numpy.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return (value - numpy.floor(value)) * 2 - 1
    i, j = numpy.floor(x), numpy.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return ((corner(i, j) * (1 - u) + corner(i + 1, j) * u) * (1 - v)
            + (corner(i, j + 1) * (1 - u) + corner(i + 1, j + 1) * u) * v)


class Geyser:
    def __init__(self, name):
        self.spec = GEYSERS[name]
        self.seed = self.spec['seed']

    def edge(self, angle, tongues=True):
        """The outline the stones reach; the apron itself ends short of its long tongues."""
        apron = numpy.array(self.spec['apron'])
        if not tongues:
            apron = numpy.minimum(apron * .95, numpy.median(apron) * 1.15)
        at = (numpy.asarray(angle) + numpy.pi) / (2 * numpy.pi) * len(apron) - .5
        return numpy.interp(at, numpy.arange(-1, len(apron) + 1), [apron[-1], *apron, apron[0]])

    def crest(self, angle):
        """The rim's radius and height: thick where it is high, and lowest where the lava once ran over."""
        x, y = numpy.cos(angle), numpy.sin(angle)
        high = .5 + .5 * noise(x * 1.7 + 9, y * 1.7, self.seed) + .3 * noise(x * 5, y * 5 + 3, self.seed)
        return (self.spec['pit'] + .9 + .4 * noise(x * 3, y * 3, self.seed + 2),
                self.spec['box'][4] * (self.spec['low'] + (.93 - self.spec['low']) * numpy.clip(high, 0, 1)))

    def slope(self, angle, share, tongues=False):
        """The apron at a share of the way from the rim to its edge: a steep cone that runs out in low flow lobes."""
        rim, high = self.crest(angle)
        radius = rim + (self.edge(angle, tongues) - rim) * share
        x, y = radius * numpy.cos(angle), radius * numpy.sin(angle)
        lumps = .5 * noise(x / 3.4, y / 3.4, self.seed + 4) + .3 * noise(x / 1.5, y / 1.5, self.seed + 6)
        height = high * numpy.clip(1 - share, 0, 1) ** 2 + .7 * share * (1 - share) + lumps * (1 - share) * numpy.clip(share * 6 + .3, 0, 1)
        return numpy.stack([x, y, numpy.maximum(height, .04)], axis=-1)

    def shell(self, segments, rings):
        """Rows of points from below the lava, up the pit's wall, over the rim and down the apron to its ragged edge."""
        angle = 2 * numpy.pi * (numpy.arange(segments) + .4 * noise(numpy.arange(segments) * 3.1, 0, self.seed)) / segments
        angle = (angle + numpy.pi) % (2 * numpy.pi) - numpy.pi
        rim, high = self.crest(angle)
        around = numpy.stack([numpy.cos(angle), numpy.sin(angle)], axis=-1)

        def ring(radius, height):
            return numpy.column_stack([around * radius[:, None], numpy.broadcast_to(height, radius.shape)])
        wall = rim - .9 + .35 * noise(around[:, 0] * 4, around[:, 1] * 4, self.seed + 8)
        rows = [ring(wall - .35, self.spec['lava'] - .3), ring(wall + .2, high * .9), ring(rim, high)]
        rows += [self.slope(angle, share) for share in rings]
        return numpy.array(rows)

    def fringe(self, angle):
        """The apron's end, in tongues and notches flush with the ground."""
        end = self.slope(angle, 1 + .12 * noise(angle * 6, 5, self.seed) + .08 * noise(angle * 14, 9, self.seed))
        end[:, 2] = 0
        return end

    def stones(self, kept):
        """The place, size, corners, shape and tint of each stone, the largest first of its kind."""
        random = numpy.random.default_rng(self.seed)
        for (count, (near, far), sizes, corners), wanted in zip(STONES, kept):
            size = numpy.sort(random.uniform(*sizes, count) * random.uniform(.7, 1, count))[::-1]
            angle, share = random.uniform(-numpy.pi, numpy.pi, count), random.uniform(near, far, count)
            shape, tint = random.uniform(.7, 1.25, (count, 3, corners)), random.uniform(.75, 1, count)
            place = self.slope(angle, share, tongues=near > .6)
            place[share > .8, 2] = 0
            yield from zip(place[:wanted], size, [corners] * wanted, shape, tint)

    def plates(self, count, cover):
        """The crust on the lava: uneven plates drawn a little apart, open over the vent and here and there."""
        pit, random = self.spec['pit'], numpy.random.default_rng(self.seed + 1)
        middles = []
        while len(middles) < count:
            # Each new plate settles in the widest gap of a few tried places.
            tried = [r * numpy.array([numpy.cos(a), numpy.sin(a)]) for r, a in
                     zip(pit * numpy.sqrt(random.uniform(0, 1.1, 6)), random.uniform(0, 2 * numpy.pi, 6))]
            middles.append(max(tried, key=lambda p: min((numpy.linalg.norm(p - m) for m in middles), default=0)))
        for k, middle in enumerate(middles):
            if numpy.linalg.norm(middle) < 1.4 or k % 5 == 4:
                continue
            turn = numpy.arange(12) * numpy.pi / 6
            corners = middle + 2 * pit * numpy.column_stack([numpy.cos(turn), numpy.sin(turn)])
            for other in middles:
                # Cut the plate half way to each neighbour.
                if other is middle:
                    continue
                side = (corners - (middle + other) / 2) @ (other - middle)
                cut = []
                for p, q, a, b in zip(corners, numpy.roll(corners, -1, axis=0), side, numpy.roll(side, -1)):
                    cut += ([p] if a <= 0 else []) + ([p + (q - p) * a / (a - b)] if (a <= 0) != (b <= 0) else [])
                corners = numpy.array(cut)
            corners = middle + (corners - middle) * cover
            far = numpy.hypot(*corners.T)
            corners = corners * numpy.minimum(1, (pit + .3) / far)[:, None]
            yield middle, corners[numpy.linalg.norm(corners - numpy.roll(corners, 1, axis=0), axis=1) > .12]


def level(name, index):
    geyser, detail = Geyser(name), LEVELS[index]
    spec, vertices, parts = geyser.spec, [], {'geyser-spatter': [], 'geyser-lava': []}
    low, high = numpy.array(spec['box'][:4:2]), numpy.array(spec['box'][1:4:2])

    def add(part, points, normals, colours, faces, scale):
        start = len(vertices)
        for p, n, c in zip(points, normals, numpy.broadcast_to(colours, (len(points), 3))):
            vertices.append([*p, *n, *numpy.clip(c, 0, 1), 1, p[0] * scale, -p[1] * scale])
        parts[part].extend(start + i for i in numpy.asarray(faces).reshape(-1))

    def facets(points, faces, colour):
        """Broken stone: every face with its own normal, a little toward the sky, or the small dark sides turn black."""
        for face in faces:
            a, b, c = points[list(face)]
            normal = numpy.cross(b - a, c - a)
            normal = normal / max(numpy.linalg.norm(normal), 1e-9) + (0, 0, .6)
            add('geyser-spatter', (a, b, c), [normal / numpy.linalg.norm(normal)] * 3, colour, (0, 1, 2), .02)

    rows = geyser.shell(detail['segments'], detail['rings'])
    count, wide = rows.shape[:2]
    # The fringe has two corners to each of the last ring.
    around = numpy.arctan2(rows[2, :, 1], rows[2, :, 0])
    between = around + ((numpy.roll(around, -1) - around) % (2 * numpy.pi)) / 2
    fringe = geyser.fringe(numpy.column_stack([around, between]).reshape(-1))
    points = numpy.vstack([rows.reshape(-1, 3), fringe])
    faces = []
    for i in range(count - 1):
        for j in range(wide):
            a, b, c, d = i * wide + j, i * wide + (j + 1) % wide, (i + 1) * wide + (j + 1) % wide, (i + 1) * wide + j
            # The shorter diagonal keeps the lumps round.
            faces += ([(a, d, c), (a, c, b)] if numpy.linalg.norm(points[a] - points[c])
                      < numpy.linalg.norm(points[b] - points[d]) else [(a, d, b), (d, c, b)])
    for j in range(wide):
        a, b, first = (count - 1) * wide + j, (count - 1) * wide + (j + 1) % wide, count * wide
        c, d, e = (first + (2 * j + k) % (2 * wide) for k in range(3))
        faces += [(a, c, d), (a, d, b), (b, d, e)]
    normals = numpy.zeros_like(points)
    for face in faces:
        a, b, c = points[list(face)]
        normals[list(face)] += numpy.cross(b - a, c - a)
    normals /= numpy.linalg.norm(normals, axis=1, keepdims=True)
    # The pit's wall glows with the lava, the rim is burnt dark and rusts in patches, and the apron pales outward.
    share = numpy.r_[numpy.repeat([0, 0, 0, *detail['rings']], wide), numpy.ones(2 * wide)][:, None]
    rust = numpy.clip(.4 + 1.2 * noise(points[:, 0] / 3, points[:, 1] / 3, geyser.seed + 12), 0, 1)[:, None] * (1 - share)
    colours = numpy.array(BURNT) * (1 - share) + share
    colours += (numpy.array(OXIDE) - colours) * rust
    colours[:wide * 2] = GLOW
    add('geyser-spatter', points, normals, colours, faces, .02)

    for place, size, corners, shape, tint in geyser.stones(detail['stones']):
        turn = 2 * numpy.pi * (numpy.arange(corners) + shape[2] * .7) / corners
        foot = numpy.column_stack([numpy.cos(turn), numpy.sin(turn)]) * size * shape[0][:, None]
        base = numpy.column_stack([foot, numpy.full(corners, -.25 * size)]) + place
        # Nothing reaches below the ground; a stone sinks a little into the slope under it.
        base[:, 2] = numpy.maximum(base[:, 2], 0)
        colour = numpy.array(BURNT) * tint if place[2] > 1.2 else numpy.full(3, tint)
        ring = [(k, (k + 1) % corners) for k in range(corners)]
        if corners == 3 or index == 2:
            facets(numpy.vstack([base, place + [0, 0, size * shape[1][0]]]), [(a, b, corners) for a, b in ring], colour)
        else:
            top = numpy.column_stack([foot * .62, size * .72 * shape[1]]) + place
            facets(numpy.vstack([base, top]), [t for a, b in ring for t in ((a, b, b + corners), (a, b + corners, a + corners))]
                   + [(corners, corners + k, corners + k + 1) for k in range(1, corners - 1)], colour)

    # The lava reaches into the wall all round.
    turn = 2 * numpy.pi * numpy.arange(detail['segments']) / detail['segments']
    pool = numpy.column_stack([numpy.cos(turn) * (spec['pit'] + .3), numpy.sin(turn) * (spec['pit'] + .3),
                               numpy.full(len(turn), spec['lava'])])
    add('geyser-lava', numpy.vstack([pool, [0, 0, spec['lava']]]), [(0, 0, 1)] * (len(pool) + 1), (1, 1, 1),
        [(k, (k + 1) % len(pool), len(pool)) for k in range(len(pool))], 1 / 12)
    for middle, corners in geyser.plates(detail['plates'], detail['cover']):
        tint = numpy.array(CRUST) * (1 + .25 * noise(*middle, geyser.seed + 40))
        size = len(corners)
        dome = numpy.vstack([numpy.column_stack([corners, numpy.full(size, spec['lava'] - .05)]), [*middle, spec['lava'] + .25]])
        rise = numpy.column_stack([(corners - middle) * .25, numpy.ones(size)])
        add('geyser-spatter', dome, [*(rise / numpy.linalg.norm(rise, axis=1, keepdims=True)), (0, 0, 1)], tint,
            [(k, (k + 1) % size, size) for k in range(size)], .06)

    # The outline fills its box: the apron and its stones stretch toward each side, the pit not at all.
    at = numpy.array(vertices)
    flat = at[:, :2]
    reach = numpy.clip((numpy.hypot(*flat.T) - spec['pit'] - 1) / 5, 0, 1)[:, None]
    flat *= 1 + (numpy.where(flat < 0, low / flat.min(axis=0), high / flat.max(axis=0)) - 1) * reach
    solid = numpy.unique(parts['geyser-spatter'])
    rim = at[solid, 2] > spec['lava'] + .3
    at[solid[rim], 2] = spec['lava'] + .3 + (at[solid[rim], 2] - spec['lava'] - .3) * (
        (spec['box'][4] - spec['lava'] - .3) / (at[solid, 2].max() - spec['lava'] - .3))
    materials = [dict(id='geyser-spatter', diffuse=[1, 1, 1], roughness=1, metallic=0, textures=[
                     dict(id='geyser-spatter', type='DIFFUSE', filename=f"../../textures/scenery/{spec['texture']}_albedo.png")]),
                 dict(id='geyser-lava', diffuse=[1, 1, 1], roughness=1, metallic=0, emissive=[1, .74, .3], textures=[
                     dict(id='geyser-lava', type=role, filename=f'../../textures/terrain/lava/lava-flow_{image}.png')
                     for role, image in (('DIFFUSE', 'albedo'), ('EMISSIVE', 'emission'))])]
    return dict(id=name, materials=materials,
                meshes=[dict(attributes=['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], vertices=at.reshape(-1).tolist(),
                             parts=[dict(id=role, type='TRIANGLES', indices=[int(i) for i in indices])
                                    for role, indices in parts.items()])],
                nodes=[dict(id=name, parts=[dict(meshpartid=role, materialid=role) for role in parts])])


if __name__ == '__main__':
    for geyser in sys.argv[1:] or GEYSERS:
        levels = {i: level(geyser, i) for i in range(3)}
        write_glb(FOLDER / f'{geyser}.glb', levels=levels)
        print(geyser, [sum(len(p['indices']) // 3 for p in m['meshes'][0]['parts']) for m in levels.values()])
