"""The HPG headquarters of the HPG Complex map sheets: its halls and machinery under the great dish (hpg_dish.py).

Run: blender -b --factory-startup --python hpg_headquarters.py   (some ten minutes, nearly all of them for drop_hidden)
Writes data/models/buildings/authored/hpg-headquarters.glb: the near level and the `building_volumes` the game reads: the
solids it takes floors and heights from, the dish's sheet that units walk on, and what of the model falls with the dish. Then,
from the repository's root,
    python tools/face_overlaps.py --fix hpg-headquarters
    python tools/buildings/authored_far.py hpg-headquarters
part its coplanar faces and make its two far levels. The same output each run.

Z 0 is the lawn, 18 units a level, 2.77 units a metre in plan. A level printed on the sheets is a height over the board: the
lawn is their level 3. The origin is the middle of hex 0117 of the HPG Heliport sheet (3317 of the whole map).
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import hpg_dish  # noqa: E402
from glb_geometry import write_glb  # noqa: E402
from hpg_kit import (BLACK, BRONZE, BROWN, CONC, CORE, DECK, DIM, GREY, GRILLE, LIGHT, PALE, PIER, SAGE, SOOT, STEEL, TEAL, WALL,  # noqa: E402
                     WARM, Part, cut, drop_hidden, frame, helper_model, inset, level_model, mirrored, tint, triangles, unit)
from shapes import bent  # noqa: E402

NAME = 'hpg-headquarters'
OUTPUT = HERE.parents[1]/'data/models/buildings/authored'/(NAME+'.glb')


# -- Outlines (counter-clockwise): both the drawn walls and the volumes the game reads ----------------------------

def stadium(x, y, r, to, n=20):
    """A round tower that runs straight on to the line y = to."""
    if y > 0:
        return [(x-r, to), (x+r, to)]+[(x+r*math.cos(t), y+r*math.sin(t)) for t in np.linspace(0, math.pi, n)]
    return [(x+r, to), (x-r, to)]+[(x-r*math.cos(t), y-r*math.sin(t)) for t in np.linspace(0, math.pi, n)]


HALL = [(-631, -21), (-579, -68), (-579, -85), (-501, -126), (-66, -126), (-45, -100), (-45, 103), (-75, 126), (-501, 126), (-579, 85), (-579, 68),
        (-631, 21)]
NORTH_DECK = [(-581, 84), (-501, 122), (-95, 122), (-95, 146), (-108, 172), (-576, 172), (-581, 167)]
SOUTH_DECK = [(-576, -177), (-108, -177), (-95, -151), (-95, -122), (-501, -122), (-581, -84), (-581, -172)]
NORTH_TOWER, SOUTH_TOWER = stadium(-440, 181, 34, 124), stadium(-440, -181, 34, -124)
DARK = [(-62, -88), (-50, -100), (36, -100), (45, -91), (45, -58), (68, -58), (68, 58), (45, 58), (45, 90), (33, 103), (-50, 103), (-62, 91)]
EAST = [(68, -70), (222, -70), (241, -88), (284, -88), (302, -66), (348, -66), (372, -97), (414, -97), (447, -50), (447, 42), (407, 90), (356, 90),
        (326, 58), (68, 58)]
RADAR = cut(207, 293, 22, 128, 12)
WEST_WING, EAST_WING, ANNEX, POD = cut(190, 208, 28, 126, 6), cut(292, 324, 28, 126, 8), cut(230, 284, 126, 168, 8), cut(113, 192, 50, 106, 9)
TURRET, NECK = cut(357, 411, 114, 168, 13), [(364, 86), (404, 86), (404, 116), (364, 116)]
GENERATORS = [(108, -198), (228, -198), (231, -195), (231, -66), (108, -66)]
SMALL_BANK = [(231, -190), (286, -190), (293, -183), (293, -90), (231, -90)]
SOUTH_ANNEX, STORE = cut(100, 160, -243, -202, 7), cut(158, 213, -229, -198, 5)
# Each with its height in levels.
VOLUMES = [(HALL, 3), (NORTH_DECK, 1), (SOUTH_DECK, 1), (NORTH_TOWER, 2), (SOUTH_TOWER, 2), (DARK, 5), (EAST, 2), (RADAR, 4), (WEST_WING, 1),
           (EAST_WING, 1), (ANNEX, 1), (POD, 1), (TURRET, 2), (NECK, 2), (GENERATORS, 2), (SMALL_BANK, 1), (SOUTH_ANNEX, 2), (STORE, 1)]


def solid(outline, height):
    """A closed block: (points, triangles facing outwards)."""
    n, top = len(outline), triangles(outline)
    faces = [tuple(i+n for i in t) for t in top]+[t[::-1] for t in top]
    for i in range(n):
        j = (i+1) % n
        faces += [(i, j, n+j), (i, n+j, n+i)]
    return [(*q, 0.) for q in outline]+[(*q, height) for q in outline], faces


# -- What the halls share -----------------------------------------------------------------------------------------

def on_wall(p, a, b, z0, z1, lean=0.):
    """A frame on a wall seen from outside (x along it from a to b, y inwards, z up its slope), and the wall's length."""
    a, b = np.array([*a, 0.]), np.array([*b, 0.])
    x = unit(b-a)
    foot = a+np.array([x[1], -x[0], 0.])*lean+(0, 0, z0)
    z = unit(a+(0, 0, z1)-foot)
    return p.within(frame(foot, x, np.cross(z, x), z)), float(np.linalg.norm(b-a))


