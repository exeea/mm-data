"""Site props built from the machines' parts: the excavation, its pipes and broken concrete, the defence gun, the
anti-tank tooth and the wrecked 'Mek limbs. Each keeps the footprint and height it is placed by; every level draws the
same seeded shapes with fewer sides."""
import math
import random

import numpy as np

from machine_shell import (BRIGHT, CONCRETE, DARK, GLASS, LOUVRE, PAINT, PLATE, RUST, STEEL, STRIPES, Machine, along, rounded, unit)
from machines import BEACON, IRON, WHITE

EARTH, SOIL = 'terrain/surfaces/dirt-ground', 'terrain/surfaces/biome-soil'
RUBBLE, SLAB = 'scenery/rubble-debris-concrete', 'scenery/rubble-slab'
PLANKS = 'structures/common/bridge-planks'
CAST, CAST_DARK, FORM = (.80, .79, .76), (.58, .57, .55), (.80, .68, .52)
BORE = (.36, .35, .34)  # A pipe's inside, which little sky reaches.
REBAR, PILE = (.62, .42, .32), (.66, .55, .48)
ARMOUR, ARMOUR_EDGE, ARMOUR_DARK = (.40, .43, .43), (.50, .53, .52), (.27, .29, .30)
WRECK, WRECK_DARK, SOOT = (.50, .51, .44), (.31, .32, .29), (.07, .065, .06)
BLACK = (.03, .03, .03)


def waves(seed, *sizes):
    """An uneven closed curve: a factor about 1 for every angle, from waves of the given sizes (two bumps up)."""
    rng = random.Random(seed)
    parts = [(k+2, size, rng.uniform(0, math.tau)) for k, size in enumerate(sizes)]
    return lambda a: 1+sum(size*math.sin(n*a+phase) for n, size, phase in parts)


def ground(m, material, points, rings, colour):
    """Earth: a rounded surface over `points`, its picture laid on from above."""
    points = np.asarray(points, float)
    normals = np.zeros_like(points)
    for ring in rings:
        for i in range(1, len(ring)-1):
            n = np.cross(points[ring[i]]-points[ring[0]], points[ring[i+1]]-points[ring[0]])
            for at in (ring[0], ring[i], ring[i+1]):
                normals[at] += n
    m.count += 1
    m.emit(material, colour, points, [unit(n) for n in normals], rings, facing=(0, 0, 1))


def heap(m, material, colour, x, y, half_x, half_y, height, seed, sides=(20, 12, 8), rows=(5, 3, 2), rough=1, sunk=0):
    """A loose heap on the ground: an uneven foot (`sunk` below it), slopes that flatten to a rounded crown off its middle."""
    n, count = m.pick(*sides), m.pick(*rows)
    foot, top = waves(seed, .08*rough, .06*rough, .04*rough, *([.05]*4 if rough > 1 else [])), waves(seed+1, .10, .08, .06)
    shift = waves(seed+2, .5)
    cx, cy = (shift(0)-1)*half_x*.4, (shift(2)-1)*half_y*.4
    points = []
    for i in range(count):
        r = 1-i/count
        for k in range(n):
            a = math.tau*k/n
            wave = foot(a) if i == 0 else 1+(top(a+i)-1)*r
            points.append((x+cx*(1-r)+half_x*r*wave*math.cos(a), y+cy*(1-r)+half_y*r*wave*math.sin(a), -sunk if i == 0 else height*(1-r**1.6)*top(2*a+i)**.7))
    points.append((x+cx, y+cy, height))
    rings = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(count-1) for k in range(n)]
    rings += [((count-1)*n+k, (count-1)*n+(k+1) % n, count*n) for k in range(n)]
    ground(m, material, points, rings, colour)


def bar(m, path, radius=.09, colour=REBAR):
    m.pipe(RUST, colour, path, radius, m.pick(5, 3))


def concrete_section(m, y, length, radius=2.2, lift=.25):
    """A concrete pipe section along y, its socket to +y, on two timber sleepers with their wedges."""
    n = m.pick(32, 16, 8, 6)
    inner, half = radius-.34, length/2
    outer = [(-half, inner), (-half, radius-.30), (-half+.05, radius-.22), (half-1.12, radius-.22), (half-1.0, radius-.03), (half-.93, radius), (half-.05, radius), (half, radius-.07), (half, inner)]
    if m.lod:
        outer = [(-half, inner), (-half, radius-.24), (half-1.1, radius-.20), (half-1.0, radius), (half, radius), (half, inner)]
    if m.lod > 1:
        outer = [(-half, inner), (-half, radius-.1), (half, radius), (half, inner)]
    centre, bore = (0, y, lift+radius), [(half, inner), (-half, inner)]
    if m.lod == 3:
        outer = outer[1:3]
        m.turned(CONCRETE, BORE, [(-half, 0), outer[0]], n, centre, (0, 1, 0))
        bore = [outer[1], (half, 0)]
    m.turned(CONCRETE, CAST, outer, n, centre, (0, 1, 0))
    m.turned(CONCRETE, BORE, bore, n, centre, (0, 1, 0))
    if m.lod < 2:
        for at in (-half+.9, half-1.7):
            m.box(PLANKS, FORM, -radius*.92, radius*.92, y+at-.32, y+at+.32, 0, .32, .04, 'b')
            for s in (-1, 1) if m.lod == 0 else ():
                m.prism(PLANKS, FORM, [(s*1.95, .32), (s*1.1, .32), (s*1.85, .92)][::s], y+at-.2, y+at+.2, 'y', .03, '')


