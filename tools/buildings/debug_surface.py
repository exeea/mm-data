"""Small authored demo with a walkable surface: a sloped deck on a mast over a two-level base, and a tower beside it.

The base (two levels) stands in the anchor's hex, the tower (four) in the hex northwest of it. The deck covers the
anchor's hex and the three east of it with nothing but air beneath: `building_surface-deck` is its open walkable sheet.
It rises 1.5 levels per column, so its hexes are 5, 7, 7 and 8 levels up. A boom stands on the deck's northern hex and
leans out over the eastern one. The deck with its mast and the boom fall with the deck, not with the base: the helpers
`building_deck-*` and `building_mast-boom` hold them. No Blender: python debug_surface.py [FILE.glb]
"""
import sys
from math import hypot
from pathlib import Path

if __name__ == '__main__':
    sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from glb_geometry import write_glb

NAME = 'debug-surface'
LEVEL = 18
BASE = [(-34, -10), (-12, -32), (20, -32), (34, -8), (34, 10), (20, 32), (-12, 32), (-34, 10)]
TOWER = [(x - 62.34375, y + 36) for x, y in [(-30, -20), (-18, -32), (18, -32), (30, -20), (30, 20), (18, 32), (-18, 32), (-30, 20)]]
MAST = [(x + 14, y) for x, y in [(-6, -6), (6, -6), (6, 6), (-6, 6)]]
DECK = [(-40, 0), (42, -70), (83, -70), (165, 0), (83, 70), (42, 70)]
BOOM, REACH = (62.34375, 36), (62, -34, 40)  # its foot, and from there to its head


def deck_height(x, y):
    return LEVEL * (5.1 + 1.5 * x / 62.34375)


class Solid:
    """Flat-shaded polygons with one colour, as write_glb's arrays."""

    def __init__(self, name, material=None, origin=None):
        self.name, self.material, self.origin, self.vertices, self.indices = name, material, origin, [], []

    def face(self, points, colour):
        a, b, c = points[0], points[1], points[2]
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        normal = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        length = sum(value * value for value in normal) ** .5
        start = len(self.vertices) // 10
        for point in points:
            self.vertices += [*point, *(value / length for value in normal), *colour, 1]
        for i in range(1, len(points) - 1):
            self.indices += [start, start + i, start + i + 1]

    def prism(self, outline, bottom, top, colour, roof=None):
        """`bottom` and `top`: heights, or functions of x and y."""
        low = [(x, y, bottom(x, y) if callable(bottom) else bottom) for x, y in outline]
        high = [(x, y, top(x, y) if callable(top) else top) for x, y in outline]
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            self.face([low[i], low[j], high[j], high[i]], colour)
        self.face(high, roof or colour)
        self.face(low[::-1], colour)
        return self

    def boom(self, side, length, colour):
        """A leaning square post from the origin: `side` wide, running `length` times its reach past both ends."""
        corners = [(-side, -side), (side, -side), (side, side), (-side, side)]
        low = [(x - length * REACH[0], y - length * REACH[1], -length * REACH[2]) for x, y in corners]
        high = [(x + (1 + length) * REACH[0], y + (1 + length) * REACH[1], (1 + length) * REACH[2]) for x, y in corners]
        for i in range(4):
            j = (i + 1) % 4
            self.face([low[i], low[j], high[j], high[i]], colour)
        self.face(high, colour)
        self.face(low[::-1], colour)
        return self

    def sheet(self, outline, height, colour):
        self.face([(x, y, height(x, y)) for x, y in outline], colour)
        return self


def grown(outline, by):
    """A convex outline round the origin or its own middle, every corner that much further out."""
    cx, cy = (sum(axis) / len(outline) for axis in zip(*outline))
    return [(x + by * (x - cx) / hypot(x - cx, y - cy), y + by * (y - cy) / hypot(x - cx, y - cy)) for x, y in outline]


def geometry(*solids):
    nodes, meshes = [], []
    for solid in solids:
        part = {'meshpartid': solid.name}
        if solid.material:
            part['materialid'] = solid.material
        meshes.append({'attributes': ['POSITION', 'NORMAL', 'COLOR'], 'vertices': solid.vertices,
                       'parts': [{'id': solid.name, 'type': 'TRIANGLES', 'indices': solid.indices}]})
        nodes.append({'id': solid.name, 'parts': [part], **({'translation': solid.origin} if solid.origin else {})})
    materials = sorted({solid.material for solid in solids if solid.material})
    return {'materials': [{'id': name, 'diffuse': [1, 1, 1], 'roughness': .7, 'metallic': .1} for name in materials],
            'meshes': meshes, 'nodes': nodes}


def build(path):
    paint, helper = 'structures/buildings/debug-panels', (.3, .8, .7)
    shell = Solid(NAME + '-lod0-shell', paint)
    shell.prism(BASE, 0, 36, (.35, .5, .75), (.58, .63, .67))
    shell.prism(TOWER, 0, 72, (.75, .5, .35), (.58, .63, .67))
    shell.prism(MAST, 36, lambda x, y: deck_height(x, y) - 1, (.4, .43, .47))
    shell.prism(DECK, lambda x, y: deck_height(x, y) - 1.5, deck_height, (.85, .72, .3))
    foot = (*BOOM, deck_height(*BOOM))
    boom = Solid(NAME + '-lod0-boom', paint, foot).boom(5, 0, (.75, .3, .3))
    write_glb(path, levels={0: geometry(shell, boom)}, groups={'building_volumes': geometry(
        Solid('building_volume-base').prism(BASE, 0, 36, helper), Solid('building_volume-tower').prism(TOWER, 0, 72, helper),
        Solid('building_surface-deck').sheet(DECK, deck_height, helper),
        Solid('building_deck-deck').prism(grown(DECK, 2), lambda x, y: deck_height(x, y) - 3, lambda x, y: deck_height(x, y) + 1, helper),
        Solid('building_deck-mast').prism(grown(MAST, 2), 36.5, deck_height, helper),
        Solid('building_mast-boom', origin=foot).boom(6, .05, helper))})


if __name__ == '__main__':
    build(Path(sys.argv[1]) if len(sys.argv) > 1
          else Path(__file__).resolve().parents[2] / 'data/models/buildings/debug' / (NAME + '.glb'))