def dress(p, outline, z0, z1, lean, only=None, pitch=30., pier=DECK):
    """What stands on a hall's walls: a foot, piers and between them sunken fields, louvres or gates; windows over 40 units."""
    h = z1-z0
    for i in only if only is not None else range(len(outline)):
        wall, length = on_wall(p, outline[i], outline[(i+1) % len(outline)], z0, z1, lean)
        with wall:
            p.box(DIM, -.8, length+.8, -1.6, .5, 0, 5, omit='bk')
            if length < 14:
                continue
            m = max(1, round(length/pitch))
            w = length/m
            for k in range(m+1):
                x = min(max(k*w, 2.6), length-2.6)
                p.box(pier, x-2.3, x+2.3, -3.0, .5, 0, h*.9, omit='bk')
            for k in range(m):
                x0, x1, kind = k*w+5, k*w+w-5, (i*7+k*3) % 5
                if x1-x0 >= 7:
                    bay(p, x0, x1, h, kind)


def bay(p, x0, x1, h, kind):
    """The field between two piers of a wall h high."""
    middle = (x0+x1)/2
    if h > 40:  # The upper storey's windows, some of them lit at night.
        p.box(tint(STEEL, .13, .14, .155), x0, x1, -.7, .5, h*.56, h*.80, omit='bkt')
        panes = max(2, min(4, round((x1-x0)/6)))
        g = (x1-x0)/panes
        for j in range(1, panes):
            p.box(GREY, x0+g*j-.6, x0+g*j+.6, -1.5, .5, h*.56, h*.80, omit='bkt')
        if kind in (0, 3):
            p.quad(WARM if kind else TEAL, [(x0+.8, -.78, h*.60), (x0+g-.8, -.78, h*.60), (x0+g-.8, -.78, h*.76), (x0+.8, -.78, h*.76)])
        p.box(DECK, x0-1, x1+1, -2., .5, h*.50, h*.535, omit='bk')
        low, high = .12*h, min(.44*h, .12*h+17)
    else:
        low, high = .24*h, .74*h
    if kind == 1:  # A gate.
        p.box(BLACK, middle-6, middle+6, -.9, .5, 2, high, omit='bk')
        p.box(GREY, middle-7.2, middle+7.2, -2.2, .5, high, high+1.8, omit='bk')
        for j in range(3):
            p.box(STEEL, middle-5.4, middle+5.4, -1.5, .5, 2+j*(high-2)/3, 2+(j+.7)*(high-2)/3, omit='bklr')
    elif kind in (2, 4):  # Louvres.
        p.box(DIM, x0, x1, -.8, .5, low, high, omit='bkt')
        for j in range(4):
            z = low+(high-low)*(j+.3)/4
            p.box(GREY, x0+1, x1-1, -1.7, .5, z, z+(high-low)*.1, omit='bklr')
    else:
        p.box(tint(WALL, .94, .95, .94), x0, x1, -1.1, .5, low, high, omit='bk')


def steps(p, outline, z, bands):
    """Stepped kerbs round a roof: (inset, width, height over z, finish) each."""
    for off, w, h, look in bands:
        p.kerb(look, inset(outline, off) if off else outline, z-3, z+h, w, .8, depth=h+3)


def battlements(p, a, b, z0, z1, pitch=13., size=5., first=6., look=GREY):
    """The short piers that stand outside a deck's edge."""
    wall, length = on_wall(p, a, b, 0, 1)
    x = first
    with wall:
        while x < length-3:
            p.box(look, x-size/2, x+size/2, -size-1.2, .5, z0, z1, omit='bk')
            x += pitch


def fan_box(p, x, y, z, w=10., h=3.2, look=PALE):
    p.box(look, x-w/2, x+w/2, y-w/2, y+w/2, z, z+h, .7)
    e = w*.36
    p.quad(GRILLE, [(x-e, y-e, z+h+.15), (x+e, y-e, z+h+.15), (x+e, y+e, z+h+.15), (x-e, y+e, z+h+.15)])


def lines(p, look, spans, z, w=.7):
    """Joints and markings on a deck."""
    for a, b in spans:
        a, b = np.array([*a, z+.12]), np.array([*b, z+.12])
        side = np.cross((0, 0, w/2), unit(b-a))
        p.quad(look, [a-side, b-side, b+side, a+side])


def pipe(p, look, path, r, sides=8, bend=6):
    p.tube(look, bent(path, bend), r, sides)


# -- West hall, its side decks and round towers --------------------------------------------------------------------

def gun(p, x, y, z):
    """A long gun in its armoured sleeve, looking west."""
    with p.at(x, y, z):
        p.box(CONC, -2, 34, -7.2, 7.2, 0, 11, 2)
        p.box(DIM, -1, 33, -3.8, 3.8, 10.6, 12.6, .6)
        for k in (6, 14, 22, 30):
            p.box(DECK, k-1, k+1, -7.8, 7.8, 0, 11.6)
        p.box(PALE, -21, -2, -6, 6, 1, 10, 1.5)
        p.box(DIM, -8, -5, -6.7, 6.7, 0, 10.7, .4)
        p.tube(BLACK, [(-20, 0, 6), (-62, 0, 6)], 2.7, 9)
        p.tube(SOOT, [(-20, 0, 6), (-37, 0, 6)], 3.9, 9)
        p.tube(SOOT, [(-57, 0, 6), (-65, 0, 6)], 3.7, 9)