def concrete_pipe(lod):
    m = Machine(lod)
    concrete_section(m, 0, 5.4)
    return m


def slab(m, colour, x, y, z, width, depth, thick, turn, tilt, roll, rng):
    """A broken floor slab: two cast edges, the others ragged, reinforcing bars out of the break."""
    ragged = [(rng.uniform(-.12, .12), rng.uniform(-.16, .10), rng.uniform(-.10, .10)) for _ in range(5)]
    bars = [(rng.uniform(-.7, .7), rng.uniform(.7, 1.6), rng.uniform(-.5, .5)) for _ in range(3)]
    low = [(-width, -depth), (width*(1+ragged[0][0]), -depth*(1+ragged[0][1]))]
    if m.lod < 2:
        low += [(width*(.82+ragged[1][0]), -depth*.2), (width*(1+ragged[2][0]), depth*(.45+ragged[2][1]))]
    low += [(width*(.7+ragged[3][0]), depth*(1+ragged[3][1])), (-width*(.35+ragged[4][0]), depth*(.86+ragged[4][1])), (-width, depth*.94)]
    high = [(px*(1-.05*(i % 2)), py*(1-.06*((i+1) % 2))) for i, (px, py) in enumerate(low)]
    with m.at(x, y, z, tilt, roll, turn):
        m.prism(SLAB, colour, low, 0, thick, 'z', .07, 'a' if m.lod else '', high)
        if m.lod == 0:
            for along_edge, out, bend in bars:
                bar(m, [(width*.7, depth*along_edge, thick*.5), (width*(1+.12)+out*.5, depth*along_edge+bend*.3, thick*.5+out*.1), (width+out, depth*along_edge+bend, thick*.5+out*.5)], .06)


