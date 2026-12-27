"""Lunar base support pieces for the multi-hex buildings (BoardMultiHexBuilding), modelled in Blender.

    blender -b --factory-startup --python tools/buildings/lunar_equipment.py

Writes data/models/buildings/multihex/lunar-equipment.glb: one node per piece and level of detail (`<piece>-lod0` to
`<piece>-lod2`), each standing on its origin with its front towards +Y (north), in board units. Pieces: `tanks`
(three pressure tanks on saddles with their manifold), `plant` (a life support unit with two fans), `airlock` (a
pressure door module that stands against a facade, its back on y = 0) and `pylon` (a dome podium's corner block).
On a dome's rim, after the printed Lunar Base map, with the wall's outer face on y = 0 and the rim's top on z = 0:
`clamp` (a yellow docking clamp), `gatehouse` (the block over an entrance), `vents`, `hatch`, `unit` and `pipes`.
On the decks and towers beside a dome, after the same map: `louvre` (a long cooling unit), `pit` (a machinery well), `bracket`
(clamps a tower's wall, y = 0, to the deck), `bay`, `skylights`, `turret` and the stencilled numbers `mark1` to `mark6`.
Under the glass, on its floor: `pod` (a habitat module), `tower` (a colony block), `planter`, `array` (solar cells on a table), `lamp` and `basin`.
Painted parts take the domes' white `dome-frame`, metal `steel`, fan guards `grille`, door frames `hazard-stripes`;
armor and dark metal are the shared paints with their colour in the vertices, which also carry contact shading and
settled regolith dust.
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from glb_geometry import write_glb  # noqa: E402

MODELS = TOOLS.parent / 'data/models'
OUT = MODELS / 'buildings/multihex'
# The domes' weathered olive armor (BoardMultiHexBuilding#PAINT).
ARMOR = (.52, .54, .41)
BOARD = {'paint': 'structures/lunar/dome-frame', 'steel': 'structures/common/steel',
         'grille': 'structures/common/grille', 'hazard': 'structures/common/hazard-stripes',
         'armor': 'structures/common/painted-render', 'dark': 'structures/common/matte-steel',
         'yellow': 'structures/common/safety-yellow', 'cobalt': 'structures/common/satin-steel',
         'window': 'structures/lunar/dome-window', 'lamp': 'structures/lunar/dome-light',
         'water': 'structures/common/reflective-glass', 'green': 'structures/lunar/biodome-garden',
         'solar': 'structures/lunar/solar-cells'}
# Board units one texture repeat covers.
REPEAT = {'paint': 12.0, 'steel': 8.0, 'grille': 5.2, 'hazard': 6.0, 'armor': 24.0, 'dark': 12.0, 'yellow': 12.0,
          'cobalt': 12.0, 'window': 4.0, 'lamp': 4.0, 'water': 24.0, 'green': 24.0, 'solar': 9.0}
TINT = {'paint': (1, 1, 1), 'steel': (.82, .82, .84), 'grille': (.75, .75, .76), 'hazard': (1, 1, 1),
        'armor': ARMOR, 'dark': (.2, .2, .19), 'yellow': (.86, .88, .55), 'cobalt': (.2, .4, .62), 'window': (1, 1, 1),
        'lamp': (1, 1, 1), 'water': (1, 1.3, 1.25), 'green': (1, 1, 1), 'solar': (1, 1, 1)}
DUST = (.62, .58, .53)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def solid(obj, kind, bevel=0.0, segments=2, smooth=0.0):
    """Tag `obj` with its material kind; bevel its edges and smooth its normals below `smooth` radians."""
    obj['kind'] = kind
    if bevel > 0:
        modifier = obj.modifiers.new('Bevel', 'BEVEL')
        modifier.width = bevel
        modifier.segments = segments
        modifier.limit_method = 'ANGLE'
        modifier.angle_limit = math.radians(40)
        modifier.harden_normals = True
    if smooth > 0:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_smooth_by_angle(angle=smooth)
        obj.select_set(False)
    return obj


def box(kind, centre, size, bevel=0.0, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre, rotation=rotation)
    obj = bpy.context.active_object
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return solid(obj, kind, bevel)


def cylinder(kind, start, end, radius, sides, bevel=0.0, cap=True):
    start, end = Vector(start), Vector(end)
    axis = end - start
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=axis.length, location=(start + end) / 2,
                                        end_fill_type='NGON' if cap else 'NOTHING')
    obj = bpy.context.active_object
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(axis.normalized())
    return solid(obj, kind, bevel, segments=3, smooth=math.radians(50))


def tanks(lod):
    sides = 24 if lod == 0 else 10
    for y in (-7.0, 0.0, 7.0):
        z = 4.2
        cylinder('paint', (-10, y, z), (10, y, z), 3.0, sides, bevel=1.4 if lod == 0 else 0)
        for x in (-6.0, 6.0):
            box('steel', (x, y, 1.4), (1.2, 5.6, 2.8), bevel=.15 if lod == 0 else 0)
        if lod == 0:
            for x in (-10.4, 10.4):
                cylinder('steel', (x, y, z), (x + math.copysign(.8, x), y, z), .7, 10)
            cylinder('steel', (11.2, y, z), (11.2, y, 1.0), .45, 8)
    cylinder('steel', (11.2, -7.6, 1.0), (11.2, 7.6, 1.0), .5, 10 if lod == 0 else 6)
    if lod == 0:
        for y in (-7.0, 0.0, 7.0):
            cylinder('steel', (0, y, 7.1), (0, y, 7.9), .5, 10)
    return Vector((24, 22))


def plant(lod):
    box('paint', (0, 0, 2.6), (13.0, 9.0, 5.2), bevel=.5 if lod == 0 else 0)
    for x in (-3.2, 3.2):
        cylinder('steel', (x, 0, 5.1), (x, 0, 6.1), 2.5, 24 if lod == 0 else 10)
        box('grille', (x, 0, 6.12), (4.2, 4.2, .02))
    box('steel', (0, -4.9, 1.6), (9.0, .8, 2.6), bevel=.1 if lod == 0 else 0)
    if lod == 0:
        for x in (-5.0, 5.0):
            cylinder('steel', (x, 4.4, 1.0), (x, 6.2, 1.0), .5, 8)
            cylinder('steel', (x, 6.2, 1.0), (x, 6.2, .0), .5, 8)
    return Vector((14, 12))


def airlock(lod):
    # A pressure door module against a facade: its back on y = 0, its door facing +Y.
    box('paint', (0, 4.5, 5.4), (11.0, 9.0, 10.8), bevel=.8 if lod == 0 else 0)
    box('hazard', (0, 9.02, 4.3), (6.4, .1, 8.4))
    box('steel', (0, 9.1, 4.0), (5.0, .3, 7.4), bevel=.1 if lod == 0 else 0)
    box('steel', (0, 9.3, 4.6), (1.4, .1, .9))
    box('paint', (0, 4.5, 11.0), (8.0, 6.0, .5), bevel=.1 if lod == 0 else 0)
    if lod == 0:
        for x in (-4.6, 4.6):
            box('paint', (x, 9.2, .5), (1.6, .8, 1.0))
        cylinder('steel', (3.6, 9.1, 9.0), (3.6, 9.9, 9.0), .45, 10)
    return Vector((11, 9))


def pylon(lod):
    # A podium's corner block, a buttress without a door (only airlocks are gates): stands on the dome's foot, half
    # inside the ring building, its front (+Y) outward.
    box('paint', (0, 0, 8.5), (15.0, 18.0, 17.0), bevel=1.0 if lod == 0 else 0)
    box('paint', (0, 0, 17.3), (11.0, 13.0, .6), bevel=.15 if lod == 0 else 0)
    box('grille', (0, 9.02, 12.5), (11.0, .1, 2.4))
    for x in (-7.52, 7.52):
        box('grille', (x, 2.0, 12.5), (.1, 9.0, 2.4))
    box('steel', (0, 9.1, 1.2), (13.0, .3, 2.4), bevel=.1 if lod == 0 else 0)
    if lod == 0:
        box('paint', (3.5, -2.0, 18.4), (3.0, 3.0, 1.6), bevel=.2)
        cylinder('steel', (-4.0, 3.0, 17.6), (-4.0, 3.0, 23.0), .3, 8)
        for x in (-6.8, 6.8):
            box('steel', (x, 9.2, 8.5), (.8, .4, 17.0))
    return Vector((15, 18))


def wedge(kind, outline, low, high, bevel=0.0):
    """An upright block over a convex outline (counter-clockwise)."""
    count = len(outline)
    data = bpy.data.meshes.new(kind)
    data.from_pydata([(x, y, z) for z in (low, high) for x, y in outline], [],
                     [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
                     + [(k, (k + 1) % count, count + (k + 1) % count, count + k) for k in range(count)])
    data.update()
    obj = bpy.data.objects.new(kind, data)
    bpy.context.collection.objects.link(obj)
    return solid(obj, kind, bevel)


def beam(kind, start, end, width, depth, bevel=0.0):
    """A bar in the plane x = constant, `depth` high square to its run."""
    start, end = Vector(start), Vector(end)
    run = end - start
    return box(kind, (start + end) / 2, (width, run.length, depth), bevel, (math.atan2(run.z, run.y), 0, 0))


def clamp(lod):
    # Two yellow jaws over the rim and down the wall, a grating between them and the ram that closes them.
    fine = .22 if lod == 0 else 0
    if lod == 2:
        box('yellow', (0, 1.4, 2.0), (6.4, 12.4, 2.4))
        box('yellow', (0, 6.6, -5.0), (6.4, 2.2, 13.0))
        return
    for x in (-2.75, 2.75):
        box('yellow', (x, 1.4, 2.0), (1.3, 12.4, 2.6), fine)
        box('yellow', (x, 6.7, -5.2), (1.3, 2.4, 13.4), fine)
        beam('yellow', (x, 6.4, -10.6), (x, 2.4, -14.0), 1.3, 1.8, fine)
    box('grille', (0, 1.6, 2.4), (4.3, 11.4, .3))
    box('dark', (0, 6.6, -4.6), (4.3, 1.4, 11.6))
    box('dark', (0, -4.4, 1.6), (7.6, 2.0, 3.2), fine)
    box('hazard', (0, 7.64, -2.0), (4.2, .1, 4.4))
    if lod == 0:
        cylinder('steel', (0, 4.6, 3.3), (0, -3.6, 3.3), .75, 12)
        cylinder('dark', (0, 5.9, 3.3), (0, .8, 3.3), 1.15, 12, bevel=.15)
        for y in (-2.2, 1.4, 5.0):
            box('yellow', (0, y, 2.75), (4.4, .7, .5))
        cylinder('dark', (-3.7, 6.7, 2.0), (3.7, 6.7, 2.0), .7, 10)


def block(lod):
    # An armored block over the rim (y = 0) and down the wall, one of a row of three.
    fine = .5 if lod == 0 else 0
    box('dark', (0, .6, .7), (8.6, 10.6, 1.4), fine / 2)
    box('dark', (0, 4.6, -6.0), (8.6, 2.6, 13.0), fine / 2)
    box('armor', (0, 1.0, 2.2), (7.4, 9.6, 3.2), fine)
    box('armor', (0, 5.4, -4.0), (7.4, 3.6, 9.4), fine)
    if lod == 2:
        return
    beam('armor', (0, 5.6, -8.6), (0, 3.4, -12.6), 7.4, 1.8, fine / 2)
    for x in (-3.9, 3.9):
        box('dark', (x, 5.0, -3.6), (.7, 1.6, 7.4), .1 if lod == 0 else 0)
    if lod == 0:
        box('dark', (0, 1.0, 3.85), (4.6, 6.2, .3), .1)
        box('armor', (0, 1.0, 4.0), (3.8, 5.4, .3), .1)
        box('lamp', (0, 7.25, -1.2), (1.6, .15, .6))
        for x in (-2.9, 2.9):
            for z in (-.6, -7.4):
                cylinder('steel', (x, 7.1, z), (x, 7.45, z), .4, 8)


def gatehouse(lod):
    # The block over an entrance: cut front corners, a stepped roof with its hatch, dark braces against the rim.
    fine = .4 if lod == 0 else 0
    body = [(-9.4, -13), (9.4, -13), (9.4, .6), (6.2, 3.8), (-6.2, 3.8), (-9.4, .6)]
    wedge('armor', body, -30, 6.2, fine)
    if lod == 2:
        return
    wedge('dark', [(x * 1.045, y * 1.05 + .15) for x, y in body], 3.0, 4.3)
    wedge('dark', [(x * 1.045, y * 1.05 + .15) for x, y in body], -30, -8.0)
    wedge('armor', [(-7.4, -11), (7.4, -11), (7.4, -.2), (4.9, 2.2), (-4.9, 2.2), (-7.4, -.2)], 6.0, 7.1, fine)
    box('dark', (0, -2.3, 7.12), (6.4, 5.6, .5))
    box('armor', (0, -2.3, 7.4), (5.2, 4.4, .6), fine / 2)
    box('hazard', (0, -8.4, 7.13), (9.6, 1.6, .12))
    for x in (-10.4, 10.4):
        box('dark', (x, -7.2, .6), (2.4, 4.6, 5.2), fine)
        box('dark', (x, -1.6, .6), (2.0, 3.0, 4.0), fine)
    box('window', (0, 3.86, 1.1), (7.0, .16, 1.9))
    box('lamp', (-5.0, -5.6, 7.4), (1.0, 1.0, .7))
    box('lamp', (5.0, -5.6, 7.4), (1.0, 1.0, .7))
    if lod == 0:
        for x in (-1.5, 1.5):
            box('steel', (x, -2.3, 7.75), (.35, 2.6, .35), .08)
        for x in (-8.2, 8.2):
            for y in (-10.6, -4.0):
                box('dark', (x, y, 6.3), (1.0, 2.8, .7), .12)


def vents(lod):
    # Two banks of louvres in one armored frame, its long side along the rim.
    fine = .15 if lod == 0 else 0
    if lod == 2:
        box('dark', (0, 0, .7), (13.4, 5.4, 1.4))
        return
    for x in (-3.5, 3.5):
        box('armor', (x, 0, .6), (6.5, 6.0, 1.3), fine)
        box('dark', (x, 0, 1.0), (5.3, 4.8, .8))
        for k in range(5 if lod == 0 else 3):
            step = 1.0 if lod == 0 else 1.6
            y = (k - (2 if lod == 0 else 1)) * step
            box('armor', (x, y, 1.42), (5.3, .34 * step, .34), 0, (.5, 0, 0))


def hatch(lod):
    fine = .15 if lod == 0 else 0
    box('dark', (0, 0, .4), (7.0, 6.2, .9))
    box('armor', (0, 0, .85), (6.0, 5.2, .9), fine)
    if lod == 0:
        cylinder('dark', (0, .4, 1.2), (0, .4, 1.55), 1.35, 14)
        cylinder('steel', (0, .4, 1.5), (0, .4, 1.8), .8, 12)
        for x in (-1.9, 1.9):
            box('dark', (x, -2.5, 1.2), (1.1, .8, .6), .08)


def unit(lod):
    # A sealed equipment box with its duct and mast.
    fine = .2 if lod == 0 else 0
    box('armor', (-1.4, 0, 1.6), (6.4, 5.0, 3.2), fine)
    box('dark', (-1.4, 0, .4), (7.2, 5.8, .8))
    box('dark', (3.4, -.6, 1.1), (3.4, 2.2, 2.0), fine)
    if lod == 0:
        box('grille', (-1.4, 0, 3.22), (4.2, 3.2, .06))
        cylinder('steel', (3.6, 1.7, 0), (3.6, 1.7, 7.4), .22, 8)
        cylinder('steel', (3.6, 1.7, 6.0), (3.6, 1.1, 6.5), 1.0, 12)


def pipes(lod):
    # Three service lines out of the rim, over its edge and down the wall.
    sides = {0: 12, 1: 6, 2: 4}[lod]
    for x in (-2.3, 0, 2.3):
        end = 2.3 - abs(x) * .15
        cylinder('steel', (x, -5.0, 1.3), (x, end, 1.3), .78, sides)
        cylinder('steel', (x, end, 1.6), (x, end, -14), .78, sides)
        if lod == 0:
            cylinder('dark', (x, end, 1.95), (x, end, .5), 1.0, sides)
            cylinder('dark', (x, -5.2, 1.3), (x, -4.0, 1.3), 1.05, sides)
    if lod < 2:
        box('dark', (0, -1.6, .8), (7.2, 1.2, 1.6))
        for z in (-3.6, -10.0):
            box('dark', (0, 1.2, z), (7.2, 2.0, 1.0))


def pod(lod):
    # A habitat pod: pale walls with a lit band, a roof of raised panels, one of them solar cells, and its roof light.
    fine = .3 if lod == 0 else 0
    box('paint', (0, 0, 4.0), (21.0, 12.0, 8.0), fine)
    box('dark', (0, 0, 8.15), (19.8, 10.8, .5))
    box('cobalt', (-6.6, 0, 8.5), (5.8, 9.6, .8), fine / 2)
    if lod == 2:
        box('paint', (3.4, 0, 8.5), (13.0, 9.6, .8))
        return
    box('paint', (0, 0, 8.5), (6.0, 9.6, .8), fine / 2)
    box('paint', (6.6, 0, 8.5), (5.8, 9.6, .8), fine / 2)
    box('solar', (0, 0, 8.95), (5.0, 8.4, .12))
    for y in (-6.06, 6.06):
        box('window', (0, y, 4.8), (16.5, .14, 2.2))
    for x in (-10.56, 10.56):
        box('dark', (x, 0, 3.0), (.2, 4.4, 5.6))
    if lod == 0:
        box('dark', (6.8, 2.2, 9.3), (3.0, 3.0, .8), .15)
        cylinder('steel', (7.0, -2.6, 8.8), (7.0, -2.6, 9.7), 1.2, 12)
        box('lamp', (-9.0, 4.4, 9.1), (.8, .8, .8))


def tower(lod):
    # A colony block of three lit storeys, its top set back under a plant room.
    fine = .35 if lod == 0 else 0
    box('paint', (0, 0, 7.0), (17.0, 15.0, 14.0), fine)
    box('paint', (0, 0, 17.0), (13.0, 11.0, 6.0), fine)
    box('cobalt', (0, 0, 20.3), (11.8, 9.8, .8), fine / 2)
    if lod == 2:
        return
    for z, x, y in ((3.8, 8.56, 7.56), (10.2, 8.56, 7.56), (17.2, 6.56, 5.56)):
        for side in (-1, 1):
            box('window', (0, side * y, z), (2 * x - 3.6, .14, 2.4))
            box('window', (side * x, 0, z), (.14, 2 * y - 3.6, 2.4))
    if lod == 0:
        for side in (-1, 1):
            box('dark', (side * 7.5, 0, 14.2), (1.0, 13.0, .5))
            box('dark', (0, side * 6.5, 14.2), (15.0, 1.0, .5))
        box('dark', (-2.2, 0, 21.2), (4.4, 5.0, 1.4), .2)
        cylinder('steel', (3.4, 2.0, 20.6), (3.4, 2.0, 25.0), .22, 8)
        box('lamp', (3.4, 2.0, 25.2), (.7, .7, .7))


def lamp(lod):
    # A street lamp.
    if lod < 2:
        cylinder('dark', (0, 0, 0), (0, 0, 6.0), .22, 6)
    box('lamp', (0, 0, 6.2), (1.1, 1.1, .7), .15 if lod == 0 else 0)


def planter(lod):
    # Hydroponic beds: rows of crop in a low trough.
    box('dark', (0, 0, .7), (20.0, 10.6, 1.4), .2 if lod == 0 else 0)
    if lod == 2:
        box('green', (0, 0, 1.6), (18.8, 9.4, .8))
        return
    for y in (-3.4, 0, 3.4):
        box('green', (0, y, 2.0), (18.6, 2.3, 2.2), .7 if lod == 0 else 0)


def array(lod):
    # Solar cells on a tilted table, facing the sky over +Y.
    tilt = math.radians(-16)
    box('dark', (0, 0, 4.0), (19.4, 10.4, .5), 0, (tilt, 0, 0))
    box('solar', (0, .08, 4.3), (18.0, 9.0, .2), 0, (tilt, 0, 0))
    if lod < 2:
        for x in (-6.5, 6.5):
            box('steel', (x, 0, 1.9), (.8, .8, 3.8))
            box('dark', (x, 0, .2), (2.2, 3.4, .4))


def basin(lod):
    # A round pool in a paved lip.
    sides = {0: 32, 1: 18, 2: 10}[lod]
    cylinder('paint', (0, 0, 0), (0, 0, 1.3), 11.5, sides, bevel=.3 if lod == 0 else 0)
    cylinder('water', (0, 0, .4), (0, 0, 1.42), 9.6, sides)
    if lod == 0:
        cylinder('paint', (0, 0, 1.2), (0, 0, 2.4), 2.0, 16, bevel=.2)
        cylinder('water', (0, 0, 2.2), (0, 0, 2.55), 1.4, 16)


def octagon(wide, deep, cut):
    x, y = wide / 2, deep / 2
    return [(x - cut, -y), (x, cut - y), (x, y - cut), (x - cut, y), (cut - x, y), (-x, y - cut), (-x, cut - y), (cut - x, -y)]


def louvre(lod):
    # A long cooling grille set flush in the deck: slats in a dark frame between two end blocks, its length along Y.
    fine = .2 if lod == 0 else 0
    wedge('dark', octagon(8.0, 20.0, 1.2), 0, .5, fine)
    count = {0: 15, 1: 8, 2: 4}[lod]
    for k in range(count):
        y = (k + .5) * 16.4 / count - 8.2
        box('armor', (0, y, .66), (5.4, .5 * 16.4 / count, .3), 0, (.45 if lod < 2 else 0, 0, 0))
    if lod == 2:
        return
    for x in (-3.4, 3.4):
        box('dark', (x, 0, .6), (.8, 17.4, .8), fine / 2)
    for y in (-9.2, 9.2):
        box('dark', (0, y, .6), (5.4, 1.6, .8), fine)


def pit(lod):
    # An open machinery well: an armored kerb round dark floor, ducts and a pump in it.
    fine = .2 if lod == 0 else 0
    box('dark', (0, 0, .2), (12.0, 12.0, .4))
    for side in (-1, 1):
        box('armor', (side * 6.0, 0, .75), (1.5, 13.5, 1.5), fine)
        box('armor', (0, side * 6.0, .75), (10.6, 1.5, 1.5), fine)
    if lod == 2:
        return
    box('steel', (-2.2, 1.6, .7), (3.4, 5.0, .7), fine / 2)
    box('dark', (2.4, -1.8, .8), (3.6, 3.2, .9), fine / 2)
    cylinder('steel', (2.6, 4.4, .7), (2.6, -4.6, .7), .4, 10 if lod == 0 else 6)
    if lod == 0:
        cylinder('steel', (-4.4, -3.4, .7), (4.4, -3.4, .7), .35, 8)
        cylinder('dark', (-2.2, 1.6, 1.0), (-2.2, 1.6, 1.35), 1.2, 14)
        for x in (-4.3, 4.3):
            box('hazard', (x * 1.4, 0, 1.52), (.5, 9.0, .05))


def bay(lod):
    # A tower roof's working end: a hatch housing beside a sunk, ribbed loading panel with one corner cut away.
    fine = .22 if lod == 0 else 0
    wedge('dark', [(x - 8.4, y) for x, y in octagon(11.4, 14.6, 1.8)], 0, .9, fine)
    wedge('armor', [(x - 8.4, y) for x, y in octagon(9.6, 12.8, 1.5)], .8, 1.4, fine)
    panel = [(1.4, -10.5), (14.4, -10.5), (14.4, 10.5), (6.6, 10.5), (1.4, 2.6)]
    wedge('dark', panel, 0, .8, fine)
    wedge('steel', [(2.6, -9.3), (13.2, -9.3), (13.2, 9.3), (7.2, 9.3), (2.6, 2.2)], .7, .95)
    if lod == 2:
        return
    for x in (4.4, 6.6, 8.8, 11.0):
        top = 9.0 if x > 7 else 2.2 + (x - 2.6) * 7.1 / 4.6 - .4
        box('dark', (x, (top - 9.0) / 2, 1.0), (.55, top + 9.0, .3))
    box('dark', (-8.4, 1.6, 1.5), (5.4, 5.4, .4), fine / 2)
    box('armor', (-8.4, 1.6, 1.75), (4.0, 4.0, .5), fine / 2)
    if lod == 0:
        box('dark', (-8.4, 1.6, 2.05), (1.0, 2.8, .3), .08)
        box('dark', (-8.4, 1.6, 2.05), (2.8, 1.0, .3), .08)
        box('hazard', (-8.4, -4.2, 1.43), (7.0, 1.2, .06))
        for y in (-7.4, 7.0):
            box('lamp', (13.8, y, 1.0), (.7, .7, .5))


def skylights(lod):
    # Two dark windows in a tower's roof, their outer corners cut.
    fine = .2 if lod == 0 else 0
    for side in (-1, 1):
        def turned(points):
            points = [(x * side, y) for x, y in points]
            return points if side > 0 else points[::-1]
        wedge('dark', turned([(1.6, -5.2), (13.0, -5.2), (13.0, 2.2), (9.6, 5.2), (1.6, 5.2)]), 0, .9, fine)
        wedge('cobalt', turned([(2.7, -4.1), (11.9, -4.1), (11.9, 1.8), (9.2, 4.1), (2.7, 4.1)]), .8, 1.0)
        if lod == 0:
            box('dark', (side * 6.6, 0, 1.0), (.4, 8.2, .3))


def turret(lod):
    # A point defence mount on its eight-sided platform, its barrels outward.
    fine = .2 if lod == 0 else 0
    wedge('dark', octagon(17.0, 17.0, 4.4), 0, 1.0, fine)
    wedge('armor', octagon(15.0, 15.0, 3.9), .9, 1.5, fine)
    cylinder('dark', (0, 0, 1.4), (0, 0, 2.7), 4.2, {0: 24, 1: 12, 2: 8}[lod])
    box('dark', (0, -.8, 4.2), (4.8, 6.8, 3.2), fine * 1.6)
    if lod == 2:
        box('dark', (0, 5.2, 4.6), (2.4, 6.4, .9))
        return
    for x in (-3.5, 3.5):
        box('armor', (x, -.6, 4.5), (1.9, 5.2, 2.5), fine)
    for x in (-1.1, 1.1):
        cylinder('dark', (x, 2.2, 4.5), (x, 5.4, 4.8), .75, 12 if lod == 0 else 6)
        cylinder('steel', (x, 5.2, 4.8), (x, 9.4, 5.2), .42, 10 if lod == 0 else 6)
    if lod == 0:
        cylinder('steel', (1.2, -2.2, 5.6), (1.2, -2.2, 6.6), 1.1, 16, bevel=.3)
        box('lamp', (-1.2, -2.4, 6.0), (.8, .8, .5))
        for x in (-6.0, 6.0):
            for y in (-3.2, 3.2):
                cylinder('steel', (x, y, 1.45), (x, y, 1.75), .45, 8)


def bracket(lod):
    # What clamps a tower to the deck beside it: a foot on the deck, a web and a raking strut up the tower's wall (y = 0).
    fine = .25 if lod == 0 else 0
    box('dark', (0, 6.4, .5), (11.0, 13.6, 1.0), fine)
    box('dark', (0, 12.4, 2.4), (11.0, 2.8, 4.8), fine)
    box('dark', (0, 6.4, 2.4), (5.2, 11.0, 4.0), fine)
    beam('dark', (0, 12.0, 4.4), (0, .6, 11.0), 4.2, 2.2, fine)
    if lod == 2:
        return
    box('dark', (0, .5, 9.4), (8.4, 1.2, 5.4), fine)
    box('hazard', (0, 12.4, 4.83), (7.6, 1.2, .06))
    if lod == 0:
        for x in (-4.2, 4.2):
            cylinder('steel', (x, 13.7, 2.4), (x, 14.2, 2.4), .8, 12)
            beam('steel', (x, 10.8, 1.4), (x, .8, 6.8), .7, .7)


# A number's strokes on a cell of 4 by 6.4: across, up, wide, high, with the gaps of a stencil.
STROKES = {'a': (0, 2.8, 2.2, .8), 'b': (1.6, 1.55, .8, 2.3), 'c': (1.6, -1.55, .8, 2.3), 'd': (0, -2.8, 2.2, .8),
           'e': (-1.6, -1.55, .8, 2.3), 'f': (-1.6, 1.55, .8, 2.3), 'g': (0, 0, 2.2, .8)}
FIGURES = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg',
           'D': 'x', '-': 'g'}


def mark(number):
    def build(lod):
        # A tower's stencilled number, read with +Y up.
        for at, figure in enumerate(f'D-0{number}'):
            x = (at - 1.5) * 6.6
            for stroke in FIGURES[figure]:
                if stroke == 'x':
                    # A D's unbroken back, its two arms and its shorter front.
                    for across, up, wide, high in ((-1.95, 0, 1.25, 8), (-.35, 3.4, 2, 1.2), (-.35, -3.4, 2, 1.2), (1.5, 0, 1.25, 5)):
                        box('dark', (x + across, up, .02), (wide, high, .04))
                    continue
                across, up, wide, high = STROKES[stroke]
                box('dark', (x + across * 1.22, up * 1.22, .02), (max(1.15, wide * 1.22), max(1.15, high * 1.22), .04))
    return build


PIECES = {'tanks': tanks, 'plant': plant, 'airlock': airlock, 'pylon': pylon, 'clamp': clamp, 'block': block, 'gatehouse': gatehouse,
          'vents': vents, 'hatch': hatch, 'unit': unit, 'pipes': pipes, 'pod': pod, 'tower': tower, 'lamp': lamp, 'planter': planter, 'array': array,
          'basin': basin, 'louvre': louvre, 'pit': pit, 'bay': bay, 'skylights': skylights, 'turret': turret,
          'bracket': bracket, **{f'mark{number}': mark(number) for number in range(1, 7)}}


def generator_ring(lod, slit=False, deep=.35, printed=True):
    # Drawn by hpg_headquarters.py. The board's own rooftop generators are tools/board-models/fittings/roofs.py.
    # The printed lunar map's generator: a long, low, dark arch on its Y axis, closed at both side faces, with a hub
    # where the shaft passes. Ventilation cuts `deep` through it run along the axis, so from above it is an oval banded
    # in cyan; through them shows the lit core inside, the only part that glows. `slit` makes one long cut along the
    # centre instead, as on the map's small units. `printed` draws the Lunar Base map's forms: near-equal rounded slots, and
    # a line that keeps its width over a pale band across the middle. Cheap on purpose: no undersides, each cut on a
    # segment boundary, no bevels. LOD1 drops the cuts' walls unless it is a slit.
    full = lod == 0
    half, height = 10.5, 3.6
    radius = (half * half + height * height) / (2 * height)

    def rise(x):
        return math.sqrt(radius * radius - x * x) - (radius - height)
    if slit:
        cuts, reach = [(-.76, .76)], .55
        rows = {-1, -.76, -.38, 0, .38, .76, 1} | ({-.72, -.57, -.16, .16, .57, .72} if printed else set())
    else:
        cuts, reach = [(c - w, c + w) for c, w in ((-.63, .036), (-.44, .045), (-.235, .052), (0, .06), (.235, .052),
                                                   (.44, .045), (.63, .036))], 1.9
        rows = {edge for cut in cuts for edge in cut} | {-1, -.83, .83, 1}
    rows = sorted(rows)
    across = ([(-3.0, .91, .7), (-2.16, 1, .95), (-reach, 1, 1), (reach, 1, 1), (2.16, 1, .95), (3.0, .91, .7)]
              if full else [(-3.0, .91, .7), (-reach, 1, 1), (reach, 1, 1), (3.0, .91, .7)])
    walls = full or slit
    floor = deep + .03
    meshes = {}

    def face(kind, *corners):
        points, index, faces = meshes.setdefault(kind, ([], {}, []))
        loop = []
        for corner in corners:
            at = tuple(round(c, 4) for c in corner)
            if at not in index:
                index[at] = len(points)
                points.append(at)
            loop.append(index[at])
        faces.append(tuple(loop))

    def skin(f, y, stretch=1, lift=1, drop=0):
        return f * half * stretch, y, rise(f * half) * lift - drop

    def lens(f):
        # The map's line keeps its width to rounded ends; plain, a lens.
        return reach * .92 * (1 if printed and abs(f) < .72 else math.sqrt(max(0, 1 - (f / (cuts[0][1] + .02)) ** 2)))
    # The arch, crowned across its width and narrower at its edges, open at each cut down to the core.
    middle = len(across) // 2 - 1
    for a, b in zip(rows, rows[1:]):
        cut = any(c0 <= a and b <= c1 for c0, c1 in cuts)
        for j, (s0, s1) in enumerate(zip(across, across[1:])):
            if not (cut and j == middle):
                banded = slit and printed and abs(a + b) < .32 and (j in (1, 3) or not full)
                face('plate' if banded else 'shell', skin(a, *s0), skin(b, *s0), skin(b, *s1), skin(a, *s1))
        if cut and walls:
            face('shell', skin(a, -reach), skin(b, -reach), skin(b, -reach, drop=floor), skin(a, -reach, drop=floor))
            face('shell', skin(a, reach, drop=floor), skin(b, reach, drop=floor), skin(b, reach), skin(a, reach))
            # A dark floor round the lit core's lens shape, which is all the cut shows.
            face('shell', skin(a, -reach, drop=floor), skin(b, -reach, drop=floor), skin(b, reach, drop=floor), skin(a, reach, drop=floor))
        if cut and slit:
            face('core', skin(a, -lens(a), drop=deep), skin(b, -lens(b), drop=deep), skin(b, lens(b), drop=deep), skin(a, lens(a), drop=deep))
    for c0, c1 in cuts:
        if not slit and full:
            # An oval of lit core, widest at the arch's crown.
            c, half_cut = (c0 + c1) / 2, (c1 - c0) / 2
            wide = reach * .96 * (1 - (.18 if printed else .45) * (c / cuts[-1][1]) ** 2)
            sides, power = (12, .55) if printed else (10, 1)
            face('core', *(skin(c + half_cut * math.copysign(abs(math.cos(k * math.tau / sides)) ** power, math.cos(k * math.tau / sides)),
                                wide * math.copysign(abs(math.sin(k * math.tau / sides)) ** power, math.sin(k * math.tau / sides)), drop=deep)
                           for k in range(sides)))
        elif not slit:
            face('core', skin(c0, -reach - deep, drop=deep), skin(c1, -reach - deep, drop=deep), skin(c1, reach + deep, drop=deep), skin(c0, reach + deep, drop=deep))
        if walls:
            face('shell', skin(c0, -reach, drop=floor), skin(c0, reach, drop=floor), skin(c0, reach), skin(c0, -reach))
            face('shell', skin(c1, -reach), skin(c1, reach), skin(c1, reach, drop=floor), skin(c1, -reach, drop=floor))
    # Closed side faces, each with a modest half-round hub where the shaft passes.
    face('shell', *(skin(f, *across[-1]) for f in rows))
    face('shell', *(skin(f, *across[0]) for f in reversed(rows)))
    steps = 6 if full else 4
    arc = [(-4.3 * math.cos(k * math.pi / steps), 1.9 * math.sin(k * math.pi / steps)) for k in range(steps + 1)]
    # The map's small units join their neighbours through these hubs.
    hub = 3.75 if slit and printed else 3.5
    for y0, y1, cap in ((3.0, hub, hub), (-hub, -3.0, -hub)):
        for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
            face('shell', (x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0))
        face('shell', *((x, cap, z) for x, z in (arc if cap > 0 else reversed(arc))))
    for kind, (points, _, faces) in meshes.items():
        data = bpy.data.meshes.new(kind)
        data.from_pydata(points, [], faces)
        data.update()
        obj = bpy.data.objects.new(kind, data)
        bpy.context.collection.objects.link(obj)
        solid(obj, kind, smooth=math.radians(35))
    return Vector((21, 7))


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def collect(name):
    """The scene's objects as one kit node: triangles by material kind, box-projected UVs, contact and dust shading."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    kinds, welds = {}, {}
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        kind = obj['kind']
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        mesh.calc_loop_triangles()
        world = evaluated.matrix_world
        rotate = world.to_3x3().inverted().transposed()
        normals = mesh.corner_normals
        vertices, faces = kinds.setdefault(kind, ([], []))
        welded = welds.setdefault(kind, {})
        for triangle in mesh.loop_triangles:
            corners = []
            for loop in triangle.loops:
                p = world @ mesh.vertices[mesh.loops[loop].vertex_index].co
                n = (rotate @ normals[loop].vector).normalized()
                axis = max(range(3), key=lambda k: abs(n[k]))
                u, v = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][axis]
                repeat = REPEAT[kind]
                shade = .7 + .3 * smoothstep(0, 3.5, p.z)
                dust = (1 - smoothstep(.2, 2.0, p.z)) * .45 + max(0.0, n.z) * .12
                colour = [(TINT[kind][c] * (1 - dust) + DUST[c] * dust) * shade for c in range(3)]
                vertex = (p.x, p.y, p.z, n.x, n.y, n.z, *colour, 1.0, u / repeat, -v / repeat)
                key = tuple(round(x, 5) for x in vertex)
                if key not in welded:
                    welded[key] = len(vertices)
                    vertices.append(list(vertex))
                corners.append(welded[key])
            faces.append(corners)
        evaluated.to_mesh_clear()
    vertices, parts = [], []
    for kind, (vs, fs) in sorted(kinds.items()):
        base = len(vertices)
        vertices.extend(vs)
        parts.append({'id': f'{name}-{kind}', 'type': 'TRIANGLES', 'indices': [i + base for f in fs for i in f]})
    node = {'id': name, 'parts': [{'meshpartid': p['id'], 'materialid': p['id'].rsplit('-', 1)[1]} for p in parts]}
    mesh = {'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'],
            'vertices': [float(x) for v in vertices for x in v], 'parts': parts}
    return mesh, node, set(kinds), sum(len(f) for _, f in kinds.values())


def materials(kinds, folder):
    """Board materials for the kinds used, by their albedo image relative to the GLB's folder."""
    textures = os.path.relpath(MODELS / 'board/textures', folder).replace(os.sep, '/') + '/'
    return [{'id': kind, 'diffuse': [1, 1, 1], 'roughness': 1, 'metallic': 0,
             'extras': {'mmBuildingPaint': True} if kind == 'paint' else {},
             'textures': [{'type': 'DIFFUSE', 'filename': f'{textures}{BOARD[kind]}_albedo.png'}]}
            for kind in sorted(kinds)]


def main():
    levels = {}
    for level in (0, 1, 2):
        meshes, nodes, kinds = [], [], set()
        for piece, build in PIECES.items():
            reset()
            build(level)
            mesh, node, used, triangles = collect(f'{piece}-lod{level}')
            meshes.append(mesh)
            nodes.append(node)
            kinds |= used
            print(f'{piece} lod{level}: {triangles} triangles')
        levels[level] = {'materials': materials(kinds, OUT), 'meshes': meshes, 'nodes': nodes}
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'lunar-equipment.glb'
    write_glb(path, levels=levels)
    print('written', path, path.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