def west_hall(p):
    p.batter(WALL, HALL, 0, 54, 5, BROWN)
    dress(p, HALL, 0, 54, 5, only=(0, 1, 9, 10, 11), pitch=33)
    dress(p, HALL, 17, 54, 5*37/54, only=(2, 3, 4, 7, 8), pitch=52)  # Above the side decks.
    steps(p, HALL, 54, ((0, 9, 2.6, CONC), (9.6, 2.2, 1.4, DIM)))
    # The pale deck between the sunken court and the dish, with a trench along either side.
    pale = tint(CONC, .80, .815, .80)
    p.slab(pale, [(-520, -92), (-60, -92), (-60, 92), (-520, 92), (-523, 88), (-523, -88)], 54, 55.0, .7)
    for s in (1, -1):
        p.slab(pale, mirrored([(-567, 79), (-526, 79), (-526, 94), (-517, 94), (-517, 115), (-513, 115)], s), 54, 55.0, .7)
        p.slab(tint(CONC, .56, .58, .58), mirrored([(-519, 92), (-514, 92), (-514, 117), (-519, 117)], s), 54, 56.4, .5)
        low, high = sorted((s*92, s*116))
        for x in (-470, -425, -300, -200):
            p.box(DIM, x-1.5, x+1.5, low, high, 54, 55.2)
        with p.at(-542, s*59, 54):  # A pale machine plate in the court with its slatted hoist.
            p.box(PALE, -15, 15, -20, 20, 0, 1.6, .7)
            p.box(GREY, -10, 3, 4, 16, 1.5, 6.5, 1)
            for k in range(6):
                p.box(BLACK, -9.4+2.1*k, -8.3+2.1*k, 4.6, 15.4, 6.3, 7.1)
            p.box(GREY, -7, -1, -15, 0, 1.5, 9.5, .8)
            p.tube(STEEL, [(-4, -12, 9.5), (-4, 10, 14.5)], 1.3, 6)
            p.box(LIGHT, 8, 11, 10, 14, 1.5, 4)
        a, b = ((-628, -24), (-582, -65.5)) if s < 0 else ((-582, 65.5), (-628, 24))
        wall, length = on_wall(p, a, b, 0, 54)
        with wall:  # Exhausts on the nose's slanting wall.
            middle = length/2
            p.box(tint(STEEL, .24, .25, .265), middle-20, middle+20, -13, 3, 3, 50, 3)
            for x in (middle-12, middle, middle+12):
                p.box(BLACK, x-4.6, x+4.6, -14.2, -10, 30, 46, .8)
                p.box(PALE, x-4.2, x+4.2, -11, -4, 49.6, 51.4, .5)
                for j in range(4):
                    p.box(GREY, x-4, x+4, -15, -13, 31.5+3.6*j, 33.2+3.6*j)
    lines(p, DIM, [((-590, -52), (-590, 52)), ((-598, -30), (-598, 30)), ((-566, -36), (-566, 36)), ((-612, -10), (-528, -10)),
                   ((-612, 6), (-528, 6))], 54.05)
    lines(p, tint(STEEL, .42, .45, .48), [((-606, -22), (-606, 22)), ((-606, -22), (-560, -22)), ((-606, 19), (-575, 19))], 54.05, .9)
    gun(p, -503, 7, 55.0)
    gun(p, -503, -14, 55.0)
    with p.at(-485, -56, 55.0):
        p.prism(DIM, cut(-21, 21, -19, 19, 5), 0, 6, 2, smooth=False)
        p.prism(PALE, cut(-15.5, 15.5, -13.5, 13.5, 3), 6, 7.4, .8, smooth=False)
        p.box(CONC, -10, 10, -8, 8, 7.3, 8.2, .4)
    with p.at(-487, 28, 55.0):
        p.box(PALE, -13, 13, -9, 9, 0, 1.8, .6)
        p.box(DECK, -9, 9, -6, 6, 1.7, 2.4)
    # Machines on the roof under the dish: air handlers, ducts and cable runs to the bearing, clear of the hexes' middles.
    for x, y in ((-120, 68), (-300, -70), (-108, -70), (-80, -70)):
        fan_box(p, x, y, 55.0, 15, 6)
    for s in (1, -1):
        pipe(p, GREY, [(-470, s*84, 58), (-262, s*84, 58), (-236, s*46, 58), (-226, s*32-26, 58)], 2.1)
        pipe(p, BRONZE, [(-470, s*79, 57.4), (-268, s*79, 57.4), (-240, s*42, 57.4), (-228, s*28-26, 57.4)], 1.5, 6)
    for s, deck in ((1, NORTH_DECK), (-1, SOUTH_DECK)):
        side_deck(p, s, deck)
    for s, tower in ((1, NORTH_TOWER), (-1, SOUTH_TOWER)):
        round_tower(p, s, tower)


def side_deck(p, s, deck):
    """The deck a level up along one side of the hall: panelled floor, low parapet, battlements, tanks at the hall's wall."""
    p.batter(WALL, deck, 0, 18, 2, DECK)
    for a, b in zip(deck, deck[1:]+deck[:1]):
        if max(abs(a[1]), abs(b[1])) < 123 or a[0] == b[0] == -95:
            continue  # The hall stands there.
        wall, length = on_wall(p, a, b, 0, 18)
        with wall:
            p.box(CONC, -.2, length+.2, -1, 4.2, 17, 22, .9)
            p.box(DIM, -.6, length+.6, -2.8, .5, 0, 4, omit='bk')
            p.box(DECK, 0, length, -1.8, .5, 11.5, 13.4, omit='bk')
        if length > 40:
            battlements(p, a, b, 9, 20.5)
    far = 168 if s > 0 else 172
    lines(p, tint(CONC, .36, .375, .38), [((x, s*126), (x, s*far)) for x in range(-545, -100, 42)]
          + [((-572, s*150), (-100, s*150)), ((-572, s*163), (-100, s*163))], 18.05)
    for x, length in ((-484, 30), (-150, 34)):
        with p.at(x, s*138, 18):
            p.tube(BLACK, [(-length/2-2, 0, 5.4), (length/2+2, 0, 5.4)], 4.4, 8)
            for k in (-length/2+4, length/2-4):
                p.box(GREY, k-1.4, k+1.4, -5, 5, 0, 6)
    with p.at(-546, s*110, 18, turn=s*28):
        p.box(LIGHT, -9, 9, -3, 3, 0, 5, .8)
        p.box(tint(STEEL, .42, .10, .08), -5, 2, -2.4, 2.4, 5, 6.6)
        p.box(BLACK, 10, 15, -2.6, 2.6, 0, 4.4, .6)
    for x in (-486, -180):
        y0, y1 = sorted((s*126, s*131))
        p.box(BLACK, x-5, x+5, y0, y1, 28, 37, .6)
        lamp = [(x-4, s*131.2, 29), (x+4, s*131.2, 29), (x+4, s*131.2, 36), (x-4, s*131.2, 36)]
        p.quad(TEAL, lamp if s < 0 else lamp[::-1])
    fan_box(p, -545, s*148, 18, 12, 5)
    fan_box(p, -250, s*150, 18, 14, 5)