def debris(seed, low, high):
    """A heap of broken concrete: crushed rubble under tilted floor slabs, lumps round its foot, bent bars out of it."""
    def build(lod):
        m, rng = Machine(lod), random.Random(seed)
        heap(m, RUBBLE, (.86, .84, .81), 0, 0, 7.9, 4.8, 1.5, seed, (30, 14, 8, 6), (4, 3, 2, 1), 1.4, .35)
        for k in range(m.pick(6, 6, 6, 4)):
            a = math.tau*(k+rng.uniform(-.25, .25))/6
            x, y = 4.7*math.cos(a), 2.5*math.sin(a)
            tone = rng.uniform(.88, 1)
            slab(m, (tone, tone*.985, tone*.95), x, y, rng.uniform(.35, .8), rng.uniform(1.7, 2.7), rng.uniform(1.2, 1.9), rng.uniform(.42, .6),
                 math.degrees(a)+rng.uniform(-40, 40), rng.uniform(-14, 14), rng.uniform(6, 20), rng)
        for k in range(26):
            a, far, size = rng.uniform(0, math.tau), rng.uniform(.6, 1.12), rng.uniform(.28, .75)
            corners = [(sx*size*rng.uniform(.6, 1.1), sy*size*rng.uniform(.6, 1.1), h*size*rng.uniform(.7, 1.1)) for h in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            tone, spin, lean = rng.uniform(.70, .95), rng.uniform(0, 360), rng.uniform(-20, 20)
            if lod == 0 or lod == 1 and size > .5:
                with m.at(8.0*far*math.cos(a), 4.9*far*math.sin(a), 1.5*(1-far**1.6)-.15 if far < 1 else -.25, lean, 0, spin):
                    m.hexa(CONCRETE, (tone, tone*.98, tone*.95), corners, .06, 'b')
        for k in range(6):
            x, y, a, reach = rng.uniform(-5.5, 5.5), rng.uniform(-2.6, 2.6), rng.uniform(0, math.tau), rng.uniform(1.4, 2.4)
            if lod < 2:
                c, s = math.cos(a), math.sin(a)
                bar(m, [(x, y, .6), (x+.5*reach*c, y+.5*reach*s, 1.7), (x+reach*c, y+reach*s, 2.05), (x+1.35*reach*c-.3*s, y+1.35*reach*s+.3*c, 1.75)][::1 if lod == 0 else 2], m.pick(.07, .10))
        m.fit(low, high)
        return m
    return build


def footing(m, x, y, formwork):
    """A cast pad with the column's starter bars standing in it, or the boards it is still to be cast in."""
    if formwork:
        for s in (-1, 1):
            m.box(PLANKS, FORM, x-2.5, x+2.5, y+s*2.4-.12, y+s*2.4+.12, .3, 1.75, .03, 'b')
            m.box(PLANKS, FORM, x+s*2.4-.12, x+s*2.4+.12, y-2.3, y+2.3, .3, 1.75, .03, 'b')
            if m.lod == 0:
                for t in (-1.3, 1.3):
                    m.beam(PLANKS, FORM, (x+t, y+s*2.5, 1.5), (x+t, y+s*3.5, .4), .22, .22, cut=.02)
                    m.beam(PLANKS, FORM, (x+s*2.5, y+t, 1.5), (x+s*3.5, y+t, .4), .22, .22, cut=.02)
    else:
        m.box(CONCRETE, CAST, x-2.3, x+2.3, y-2.3, y+2.3, .3, 1.5, .1, 'b')
        m.box(CONCRETE, CAST, x-.95, x+.95, y-.95, y+.95, 1.45, 2.3, .06, 'b')
    top = 4.7 if formwork else 5.2
    spots = [(-.7, -.7), (0, -.7), (.7, -.7), (.7, 0), (.7, .7), (0, .7), (-.7, .7), (-.7, 0)]
    if m.lod < 2:
        for px, py in spots[::m.pick(1, 2)]:
            bar(m, [(x+px, y+py, .5), (x+px, y+py, top)], m.pick(.07, .11))
        for z in (2.7, 3.4, 4.1)[::m.pick(1, 2)]:
            m.pipe(RUST, REBAR, [(x+px*.78/.7, y+py*.78/.7, z) for px, py in spots[::2]], m.pick(.05, .08), 3, True)
    else:
        m.box(RUST, REBAR, x-.5, x+.5, y-.5, y+.5, 1.4, top, 0, 'bt')


def site_excavation(lod):
    """An excavation: a sheet-pile wall braced round the dug floor, the bank of earth outside it and the spoil heaped at
    one end, footings cast and still in their boards, pipe sections waiting, a ladder, barriers along the open side."""
    m = Machine(lod)
    near, fine = lod == 0, lod < 2
    x0, x1, y0, y1 = -22.0, 20.0, -21.0, 21.0
    # The bank: rows across it from its foot to the wall, stations round it.
    bank, crest = waves(3, .5, .4, .35, .3), waves(5, .10, .08, .10, .06)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    offset = lambda d, r: rounded([(x+(d if x > 0 else -d), y+(d if y > 0 else -d)) for x, y in corners], r, m.pick(3, 2, 1))
    count = m.pick(72, 28, 0)
    rows = [offset(d, r) for d, r in ((4.6, 5.0), (3.2, 3.6), (1.7, 2.0), (.5, .8), (-.05, .2))]
    heights = [0, 1.5, 2.95, 3.5, 3.4]
    if not fine:
        rows, heights = [rows[0], rows[3], rows[4]], [0, 3.5, 3.4]
    stations = [[p for p, _ in along(row, count)] if fine else row for row in rows]
    points, colours = [], []
    for i, (row, height) in enumerate(zip(stations, heights)):
        for k, p in enumerate(row):
            a = math.atan2(p[1], p[0]+1)
            inner = i in (0, len(rows)-1)
            points.append((*(np.asarray(p)*(1 if inner else 1+.02*(bank(3*a)-1))), height*(1 if inner else crest(4*a+i))))
            colours.append(np.array((.92, .84, .72))*min(1.08, 1-.4*(crest(5*a+2*i)-1))*(.86 if i == len(rows)-1 else 1))
    n = len(stations[0])
    ground(m, EARTH, points, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(rows)-1) for k in range(n)], colours)
    # The sheet piles: troughs near by, a plain wall from afar, a beam round their inside with braces across the corners.
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i+1) % 4]
        way = unit((bx-ax, by-ay))
        out = np.array((way[1], -way[0]))
        length = math.dist((ax, ay), (bx, by))
        a = np.array((ax, ay))
        steps = [(0, 0), (length, 0)]
        if near:
            waves_of = round(length/2.8)
            steps = [(length*(k+t)/waves_of, d) for k in range(waves_of) for t, d in ((0, -.32), (.3, -.32), (.5, .32), (.8, .32))]+[(length, -.32)]
        inside = [a+way*d-out*e for d, e in steps]
        for p, q in zip(inside, inside[1:]):
            m.panel(RUST, PILE, [(*q, .2), (*p, .2), (*p, 4.2), (*q, 4.2)])
            m.panel(RUST, PILE, [(*(p+out*.16), 3.2), (*(q+out*.16), 3.2), (*(q+out*.16), 4.2), (*(p+out*.16), 4.2)])
            m.panel(RUST, PILE, [(*p, 4.2), (*(p+out*.16), 4.2), (*(q+out*.16), 4.2), (*q, 4.2)])
        if fine:
            m.beam(RUST, (.50, .40, .34), (*(a-out*.62), 3.1), (*(a+way*length-out*.62), 3.1), .5, .62, cut=.05)
            m.beam(RUST, (.50, .40, .34), (*(a+way*6-out*.6), 3.1), (*(a+way*.6-out*6), 3.1), .45, .5, cut=.05)
    # The floor: trodden and rutted, darker where it is damp.
    cells = m.pick(14, 6, 2)
    damp, bumps = waves(11, .5, .4, .3, .3), waves(13, .3, .3, .2, .2)
    points, colours = [], []
    for j in range(cells+1):
        for i in range(cells+1):
            x, y = x0+(x1-x0)*i/cells, y0+(y1-y0)*j/cells
            edge = i in (0, cells) or j in (0, cells)
            points.append((x, y, .28 if edge or not fine else .28+.17*(bumps(x*.21)-1+bumps(y*.23+1)-1)))
            wet = max(0, min(1, .45+.5*(damp(x*.13)-1)+.5*(damp(y*.12+2)-1)))
            colours.append(np.array((1, .98, .95))*(1-.42*wet))
    ground(m, SOIL, points, [(j*(cells+1)+i, j*(cells+1)+i+1, (j+1)*(cells+1)+i+1, (j+1)*(cells+1)+i) for j in range(cells) for i in range(cells)], colours)
    for k, (x, y) in enumerate(((1.0, -11.0), (1.0, 1.0), (11.5, -11.0), (11.5, 1.0))):
        footing(m, x, y, k == 3)
    for k, (cx, cy, hx, hy, tall) in enumerate(((27.2, 12.0, 4.2, 5.6, 5.0), (27.5, .5, 3.9, 5.0, 4.2), (26.9, -11.0, 4.5, 5.8, 5.6))):
        heap(m, EARTH, (.94, .84, .70), cx, cy, hx, hy, tall, 20+k, (22, 12, 7), (6, 3, 2))
    with m.at(-14.0):
        for y in (11.0, 5.5, 0):
            concrete_section(m, y, 5.3, 2.0, .5)
    for k in range(m.pick(9, 3, 1)):  # Bars and boards laid out on bearers.
        wide = m.pick(0, .3, .9)
        x = 1.4+k*m.pick(.34, 1.0, 1)
        if lod < 2:
            bar(m, [(x, 9.0, .75+.08*(k % 2)), (x, 19.0, .75+.08*(k % 2))], m.pick(.1, .2))
        else:
            m.box(RUST, REBAR, x-.2, x+2.8, 9.0, 19.0, .5, .9, 0, 'b')
    if fine:
        for y in (10.5, 17.5):
            m.box(PLANKS, FORM, .9, 4.6, y-.25, y+.25, .3, .65, .03, 'b')
    for z in range(m.pick(3, 1)):
        for k in range(m.pick(4, 1)):
            m.box(PLANKS, FORM, *((8.0+k*.95, 8.9+k*.95) if near else (8.0, 11.8)), 10.0+.3*(z % 2), 18.0+.3*(z % 2), .35+z*.34, .35+(z+1)*.33 if near else 1.35, .03, 'b')
    if fine:
        m.ladder((.80, .80, .78), (14.0, y1-2.0, .3), (14.0, y1-.55, 5.4), (0, -1, 0), 1.3, .62, .07)
    for y in (-13.0, 0.0, 13.0):  # Trestle barriers along the open side.
        for z0, z1 in ((1.9, 2.7), (.8, 1.35))[:m.pick(2, 2, 1)]:
            m.box(STRIPES, WHITE, -26.1, -25.9, y-4.4, y+4.4, z0, z1, 0, 'b')
        for py in (y-3.7, y+3.7) if fine else ():
            for s in (-1, 1):
                m.beam(DARK, (.86, .86, .84), (-26.0+s*.55, py, 0), (-26.0+s*.12, py, 2.8), .22, .12, (0, 1, 0), .02)
            if near:
                m.rod(BEACON, (.80, .35, .06), (-26.0, py, 2.72), (-26.0, py, 3.15), .2, 8, 'b', .05)
    return m