def round_tower(p, s, tower):
    p.batter(WALL, tower, 0, 36, 2.5, CONC)
    p.kerb(DECK, tower, 33, 39, 6.5, 1.4, depth=3)
    for t in np.linspace(.2, math.pi-.2, 8):
        with p.at(-440, s*181, 0, turn=math.degrees(s*t)):
            p.box(DECK, 33, 38, -2.4, 2.4, 0, 34, omit='bl')
    with p.at(-440, s*181, 36, turn=200*s):  # Its turret.
        p.lathe(PALE, [(25, 0), (25, 1.3), (24, 2)], 20)
        p.lathe(DIM, [(14, 2), (14, 4), (12.5, 5)], 14)
        p.box(STEEL, -9, 7, -5, 5, 5, 13, 1.6)
        p.box(BLACK, -14, -7, -7.5, 7.5, 8, 15, 1.2, omit='')
        p.box(GREY, 5, 12, -3, 3, 5, 9, .8)
        for y in (-3, 3):
            p.tube(SOOT, [(-13, y, 12), (-25, y, 14.5)], 1.4, 7)
    y0, y1 = sorted((s*130, s*158))
    for x in (-462, -450, -430, -418):
        p.box(DIM, x-1, x+1, y0, y1, 36, 36.8)


# -- The high dark block under the dish's raised side ------------------------------------------------------------------

def dark_block(p):
    wall, cap, grey = tint(WALL, .86, .87, .865), tint(CONC, .58, .59, .595), tint(CONC, .62, .63, .635)
    p.batter(wall, DARK, 0, 90, 3, tint(BROWN, .66, .655, .605))
    dress(p, DARK, 0, 90, 3, only=(1, 2, 3, 4, 6, 7, 8, 9), pitch=33, pier=PIER)
    dress(p, DARK, 34, 90, 3*56/90, only=(5,), pitch=33, pier=PIER)  # Above the east hall.
    steps(p, DARK, 90, ((0, 7, 2.4, grey), (7.6, 2, 1, BLACK)))
    p.slab(cap, [(-48, 33), (36, 33), (36, 92), (30, 95), (-48, 95)], 88, 96, 2.6)
    p.slab(cap, [(-48, -92), (30, -92), (36, -88), (36, -36), (-48, -36)], 88, 96, 2.6)
    for s in (1, -1):
        y0, y1 = sorted((s*42, s*86))
        p.box(grey, 10, 30, y0, y1, 95.6, 98, .8)
        p.box(LIGHT, 24.5, 27, y0+3, y1-3, 97.8, 99, .4)
        for k in range(6):
            p.box(BLACK, -42+7*k, -38+7*k, y0+2, y1-2, 95.6, 97.2)
    # The plant in the court between the ridges.
    p.box(grey, 12, 28, -24, -4, 89, 93, .8)
    p.box(STEEL, 15, 25, -21, -7, 93, 97, .8)
    p.box(grey, 40, 60, -29, -4, 89, 95, 1)
    p.box(BLACK, 45, 56, -20, -10, 95, 98, .8)
    p.box(LIGHT, 47, 54, -18, -12, 98, 98.8)
    p.box(grey, 48, 62, 8, 28, 89, 94, 1)
    fan_box(p, 55, 18, 94, 9, 2, GREY)
    pipe(p, GREY, [(-10, 20, 92), (30, 20, 92), (44, 2, 92), (44, -30, 92)], 1.8)
    for y in (-26, 18):
        p.box(TEAL, 66.6, 68.6, y-4, y+4, 60, 68, omit='l')
    # The dark cleft to the east hall, and the row of slabs over its edge.
    p.box(SOOT, 68.5, 99, -34, 34, 36, 36.5)
    for y in (26, 12, -2, -16, -30):
        p.box(tint(CONC, .52, .535, .545), 97, 133, y-5, y+5, 36, 45, 1.4)
        p.box(PALE, 100, 131, y-3.8, y+3.8, 44.6, 45.6)
        p.box(BLACK, 94.6, 98, y-4, y+4, 37.5, 43.5, omit='br')


# -- East hall ---------------------------------------------------------------------------------------------------------