# -- Military ---------------------------------------------------------------------------------------

def dragon_tooth(lod):
    """A cast anti-tank tooth on its footing, its edges worn, a lifting eye in its head."""
    m = Machine(lod)
    m.dust = (1.4, .35, (.42, .38, .33))
    if lod < 2:
        m.box(CONCRETE, CAST_DARK, -3.2, 3.2, -3.2, 3.2, 0, .55, .14, 'b')
    half, foot = m.pick((2.7, .55), (2.7, .55), (3.2, 0))
    head, top = m.pick((.95, 4.2), (1.12, 3.85), (.95, 4.3))
    m.box(CONCRETE, CAST, -half, half, -half, half, foot, top, .34, 'bt' if lod else 'b', (-head, head, -head, head))
    if lod == 1:  # The worn head's rolled edge as one slope.
        m.box(CONCRETE, CAST, -1.12, 1.12, -1.12, 1.12, 3.85, 4.3, 0, 'bt', (-.8, .8, -.8, .8))
    if lod:  # The head, in the light its rolled edge catches: it stands out from pale ground.
        r = m.pick(0, .8, .95)
        m.panel(CONCRETE, (.88, .87, .83), [(-r, -r, 4.3), (r, -r, 4.3), (r, r, 4.3), (-r, r, 4.3)])
    if lod == 0:
        m.pipe(RUST, REBAR, [(-.38, 0, 4.15), (-.38, 0, 4.36), (.38, 0, 4.36), (.38, 0, 4.15)], .05, 3)
    return m


def about(outline, factor, centre=(0, 0)):
    return [(centre[0]+(x-centre[0])*factor, centre[1]+(y-centre[1])*factor) for x, y in outline]