def east_hall(p):
    p.batter(WALL, EAST, 0, 36, 4.5, BROWN)
    dress(p, EAST, 0, 36, 4.5, only=range(2, 12))
    steps(p, EAST, 36, ((0, 6.4, 1.0, DECK), (6.8, 6.2, 3.4, PALE), (13.0, 1.6, .2, DIM), (14.6, 5.8, 2.2, tint(CONC, .66, .68, .68))))
    lines(p, DIM, [((386, -75), (386, -34)), ((386, 40), (386, 69)), ((336, 8), (336, 38)), ((365, -22), (426, -22)), ((412, -22), (412, 24)),
                   ((404, 24), (426, 24))], 36.05, .8)
    # The skylight slab, its two vents, seams and little grids.
    p.box(tint(PALE, .86, .875, .86), 222, 361, -40, 3, 35, 38.4, .9)
    for x in (243, 264):
        fan_box(p, x, -14, 38.4, 11, 3.4, tint(PALE, .70, .72, .72))
    for x in (302, 309):
        p.box(DECK, x-.4, x+.4, -39.5, 2.5, 38.3, 38.7)
    for x in (317, 330.5, 344):
        for y in (-8, -20):
            p.box(BLACK, x-3.2, x+3.2, y-3.2, y+3.2, 38.2, 38.8)
            for k in range(4):
                p.box(GREY, x-3.2+1.6*k, x-2.6+1.6*k, y-3.2, y+3.2, 38.7, 39.3)
    # Twin guns and service machines on the bastion's floor.
    for y in (17, -31):
        p.box(PALE, 397, 413, y-5, y+5, 36, 43, 1.2)
        p.box(DIM, 413, 418, y-3, y+3, 36, 41, .6)
        for e in (-2.6, 2.6):
            p.tube(tint(STEEL, .50, .53, .55), [(398, y+e, 40.5), (370, y+e, 40.5)], 1.7, 8)
    p.box(LIGHT, 390, 399, 28, 42, 36, 42, 1)
    p.tube(GREY, [(392, 40, 42), (392, 52, 46)], 1.4, 6)
    p.tube(GREY, [(397, 40, 42), (397, 50, 46)], 1.4, 6)
    p.box(GREY, 399, 406, 33, 38, 36, 40, .6)
    p.box(LIGHT, 394, 406, -60, -52, 36, 42, 1)
    p.box(BLACK, 394, 406, -51, -39, 36, 44, 1)
    p.box(LIGHT, 247, 278, -56, -49, 36, 39, .6)
    p.tube(GREY, [(250, -52.5, 40.5), (275, -52.5, 40.5)], 1.3, 6)
    with p.at(168, 14, 36):
        p.box(LIGHT, -6, 9, -5, 4, 0, 7, 1.2)
        p.tube(LIGHT, [(-1, 3, 5), (-1, 17, 8)], 1.7, 7)
        p.tube(GREY, [(-5, 0, 4), (-22, 0, 5)], 1.3, 6)
    # The shaft's head: a raised frame round a sunken court, three exhausts bent out of the light block behind it.
    head = [(143, -52), (143, -74), (155, -87), (195, -87), (207, -74), (207, -52), (200, -44), (150, -44)]
    p.batter(tint(WALL, .90, .91, .90), head, 20, 41, 2.5, tint(BROWN, .46, .465, .43))
    p.kerb(CONC, head, 39, 45, 6.4, 1.2, depth=4)
    for x in (162.5, 187.5):
        p.box(DIM, x-1.5, x+1.5, -82, -49, 41, 44.4)
    p.box(PALE, 146, 190, -44, -18, 35, 50, 2.4)
    p.box(CONC, 190, 200, -42, -20, 35, 45, 1.6)
    for x in (161, 170, 179):
        pipe(p, tint(STEEL, .60, .62, .62), [(x, -22, 46), (x, -8, 46), (x, -3, 38)], 3.4, 9, 7)
    # Exhaust bank on the east wall, in a dark frame.
    for y in (30, 15, 1, -13, -28):
        p.box(tint(CONC, .40, .415, .425), 443, 464, y-6.6, y+6.6, 0, 30, 2, omit='bl')
        p.box(tint(PALE, .86, .87, .80), 446, 461, y-4.8, y+4.8, 29.6, 33, 1.2)
        p.box(BLACK, 461, 465.4, y-4.4, y+4.4, 8, 24, omit='lb')
        for j in range(4):
            p.box(GREY, 464.6, 466.4, y-4.4, y+4.4, 9.5+3.6*j, 11.4+3.6*j, omit='lb')
    for y in (40, -38):
        p.box(BLACK, 441, 470, y-2.4, y+2.4, 0, 35, 1.2)
    p.box(BLACK, 464, 474, -20, 6, 0, 20, 2.4, omit='bl')
    for x, y, t in ((431, 66, 50), (434, -73, -54)):
        with p.at(x, y, 0, turn=t):
            p.box(BLACK, -3, 14, -8, 8, 6, 30, 1.6)
            for j in range(4):
                p.box(BRONZE, 13, 15.4, -6.6, 6.6, 9+5*j, 12+5*j, omit='lb')
    p.box(tint(STEEL, .30, .36, .40), 309, 341, -76, -66, 0, 20, 1.4)
    p.box(TEAL, 322, 328, -73, -69, 20, 20.4)
    battlements(p, (68, -70), (107, -70), 12, 30, 13, 6, 8)
    battlements(p, (107, 58), (68, 58), 12, 30, 13, 6, 8)


# -- Radar and turret ------------------------------------------------------------------------------------------------------

def radar(p):
    wall, cap, grey = tint(WALL, .96, .97, .96), tint(CONC, .62, .63, .635), tint(CONC, .60, .62, .62)
    p.batter(wall, RADAR, 0, 72, 4, cap)
    dress(p, RADAR, 16, 72, 4*56/72, pitch=38, pier=PIER)
    p.kerb(grey, RADAR, 70, 74.5, 5, 1, depth=2)
    # Wings one level up: sloping housings with louvres that lean on the core.
    for wing, outer, inner in ((WEST_WING, 192, 207), (EAST_WING, 318, 293)):
        p.batter(wall, wing, 0, 18, 2, cap)
        for y in (44, 68, 92, 112):
            p.loft(cap, [[(outer, y+e, 18), (inner, y+e, 18), (inner, y+e, 38), (outer, y+e, 22)] for e in (-9, 9)])
            for u in (.2, .4, .6, .8):
                x, z = outer+(inner-outer)*u, 22+16*u+.3
                p.beam(GREY, (x, y-6.5, z), (x, y+6.5, z), 1.6, 1.6, ends='')
    p.box(BLACK, 323, 331, 76, 94, 6, 16, 1)
    # Annex in the north and the pod in the west.
    p.batter(WALL, ANNEX, 0, 18, 2, CONC)
    p.kerb(DECK, ANNEX, 16, 21, 5, 1, depth=3)
    p.box(PALE, 242, 272, 146, 160, 17, 20.4, 1)
    p.box(CONC, 246, 268, 149, 157, 20.3, 21.4, .5)
    p.box(LIGHT, 250, 264, 126, 136, 18, 24, 1)
    p.batter(WALL, POD, 0, 18, 2.4, CONC)
    p.kerb(PALE, POD, 15, 20, 4, 1, depth=2)
    p.slab(PALE, cut(131, 180, 57, 90, 7), 17, 25, 3)
    p.box(BLACK, 152.6, 167.4, 58.6, 79.4, 24.8, 25.3)
    p.box(TEAL, 154, 166, 60, 78, 25.2, 25.7)
    battlements(p, (183, 106), (122, 106), 4, 18, 11.4, 5, 5)
    battlements(p, (230, 128), (207, 128), 20, 60, 11, 5, 6, cap)
    battlements(p, (293, 128), (284, 128), 20, 60, 13, 5, 4, cap)
    # Turntable: rings, dark pads on their joints, the fork with its drive.
    with p.at(251, 76, 72):
        p.lathe(tint(STEEL, .42, .445, .48), [(47, 0), (47, 3), (45.6, 4.4), (34, 4.4), (34, 2.6), (31, 2.6), (31, 5.4), (24, 5.4), (22, 3.4)], 28)
        for k in range(14):
            with p.at(turn=360/14*k):
                p.box(BLACK, 36.5, 43.5, -6, 6, 4.2, 5.6)
        for k in range(8):
            with p.at(turn=45*k+8):
                p.box(GREY, 25, 30, -2, 2, 5.2, 6.4)
        with p.at(turn=130):
            p.box(BLACK, -14, -2, -9, 9, 3, 16, 1.4)
            for s in (-1, 1):
                p.box(STEEL, -9, 9, s*17-3.4, s*17+3.4, 3, 30, 1.6)
                p.tube(GREY, [(0, s*13, 26), (0, s*22, 26)], 5.4, 12)
                p.tube(LIGHT, [(-13, s*6, 8), (4, s*6, 24)], 2, 8)
    # The panel dish looks north-west and up.
    turn, tilt = math.radians(130), math.radians(44)
    face = np.array([math.cos(turn)*math.sin(tilt), math.sin(turn)*math.sin(tilt), math.cos(tilt)])
    side = np.array([-math.sin(turn), math.cos(turn), 0])
    with p.within(frame(np.array([251, 76, 104.])+face*5, side, np.cross(face, side), face)):
        panel_dish(p)


def panel_dish(p):
    """Three facets of slats in a frame, girders behind, a feed on four struts; it looks along z."""
    for a, b, za, zb, ca, cb, bars in ((-57, -24, 9., 0, 12, 0, 7), (-24, 24, 0, 0, 0, 0, 9), (24, 57, 0, 9., 0, 12, 7)):
        def at(x, y, z):
            return x, y, za+(zb-za)*(x-a)/(b-a)+z
        outline = [(a, -33+ca), (b, -33+cb), (b, 33-cb), (a, 33-ca)]
        p.add(SAGE, [at(*q, 1) for q in outline]+[at(*q, -2.5) for q in outline],
              [[0, 1, 2, 3], [7, 6, 5, 4]]+[[4+k, 4+(k+1) % 4, (k+1) % 4, k] for k in range(4)], smooth=False, closed=True)
        for k in range(bars+1):
            x, c = a+(b-a)*(k/bars), ca+(cb-ca)*(k/bars)
            p.strip(tint(SAGE, .44, .47, .41), at(x, -33+c, 1), at(x, 33-c, 1), (0, 0, 1), .8, .9)
        for y in (-14, 14):
            p.strip(tint(SAGE, .40, .43, .38), at(a, y, 1), at(b, y, 1), (0, 0, 1), 1.3, 1.3)
        reach = .8 if ca or cb else 1
        for y in (-22*reach, 0, 22*reach):
            p.beam(STEEL, at(a+2, y, -4.4), at(b-2, y, -4.4), 2.6, 4)
    for x in (-24, -8, 8, 24):
        p.beam(tint(STEEL, .28, .31, .36), (x, -31, -6), (x, 31, -6), 3.4, 7)
    p.box(BLACK, -13, 13, -11, 11, -19, -7, 2, omit='')
    foot = [np.array(q, float) for q in ((-30, -27, 2), (30, -27, 2), (30, 27, 2), (-30, 27, 2))]
    head = [np.array(q, float) for q in ((-13, -9, 44), (13, -9, 44), (13, 9, 44), (-13, 9, 44))]
    for k in range(4):
        p.tube(STEEL, [foot[k], head[k]], 1.5, 6)
        p.tube(STEEL, [head[k], head[(k+1) % 4]], 1.5, 6)
    for a, b, c, d in ((foot[k], head[k], foot[k+1], head[k+1]) for k in (0, 2)):
        for i in range(5):
            u, w = i/5, (i+1)/5
            p.tube(GREY, [a+(b-a)*u, c+(d-c)*w] if i % 2 else [c+(d-c)*u, a+(b-a)*w], .8, 4)
    p.box(BLACK, -9, 9, -7, 7, 38, 48, 1.6, omit='')
    p.lathe(LIGHT, [(3, 30), (7, 34), (7, 38)], 14, caps='b')
    p.box(GREY, -3, 3, -16, -9, 40, 45, .6, omit='')