def orbital_gun(lod):
    """A planetary defence gun, its muzzles to -y: a concrete emplacement with a hazard band and a sunken service well, an
    armoured house on its race ring, two recoiling barrels, sights across the roof, a cupola, vents, a mast."""
    m = Machine(lod)
    near, fine = lod == 0, lod < 2
    n = m.pick(48, 24, 12)
    m.turned(CONCRETE, CAST, [(0, 24), (2.1, 24), (3.0, 22.9), (3.0, 21.5)], n)
    m.turned(STRIPES, WHITE, [(3.0, 21.5), (3.0, 19.5)], n, uvs=lambda a, t, r: (a*42, (r-19.5)/3))
    m.turned(CONCRETE, CAST, [(3.0, 19.5), (3.0, 17.7), (1.6, 17.5)], n)
    m.turned(PLATE, (.44, .45, .46), [(1.6, 17.5), (1.6, 11.8)], n)
    if near:  # Casting joints, the well's lockers and hatches, a rail round its edge.
        for k in range(12):
            with m.at(rz=30*k+15):
                m.panel(CONCRETE, (.30, .29, .28), [(21.6, -.07, 3.012), (22.9, -.07, 3.012), (22.9, .07, 3.012), (21.6, .07, 3.012)])
                m.panel(CONCRETE, (.30, .29, .28), [(24.01, -.07, 0), (24.01, .07, 0), (24.01, .07, 2.1), (24.01, -.07, 2.1)])
        for a in (20, 62, 118, 160, 235, 305):
            with m.at(rz=a):
                m.box(PAINT, ARMOUR_EDGE, 15.4, 17.0, -1.6, 1.6, 1.6, 3.5, .1, 'b')
                m.box(DARK, IRON, 15.3, 15.42, -.3, .3, 2.6, 2.8, .02, '')
        m.railing((.66, .52, .16), [(18.2*math.cos(math.tau*k/24), 18.2*math.sin(math.tau*k/24), 3.0) for k in range(24)], 1.9, .07, 4.8, 2, True)
    m.turned(STEEL, (.36, .36, .37), [(1.6, 13.2), (3.0, 13.2), (3.6, 12.6), (3.6, 11.2)], m.pick(36, 18, 10))
    if near:
        for k in range(24):
            x, y = 12.0*math.cos(math.tau*k/24), 12.0*math.sin(math.tau*k/24)
            m.rod(STEEL, (.52, .52, .52), (x, y, 3.6), (x, y, 3.9), .24, 6, 'b')
    m.turned(DARK, IRON, [(3.6, 11.2), (4.8, 9.6)], m.pick(24, 12, 8))
    # The house: a faceted armoured body, its roof plates sloped in.
    plan = [(-7.4, -8.2), (7.4, -8.2), (11.2, -3.2), (11.6, 7.4), (8.2, 12.5), (-8.2, 12.5), (-11.6, 7.4), (-11.2, -3.2)]
    roof = about(plan, .80, (0, 2.8))
    m.prism(PAINT, ARMOUR, about(plan, .97), 4.3, 8.5, 'z', .22, 'b' if fine else 'ab', plan)
    m.prism(PAINT, ARMOUR, plan, 8.5, 11.0, 'z', .22, 'a', roof)
    if fine:
        m.prism(DARK, ARMOUR_DARK, about(plan, 1.012), 8.36, 8.62, 'z', .05, '')
    # The guns, on their trunnions.
    for x in (-4.4, 4.4):
        with m.at(x, -7.4, 7.0, rx=-6.8):
            m.rod(PAINT, ARMOUR_DARK, (-2.35, 0, 0), (2.35, 0, 0), 2.2, m.pick(20, 10, 6), 'ab', .22)
            m.prism(PAINT, ARMOUR_EDGE, [(0, -1.75), (-3.4, -1.45), (-3.9, -.9), (-3.9, .9), (-3.4, 1.45), (0, 1.75)][::-1], -1.8, 1.8, 'x', .18, '')
            sides, barrel = m.pick(20, 10, 6), (.30, .31, .32)
            profile = [(0, 1.62), (2.5, 1.62), (2.8, 1.3), (5.4, 1.2), (5.6, 1.48), (7.4, 1.48), (7.6, 1.14), (12.0, 1.0),
                       (12.1, 1.5), (12.75, 1.5), (12.85, 1.08), (13.2, 1.08), (13.3, 1.5), (14.1, 1.5), (14.2, 1.38), (14.2, .72)]
            if lod == 1:
                profile = [(0, 1.62), (2.6, 1.62), (2.8, 1.25), (12.0, 1.0), (12.1, 1.5), (14.2, 1.45), (14.2, .72)]
            if lod == 2:
                profile = [(0, 1.62), (2.6, 1.4), (12.0, 1.1), (12.0, 1.5), (14.2, 1.5), (14.2, 0)]
            m.turned(STEEL, barrel, profile, sides, (0, -3.9, 0), (0, -1, 0))
            if fine:
                m.turned(DARK, BLACK, [(14.2, .72), (11.0, .72), (11.0, 0)], sides, (0, -3.9, 0), (0, -1, 0))
                for s in (-1, 1):  # The recoil cylinders over the barrel.
                    m.rod(PAINT, ARMOUR_EDGE, (s*.85, -2.0, 1.75), (s*.85, -7.6, 1.75), .48, m.pick(12, 6), 'b', .1)
                    m.rod(BRIGHT, (.80, .81, .82), (s*.85, -7.6, 1.75), (s*.85, -9.0, 1.60), .26, m.pick(8, 4), 'b')
                m.box(PAINT, ARMOUR_DARK, -1.5, 1.5, -9.5, -8.9, -1.35 if near else 0, 2.2, .1, '')
    # The sights across the roof, the cupola, the search radar, the hatch, vents and mast.
    m.rod(PAINT, ARMOUR_DARK, (-12.7, 3.6, 9.9), (12.7, 3.6, 9.9), .78, m.pick(14, 8, 5), 'ab', .1)
    for s in (-1, 1):
        m.box(PAINT, ARMOUR_EDGE, *sorted((s*11.6, s*13.4)), 2.5, 4.8, 8.9, 10.9, .14, '')
        if fine:
            m.panel(GLASS, (.10, .16, .22), [(s*12.5-.55, 2.47, 9.4), (s*12.5+.55, 2.47, 9.4), (s*12.5+.55, 2.47, 10.4), (s*12.5-.55, 2.47, 10.4)])
            # Louvred intakes in their frames, down each side.
            for y in (-.6, 6.4):
                frame = [(s*11.36, y-1.9, 5.2), (s*11.52, y+1.9, 5.2), (s*11.60, y+1.9, 7.8), (s*11.44, y-1.9, 7.8)]
                frame = [(px+s*(.05 if y < 0 else .10), py, pz) for px, py, pz in frame]
                m.panel(LOUVRE, (.52, .54, .54), frame if s > 0 else frame[::-1])
        if near:  # Smoke dischargers at the front corners.
            for k in range(4):
                a = math.radians(-90+s*(20+16*k))
                p = np.array((s*9.0+1.2*math.cos(a), -5.7+1.2*math.sin(a), 8.9))
                m.rod(DARK, IRON, p, p+np.array((math.cos(a)*.9, math.sin(a)*.9, .7)), .26, 8, 'b')
    m.turned(PAINT, ARMOUR_EDGE, [(0, 2.0), (.75, 1.9), (1.05, 1.55), (1.05, 0)], m.pick(18, 10, 6), (-3.6, 7.0, 11.0))
    m.turned(PAINT, (.60, .61, .59), [(0, 1.5), (.5, 1.5), (1.2, 1.2), (1.65, .65), (1.8, 0)], m.pick(18, 10, 6), (3.6, 1.4, 11.0))
    m.rod(DARK, IRON, (6.6, 9.0, 10.6), (6.6, 9.0, 15.2), m.pick(.12, .2, .28), m.pick(6, 3, 3), '')
    if fine:
        m.box(PAINT, ARMOUR_EDGE, 1.8, 5.4, 6.2, 9.2, 10.9, 11.35, .12, 'b')
        m.box(PAINT, ARMOUR_EDGE, -5.6, -1.8, -1.6, 2.2, 10.9, 11.25, .12, 'b')
        m.box(PAINT, ARMOUR_EDGE, -5.0, 5.0, 12.3, 14.2, 5.2, 8.9, .2, '')  # The ammunition hoist's bustle.
    if near:
        m.rod(BEACON, (.62, .08, .06), (6.6, 9.0, 15.1), (6.6, 9.0, 15.4), .2, 8, 'b')
        for k in range(6):  # Vision blocks round the cupola.
            with m.at(-3.6, 7.0, 11.0, rz=60*k):
                m.box(GLASS, (.10, .16, .22), 1.62, 2.0, -.35, .35, .35, .68, .04, 'l')
        m.rod(DARK, IRON, (2.2, 9.3, 11.3), (5.0, 9.3, 11.3), .13, 6, 'ab')
        for x, y in ((-1.0, 9.8), (.2, 9.8)):
            m.turned(PAINT, ARMOUR_DARK, [(0, .38), (.45, .38), (.45, .62), (.62, .62), (.8, .3), (.8, 0)], 12, (x, y, 11.0))
        for s in (-1, 1):
            m.ladder((.62, .63, .62), (s*6.4, 12.7, 4.4), (s*6.4, 12.0, 11.3), (0, 1, 0), 1.2, .7, .07)
            m.box(DARK, IRON, s*2.4-.9, s*2.4+.9, 14.18, 14.3, 5.8, 8.2, .05, '')
            for y in (-1.0, 9.6):  # Lifting eyes.
                m.pipe(DARK, IRON, [(s*6.6, y-.35, 10.95), (s*6.6, y-.35, 11.4), (s*6.6, y+.35, 11.4), (s*6.6, y+.35, 10.95)], .08, 5)
    return m