def turret(p):
    p.batter(WALL, TURRET, 0, 36, 4, CONC)
    dress(p, TURRET, 0, 36, 4, pitch=22)
    p.kerb(DECK, TURRET, 33, 38.6, 5.5, 1.2, depth=2.4)
    p.kerb(PALE, inset(TURRET, 7), 35, 37.4, 2.6, .5, depth=1)
    p.batter(WALL, NECK, 0, 36, 2, CONC)
    p.box(BLACK, 374, 394, 92, 104, 35.5, 36.3)
    p.box(TEAL, 376, 392, 94, 102, 36.2, 36.7)
    for x in (368, 400):
        p.box(PALE, x-2, x+2, 86, 116, 35, 39, .7)
    for t in (0, 90, 180):
        with p.at(384, 141, 0, turn=t):
            p.box(BLACK, 27, 37, -6, 6, 4, 31, 1.4)
            for j in range(4):
                p.box(BRONZE, 36, 38.2, -4.6, 4.6, 8+5*j, 11+5*j, omit='lb')
    with p.at(384, 139, 36, turn=52):
        p.lathe(STEEL, [(20, 0), (20, 3), (18.5, 4.5), (13, 4.5), (13, 7), (11, 8.5)], 20)
        p.lathe(LIGHT, [(16.6, 4.4), (16.6, 5.4), (15, 5.4)], 20, caps='')
        p.box(tint(STEEL, .36, .40, .46), -11, 7, -8, 8, 7, 19, 2.4)
        p.box(BLACK, 2, 24, -6.4, 6.4, 12, 20, 1.4, omit='')
        for k in range(5):
            p.box(GREY, 4+4*k, 5.6+4*k, -6.8, 6.8, 11.6, 20.5)
        for y in (-3.4, 3.4):
            p.tube(SOOT, [(22, y, 16), (37, y, 17)], 2.2, 8)
        for x, y in ((16, 12), (5, 14), (16, -12), (-7, -13)):
            p.lathe(tint(PALE, .86, .84, .76), [(4.2, 8), (5.4, 11), (4.6, 15), (2, 17.4)], 10, x, y)


# -- Generators ------------------------------------------------------------------------------------------------------------

def drum(p, x, y, half, radius, z, width, slits):
    """A generator: a round dark drum over the shaft, `half` its reach each way, its crown at z. `slits` are the angles of
    cuts of one size across it; without them it has one, along its arc. A cut is a narrow gap behind a dark lip, its glowing
    core sunk in it."""
    shell, lip = tint(STEEL, .235, .247, .268), tint(STEEL, .085, .09, .10)
    w, centre, end = width/2, z-radius, math.asin(half/radius)
    arc = np.linspace(-end, end, 13 if slits else 11)
    inner = 8.2 if slits else 2.4  # The shoulders end here.

    def at(t, r, across):
        return x+r*math.sin(t), y+across, centre+r*math.cos(t)

    def skin(look, angles, rows, smooth=True):
        """A surface through arcs: `rows` of (across, off the radius), numbers or one for every angle, from south to north."""
        n = len(angles)
        verts = [at(t, radius+(off[k] if np.ndim(off) else off), across[k] if np.ndim(across) else across)
                 for across, off in rows for k, t in enumerate(angles)]
        p.add(look, verts, [[i*n+k, i*n+k+1, (i+1)*n+k+1, (i+1)*n+k] for i in range(len(rows)-1) for k in range(n-1)], smooth=smooth)
    for s in (-1, 1):  # Its shoulders and its flat sides.
        rows = [(s*w, -.42*w), (s*w*.93, -.2*w), (s*w*.79, -.055*w), (s*inner, 0.)]
        skin(shell, arc, rows if s < 0 else rows[::-1])
        rows = [(s*w, -radius+1.), (s*w, -.42*w)]
        skin(tint(shell, .12, .125, .14), arc, rows if s < 0 else rows[::-1], False)
    if not slits:
        reach = .8*end
        angles = np.array([-reach, -reach+.07, *np.linspace(-reach+.2, reach-.2, 7), reach-.07, reach])
        open_, raised = np.array([0., .8]+[1.2]*7+[.8, 0.]), np.array([0.]+[.5]*9+[0.])
        for a, b in ((-end, -reach), (reach, end)):
            skin(shell, [a, b], [(-inner-.5, .03), (inner+.5, .03)])
        for s in (-1, 1):
            rows = [(s*(inner+.5), .03), (s*2.1, raised), (s*open_, raised), (s*open_, -1.7)]
            skin(lip, angles, rows if s < 0 else rows[::-1])
        skin(CORE, angles, [(-open_, -1.7), (open_, -1.7)])
        return
    o, e, length = 1.5/radius, 2.7/radius, 6.4  # Half a cut's width and its lip's, in radians; half its length.
    for a, b in zip([-end]+[t+e for t in slits], [t-e for t in slits]+[end]):
        skin(shell, np.linspace(a, b, max(1, round((b-a)/.15))+1), [(-inner-.9, -.1), (inner+.9, -.1)])
    for t in slits:
        hole = [(o, -length+2), (o, length-2), (o*.4, length), (-o*.4, length), (-o, length-2), (-o, -length+2), (-o*.4, -length), (o*.4, -length)]
        edge = [(e, -inner-.9), (e, inner+.9), (-e, inner+.9), (-e, -inner-.9)]
        p.add(lip, [at(t+u, radius-.1, v) for u, v in edge]+[at(t+u, radius-.5, v) for u, v in hole],
              [[0, 1, 5, 4], [1, 6, 5], [1, 2, 7, 6], [2, 8, 7], [2, 3, 9, 8], [3, 10, 9], [3, 0, 11, 10], [0, 4, 11]])
        p.add(SOOT, [at(t+u, radius-d, v) for d in (.5, 2.2) for u, v in hole], [[i, (i+1) % 8, 8+(i+1) % 8, 8+i] for i in range(8)])
        p.add(CORE, [at(t+u, radius-2.2, v) for u, v in hole], [list(range(8))], smooth=False)