# -- Salvage ----------------------------------------------------------------------------------------
# A wrecked 'Mek limb stands along z, its torn joint at its open end; the board lays it where it fell.

def torn_sleeve(m, material, colour, outline, z, edge):
    """An armour sleeve from the height z to a ragged edge about the height `edge`, torn plate seen from both sides."""
    rng = random.Random(len(outline)*7+int(edge*10))
    way = 1 if edge > z else -1
    points = [np.array(p) for p in outline]
    ring = [p for a, b in zip(points, points[1:]+points[:1]) for p in ((a, a*.6+b*.4) if m.lod < 2 else (a,))]
    ends = [edge+way*rng.uniform(-.75, .75) for _ in ring]
    for k in range(len(ring)):
        j = (k+1) % len(ring)
        quad = [(*ring[k], z), (*ring[j], z), (*(ring[j]*(1+.05*(j % 2))), ends[j]), (*(ring[k]*(1+.05*(k % 2))), ends[k])]
        m.panel(material, colour, quad if way > 0 else quad[::-1])
        if m.lod < 2:
            m.panel(material, tuple(c*.45 for c in colour), quad[::-1] if way > 0 else quad)


def torn_joint(m, z, way, radius, seed):
    """What hangs out of a torn joint: its ball, bent struts, cut cables; `way` is 1 up or -1 down."""
    rng = random.Random(seed)
    m.turned(STEEL, (.34, .33, .32), [(-radius*.95, radius*.3), (-radius*.6, radius*.8), (0, radius), (radius*.6, radius*.8), (radius*.95, radius*.3), (radius*.95, 0)],
             m.pick(16, 8, 6), (0, 0, z), (0, 0, way))
    if m.lod == 2:
        return
    for k in range(3):
        a = math.tau*k/3+rng.uniform(-.3, .3)
        x, y = radius*.95*math.cos(a), radius*.95*math.sin(a)
        m.beam(RUST, (.60, .48, .40), (x, y, z-way*.6), (x*1.25, y*1.25, z+way*radius*.95), .34, .34, (0, 1, .2), .04, '', (.16, .3))
    for k in range(m.pick(7, 3)):
        a, bend = rng.uniform(0, math.tau), rng.uniform(.4, 1.3)
        x, y = radius*.7*math.cos(a), radius*.7*math.sin(a)
        path = [(x, y, z), (x*1.3, y*1.3, z+way*radius*.6), (x*1.3+bend*math.cos(a+1), y*1.3+bend*math.sin(a+1), z+way*radius*rng.uniform(.75, 1.05))]
        m.pipe(DARK, (.30, .10, .08) if k % 3 == 0 else (.07, .07, .075), path, m.pick(.12, .16), m.pick(5, 3))


def shell_plan(x, y, corner):
    """A limb armour's cross-section: a rectangle with its corners cut."""
    return [(-x+corner, -y), (x-corner, -y), (x, -y+corner), (x, y-corner), (x-corner, y), (-x+corner, y), (-x, y-corner), (-x, -y+corner)]


def bolts(m, spots, way, colour=(.50, .50, .48), radius=.16):
    if m.lod == 0:
        for p in spots:
            m.rod(STEEL, colour, p, np.add(p, np.multiply(way, .12)), radius, 6, 'b')


def salvage_arm(lod):
    """A 'Mek arm: the torn shoulder, an armoured upper arm, the elbow in its fork, a forearm with its shield, vents and
    feed, an autocannon's barrel out of the cuff."""
    m = Machine(lod)
    m.dust = (7.0, .8, SOOT)
    near, fine = lod == 0, lod < 2
    torn_joint(m, 1.1, -1, 2.1, 3)
    torn_sleeve(m, PAINT, WRECK, shell_plan(2.45, 2.05, .6), 3.4, 1.6)
    m.prism(PAINT, WRECK, shell_plan(2.45, 2.05, .6), 3.4, 9.7, 'z', .14, 'a', shell_plan(2.05, 1.75, .5))
    if fine:
        m.box(PAINT, WRECK_DARK, 2.1, 2.72, -1.35, 1.35, 4.0, 9.0, .12, 'l', None)
        m.box(PAINT, WRECK_DARK, -1.3, 1.3, -2.45, -1.7, 4.4, 8.4, .12, 'k')
        bolts(m, [(2.72, y, z) for y in (-1.0, 1.0) for z in (4.5, 8.5)], (1, 0, 0))
    # The elbow: its drum in the upper arm's fork, a ram behind it.
    for s in (-1, 1):
        m.box(STEEL, (.36, .35, .34), *sorted((s*1.35, s*2.0)), -1.2, 1.2, 9.4, 12.0, .1, '')
    m.rod(STEEL, (.28, .28, .28), (-2.55, 0, 11.2), (2.55, 0, 11.2), 1.55, m.pick(18, 10, 6), 'ab', .18)
    if fine:
        for s in (-1, 1):
            m.rod(BRIGHT, (.62, .62, .62), (s*2.5, 0, 11.2), (s*2.8, 0, 11.2), .7, m.pick(12, 6), 'ab', .08)
        for x in (-.9, .9):
            m.ram((x, 2.0, 8.0), (x, 2.0, 13.6), .34, .5)
    # The forearm and its weapon.
    low, high = shell_plan(2.2, 1.9, .55), shell_plan(3.0, 2.35, .7)
    m.prism(PAINT, WRECK, low, 12.3, 19.9, 'z', .15, '', high)
    m.prism(PAINT, WRECK_DARK, shell_plan(3.2, 2.6, .8), 19.9, 21.1, 'z', .14, 'a', shell_plan(3.0, 2.4, .8))
    if fine:
        m.hexa(PAINT, WRECK, [(2.2, -1.9, 12.9), (2.9, -1.9, 12.9), (2.9, 1.9, 12.9), (2.2, 1.9, 12.9), (2.75, -2.2, 19.5), (3.3, -2.2, 19.5), (3.3, 2.2, 19.5), (2.75, 2.2, 19.5)], .14, 'l')
        m.panel(LOUVRE, (.40, .41, .38), [(-2.42, 1.2, 13.6), (-2.42, -1.2, 13.6), (-2.92, -1.2, 18.6), (-2.92, 1.2, 18.6)])
        m.box(PAINT, WRECK_DARK, -1.6, 1.6, -2.8, -1.9, 14.0, 18.6, .12, 'k')
        m.pipe(DARK, (.12, .12, .125), [(1.2, 1.8, 13.6), (1.2, 2.45, 14.6), (1.2, 2.45, 18.4), (1.2, 2.1, 19.4)], .35, m.pick(8, 4))
        bolts(m, [(x, -2.8, z) for x in (-1.2, 1.2) for z in (14.5, 16.3, 18.1)], (0, -1, 0))
    m.turned(STEEL, (.26, .26, .27), [(0, 1.5), (.5, 1.5), (.6, 1.12), (1.3, 1.12), (1.35, 1.3), (2.05, 1.3), (2.1, 1.2), (2.1, .8)] if near else [(0, 1.3), (2.1, 1.25), (2.1, .8 if fine else 0)],
             m.pick(16, 10, 6), (0, 0, 21.1))
    if fine:
        m.turned(DARK, BLACK, [(2.1, .8), (.4, .8), (.4, 0)], m.pick(16, 10), (0, 0, 21.1))
    return m