def shaft(p, x, z, r, y0, y1, collars=()):
    """The upper side of a shaft along y, with its collars."""
    n = 14
    arc = np.linspace(-1.35, 1.35, n+1)

    def sheet(look, rows):
        verts = [(x+radius*math.sin(t), y, z+radius*math.cos(t)) for y, radius in rows for t in arc]
        p.add(look, verts, [[k*(n+1)+i, k*(n+1)+i+1, (k+1)*(n+1)+i+1, (k+1)*(n+1)+i] for k in range(len(rows)-1) for i in range(n)])
    sheet(BLACK, [(y0, r), (y1, r)])
    for y in collars:
        sheet(tint(STEEL, .27, .29, .32), [(y-3, r+.5), (y-3, r+2.5), (y+3, r+2.5), (y+3, r+.5)])


def generators(p):
    wall, floor, kerb = tint(WALL, .94, .95, .94), tint(CONC, .46, .47, .475), tint(CONC, .64, .65, .655)
    p.batter(wall, GENERATORS, 0, 34, 3)
    p.quad(floor, [(110, -196, 24), (229, -196, 24), (229, -68, 24), (110, -68, 24)])
    dress(p, GENERATORS, 0, 34, 3, only=(0, 1, 4), pitch=32, pier=PIER)
    p.kerb(kerb, GENERATORS, 30, 37.6, 5, 1.2, depth=13.8)
    # Side walks at the volume's height with pipe runs, the shaft and its collars between the housings.
    for x0, x1 in ((114, 131), (219, 226)):
        p.box(floor, x0, x1, -192, -72, 24, 36, .8)
    for x, look in ((117, BLACK), (121.5, GREY), (126, BRONZE)):
        pipe(p, look, [(x, -72, 38), (x, -188, 38)], 1.4, 7)
    for y in (-113, -147, -180.5):
        for e in (-5, 0, 5):
            p.tube(BLACK, [(108, y+e, 38.4), (136, y+e, 38.4)], 1.5, 7)
        p.box(kerb, 112, 116, y-9, y+9, 34, 40.5, .6)
        p.box(BLACK, 97, 109, y-19.6, y-13.4, 14, 24, 1.4)
    for x in (123, 133, 214):
        p.tube(SOOT, [(x, -70, 39), (x, -90, 39)], 2.6, 9)
    shaft(p, 174.5, 20, 17.5, -193, -92, (-96, -130, -164))
    for y in (-113, -147, -180.5):
        drum(p, 174.5, y, 38, 45, 45, 26., [math.radians(11*k) for k in range(-3, 4)])
    # The small bank, a level lower.
    p.batter(wall, SMALL_BANK, 0, 18, 2, floor)
    p.kerb(kerb, SMALL_BANK, 15, 21, 4, 1, depth=3)
    shaft(p, 262, 16, 9, -167, -94)
    for y in (-105, -124, -142.5, -161):
        drum(p, 262, y, 19.5, 22, 30, 14.5, ())
    for x in (235.6, 239.4):
        p.tube(BLACK, [(x, -94, 20), (x, -176, 20)], 1.3, 6)
    for y in (-105, -143, -161):
        p.box(BLACK, 292, 303, y-2.6, y+2.6, 8, 15, 1)
    p.box(kerb, 248, 280, -187, -175, 17, 22, .8)
    # Annex and store at the south end.
    p.batter(tint(WALL, .97, .98, .97), SOUTH_ANNEX, 0, 36, 2.5, floor)
    dress(p, SOUTH_ANNEX, 0, 36, 2.5, pitch=28, pier=PIER)
    p.kerb(kerb, SOUTH_ANNEX, 33, 38, 4.4, 1, depth=2)
    p.box(kerb, 120, 136, -230, -216, 35, 38.4, .8)
    p.box(BRONZE, 104.6, 146, -211, -208.4, 35.6, 37)
    p.box(BRONZE, 147, 149.6, -238, -207, 35.6, 37.2)
    for x in (119, 135):
        p.box(TEAL, x-4, x+4, -238, -233, 35.6, 36.5)
    p.batter(wall, STORE, 0, 18, 2, floor)
    p.box(BLACK, 178, 190, -234, -228, 0, 15, 1)
    for k in range(7):
        p.box(GREY, 164+6*k, 167+6*k, -226, -203, 18, 22, .6)


# -- The file ----------------------------------------------------------------------------------------------------------------

def near_level():
    p = Part()
    hpg_dish.dish(p)
    below = {key: len(indices) for key, (_, _, indices) in p.parts.items()}
    west_hall(p)
    dark_block(p)
    east_hall(p)
    radar(p)
    turret(p)
    generators(p)
    print('hidden triangles taken off:', drop_hidden(p, below, hpg_dish.AXIS))
    return p


if __name__ == '__main__':
    near = near_level()
    write_glb(OUTPUT, levels={0: level_model(near, NAME)}, groups={'building_volumes': helper_model({
        **{f'building_volume-{i}-whole': solid(outline, 18.*levels) for i, (outline, levels) in enumerate(VOLUMES)},
        'building_surface-0-whole': hpg_dish.walking_surface(), **hpg_dish.carried()})})
    print(NAME, sum(len(rows) for rows, _, _ in near.parts.values()), 'vertices,', sum(len(i) for _, _, i in near.parts.values())//3, 'triangles')