def salvage_leg(lod):
    """A 'Mek leg, its foot to -y: the torn hip, an armoured thigh, the knee under its cap, a shin with its shield and
    calf rams, the ankle, a foot with two toes and a heel."""
    m = Machine(lod)
    near, fine = lod == 0, lod < 2
    torn_joint(m, 25.6, 1, 2.2, 5)
    torn_sleeve(m, PAINT, tuple(c*.6 for c in WRECK), shell_plan(3.3, 2.9, .8), 23.0, 25.0)
    m.prism(PAINT, WRECK, shell_plan(2.9, 2.5, .7), 15.6, 23.0, 'z', .16, 'b', shell_plan(3.3, 2.9, .8))
    if fine:
        m.box(PAINT, WRECK_DARK, -2.0, 2.0, -3.35, -2.4, 17.0, 22.2, .16, 'k', (-2.2, 2.2, -3.45, -2.6))
        for s in (-1, 1):
            m.box(PAINT, WRECK, *sorted((s*2.7, s*3.5)), -1.5, 1.5, 17.2, 22.0, .14, 'r' if s < 0 else 'l')
            bolts(m, [(s*3.5, y, z) for y in (-1.1, 1.1) for z in (17.7, 21.5)], (s, 0, 0))
        bolts(m, [(x, -3.42, z) for x in (-1.6, 1.6) for z in (17.6, 21.6)], (0, -1, 0))
    # The knee, its cap over it, the shin with its shield, two rams behind.
    m.rod(STEEL, (.28, .28, .28), (-3.35, 0, 14.0), (3.35, 0, 14.0), 1.9, m.pick(20, 10, 6), 'ab', .2)
    m.prism(PAINT, WRECK_DARK, [(-2.0, 11.9), (-3.0, 12.2), (-3.55, 13.4), (-3.55, 14.6), (-3.0, 15.8), (-2.0, 16.1)][::-1] if fine else [(-2.0, 12.0), (-3.5, 13.0), (-3.5, 15.0), (-2.0, 16.0)][::-1], -2.2, 2.2, 'x', .16, '')
    m.prism(PAINT, WRECK, shell_plan(2.2, 2.1, .6), 3.6, 12.4, 'z', .16, '', shell_plan(3.0, 2.6, .8))
    if fine:
        for s in (-1, 1):
            m.rod(BRIGHT, (.62, .62, .62), (s*3.3, 0, 14.0), (s*3.6, 0, 14.0), .8, m.pick(12, 6), 'ab', .08)
            m.ram((s*1.5, 2.3, 4.6), (s*1.5, 2.7, 12.8), .5, .55)
        m.hexa(PAINT, WRECK, [(-1.7, -2.75, 4.2), (1.7, -2.75, 4.2), (1.7, -2.0, 4.2), (-1.7, -2.0, 4.2), (-2.3, -3.3, 11.2), (2.3, -3.3, 11.2), (2.3, -2.3, 11.2), (-2.3, -2.3, 11.2)], .16, 'k')
        for s in (-1, 1):
            m.panel(LOUVRE, (.40, .41, .38), [(s*2.50, -s*1.1, 6.0), (s*2.50, s*1.1, 6.0), (s*2.86, s*1.1, 10.0), (s*2.86, -s*1.1, 10.0)])
        bolts(m, [(x, -3.02, 5.4) for x in (-1.3, 1.3)]+[(x, -3.28, 10.4) for x in (-1.8, 1.8)], (0, -1, 0))
    m.rod(STEEL, (.28, .28, .28), (-2.8, 0, 2.3), (2.8, 0, 2.3), 1.4, m.pick(16, 8, 6), 'ab', .16)
    # The foot: a wedge under the ankle, two toes and the heel on their hinges.
    m.hexa(PAINT, WRECK_DARK, [(-3.3, -4.2, -1.8), (3.3, -4.2, -1.8), (3.0, 2.2, -1.8), (-3.0, 2.2, -1.8), (-2.7, -3.4, .3), (2.7, -3.4, .3), (2.0, 1.6, 1.7), (-2.0, 1.6, 1.7)], .18, '')
    for x in (-1.85, 1.85):
        m.hexa(PAINT, WRECK, [(x-1.35, -7.7, -1.8), (x+1.35, -7.7, -1.8), (x+1.65, -4.3, -1.8), (x-1.65, -4.3, -1.8),
                              (x-1.1, -7.2, -1.1), (x+1.1, -7.2, -1.1), (x+1.35, -4.3, .1), (x-1.35, -4.3, .1)], .16, '')
        if near:
            m.rod(STEEL, (.40, .40, .40), (x-1.5, -4.25, -.5), (x+1.5, -4.25, -.5), .5, 10, 'ab', .06)
    m.hexa(PAINT, WRECK, [(-1.8, 2.2, -1.8), (1.8, 2.2, -1.8), (1.4, 3.4, -1.8), (-1.4, 3.4, -1.8), (-1.6, 2.2, .4), (1.6, 2.2, .4), (1.2, 3.1, -.5), (-1.2, 3.1, -.5)], .14, 'f')
    return m
