"""The rolling stock and the track's fixed pieces (data/models/board/scenery/rail): three families of vehicles built of
the parts below, three levels each. 2.8 units to the metre; origin on the track's centre line at rail-top height, the
nose at +y; the couplers' faces mark a vehicle's length (README.md, Rail pieces).

Run: python rail.py [name ...]     (none: all; standard library only)
"""
import math
import random
import sys

from shapes import (AMBER_LAMP, BOARD, COACH, CONCRETE, FAN, GLASS, GRILLE, HAZARD, LOUVRE, PAINT, RED_LAMP, RUST, SATIN, SLOTS, STEEL, TAU, TREADPLATE,
                    WARM, WHITE, WORN, lamp, paint, rounded, slots, tone, write)
from glb_geometry import read_glb  # shapes puts the tools on the path.

PRESETS = [['Olive', '#4c5730'], ['Tan', '#a88c4f'], ['Cream', '#d6ccab'], ['Gunmetal', '#3d454c'], ['Grey', '#808585'], ['Silver', '#b8bab8'],
           ['White', '#dbded9'], ['Black', '#212124'], ['Oxide red', '#732417'], ['Blue', '#24407a'], ['Yellow', '#dba31f'], ['Orange', '#d1611a']]
OLIVE, TAN, ORANGE, OXIDE, CREAM = '#4c5730', '#a88c4f', '#d1611a', '#732417', '#d6ccab'
GUNMETAL, YELLOW, SNOW, BLUE = '#3d454c', '#dba31f', '#dbded9', '#24407a'
FROM_DARK = ((.13, .135, .14), 0)
FRAME, RUBBER, IRONWORK = ((.21, .21, .22), 0), ((.075, .075, .08), 0), ((.47, .43, .41), 0)
RAILING, GALVANISED, LENS, RED_LENS = ((.80, .62, .16), 0), ((.62, .64, .65), 0), ((1, .96, .86), 0), ((.62, .06, .04), 0)
LIT = lamp((.32, .21, .055), key=GLASS)  # A compartment's window, lit after dusk.
SMOKED = (.40, .42, .45)
GRATING, PLATE = (.40, .41, .42), (.48, .49, .50)  # Walked-on steel: duller than the materials' clean metal.
ORE = 'terrain/surfaces/scatter-stone'
PLANKS = 'structures/common/bridge-planks'
GAUGE, WHEEL = 2.1, 1.3  # The wheels' centre lines off the track's, and their radius.
SOILED = (1.0, 8.6, (.66, .60, .52))


def shade(look, factor):
    return tone(look[0], factor), look[1]


# -- Running gear -----------------------------------------------------------------------------------

def bogie(m, reach, axles=2, colour=IRONWORK):
    """A bogie about its pivot: cast side frames with springs and axle boxes, wheels, brake gear. Its outer axles stand
    `reach` from the pivot."""
    if not m.middle:
        m.box(PAINT, -2.9, 2.9, -reach-.8, reach+.8, 0, 2.3, *FRAME, omit='bt')
        return
    stations = [reach*(2*k/(axles-1)-1) for k in range(axles)]
    end = reach+.95
    outline = [(-end, 1.0), (-end, 1.75), (-reach-.3, 2.05), (-reach+.9, 2.1), (-reach+1.4, 2.55), (reach-1.4, 2.55), (reach-.9, 2.1),
               (reach+.3, 2.05), (end, 1.75), (end, 1.0), (reach+.45, .92), (reach-.75, 1.0), (reach-1.4, .72), (-reach+1.4, .72), (-reach+.75, 1.0), (-reach-.45, .92)]
    with m.mirrored():
        m.prism(RUST, outline if m.near else outline[:2]+outline[4:6]+outline[8:10]+outline[12:14], 'x', 2.5, 3.05, *colour, caps='b', bevel=.09)
        for y in stations:
            m.turned(SATIN if m.near else RUST, (GAUGE, y, WHEEL), 'x', m.pick([(0, .16), (.95, .10), (1.05, .24), (WHEEL, .24), (WHEEL, -.2)], [(0, .24), (WHEEL, .24), (WHEEL, -.2)]),
                     m.pick(16, 8), *(shade(colour, 1.15) if m.near else shade(colour, .9)), start=90)
            if m.near:
                m.rod(RUST, (3.0, y, WHEEL), (3.34, y, WHEEL), .42, 8, *shade(colour, .85), caps='b', bevel=.08)
        if m.near:
            for y in stations[:-1]:
                middle = y+reach/(axles-1)
                for dy in (-.36, .36):
                    m.turned(PAINT, (3.0, middle+dy, 1.0), 'z', [(.26, 0), (.26, 1.0)], 8, (.17, .17, .18), 0, start=-90, arc=180)
            m.box(RUST, 2.3, 2.6, -reach-.2, reach+.2, .75, .95, *shade(colour, .7), omit='bl')
    if m.near:
        m.box(RUST, -2.5, 2.5, -.6, .6, 1.5, 2.5, *shade(colour, .8), omit='bt')


def coupler(m, y):
    """An automatic coupler at the vehicle's end `y`, its draft gear and the brake hoses beside it."""
    s = 1 if y > 0 else -1
    if not m.middle:
        m.box(PAINT, -.4, .4, min(y, y-s*2.2), max(y, y-s*2.2), 2.2, 2.8, *FROM_DARK, omit='b')
        return
    m.box(RUST, -.24, .24, *sorted((y-s*2.6, y-s*.9)), 2.27, 2.73, *IRONWORK)
    if m.near:
        head = [(-.42, y-s*1.05), (.42, y-s*1.05), (.62, y-s*.55), (.50, y-s*.12), (.22, y), (.05, y-s*.34), (-.34, y-s*.30), (-.36, y), (-.62, y-s*.12), (-.66, y-s*.6)]
        m.prism(RUST, head, 'z', 2.08, 2.94, *shade(IRONWORK, 1.1), bevel=.07)
        m.box(RUST, -.9, .9, *sorted((y-s*2.0, y-s*1.55)), 1.95, 3.0, *shade(IRONWORK, .7), bevel=.06, omit='')
        for x, d in ((-.92, .1), (.86, .16), (1.1, .16)):
            m.pipe(PAINT, [(x, y-s*2.2, 2.75), (x, y-s*1.2, 2.72), (x*.96, y-s*.62, 2.2), (x*.8, y-s*.34, 1.86+d)], .075, 5, *RUBBER)
            m.rod(PAINT, (x*.8, y-s*.42, 1.80+d), (x*.8, y-s*.16, 2.0+d), .1, 5, *RED_LENS)
    else:
        m.box(RUST, -.6, .6, *sorted((y-s*1.0, y)), 2.1, 2.92, *shade(IRONWORK, 1.1), omit='b')


def stripes(m, x, y, z0, z1, s, repeat=2.6):
    """A hazard-striped board across the vehicle's end, facing `s` along y."""
    m.quad(HAZARD, [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)][::-s], repeat=repeat)


def lamps(m, places, y, s, radius=.34, look=LENS, light=WARM):
    """Round lamps in dark rims on a face looking `s` along y."""
    for x, z in places:
        if m.near:
            m.turned(PAINT, (x, y, z), 'y', [(radius+.1, 0), (radius+.1, s*.16), (radius, s*.16), (radius, s*.06)], 12, *FROM_DARK)
            m.turned(lamp(light), (x, y, z), 'y', [(0, s*.10), (radius*.7, s*.08), (radius, s*.05)], 12, *look)
        elif m.middle:
            m.quad(lamp(light), [(x-radius, y+s*.03, z-radius), (x+radius, y+s*.03, z-radius), (x+radius, y+s*.03, z+radius), (x-radius, y+s*.03, z+radius)][::-s], *look)


def ladder(m, x, y0, y1, z0, z1, step=.75, out=.22, look=RAILING):
    """A ladder on a side at `x`, its rungs along y."""
    if m.near:
        s = 1 if x > 0 else -1
        for y in (y0, y1):
            m.pipe(PAINT, [(x, y, z0), (x+s*out, y, z0+.1), (x+s*out, y, z1-.1), (x, y, z1)], .06, 4, *look)
        for k in range(1, round((z1-z0)/step)+1):
            z = z0+(z1-z0)*k/(round((z1-z0)/step)+1)
            m.pipe(PAINT, [(x+s*out, y0, z), (x+s*out, y1, z)], .05, 4, *look)


def end_ladder(m, x0, x1, y, z0, z1, s, step=.75, look=RAILING):
    """A ladder on an end at `y` that looks `s` along y."""
    if m.near:
        for x in (x0, x1):
            m.pipe(PAINT, [(x, y, z0), (x, y+s*.2, z0+.1), (x, y+s*.2, z1-.1), (x, y, z1)], .06, 4, *look)
        for k in range(1, round((z1-z0)/step)+1):
            z = z0+(z1-z0)*k/(round((z1-z0)/step)+1)
            m.pipe(PAINT, [(x0, y+s*.2, z), (x1, y+s*.2, z)], .05, 4, *look)


def railing(m, path, height=2.3, posts=None, look=RAILING, radius=.07):
    """A handrail over a walkway's edge: posts at the path's points, a top bar and a middle one."""
    if m.level == 2:
        return
    sides = m.pick(4, 3)
    for lift in m.pick((height, height*.52), (height,)):
        m.pipe(PAINT, [(x, y, z+lift) for x, y, z in path], radius*m.pick(1, 1.6), sides, *look)
    if m.near:
        for x, y, z in posts or path:
            m.pipe(PAINT, [(x, y, z), (x, y, z+height)], radius, 4, *look)


def fan(m, x, y, z, radius):
    """A roof fan under its ring guard."""
    if m.level == 2:
        return
    m.turned(PAINT, (x, y, z), 'z', [(radius+.22, 0), (radius+.22, .34), (radius+.1, .44), (radius, .44), (radius, .12)][:m.pick(5, 3)], m.pick(20, 8), *shade(FRAME, 1.1))
    r, top, sides = radius, z+m.pick(.14, .36), m.pick(16, 8)
    circle = [(math.cos(TAU*k/sides), math.sin(TAU*k/sides)) for k in range(sides)]
    m.add(FAN, [(x+r*c, y+r*s, top) for c, s in circle], [tuple(range(sides))], (.92, .93, .95), uvs=[[(.5+.5*c, .5+.5*s) for c, s in circle]])
    if m.near:
        for turn in (0, 45, 90, 135):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            m.pipe(PAINT, [(x-r*c, y-r*s, z+.42), (x+r*c, y+r*s, z+.42)], .045, 3, *FROM_DARK)


def vent_box(m, x0, x1, y0, y1, z0, z1, look):
    """A roof unit: a chamfered case with louvred flanks and a grille on top."""
    m.box(PAINT, x0, x1, y0, y1, z0, z1, *look, bevel=.14)
    if m.middle:
        inset_y, w = .35, x1-x0
        m.quad(GRILLE, [(x0+.18*w, y0+inset_y, z1+.02), (x1-.18*w, y0+inset_y, z1+.02), (x1-.18*w, y1-inset_y, z1+.02), (x0+.18*w, y1-inset_y, z1+.02)], GRATING, repeat=2.0)
        if m.near:
            for s in (-1, 1):
                x = x1+.02 if s > 0 else x0-.02
                m.quad(LOUVRE, [(x, y0+inset_y, z0+.12), (x, y1-inset_y, z0+.12), (x, y1-inset_y, z1-.2), (x, y0+inset_y, z1-.2)][::s], *shade(look, .8))


def underframe(m, y0, y1, z0=2.45, z1=3.4, half=3.7, look=FRAME):
    """The vehicle's frame: side sills with a flange, cross members, brake reservoir and rigging between the bogies."""
    m.box(RUST if m.middle else PAINT, -half, half, y0, y1, z0, z1, *(shade(IRONWORK, .55) if m.middle else look), omit='bt')


def gear_boxes(m, places, half=3.6, look=FRAME):
    """Equipment cases slung under the frame, (y0, y1, depth[, louvred]) on both sides."""
    if m.level == 2:
        return
    with m.mirrored():
        for y0, y1, deep, *vented in places:
            m.box(PAINT, half-1.4, half, y0, y1, 2.6-deep, 2.7, *look, bevel=.1, omit='tl')
            if m.near and vented and vented[0]:
                m.quad(LOUVRE, [(half+.015, y0+.3, 2.75-deep), (half+.015, y1-.3, 2.75-deep), (half+.015, y1-.3, 2.35), (half+.015, y0+.3, 2.35)], (.62, .62, .64))
            elif m.near:
                m.box(PAINT, half, half+.05, (y0+y1)/2-.3, (y0+y1)/2+.3, 2.2, 2.3, *GALVANISED, omit='l')


def reservoir(m, x, y0, y1, z=1.75, radius=.5, look=FRAME):
    if m.middle:
        m.rod(PAINT, (x, y0, z), (x, y1, z), radius, m.pick(10, 6), *look, bevel=.18)


# -- Bodies -----------------------------------------------------------------------------------------

def hull(half, sill, eaves, top, crown, shoulder=5, tuck=.35, shrink=0.0):
    """A body's cross-section from its right sill up over the roof to the left one: a tucked sill, an upright side up to
    the eaves, a round shoulder to the crown's edge at `crown` from the middle, a slightly arched roof."""
    right = [(half-tuck, sill), (half, sill+tuck*1.6), (half, eaves)]
    for k in range(1, shoulder+1):
        a = math.pi/2*k/shoulder
        right.append((crown+(half-crown)*math.cos(a), eaves+(top-.22-eaves)*math.sin(a)))
    ring = right+[(0, top)]+[(-x, z) for x, z in right[::-1]]
    if shrink:
        ring = [(x*(1-shrink/half), z if z < sill+tuck*1.7 else z-shrink) for x, z in ring]
    return ring


def body(m, y0, y1, look, material=PAINT, ends=(.45, .45), roof=None, bands=(), open_side=True, **section):
    """A coach body from y0 to y1 with rounded ends. Its flat sides are left out between the ends and made of `bands`:
    (from, to, look, openings[, material]) up the side, each a wall with real openings."""
    shoulder = m.pick(6, 3, 1)
    ring = hull(shoulder=shoulder, **section)
    count = len(ring)
    small = hull(shoulder=shoulder, shrink=ends[0], **section), hull(shoulder=shoulder, shrink=ends[1], **section)
    colours = [None]*count
    if roof:
        for k in range(2, count-3):
            colours[k] = roof
    a, b = y0+ends[0]*1.1, y1-ends[1]*1.1

    def at(points, y): return [(x, y, z) for x, z in points]
    if m.near:
        mid0 = [((p[0]*.35+q[0]*.65), (p[1]*.35+q[1]*.65)) for p, q in zip(small[0], ring)]
        mid1 = [((p[0]*.35+q[0]*.65), (p[1]*.35+q[1]*.65)) for p, q in zip(small[1], ring)]
        m.loft(material, [at(small[0], y0), at(mid0, y0+ends[0]*.3), at(ring, a)], *look, caps='a', skip=(count-1,), colours=colours, crease=50)
        m.loft(material, [at(ring, b), at(mid1, y1-ends[1]*.3), at(small[1], y1)], *look, caps='b', skip=(count-1,), colours=colours, crease=50)
    else:
        m.loft(material, [at(small[0], y0), at(ring, a)], *look, caps='a', skip=(count-1,), colours=colours, crease=50)
        m.loft(material, [at(ring, b), at(small[1], y1)], *look, caps='b', skip=(count-1,), colours=colours, crease=50)
    m.loft(material, [at(ring, a), at(ring, b)], *look, caps='', skip=(count-1, 1, count-3), colours=colours, crease=50)
    half, low, high = section['half'], ring[1][1], section['eaves']
    with m.mirrored():
        for band in bands or ((low, high, look, ()),):
            z0, z1, tint, openings = band[:4]
            m.wall(band[4] if len(band) > 4 else material, (half, max(z0, low)), (half, min(z1, high)), a, b, openings, *tint)


def gutter(m, x, y0, y1, z, look):
    """The rain strip over a side."""
    if m.near:
        with m.mirrored():
            m.box(PAINT, x-.02, x+.1, y0, y1, z-.07, z+.09, *look, omit='l')


def plate_seams(m, x, z0, z1, stations, look):
    """Welded cover strips up a side."""
    if m.near:
        with m.mirrored():
            for y in stations:
                m.box(WORN, x-.02, x+.05, y-.09, y+.09, z0, z1, *look, omit='lbt')


def gangway(m, y, s, half=1.75, z0=3.2, z1=9.8, look=RUBBER):
    """The bellows round a coach's end door, out to `y`, and the door within."""
    ring = rounded(-half, half, z0, z1, .5, m.pick(2, 1)) if m.middle else [(half, z1), (-half, z1), (-half, z0), (half, z0)]
    inner = [(x*.84, z0+.3+(z-z0)*.93) for x, z in ring]
    folds = 4
    if m.near:
        rings = []
        for k in range(2*folds+1):
            ripple = 0 if k % 2 else .16
            rings.append([(x*(1-ripple/half), y-s*1.5*(1-k/(2*folds)), z-ripple*(1 if z > 6 else -1)) for x, z in ring])
        m.loft(PAINT, rings, *look, caps='', crease=20)
    else:
        m.loft(PAINT, [[(x, y-s*1.5, z) for x, z in ring], [(x, y, z) for x, z in ring]], *look, caps='')
    count = len(ring)
    points = [(x, y, z) for x, z in ring]+[(x, y, z) for x, z in inner]
    m.add(PAINT, points, [(k, (k+1) % count, count+(k+1) % count, count+k)[::-s] for k in range(count)], *shade(look, 1.5))
    m.quad(PAINT, [(x, y-s*.4, z) for x, z in inner][::-s], (.34, .35, .36))
    if m.near:
        m.quad(GLASS, [(-.6, y-s*.38, 6.6), (.6, y-s*.38, 6.6), (.6, y-s*.38, 8.4), (-.6, y-s*.38, 8.4)][::-s], SMOKED)


def door(m, x, y0, y1, z0, z1, look, window=True, handle=True):
    """A plug door proud of the side: a panel, its window, a handle and the steps below."""
    if m.level == 2:
        return
    s = 1 if x > 0 else -1
    if m.near:
        m.box(PAINT, *sorted((x-s*.02, x+s*.03)), y0-.12, y1+.12, z0-.05, z1+.12, *RUBBER, omit='l' if s > 0 else 'r')
    m.box(PAINT, *sorted((x, x+s*.08)), y0, y1, z0, z1, *look, bevel=.03, omit='l' if s > 0 else 'r')
    if window:
        w, base = (y1-y0)*.24, z0+(z1-z0)*.52
        face = x+s*.09
        m.quad(LIT, [(face, y0+w, base), (face, y1-w, base), (face, y1-w, z1-.55), (face, y0+w, z1-.55)][::s], SMOKED)
    if m.near:
        if handle:
            m.pipe(PAINT, [(x+s*.08, y0-.3, z0+1.6), (x+s*.2, y0-.3, z0+1.7), (x+s*.2, y0-.3, z0+3.4), (x+s*.08, y0-.3, z0+3.5)], .045, 4, *GALVANISED)
        for k, z in enumerate((z0-.55, z0-1.3)):
            m.box(TREADPLATE, *sorted((x-s*.95, x-s*.1*k)), y0+.1, y1-.1, z-.08, z, PLATE, omit='')


# -- Vehicles ---------------------------------------------------------------------------------------

def coach(m):
    """Frontier Rail's armoured coach: shuttered windows in thick frames, a welded skirt, twin roof coolers."""
    look, trim = (paint(OLIVE), 1), (paint(ORANGE), 2)
    m.grime = SOILED
    windows = [(y-1.35, y+1.35, .18, .80, LIT, SMOKED) for y in [-19.0+4.75*k for k in range(9)]]
    body(m, -29.6, 29.6, look, PAINT, half=4.2, sill=3.15, eaves=9.35, top=11.45, crown=2.3, roof=shade(look, .82),
         bands=((0, 5.3, look, ()), (5.3, 6.0, trim, (), PAINT), (6.0, 9.35, look, windows)))
    gutter(m, 4.2, -29.0, 29.0, 9.4, shade(look, .7))
    plate_seams(m, 4.2, 3.3, 5.28, [-21.4, -14.2, -7.1, 0, 7.1, 14.2, 21.4], shade(look, .85))
    if m.near:
        with m.mirrored():
            for y0, y1, *_ in windows:  # Armoured shutters, folded up over the panes.
                m.box(PAINT, 4.18, 4.36, y0-.12, y1+.12, 8.78, 9.2, *shade(look, .9), bevel=.05, omit='l')
                m.box(PAINT, 4.18, 4.32, y0-.12, y1+.12, 6.32, 6.52, *shade(look, .8), omit='l')
    for y in (-24.9, 24.9):
        for x in (4.2, -4.2):
            door(m, x, y-1.25, y+1.25, 3.2, 9.0, shade(look, .72))
    for y in (-13.5, 13.5):
        vent_box(m, -1.95, 1.95, y-3.6, y+3.6, 11.2, 12.2, shade(look, .92))
        if m.near:
            for d in (-1.7, 1.7):
                fan(m, 0, y+d, 11.82, 1.2)
    if m.middle:
        for y in (-5.6, 0, 5.6):
            m.box(PAINT, -.8, .8, y-1.0, y+1.0, 11.3, 11.75, *shade(look, .75), bevel=.1)
    if m.near:
        m.pipe(PAINT, [(1.4, -8.4, 11.3), (1.4, 8.4, 11.3)], .09, 4, *FRAME)
        m.rod(PAINT, (-1.3, -21.6, 11.2), (-1.3, -21.6, 12.25), .06, 4, *FROM_DARK)
    for s in (-1, 1):
        gangway(m, s*30.4, s)
        coupler(m, s*31.0)
        if m.near:
            stripes(m, 3.6, s*29.63, 2.75, 3.35, s)
        lamps(m, ((-3.0, 8.6), (3.0, 8.6)), s*29.6, s, .26, RED_LENS, RED_LAMP)
    underframe(m, -28.4, 28.4, 2.6, 3.5, 2.9)
    gear_boxes(m, ((-13.6, -8.4, 1.5, True), (-7.6, -4.2, 1.2), (3.6, 9.4, 1.6, True), (10.4, 13.6, 1.1)))
    with m.placed((0, -21.5, 0), (0, 21.5, 0)):
        bogie(m, 3.5)


DARK_BAND = ((.115, .13, .16), 0)


def express_section():
    return dict(half=4.15, sill=2.1, eaves=8.7, top=11.2, crown=.9, tuck=.7)


def express_windows(m, y0, y1, step=2.9):
    if m.level == 2:
        return []  # The dark band alone.
    count = round((y1-y0)/step)
    step = (y1-y0)/count
    return [(y0+step*k+.16, y0+step*(k+1)-.16, .06, .94, LIT, SMOKED) for k in range(count)]


def express_roof(m, y0, y1, look, coolers):
    """The roof fairing: a grey cover along the middle with its grilles."""
    top = 11.72
    # Its ends lie on the arch of the roof, so they come out of it along one clean line.
    rings = [[(-w-.2, y, 10.5), (-w, y, edge), (0, y, middle), (w, y, edge), (w+.2, y, 10.5)]
             for y, w, edge, middle in ((y0, 1.5, 10.88, 11.14), (y0+1.8, 1.6, top, top), (y1-1.8, 1.6, top, top), (y1, 1.5, 10.88, 11.14))]
    m.loft(PAINT, rings, *look, skip=(4,), crease=20)
    if m.middle:
        for y in coolers:
            m.quad(GRILLE, [(-1.25, y-1.9, top+.02), (1.25, y-1.9, top+.02), (1.25, y+1.9, top+.02), (-1.25, y+1.9, top+.02)], (.72, .74, .77), repeat=2.0)
            if m.near:
                for k in range(-1, 2):
                    m.box(PAINT, -1.4, 1.4, y+k*1.9-.09, y+k*1.9+.09, top-.02, top+.11, *shade(look, .9))


def skirt_details(m, half, spans, look):
    """Hatches with louvres in a long skirt."""
    if m.near:
        with m.mirrored():
            for y0, y1 in spans:
                m.box(COACH, half-.02, half+.04, y0, y1, 2.95, 4.2, *shade(look, .93), bevel=.02, omit='l')
                m.quad(SLOTS, [(half+.05, y0+.35, 3.1), (half+.05, y1-.35, 3.1), (half+.05, y1-.35, 4.05), (half+.05, y0+.35, 4.05)], tone(look[0], .8), look[1], repeat=1.7)


def express_car(m):
    look, trim = (paint(SNOW), 1), (paint(BLUE), 2)
    m.grime = (1.6, 6.5, (.74, .70, .64))
    windows = express_windows(m, -22.4, 22.4)
    body(m, -30.2, 30.2, look, COACH, ends=(.7, .7), roof=shade(look, .97), bands=(
        (0, 4.45, look, ()), (4.45, 5.05, trim, ()), (5.05, 5.4, look, ()), (5.4, 7.95, DARK_BAND, windows), (7.95, 8.7, look, ())), **express_section())
    skirt_details(m, 4.15, ((-13.2, -9.2), (-5.4, -1.4), (3.2, 7.2), (10.4, 13.6)), look)
    for y in (-26.0, 26.0):
        for x in (4.15, -4.15):
            door(m, x, y-1.35, y+1.35, 3.0, 8.5, trim, handle=False)
    express_roof(m, -14.5, 14.5, ((.42, .44, .47), 0), (-8, 0, 8))
    if m.near:
        for y in (-20.5, 20.5):
            m.box(COACH, -.7, .7, y-.9, y+.9, 11.0, 11.42, *shade(look, .85), bevel=.1)
    for s in (-1, 1):
        gangway(m, s*31.0, s, 1.85, 3.0, 9.8)
        coupler(m, s*31.0)
    if m.middle:
        m.box(PAINT, -3.6, 3.6, -14, 14, 1.7, 2.4, *FROM_DARK, omit='bt')
    with m.placed((0, -21.5, 0), (0, 21.5, 0)):
        bogie(m, 3.5)


def express_power_car(m):
    """The Express' power car: a drawn-out nose under one sweep of glass, pantograph and transformer covers on the roof."""
    look, trim = (paint(SNOW), 1), (paint(BLUE), 2)
    m.grime = (1.6, 6.5, (.74, .70, .64))
    section = express_section()
    windows = express_windows(m, -22.0, 5.0)
    nose0 = 11.0
    shoulder = m.pick(6, 3, 1)
    # The passenger body up to the nose, its front end left to the nose's loft.
    ring = hull(shoulder=shoulder, **section)
    count = len(ring)

    def at(points, y): return [(x, y, z) for x, z in points]
    small = hull(shoulder=shoulder, shrink=.7, **section)
    m.loft(COACH, [at(small, -30.2), at([((p[0]+2*q[0])/3, (p[1]+2*q[1])/3) for p, q in zip(small, ring)], -30.0), at(ring, -29.4)] if m.near else [at(small, -30.2), at(ring, -29.4)],
           *look, caps='a', skip=(count-1,), crease=50)
    m.loft(COACH, [at(ring, -29.4), at(ring, nose0)], *look, caps='', skip=(count-1, 1, count-3), crease=50)
    with m.mirrored():
        for z0, z1, tint, openings in ((ring[1][1], 4.45, look, ()), (4.45, 5.05, trim, ()), (5.05, 5.4, look, ()), (5.4, 7.95, DARK_BAND, windows), (7.95, 8.7, look, ())):
            m.wall(COACH, (4.15, z0), (4.15, z1), -29.4, nose0, openings, *tint)
    # The nose: the section narrows, sinks and rounds off to the tip, blue round the cab, glazed in front of it.
    stations = m.pick(16, 7, 4)
    tip = 32.0
    side = [(4.15, z) for z in (ring[1][1], 4.45, 5.05, 5.4, 7.95, 8.7)]
    full = [ring[0]]+side+ring[3:count-3]+[(-x, z) for x, z in side[::-1]]+[ring[-1]] if m.middle else ring
    n, rings = len(full), []
    for k in range(stations+1):
        t = k/stations
        t = 1-(1-t)**1.5 if m.middle else t
        wide = .38+.62*(1-t**2.6)**.5
        fall = 1-.80*t**1.75*(1.12-.12*t)
        low, blunt = 2.1+.8*t**2, {stations: .58, stations-1: .88}.get(k, 1) if m.near else 1  # The tip is rounded off.
        middle = low+4.0*fall
        rings.append([(x*wide*blunt, nose0+(tip-nose0)*t, middle+(low+(z-2.1)*fall-middle)*blunt) for x, z in full])

    def nose_paint(r, k):
        y, strip = (rings[r][0][1]+rings[r+1][0][1])/2, min(k, n-2-k)  # The strips run from sill to sill.
        if strip >= (7 if m.middle else 2) and 14.2 < y < 20.5:
            return SMOKED, 0, GLASS
        if m.middle and strip == 2:
            return trim
        if m.middle and strip >= 4 and 12.8 < y < 21.8:
            return DARK_BAND
        if m.near and strip == 4 and 28.4 < y < 30.6:
            return *LENS, lamp(WARM)
        return None
    m.loft(COACH, rings, *look, caps='b', skip=(n-1,), colours=nose_paint, crease=60)
    express_roof(m, -26.5, -10.5, ((.42, .44, .47), 0), (-22.6, -14.6))
    y, z = -18.6, 11.68  # The pantograph, folded half way.
    if m.middle:
        for x in (-1.15, 1.15) if m.near else ():
            m.pipe(PAINT, [(x, y-1.1, z), (x*.55, y+1.6, z+.85)], .07, 4, *FROM_DARK)
            m.pipe(PAINT, [(x*.55, y+1.6, z+.85), (x*.8, y-.7, z+1.45)], .06, 4, *FROM_DARK)
            m.rod(PAINT, (x, y-1.1, z-.1), (x, y-1.1, z+.25), .16, 6, (.55, .30, .20))
    m.box(PAINT, -1.6, 1.6, y-.85, y-.55, z+1.42, z+1.56, *FROM_DARK, omit='b')
    skirt_details(m, 4.15, ((-13.2, -9.2), (-5.4, -1.4), (1.6, 4.4)), look)
    for x in (4.15, -4.15):
        door(m, x, 6.6, 9.2, 3.0, 8.5, trim, handle=False)
        door(m, x, -27.3, -24.7, 3.0, 8.5, trim, handle=False)
    gangway(m, -31.0, -1, 1.85, 3.0, 9.8)
    coupler(m, -32.0)
    lamps(m, ((-3.1, 4.0), (3.1, 4.0)), -30.2, -1, .26, RED_LENS, RED_LAMP)
    if m.middle:
        m.box(PAINT, -3.6, 3.6, -14, 4, 1.7, 2.4, *FROM_DARK, omit='bt')
        m.box(PAINT, -2.6, 2.6, 15.5, 26.5, 1.5, 2.9, *FROM_DARK, omit='bt')
    with m.placed((0, -21.5, 0), (0, 9, 0)):
        bogie(m, 3.6)


def box_car(m):
    """Frontier Rail's cargo wagon: ribbed steel sides, twin sliding doors on their rails, a corrugated roof."""
    look, trim = (paint(OLIVE), 1), (paint(TAN), 2)
    m.grime = SOILED
    half, y1 = 4.35, 21.2
    m.box(WORN, -half, half, -y1, y1, 3.0, 11.7, *look, omit='bt')
    # The end panels carry the owner's colour; the doors stand proud between them.
    roof = [(-half-.12, 11.6), (-half-.12, 11.95), (-half+.5, 12.35), (0, 12.85), (half-.5, 12.35), (half+.12, 11.95), (half+.12, 11.6)]
    m.prism(PAINT, roof, 'y', -y1-.15, y1+.15, *shade(look, .86), bevel=0, skip=(6,), crease=20)
    if m.middle:
        for k in range(m.pick(13, 7)):  # Standing seams over the roof.
            y = -19.8+39.6*k/m.pick(12, 6)
            m.prism(PAINT, [(-half-.05, 11.95), (-half+.5, 12.46), (0, 12.97), (half-.5, 12.46), (half+.05, 11.95), (half-.5, 12.30), (0, 12.80), (-half+.5, 12.30)],
                    'y', y-.12, y+.12, *shade(look, .74), caps='ab' if m.near else '', skip=(4, 5, 6, 7), crease=10)
    with m.mirrored():
        for s in (-1, 1):
            a, b = sorted((s*8.4, s*20.6))
            m.quad(WORN, [(half+.02, a, 3.7), (half+.02, b, 3.7), (half+.02, b, 11.1), (half+.02, a, 11.1)], *trim)
            if m.near:
                for z in (3.62, 11.1):  # The panel's frame.
                    m.box(WORN, half, half+.16, a-.1, b+.1, z-.12, z+.12, *shade(look, .8), omit='l')
                for y in (a, a+(b-a)*.25, a+(b-a)*.5, a+(b-a)*.75, b):
                    m.box(WORN, half, half+.2, y-.13, y+.13, 3.6, 11.15, *shade(look, .84), bevel=.05, omit='lbt')
                for k in (0, 1):  # The mark: two chevrons.
                    y, z, w = (a+b)/2+(1.5 if s > 0 else -1.5), 8.3-k*1.25, .95
                    m.quad(WORN, [(half+.05, y-w, z), (half+.05, y, z-.85), (half+.05, y, z-.25), (half+.05, y-w, z+.6)], *shade(look, .7))
                    m.quad(WORN, [(half+.05, y, z-.85), (half+.05, y+w, z), (half+.05, y+w, z+.6), (half+.05, y, z-.25)], *shade(look, .7))
        for a, b, lift in ((-8.0, -.1, 0), (.1, 8.0, .05)):  # The doors: pressed ribs, a frame, a lock bar.
            m.box(WORN, half, half+.22+lift, a, b, 3.45, 11.2, *shade(look, .96), bevel=.06, omit='l')
            if m.near:
                face = half+.22+lift
                for k in range(6):
                    y = a+.9+(b-a-1.8)*k/5
                    m.add(WORN, [(face, y-.28, 4.0), (face+.15, y-.13, 4.15), (face+.15, y+.13, 4.15), (face, y+.28, 4.0), (face, y-.28, 10.7), (face+.15, y-.13, 10.55), (face+.15, y+.13, 10.55), (face, y+.28, 10.7)],
                              [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7), (0, 3, 2, 1)], *look)
        if m.near:
            for z in (3.3, 11.32):  # The door rails.
                m.box(STEEL, half, half+.36, -16.6, 16.6, z-.09, z+.09, (.9, .9, .92), omit='l')
            for y in (-.55, .55):
                m.rod(PAINT, (half+.34, y, 3.8), (half+.34, y, 10.9), .07, 5, *GALVANISED)
            m.box(PAINT, half+.24, half+.42, -.75, .75, 6.6, 6.85, *GALVANISED, omit='l')
    if m.near:  # Ladders on the corners the brakeman uses, the wheel on one end.
        for s in (-1, 1):
            ladder(m, s*(half+.12), s*20.7-.42, s*20.7+.42, 3.0, 12.2)
    for s in (-1, 1):
        if m.near:
            for x in (-2.9, -1.0, 1.0, 2.9):
                m.box(WORN, x-.16, x+.16, *sorted((s*y1, s*(y1+.18))), 3.2, 11.6, *shade(look, .88), bevel=.05, omit='bt'+('k' if s > 0 else 'f'))
            end_ladder(m, s*2.0-.45, s*2.0+.45, s*(y1+.15), 3.2, 11.8, s)
        m.box(PAINT, -4.3, 4.3, *sorted((s*(y1-.4), s*(y1+.3))), 2.5, 3.35, *FRAME)
        if m.middle:
            stripes(m, 4.2, s*(y1+.32), 2.55, 3.3, s)
        coupler(m, s*23.0)
    if m.near:
        m.turned(RUST, (-2.2, y1+.55, 9.0), 'y', [(.95, 0), (1.05, .06), (.95, .12), (.85, .06), (.95, 0)], 14, *shade(IRONWORK, 1.1))
        m.pipe(RUST, [(-2.2, y1, 9.0), (-2.2, y1+.6, 9.0)], .1, 5, *IRONWORK)
        for a in (0, 60, 120):
            c, s = .92*math.cos(math.radians(a)), .92*math.sin(math.radians(a))
            m.pipe(RUST, [(-2.2-c, y1+.6, 9-s), (-2.2+c, y1+.6, 9+s)], .05, 3, *IRONWORK)
    underframe(m, -y1, y1, 2.4, 3.05, 3.0)
    gear_boxes(m, ((-6.5, -3.0, 1.0), (2.0, 7.0, .9)))
    reservoir(m, -1.2, -6.0, -1.0)
    with m.placed((0, -15.5, 0), (0, 15.5, 0)):
        bogie(m, 2.35)


def ends_platform(m, length, look, half=4.2, stripe=True, deep=5.2, rail=True):
    """A tank's or hopper's end platforms: a treadplate deck on its beam, striped, railed, with the couplers."""
    for s in (-1, 1):
        y = s*(length/2-.05)
        a, b = sorted((y, y-s*deep))
        m.box(PAINT, -half, half, a, b, 2.9, 3.75, *look, bevel=.08, omit='b')
        if m.near:
            m.quad(TREADPLATE, [(-half+.2, a+.2, 3.77), (half-.2, a+.2, 3.77), (half-.2, b-.2, 3.77), (-half+.2, b-.2, 3.77)], PLATE)
        if stripe and m.middle:
            stripes(m, half-.05, y+s*.02, 2.95, 3.7, s)
        coupler(m, s*length/2)


def lumps(m, x, y0, y1, base, top, seed, scale=1.0):
    """Ore heaped between the walls at ±x: three merging cones of loose rock, a few boulders on the near level."""
    rng = random.Random(seed)
    across, along = m.pick((10, 30), (5, 12), (2, 4))
    peaks = [(y0+(y1-y0)*f, rng.uniform(.86, 1.0)) for f in (.2, .5, .8)]
    bumps = [(rng.uniform(.5, 1.6), rng.uniform(.5, 1.6), rng.uniform(0, 6.3), rng.uniform(.05, .14)) for _ in range(5)]

    def height(px, py):
        cone = max(h-abs(py-c)/((y1-y0)*.42) for c, h in peaks)
        cone = max(0.0, cone)*(1-.75*(abs(px)/x)**1.7)
        rough = sum(a*math.sin(u*px+v*py+w) for u, v, w, a in bumps) if m.middle else 0
        edge = min(1.0, (x-abs(px))/.6, (py-y0)/.8, (y1-py)/.8)
        return base+(top-base)*cone+rough*max(0, edge)*1.6
    points = [(-x+2*x*i/across, y0+(y1-y0)*j/along) for j in range(along+1) for i in range(across+1)]
    heights = [(px, py, height(px, py)) for px, py in points]
    faces = []
    for j in range(along):
        for i in range(across):
            a = j*(across+1)+i
            faces += [(a, a+1, a+2+across), (a, a+2+across, a+1+across)] if (i+j) % 2 else [(a, a+1, a+1+across), (a+1, a+2+across, a+1+across)]
    m.add(ORE, heights, faces, (.62, .60, .58), 0, crease=55, repeat=9.0*scale)
    if m.near:
        for _ in range(26):
            px, py, r = rng.uniform(-x*.8, x*.8), rng.uniform(y0+1, y1-1), rng.uniform(.22, .55)
            pz, spin = height(px, py), rng.uniform(0, 6)
            ring = [(px+r*rng.uniform(.7, 1.1)*math.cos(spin+TAU*k/5), py+r*rng.uniform(.7, 1.1)*math.sin(spin+TAU*k/5), pz-r*.1) for k in range(5)]
            cap = [(px+r*.55*math.cos(spin+.4+TAU*k/5), py+r*.55*math.sin(spin+.4+TAU*k/5), pz+r*rng.uniform(.5, .8)) for k in range(5)]
            f = rng.uniform(.5, .78)
            m.add(ORE, ring+cap, [(k, (k+1) % 5, 5+(k+1) % 5, 5+k) for k in range(5)]+[(5, 6, 7, 8, 9)], (f, f*.97, f*.94), crease=20, repeat=5)


def hopper(m, length, half, top, look, trim, bay, chutes, brace, seed):
    """An open hopper wagon: steel sides braced outside over sloped floors, a rim, heaped ore, discharge chutes."""
    m.grime = SOILED
    y1, foot = length/2-1.3, bay
    low = 4.6
    wall = .16
    # The side's outline in y, z: long at the rim, drawn in to the chutes below.
    side = [(-foot, low), (foot, low), (y1, 8.4), (y1, top), (-y1, top), (-y1, 8.4)]
    with m.mirrored():
        m.prism(WORN, side, 'x', half-wall, half, *look, caps='ab', skip=(0, 3), crease=20)
    inner = shade(look, .55)
    for s in (-1, 1):
        a = s*y1
        face = [(-half, a, 8.4), (half, a, 8.4), (half, a, top), (-half, a, top)]
        m.quad(WORN, face[::-s], *look)
        m.quad(WORN, [(x, y-s*wall, z) for x, y, z in face][::s], *inner)
        slope = [(-half, s*foot, low), (half, s*foot, low), (half, a, 8.4), (-half, a, 8.4)]
        m.quad(WORN, slope[::-s], *shade(look, .8))
        if m.near:
            for x in (-2.6, 0, 2.6):  # Stiffeners under the slope and up the end.
                m.box(WORN, x-.14, x+.14, *sorted((a, a+s*.2)), 8.4, top, *shade(look, .86), omit='b'+('k' if s > 0 else 'f'))
                run = ((a-s*foot)**2+(8.4-low)**2)**.5
                ny, nz = s*(8.4-low)/run, -(abs(a)-foot)/run
                p = [(x-.14, s*foot, low), (x+.14, s*foot, low), (x+.14, a, 8.4), (x-.14, a, 8.4)]
                q = [(px, py+ny*.3, pz+nz*.3) for px, py, pz in p]
                m.solid(WORN, p+q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *shade(look, .7), drop=(0,))
    # The rim: a square bar round the opening.
    outer, hole = [(-half-.22, -y1-.22), (half+.22, -y1-.22), (half+.22, y1+.22), (-half-.22, y1+.22)], [(-half+.12, -y1+.12), (half-.12, -y1+.12), (half-.12, y1-.12), (-half+.12, y1-.12)]
    for z0, z1 in ((top-.35, top+.12),):
        points = [(*p, z1) for p in outer]+[(*p, z1) for p in hole]+[(*p, z0) for p in outer]
        m.add(PAINT, points, [(k, (k+1) % 4, 4+(k+1) % 4, 4+k) for k in range(4)]+[(8+k, 8+(k+1) % 4, (k+1) % 4, k) for k in range(4)], *trim)
    lumps(m, half-wall, -y1+wall, y1-wall, top-1.9, top+.35, seed)
    if m.middle:
        with m.mirrored():
            brace(m, half, y1, foot, low, top, look, trim)
    # Chutes under the floor, their gates and operating rods.
    for y in chutes:
        ring = [(-2.9, y-2.1), (2.9, y-2.1), (2.9, y+2.1), (-2.9, y+2.1)]
        small = [(x*.62, y+(q-y)*.42) for x, q in ring]
        m.loft(WORN, [[(*p, low+.05) for p in ring], [(*p, 2.0) for p in small]], *shade(look, .72), caps='', crease=20)
        if m.near:
            m.box(RUST, -2.0, 2.0, y-1.1, y+1.1, 1.75, 2.02, *IRONWORK, omit='t')
            m.rod(STEEL, (-3.4, y, 2.35), (3.4, y, 2.35), .12, 6, (.9, .9, .9))
    m.box(RUST if m.middle else PAINT, -1.1, 1.1, -y1, y1, 2.6, 4.2, *(shade(IRONWORK, .6) if m.middle else FRAME), omit='b')
    ends_platform(m, length-1.9, FRAME, deep=2.6)
    for s in (-1, 1):
        coupler(m, s*length/2)
        with m.mirrored():
            if m.middle:  # Struts from the platform to the body's corners.
                m.box(PAINT, half-1.0, half-.62, *sorted((s*(y1-1.4), s*(y1-1.0))), 3.7, 8.0, *FRAME, omit='bt')
        end_ladder(m, s*2.3-.5, s*2.3+.5, s*(y1+.2), 3.8, top, s)


def ore_hopper(m):
    look, trim = (paint(GUNMETAL), 1), (paint(YELLOW), 2)

    def ribs(m, half, y1, foot, low, top, look, trim):
        for k in range(8):
            y = -14.9+29.8*k/7
            z = max(low, 8.4-(y1-abs(y))*(8.4-low)/(y1-foot)) if abs(y) > foot else low
            m.box(WORN, half, half+.3, y-.17, y+.17, z+.05, top-.35, *shade(look, .92), bevel=.06, omit='lbt' if m.near else 'lbtkf')
        if m.near:
            for a in ((-.9, 0), (.0, .9)):
                m.quad(PAINT, [(half+.03, a[0], 9.6+abs(a[0])), (half+.03, a[1], 9.6+abs(a[1])), (half+.03, a[1], 10.4+abs(a[1])), (half+.03, a[0], 10.4+abs(a[0]))], *trim)
            m.box(WORN, half, half+.12, -y1, y1, 8.3, 8.52, *shade(look, .84), omit='lkf')
    hopper(m, 40, 4.3, 12.5, look, trim, 9.6, (-5.2, 5.2), ribs, 7)
    with m.placed((0, -13.2, 0), (0, 13.2, 0)):
        bogie(m, 2.35)


def heavy_hopper(m):
    look, trim = (paint(OXIDE), 1), (paint(CREAM), 2)

    def truss(m, half, y1, foot, low, top, look, trim):
        """Ironline's hopper is braced like a bridge: posts and diagonals between a top and a bottom chord."""
        stations = [-17.4+34.8*k/8 for k in range(9)]

        def floor(y): return max(low, 8.4-(y1-abs(y))*(8.4-low)/(y1-foot)) if abs(y) > foot else low
        for y in stations:
            m.box(WORN, half, half+.34, y-.19, y+.19, floor(y)+.05, top-.35, *shade(look, .9), bevel=.06, omit='lbt' if m.near else 'lbtkf')
        for k, (a, b) in enumerate(zip(stations, stations[1:])):
            up = k % 2 == 0
            p, q = (a, floor(a)+.35 if up else top-.6), (b, top-.6 if up else floor(b)+.35)
            long = math.hypot(q[0]-p[0], q[1]-p[1])
            ny, nz = -(q[1]-p[1])/long*.17, (q[0]-p[0])/long*.17
            ring = [(p[0]-ny, p[1]-nz), (q[0]-ny, q[1]-nz), (q[0]+ny, q[1]+nz), (p[0]+ny, p[1]+nz)]
            m.prism(WORN, ring, 'x', half, half+.26, *shade(look, .84), caps='b', skip=() if m.near else (0, 1, 2, 3))
        if m.near:
            m.box(WORN, half, half+.2, -y1, y1, 8.3, 8.6, *shade(look, .8), omit='lkf')
    hopper(m, 42, 4.36, 13.65, look, trim, 11.2, (-6.4, 0, 6.4), truss, 11)
    with m.placed((0, -14.4, 0), (0, 14.4, 0)):
        bogie(m, 2.35)


def tank(m, length, radius, centre, look, ends, band, half_length, saddle):
    """A tank on its saddles: a plated barrel with welded girths and dished ends, a walkway with railings along its top,
    a manhole and valves in it."""
    sides = m.pick(28, 14, 8)
    dish = [radius*math.sin(math.radians(a)) for a in m.pick((0, 25, 45, 60, 72, 82, 90), (0, 45, 75, 90), (0, 90))]
    depth = 1.7
    start = 90
    for s in (-1, 1):
        profile = [(r, s*(half_length+depth*math.sqrt(max(0.0, 1-(r/radius)**2)))) for r in dish]
        m.turned(PAINT, (0, 0, centre), 'y', profile, sides, *ends, crease=50, start=start)
    courses = m.pick((-half_length, -half_length/3, half_length/3, half_length), (-half_length, half_length), (-half_length, half_length))
    for a, b in zip(courses, courses[1:]):
        m.turned(PAINT, (0, 0, centre), 'y', [(radius, a), (radius, b)], sides, *look, crease=50, start=start)
    if m.near:
        for y in courses[1:-1]:  # The welded girths.
            m.turned(PAINT, (0, 0, centre), 'y', [(radius, y-.12), (radius+.05, y-.08), (radius+.05, y+.08), (radius, y+.12)], sides, *shade(look, .85), crease=60, start=start)
    for y, wide, tint in band:
        if m.middle:
            m.turned(PAINT, (0, 0, centre), 'y', [(radius, y-wide), (radius+.07, y-wide), (radius+.07, y+wide), (radius, y+wide)], sides, *tint, crease=40, start=start)
        else:
            m.turned(PAINT, (0, 0, centre), 'y', [(radius+.02, y-wide), (radius+.02, y+wide)], sides, *tint, start=start)
    for y in saddle:  # Cradles under the barrel.
        arc = [(radius*1.02*math.cos(math.radians(a)), centre+radius*1.02*math.sin(math.radians(a))) for a in m.pick((205, 225, 250, 270, 290, 315, 335), (205, 240, 270, 300, 335), (215, 270, 325))]
        m.prism(PAINT, [(-3.2, 3.2), *arc, (3.2, 3.2)] if arc[0][1] > 3.2 else arc, 'y', y-.45, y+.45, *FRAME, crease=20, skip=range(1, len(arc)))


def tank_fittings(m, y0, y1, top, look=RAILING, deck=1.15, dome=0.0):
    """The walkway on a tank: grating on brackets, railings, the manhole's cover and its valves."""
    m.box(PAINT, -deck, deck, y0, y1, top-.3, top+.12, *FRAME, omit='b')
    if m.middle:
        m.quad(GRILLE, [(-deck+.06, y0+.06, top+.14), (deck-.06, y0+.06, top+.14), (deck-.06, y1-.06, top+.14), (-deck+.06, y1-.06, top+.14)], GRATING, repeat=2.6)
        for x in (-deck, deck):
            count = 7
            railing(m, [(x, y0+(y1-y0)*k/count, top+.1) for k in range(count+1)], 1.6, look=look, radius=.055)
        m.turned(PAINT, (0, dome, top), 'z', [(.95, .1), (.95, .55), (.8, .72), (0, .82)] if m.near else [(.95, .1), (.95, .6), (0, .8)], m.pick(16, 6), *GALVANISED, crease=40)
    else:  # The top bars alone.
        for x in (-deck, deck):
            m.pipe(PAINT, [(x, y0, top+1.7), (x, y1, top+1.7)], .1, 3, *look)
    if m.near:
        for k in range(6):
            c, s = math.cos(TAU*k/6), math.sin(TAU*k/6)
            m.rod(PAINT, (.86*c, dome+.86*s, top+.4), (.86*c, dome+.86*s, top+.86), .09, 5, *FROM_DARK, caps='b')
        for y in (dome-2.2, dome+2.2):
            m.rod(PAINT, (0, y, top+.1), (0, y, top+.75), .3, 8, *RED_LENS, bevel=.06)
            m.turned(PAINT, (0, y, top+.8), 'z', [(.44, 0), (.44, .08), (0, .1)], 8, *RUBBER)


def tank_piping(m, radius, centre):
    """The discharge line under the barrel and the ladder up its side."""
    if m.near:
        m.rod(PAINT, (0, 0, centre-radius+.2), (0, 0, 2.2), .5, 10, *FRAME)
        m.rod(PAINT, (-3.3, 0, 2.35), (3.3, 0, 2.35), .26, 8, *FRAME)
        for s in (-1, 1):
            m.turned(PAINT, (s*3.3, 0, 2.35), 'x', [(.42, 0), (.42, s*.22), (.2, s*.26), (0, s*.26)], 8, *RED_LENS)
            path = [(s*(radius+.25), 5.0, 3.0), (s*(radius+.25), 5.0, centre+.6)]
            for a in (20, 45, 65):
                path.append((s*(radius+.2)*math.cos(math.radians(a)), 5.0, centre+(radius+.2)*math.sin(math.radians(a))))
            path.append((s*1.15, 5.0, centre+radius+.2))
            for d in (-.45, .45):
                m.pipe(PAINT, [(x, y+d, z) for x, y, z in path], .06, 4, *FROM_DARK)
            for k in range(8):
                z = 3.5+k*.72
                x = s*(radius+.25) if z < centre+.6 else s*(radius+.22)*math.cos(math.asin(min(.95, (z-centre)/(radius+.22))))
                m.pipe(PAINT, [(x, 4.55, z), (x, 5.45, z)], .05, 4, *FROM_DARK)
    if m.middle:
        with m.mirrored():
            m.box(PAINT, 3.1, 3.5, -11.0, 11.0, 2.75, 3.3, *FRAME, omit='lb')
        reservoir(m, 2.6, -6.2, -1.6, 2.1, .46)
        reservoir(m, -2.6, 1.8, 6.4, 2.1, .46)


def placard(m, radius, centre, y, look):
    """The hazard diamond on both sides of a tank."""
    if m.middle:
        x, r = radius+.06, .85
        with m.mirrored():
            m.quad(PAINT, [(x, y-r, centre), (x-.02, y, centre-r), (x, y+r, centre), (x-.02, y, centre+r)], *look)


def tank_car(m):
    """Frontier Rail's tanker, a hoop of armoured pipe round each end."""
    look, trim = (paint(OLIVE), 1), (paint(ORANGE), 2)
    m.grime = SOILED
    radius, centre = 3.75, 7.75
    tank(m, 42, radius, centre, look, shade(look, .9), ((-13.6, .5, trim), (13.6, .5, trim)), 14.6, (-10.6, 10.6))
    tank_fittings(m, -11.4, 11.4, 11.55)
    tank_piping(m, radius, centre)
    placard(m, radius, centre-.2, 8.2, ((.82, .40, .10), 0))
    ends_platform(m, 42, FRAME)
    for s in (-1, 1):
        y = s*17.6
        path = [(3.9, y, 3.6), (4.2, y, 8.8), (2.6, y, 12.0), (-2.6, y, 12.0), (-4.2, y, 8.8), (-3.9, y, 3.6)]
        if m.middle:
            m.pipe(PAINT, path, m.pick(.24, .28), m.pick(8, 4), *FROM_DARK)
            if m.near:
                for x in (-3.0, 3.0):
                    m.pipe(PAINT, [(x*1.33, y, 9.3), (x, s*15.2, 9.6)], .14, 5, *FROM_DARK)
        railing(m, [(4.0, s*20.7, 3.7), (4.0, s*18.4, 3.7)], 1.9)
        railing(m, [(-4.0, s*20.7, 3.7), (-4.0, s*18.4, 3.7)], 1.9)
    with m.placed((0, -13.5, 0), (0, 13.5, 0)):
        bogie(m, 2.35)


def insulated_tanker(m):
    """Ironline's insulated tanker: a clad barrel of greater girth between painted end bells."""
    look, trim = (paint(OXIDE), 1), (paint(CREAM), 2)
    m.grime = SOILED
    radius, centre = 4.15, 7.95
    tank(m, 42, radius, centre, trim, look, ((-14.2, .42, look), (14.2, .42, look)), 14.6, (-10.6, 10.6))
    if m.near:  # The cladding's straps.
        for y in (-9.7, -2.4, 2.4, 9.7):
            m.turned(PAINT, (0, 0, centre), 'y', [(radius, y-.1), (radius+.045, y-.1), (radius+.045, y+.1), (radius, y+.1)], 28, *GALVANISED, start=90)
    tank_fittings(m, -11.0, 11.0, 12.05, FROM_DARK)
    tank_piping(m, radius, centre)
    placard(m, radius, centre-.2, 8.2, ((.82, .40, .10), 0))
    ends_platform(m, 42, look)
    for s in (-1, 1):
        railing(m, [(4.0, s*18.2, 3.7), (4.0, s*20.75, 3.7), (1.5, s*20.75, 3.7)], 2.0, look=FROM_DARK)
        railing(m, [(-4.0, s*18.2, 3.7), (-4.0, s*20.75, 3.7), (-1.5, s*20.75, 3.7)], 2.0, look=FROM_DARK)
    with m.placed((0, -13.5, 0), (0, 13.5, 0)):
        bogie(m, 2.35)


def flatbed(m, length, look, deck_z=4.4, bogies=15.0, axles=2, reach=2.35, planks=True):
    """A flat wagon: fish-bellied side sills, a planked deck between steel edges, stake pockets, striped ends."""
    y1, half = length/2-1.3, 4.3
    sill = [(-y1, deck_z), (-y1, deck_z-.95), (-bogies+4.4, deck_z-1.05), (-bogies+8, 2.2), (bogies-8, 2.2), (bogies-4.4, deck_z-1.05), (y1, deck_z-.95), (y1, deck_z)]
    with m.mirrored():
        m.prism(WORN, sill, 'x', half-.45, half, *look, caps='ab' if m.near else 'b', skip=(7,), crease=20)
        if m.near:
            m.box(WORN, half, half+.1, -y1, y1, deck_z-.22, deck_z, *shade(look, .85), omit='l')
            for k in range(9):
                y = -y1+2.0+(2*y1-4.0)*k/8
                m.box(PAINT, half, half+.1, y-.34, y+.34, deck_z-.92, deck_z-.24, *FRAME, omit='lt')
    m.box(PLANKS if planks and m.middle else PAINT, -half+(.12 if m.near else 0), half-(.12 if m.near else 0), -y1, y1, deck_z-.3, deck_z, *(((.72, .68, .64), 0) if m.middle else FRAME),
          omit='b') if not m.near else planking(m, half-.3, y1, deck_z)
    if m.near:
        with m.mirrored():
            m.box(TREADPLATE, half-.32, half, -y1, y1, deck_z-.05, deck_z+.05, PLATE, omit='bl')
    for s in (-1, 1):
        m.box(PAINT, -half, half, *sorted((s*y1, s*(y1-.4))), deck_z-1.0, deck_z+.04, *FRAME)
        if m.middle:
            stripes(m, half-.05, s*(y1+.02), deck_z-.95, deck_z-.05, s)
        coupler(m, s*length/2)
        if m.near:  # The brake wheel on its stand, a grab iron at each corner.
            x, y = s*3.2, s*(y1-1.2)
            m.pipe(RUST, [(x, y, deck_z), (x, y, deck_z+2.2)], .09, 5, *IRONWORK)
            m.turned(RUST, (x, y, deck_z+2.2), 'z', [(.85, 0), (.95, .06), (.85, .12), (.75, .06), (.85, 0)], 14, *IRONWORK)
            for a in (0, 60, 120):
                c, q = .84*math.cos(math.radians(a)), .84*math.sin(math.radians(a))
                m.pipe(RUST, [(x-c, y-q, deck_z+2.26), (x+c, y+q, deck_z+2.26)], .045, 3, *IRONWORK)
            for x in (-half, half):
                t = 1 if x > 0 else -1
                m.pipe(PAINT, [(x, s*(y1-.3), 3.4), (x+t*.1, s*(y1-.3), 2.3), (x+t*.1, s*(y1-1.5), 2.3), (x, s*(y1-1.5), 3.4)], .055, 4, *RAILING)
    m.box(RUST if m.middle else PAINT, -1.0, 1.0, -y1, y1, 2.4, deck_z-.3, *(shade(IRONWORK, .6) if m.middle else FRAME), omit='bt')
    reservoir(m, 2.2, -4.5, .5, 2.3)
    with m.placed((0, -bogies, 0), (0, bogies, 0)):
        bogie(m, reach, axles)


def planking(m, half, y1, z):
    """A deck of cross planks, their joints open; every one a little off its neighbour's tone."""
    rng, count = random.Random(3), 26
    wide = 2*y1/count
    for k in range(count):
        a = -y1+wide*k
        f = rng.uniform(.62, .80)
        lift = rng.uniform(0, .03)
        points = [(x, y, zz) for x, y, zz in ((-half, a+.03, z+lift), (half, a+.03, z+lift), (half, a+wide-.03, z+lift), (-half, a+wide-.03, z+lift))]
        shift = rng.uniform(0, 1)
        m.add(PLANKS, points, [(0, 1, 2, 3)], (f, f*.95, f*.9), uvs=[[(shift, 0), (shift, 1.6), (shift+.24, 1.6), (shift+.24, 0)]])
    m.quad(PAINT, [(-half, -y1, z-.12), (half, -y1, z-.12), (half, y1, z-.12), (-half, y1, z-.12)], *RUBBER)


def heavy_flatbed(m):
    """Frontier Rail's heavy flatbed with a power unit as its load: generator house, turbine barrel, stacks, lashings."""
    look, trim = (paint(OLIVE), 1), (paint(ORANGE), 2)
    m.grime = (1.0, 6.0, (.66, .60, .52))
    flatbed(m, 48, look, bogies=15.6, axles=3, reach=2.9)
    z = 4.4
    pale = shade(look, 1.12)
    # Skids, then the house with chamfered shoulders.
    with m.mirrored():
        m.box(PAINT, 1.6, 2.5, -13.4, 12.2, z, z+.75, *FRAME, omit='bt')
    house = [(-3.05, z+.7), (3.05, z+.7), (3.05, 10.6), (2.2, 11.6), (-2.2, 11.6), (-3.05, 10.6)]
    m.prism(PAINT, house, 'y', -13.2, 3.2, *pale, bevel=.16, skip=(0,), crease=20)
    if m.middle:
        with m.mirrored():
            m.quad(SLOTS, [(3.07, -11.6, 6.4), (3.07, -7.4, 6.4), (3.07, -7.4, 9.8), (3.07, -11.6, 9.8)], *shade(pale, .85))
            m.quad(SLOTS, [(3.07, -3.2, 6.4), (3.07, 1.0, 6.4), (3.07, 1.0, 9.8), (3.07, -3.2, 9.8)], *shade(pale, .85))
            if m.near:
                for y0, y1 in ((-11.8, -7.2), (-3.4, 1.2)):
                    for a, b, c, d in ((y0, y1, 6.2, 6.4), (y0, y1, 9.8, 10.0), (y0, y0+.2, 6.4, 9.8), (y1-.2, y1, 6.4, 9.8)):
                        m.box(PAINT, 3.05, 3.17, a, b, c, d, *shade(pale, .92), omit='l')
                m.box(PAINT, 3.05, 3.15, -6.6, -4.2, 5.6, 10.0, *shade(pale, .96), bevel=.03, omit='l')
                m.box(PAINT, 3.15, 3.24, -4.75, -4.55, 7.4, 8.2, *GALVANISED, omit='l')
        vent_box(m, -1.5, 1.5, -5.6, .6, 11.5, 12.1, shade(pale, .85))
        for x in (-1.15, 1.15):  # The stacks.
            m.turned(PAINT, (x, -10.4, 11.5), 'z', [(.72, 0), (.72, 1.05), (.9, 1.15), (.9, 1.6), (.66, 1.6), (.62, 1.0)][:m.pick(6, 4)], m.pick(14, 6), *shade(FRAME, .85))
    else:
        m.box(PAINT, -1.7, 1.7, -11.2, -9.6, 11.5, 13.1, *FRAME)
    # The turbine: a flanged barrel with cooling ribs, its bell facing the front.
    sides = m.pick(24, 12, 8)
    middle = 7.95
    profile = [(2.7, 3.2), (2.7, 4.0)]
    if m.near:
        for k in range(6):
            y = 4.2+k*1.05
            profile += [(2.55, y), (2.55, y+.55), (2.82, y+.62), (2.82, y+.98)]
    profile += [(2.62, 10.6), (3.05, 11.2), (3.05, 11.9), (2.5, 11.9), (2.3, 11.2), (0, 11.0)] if m.middle else [(2.7, 11.9), (0, 11.9)]
    m.turned(PAINT, (0, 0, middle), 'y', profile, sides, *shade(pale, .92), crease=35)
    if m.near:
        m.turned(PAINT, (0, 0, middle), 'y', [(3.05, 11.1), (3.13, 11.15), (3.13, 11.5), (3.05, 11.55)], sides, *trim)
        for k in range(10):
            c, s = math.cos(TAU*k/10), math.sin(TAU*k/10)
            m.pipe(PAINT, [(.4*c, 11.15, middle+.4*s), (2.35*c, 11.3, middle+2.35*s)], .12, 4, *FRAME)
        m.turned(PAINT, (0, 0, middle), 'y', [(.75, 11.0), (.6, 11.6), (0, 11.85)], 12, *GALVANISED)
        m.pipe(PAINT, [(2.9, -6.0, 5.4), (3.5, -6.0, 5.4), (3.5, 4.6, 5.4), (2.6, 4.6, 6.2)], .16, 6, *GALVANISED)
    # Webbing over the load, turnbuckles and chocks.
    for y in (-12.0, 1.6):
        path = [(3.09, z+.2), (3.09, 10.62), (2.22, 11.65), (-2.22, 11.65), (-3.09, 10.62), (-3.09, z+.2)]
        points = [(x, y+d, zz) for d in (-.32, .32) for x, zz in path]
        m.add(PAINT, points, [(k+6, k+7, k+1, k) for k in range(5)], *trim)
    if m.middle:
        with m.mirrored():
            for y in (-12.0, 1.6):
                m.box(PAINT, 3.05, 3.75, y-.6, y+.6, z, z+.95, *trim, bevel=.12)
            for y, far in ((-13.2, -19.4), (11.6, 18.6)):
                m.pipe(PAINT, [(2.5, y, 9.4), (3.5, far, z+.1)], m.pick(.085, .13), m.pick(4, 3), *trim)
            if m.near:
                m.box(PAINT, 2.4, 3.6, 7.6, 9.0, z, z+1.0, *trim, bevel=.12)
        railing(m, [(1.95, -12.9, 11.5), (1.95, -10.4, 11.5), (1.95, -8.0, 11.5)], 1.4)
        railing(m, [(-1.95, -12.9, 11.5), (-1.95, -10.4, 11.5), (-1.95, -8.0, 11.5)], 1.4)
    end_ladder(m, -1.0, -.1, -13.2, 5.2, 11.9, -1)


def equipment_carrier(m):
    """Ironline's equipment carrier: an excavator chained down on its deck, its arm folded forward."""
    look, trim = (paint(OXIDE), 1), (paint(CREAM), 2)
    m.grime = (1.0, 6.0, (.66, .60, .52))
    flatbed(m, 48, look, bogies=15.6, axles=2, reach=2.35)
    with m.placed((0, -3.0, 4.4)):
        excavator(m, look, trim)
    if m.middle:
        with m.mirrored():
            for y in (-9.6, 4.6):
                m.box(PAINT, 1.9, 3.7, y-.45, y+.45, 4.4, 5.3, *RAILING, bevel=.12)
            for a, b in (((2.6, -8.6, 6.0), (4.0, -12.4, 4.5)), ((2.6, 3.0, 6.0), (4.0, 7.2, 4.5))):
                m.pipe(RUST, [a, b], m.pick(.1, .14), m.pick(4, 3), *IRONWORK)


def excavator(m, look, trim):
    """A tracked excavator, its house turned with the arm along +y; stands on z = 0."""
    with m.mirrored():
        oval = [(-4.6, .75), (-4.1, .12), (-3.4, 0), (3.4, 0), (4.1, .12), (4.6, .75), (4.5, 1.4), (3.8, 1.85), (-3.8, 1.85), (-4.5, 1.4)]
        m.prism(RUST if m.middle else PAINT, oval, 'x', 1.75, 3.25, *(shade(IRONWORK, .75) if m.middle else FRAME), caps='ab' if m.near else 'b', crease=20)
        if m.near:
            for k in range(20):  # Grousers over the track's top run and its ends.
                y = -3.9+7.8*k/19
                m.box(RUST, 1.7, 3.3, y-.11, y+.11, 1.84, 1.98, *shade(IRONWORK, .9))
            for y in (-3.6, -2.2, -.75, .75, 2.2, 3.6):
                r = .72 if abs(y) > 3 else .46
                m.rod(PAINT, (3.2, y, .92 if abs(y) > 3 else .55), (3.42, y, .92 if abs(y) > 3 else .55), r, 12, *shade(GALVANISED, .7), caps='b', bevel=.05)
    m.box(PAINT, -1.8, 1.8, -2.4, 2.4, .7, 1.7, *FRAME, omit='b')
    m.turned(PAINT, (0, 0, 1.7), 'z', [(1.9, 0), (1.9, .45)], m.pick(16, 8, 6), *shade(FRAME, .8))
    z = 2.1
    house = [(-2.75, -5.6), (2.75, -5.6), (3.0, -4.9), (3.0, 2.4), (-3.0, 2.4), (-3.0, -4.9)]
    m.prism(WORN, house, 'z', z, z+2.9, *look, bevel=.14, caps='b' if not m.near else 'ab', crease=20)
    m.box(WORN, -2.85, 2.85, -6.3, -4.6, z+.1, z+2.4, *shade(look, .8), bevel=.35)  # The counterweight.
    if m.middle:
        m.box(WORN, -.2, 2.7, -4.4, .8, z+2.9, z+3.7, *shade(look, .94), bevel=.16)
        m.quad(GRILLE, [(.2, -3.9, z+3.72), (2.3, -3.9, z+3.72), (2.3, -1.4, z+3.72), (.2, -1.4, z+3.72)], GRATING, repeat=2.0)
        with m.mirrored():
            m.quad(SLOTS, [(3.02, -4.4, z+.7), (3.02, -1.4, z+.7), (3.02, -1.4, z+2.3), (3.02, -4.4, z+2.3)], *shade(look, .85))
        m.rod(PAINT, (2.0, -.2, z+3.6), (2.0, -.2, z+4.7), .22, m.pick(8, 4), *FROM_DARK)
    # The cab: glass between corner posts under a flat roof.
    x0, x1, y0, y1, base, top = -2.9, -.85, -.9, 2.3, z+2.4, z+5.35
    m.box(GLASS, x0+.12, x1-.12, y0+.12, y1-.12, base+.9, top-.2, SMOKED, omit='bt')
    m.box(PAINT, x0, x1, y0, y1, base, base+1.0, *trim, bevel=.05)
    m.box(PAINT, x0-.12, x1+.12, y0-.12, y1+.22, top-.25, top, *trim, bevel=.08, omit='')
    if m.near:
        for x in (x0+.1, x1-.1):
            for y in (y0+.1, (y0+y1)/2-.2, y1-.1):
                m.box(PAINT, x-.1, x+.1, y-.1, y+.1, base+.95, top-.2, *trim, omit='bt')
        lamps(m, ((x0+.4, top+.2), (x1-.4, top+.2)), y1+.1, 1, .16)
    # Boom, stick and bucket, folded; rams beside the boom.
    boom = [(1.6, z+.5), (1.9, z+1.8), (5.0, z+5.8), (6.4, z+6.8), (7.5, z+6.5), (7.2, z+5.8), (6.2, z+5.4), (3.0, z+.7)]
    m.prism(WORN, boom, 'x', .0, 1.05, *look, bevel=.1, crease=25, caps='ab')
    stick = [(6.8, z+7.05), (7.6, z+7.2), (8.35, z+1.5), (7.75, z+1.3)]
    m.prism(WORN, stick, 'x', .18, .87, *shade(look, .92), bevel=.08, caps='ab')
    bucket = [(7.4, z+1.7), (8.5, z+1.75), (9.2, z+.7), (9.0, z-.8), (8.0, z-1.6), (6.9, z-1.5), (7.9, z-.7), (8.1, z+.3)]
    m.prism(RUST if m.middle else PAINT, bucket, 'x', -.55, 1.6, *(IRONWORK if m.middle else FRAME), caps='ab', bevel=.06, crease=30)
    if m.middle:
        for x in (-.2, 1.25):
            m.rod(PAINT, (x, 2.2, z+.9), (x, 3.6, z+2.9), .24, m.pick(8, 4), *FROM_DARK)
            m.rod(SATIN, (x, 3.6, z+2.9), (x, 4.7, z+4.6), .13, m.pick(6, 3), (1, 1, 1))
        m.rod(PAINT, (.52, 5.0, z+6.55), (.52, 6.4, z+7.08), .22, m.pick(8, 4), *FROM_DARK)
    if m.near:
        for x in (-.4, .1, .6, 1.1):
            m.box(RUST, x-.1, x+.3, 6.35, 6.95, z-1.62, z-1.42, *IRONWORK, omit='')
    railing(m, [(2.85, -5.2, z+2.9), (2.85, -2.6, z+2.9), (2.85, .6, z+2.9)], 1.3)


def container_wagon(m):
    """Ironline's container wagon, two of the port's containers on it, each in a colour slot of its own."""
    look = (paint(OXIDE), 1)
    m.grime = (1.0, 5.0, (.66, .60, .52))
    flatbed(m, 46, look, bogies=15.5)
    for y, tint, turn in ((-7.3, (paint(CREAM), 2), 0), (7.3, (paint('#783b3b'), 3), 1)):
        container(m, y, 4.4, tint, turn)
        if m.near:
            with m.mirrored():
                for d in (-6.4, 6.4):
                    m.box(PAINT, 2.7, 3.5, y+d-.4, y+d+.4, 4.4, 4.62, *RAILING, bevel=.05)


PORT_CONTAINER = 'scenery/seaport/yard/container.glb'


def container_slot(name, colour):
    """A container's colour slot, with the port's own presets."""
    return name, colour, read_glb(BOARD/PORT_CONTAINER, level=0)['extras']['mmColourSlots'][0]['presets']


def container(m, y, z, look, half_turn=False):
    """One of the port's containers (scenery/seaport/yard/container), its paint in the wagon's slot."""
    source = read_glb(BOARD/PORT_CONTAINER, level=(0, 2, 3)[m.level])
    own = paint(source['extras']['mmColourSlots'][0]['colour'])
    materials = {entry['id']: entry['textures'][0]['filename'].split('textures/')[1].removesuffix('_albedo.png') for entry in source['materials']}
    sign = -1 if half_turn else 1
    corners = {}

    def walk(node, shift, scale):
        shift = [a+b*c for a, b, c in zip(shift, node.get('translation', (0, 0, 0)), scale)]
        scale = [a*b for a, b in zip(scale, node.get('scale', (1, 1, 1)))]
        for entry in node['parts']:
            yield entry, shift, scale
        for child in node['children']:
            yield from walk(child, shift, scale)
    mesh = source['meshes'][0]
    parts = {part['id']: part for part in mesh['parts']}
    for root in source['nodes']:
        for entry, shift, scale in walk(root, [0, 0, 0], [1, 1, 1]):
            index, rows, tris = {}, [], []
            numbers = parts[entry['meshpartid']]['indices']
            for i in numbers:
                if i not in index:
                    v = mesh['vertices'][i*12:i*12+12]
                    slot = mesh['slots'][i] if 'slots' in mesh else 0
                    tint = tuple(min(1.0, v[6+k]*look[0][k]/own[k]) for k in range(3)) if slot else tuple(v[6:9])
                    p = [v[k]*scale[k]+shift[k] for k in range(3)]
                    n = [v[3+k]/scale[k] for k in range(3)]
                    size = math.sqrt(sum(c*c for c in n)) or 1
                    n = [c/size for c in n]
                    index[i] = len(rows)
                    rows.append([(sign*p[0], sign*p[1]+y, p[2]+z), (sign*n[0], sign*n[1], n[2]), tint, tuple(v[10:12]), look[1] if slot else 0])
            tris = [tuple(index[i] for i in numbers[k:k+3]) for k in range(0, len(numbers), 3)]
            m.groups.append([materials[entry['materialid']], rows, tris])


def plough(m, y, half, z0=.5, z1=2.9):
    """A striped snow plough under the nose."""
    points = [(-half, y-1.4, z0), (0, y, z0), (half, y-1.4, z0), (half, y-1.9, z1), (0, y-.7, z1), (-half, y-1.9, z1)]
    m.add(HAZARD if m.middle else PAINT, points, [(0, 5, 4, 1), (1, 4, 3, 2)], WHITE if m.middle else (.5, .4, .15), uvs=[[(0, 0), (0, .8), (1.3, .8), (1.3, 0)], [(1.3, 0), (1.3, .8), (2.6, .8), (2.6, 0)]])
    m.add(PAINT, points, [(1, 4, 5, 0), (2, 3, 4, 1)], *RUBBER)


def locomotive(m):
    """Frontier Rail's armoured freight locomotive: a wedge nose, an armoured cab with slit windows, plated flanks with
    radiators, a raised fan deck at the tail, six axles."""
    look, trim = (paint(OLIVE), 1), (paint(ORANGE), 2)
    m.grime = SOILED
    half = 4.15
    stripe = (5.55, 6.15)
    louvres = [(a, b, .22, .84, LOUVRE, *shade(look, .8)) for a, b in ((-23.6, -19.2), (-17.8, -13.4), (-1.6, 2.8))]
    body(m, -26.7, 9.6, look, PAINT, ends=(.5, .02), roof=shade(look, .84), half=half, sill=3.3, eaves=9.7, top=11.35, crown=2.6,
         bands=((0, stripe[0], look, ()), (*stripe, trim, (), PAINT), (stripe[1], 9.7, look, louvres)))
    if m.near:
        with m.mirrored():
            for a, b, *_ in louvres:  # A frame round each radiator.
                for y0, y1, z0, z1 in ((a-.2, b+.2, 6.68, 6.93), (a-.2, b+.2, 9.13, 9.38), (a-.2, a, 6.9, 9.15), (b, b+.2, 6.9, 9.15)):
                    m.box(PAINT, half-.02, half+.12, y0, y1, z0, z1, *shade(look, .9), omit='l')
            m.box(PAINT, half-.02, half+.1, -11.4, -3.4, 6.6, 9.4, *shade(look, .97), bevel=.05, omit='l')  # Bolt-on armour.
            for y in (-10.9, -7.4, -3.9):
                for z in (6.95, 9.05):
                    m.rod(PAINT, (half+.08, y, z), (half+.18, y, z), .12, 6, *shade(look, .7), caps='b')
    plate_seams(m, half, 3.4, stripe[0], [-24.4, -18.6, -12.4, -6.2, 0, 6.2], shade(look, .84))
    gutter(m, half, -26.0, 9.0, 9.75, shade(look, .7))
    # The fan deck.
    deck = [(-3.1, 10.7), (-2.6, 12.0), (2.6, 12.0), (3.1, 10.7)]
    m.prism(PAINT, deck, 'y', -25.4, -11.4, *shade(look, .92), skip=(3,), bevel=.12, crease=20)
    for y in (-21.8, -16.0):
        fan(m, 0, y, 11.98, 1.75)
    if m.middle:
        with m.mirrored():
            m.quad(LOUVRE, [(3.0, -24.4, 10.95), (3.0, -12.4, 10.95), (2.72, -12.4, 11.7), (2.72, -24.4, 11.7)], *shade(look, .8))
        for x in (-1.1, 1.1):
            m.turned(PAINT, (x, -12.8, 11.9), 'z', [(.42, 0), (.42, .5), (.52, .55), (.52, .95), (.36, .95), (.34, .4)][:m.pick(6, 4)], m.pick(10, 5), *FROM_DARK)
        for y in (-7.8, -2.2, 3.0):
            m.box(PAINT, -1.25, 1.25, y-1.3, y+1.3, 11.2, 11.72, *shade(look, .8), bevel=.12)
    # The cab: a raised house whose front rakes down to the nose.
    roof_half, waist = 2.75, 9.6
    rings = []
    for y, top in ((9.4, 12.75), (10.3, 13.5), (15.7, 13.5), (16.5, 13.1), (20.3, 9.15)):
        shoulder = min(waist, top-.05)
        crown = roof_half+(half-roof_half)*max(0, (waist+.4-top)/2) if top < waist+.4 else roof_half
        rings.append([(half-.3, y, 3.3), (half, y, 3.7), (half, y, stripe[0]), (half, y, stripe[1]), (half, y, shoulder), (max(crown, roof_half) if top > waist else half-.3, y, top),
                      (-(max(crown, roof_half) if top > waist else half-.3), y, top), (-half, y, shoulder), (-half, y, stripe[1]), (-half, y, stripe[0]), (-half, y, 3.7), (-half+.3, y, 3.3)])
    looks = [None]*12
    looks[2] = looks[8] = trim
    m.loft(PAINT, rings, *look, caps='a', skip=(11,), colours=looks, crease=25)
    # Slit windows: armoured frames, glass set back.
    front = ((16.5, 13.1), (20.3, 9.15))
    slope = math.hypot(front[1][0]-front[0][0], front[0][1]-front[1][1])
    ny, nz = (front[0][1]-front[1][1])/slope, (front[1][0]-front[0][0])/slope

    def rake(x, t, out): return x, front[0][0]+(front[1][0]-front[0][0])*t+ny*out, front[0][1]+(front[1][1]-front[0][1])*t+nz*out
    for a, b in ((-2.7, -.12), (.12, 2.7)):
        wide = .35
        pane = [rake(a-(wide if a < -1 else 0), .52, .05), rake(b+(wide if b > 1 else 0), .52, .05), rake(b, .14, .05), rake(a, .14, .05)]
        m.quad(GLASS, pane, SMOKED)
    if m.near:
        for t0, t1 in ((.08, .14), (.52, .60)):
            wide = 2.95+.5*t0
            p = [rake(-wide, t1, 0), rake(wide, t1, 0), rake(wide, t0, 0), rake(-wide, t0, 0)]
            q = [rake(-wide, t1, .2), rake(wide, t1, .2), rake(wide, t0, .2), rake(-wide, t0, .2)]
            m.solid(PAINT, p+q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *shade(look, .85), drop=(0,))
        for x in (-2.95, 0, 2.95):
            p = [rake(x-.12, .54, 0), rake(x+.12, .54, 0), rake(x+.12, .12, 0), rake(x-.12, .12, 0)]
            q = [rake(x-.12, .54, .2), rake(x+.12, .54, .2), rake(x+.12, .12, .2), rake(x-.12, .12, .2)]
            m.solid(PAINT, p+q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *shade(look, .85), drop=(0,))
    if m.middle:
        with m.mirrored():
            # The side slits lie in the sloped cheek of the cab, the door below them.
            def cheek(y, t, out):
                x0, z0, x1, z1 = half, waist, roof_half, 13.5
                long = math.hypot(x0-x1, z1-z0)
                return x0+(x1-x0)*t+(z1-z0)/long*out, y, z0+(z1-z0)*t+(x0-x1)/long*out
            m.quad(GLASS, [cheek(11.4, .22, .04), cheek(15.3, .22, .04), cheek(15.3, .62, .04), cheek(11.4, .62, .04)], SMOKED)
            if m.near:
                for y0, y1, t0, t1 in ((11.1, 15.6, .12, .22), (11.1, 15.6, .62, .72), (11.1, 11.4, .2, .64), (15.3, 15.6, .2, .64), (13.2, 13.45, .2, .64)):
                    p = [cheek(y0, t0, 0), cheek(y1, t0, 0), cheek(y1, t1, 0), cheek(y0, t1, 0)]
                    q = [cheek(y0, t0, .18), cheek(y1, t0, .18), cheek(y1, t1, .18), cheek(y0, t1, .18)]
                    m.solid(PAINT, p+q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *shade(look, .85), drop=(0,))
                m.box(PAINT, half, half+.09, 11.0, 13.2, 3.7, 9.2, *shade(look, .92), bevel=.04, omit='l')
                m.box(PAINT, half+.09, half+.2, 12.8, 12.95, 6.4, 7.2, *GALVANISED, omit='l')
                for y in (10.7, 13.5):
                    m.pipe(PAINT, [(half, y, 3.6), (half+.24, y, 3.7), (half+.24, y, 8.0), (half, y, 8.1)], .055, 4, *RAILING)
                for z in (1.3, 2.2):
                    m.box(TREADPLATE, half-.9, half+.05, 11.1, 13.1, z-.1, z, PLATE, omit='')
    # The nose: a wedge with chamfered cheeks.
    nose = []
    for y, h, top, low in ((20.2, half, 9.15, 3.3), (24.6, 3.75, 7.9, 3.0), (26.1, 3.35, 7.1, 2.9)):
        nose.append([(h-.3, y, low), (h, y, low+.4), (h, y, stripe[0]), (h, y, stripe[1]), (h, y, top-.55), (h-.6, y, top), (-h+.6, y, top), (-h, y, top-.55), (-h, y, stripe[1]), (-h, y, stripe[0]), (-h, y, low+.4), (-h+.3, y, low)])
    m.loft(PAINT, nose, *shade(look, 1.02), caps='b', skip=(11,), colours=looks, crease=25)
    if m.near:
        m.box(PAINT, -1.3, 1.3, 26.05, 26.2, 3.5, 5.3, *shade(look, .85), bevel=.05, omit='k')
        for x in (-2.6, 2.6):  # The headlamps' armoured boxes.
            m.box(PAINT, x-.75, x+.75, 25.6, 26.35, 5.4, 6.7, *shade(look, .8), bevel=.1, omit='k')
        lamps(m, ((-2.6, 6.05), (2.6, 6.05)), 26.33, 1, .42)
        for x in (-2.4, 2.4):
            m.pipe(PAINT, [(x, 21.6, 8.75), (x, 21.7, 9.3), (x, 24.0, 8.75), (x, 24.1, 8.05)], .055, 4, *RAILING)
        for x in (-.7, .7):  # Horns and the aerial on the cab's roof.
            m.turned(PAINT, (x, 14.2, 13.61), 'y', [(.1, -.9), (.1, .2), (.26, .75)], 8, *GALVANISED)
            m.box(PAINT, x-.1, x+.1, 13.4, 13.7, 13.45, 13.75, *FROM_DARK)
        m.rod(PAINT, (2.0, 11.4, 13.4), (2.0, 11.4, 13.87), .05, 4, *FROM_DARK)
    elif m.middle:
        lamps(m, ((-2.6, 6.05), (2.6, 6.05)), 26.12, 1, .5)
    if m.middle:
        for x, y in ((-1.7, 12.0), (1.7, 15.0)):  # Beacons.
            m.turned(lamp(AMBER_LAMP), (x, y, 13.45), 'z', [(.3, 0), (.28, .3), (0, .42)], m.pick(8, 4), (.95, .55, .12))
    plough(m, 27.4, 3.6)
    coupler(m, 28.0)
    coupler(m, -28.0)
    if m.middle:
        stripes(m, 3.7, -26.74, 2.75, 3.7, -1)
    lamps(m, ((-2.9, 8.0), (2.9, 8.0)), -26.7, -1, .3, RED_LENS, RED_LAMP)
    if m.near:
        m.box(PAINT, -1.4, 1.4, -26.85, -26.6, 3.9, 9.4, *shade(look, .9), bevel=.06, omit='f')
        m.quad(GLASS, [(-.75, -26.87, 7.2), (.75, -26.87, 7.2), (.75, -26.87, 8.8), (-.75, -26.87, 8.8)], SMOKED)
        for x in (-3.4, 3.4):
            m.pipe(PAINT, [(x, -26.6, 1.3), (x, -27.0, 1.4), (x, -27.0, 6.2), (x, -26.6, 6.3)], .06, 4, *RAILING)
    underframe(m, -26.0, 25.0, 2.6, 3.6, 2.9)
    if m.middle:  # The fuel tank between the bogies.
        m.prism(PAINT, [(-3.6, 2.8), (-3.6, 1.4), (-2.9, .75), (2.9, .75), (3.6, 1.4), (3.6, 2.8)], 'y', -6.6, 6.6, *FRAME, bevel=.15, skip=(5,), crease=20)
    with m.placed((0, -17.5, 0), (0, 17.5, 0)):
        bogie(m, 5.6, 3)


def colony_locomotive(m):
    """Ironline's hood locomotive: a narrow engine hood with railed walkways each side, a cab behind a short nose."""
    look, trim = (paint(OXIDE), 1), (paint(CREAM), 2)
    m.grime = SOILED
    y0, y1, deck = -26.6, 26.4, 4.05
    m.box(PAINT, -4.35, 4.35, y0, y1, 3.0, deck, *look, bevel=.08, omit='b')
    if m.near:
        with m.mirrored():
            m.quad(TREADPLATE, [(3.02, y0+.2, deck+.02), (4.25, y0+.2, deck+.02), (4.25, 13.4, deck+.02), (3.02, 13.4, deck+.02)], PLATE)
            m.quad(TREADPLATE, [(2.7, 20.6, deck+.02), (4.25, 20.6, deck+.02), (4.25, 26.2, deck+.02), (2.7, 26.2, deck+.02)], PLATE)
    # The hood: doors and radiators in its flanks, rounded shoulders.
    hood = dict(half=3.0, sill=deck-.1, eaves=9.6, top=10.75, crown=1.9, tuck=.05)
    doors = [(a, a+3.3, .30, .86, LOUVRE, *shade(look, .8)) for a in (-24.6, -20.4, -12.2, -7.4, -2.6, 2.2)]
    body(m, -26.0, 8.4, look, PAINT, ends=(.35, .02), roof=shade(look, .86), bands=((0, 5.1, shade(look, .9), ()), (5.1, 9.6, look, doors)), **hood)
    if m.near:
        with m.mirrored():
            for a in [-24.9, -20.7, -16.4, -12.5, -7.7, -2.9, 1.9, 6.2]:
                m.box(PAINT, 2.98, 3.08, a-.07, a+.07, 4.3, 9.5, *shade(look, .84), omit='lbt')
            for a in (-10.4, -5.6, -.8, 4.0):
                m.box(PAINT, 3.0, 3.12, a, a+.5, 5.5, 5.65, *GALVANISED, omit='l')
    # The radiator house at the tail and what stands on the hood.
    cap = [(-2.6, 10.5), (-2.3, 11.65), (2.3, 11.65), (2.6, 10.5)]
    m.prism(PAINT, cap, 'y', -25.4, -13.4, *shade(look, .95), skip=(3,), bevel=.12, crease=20)
    for y in (-22.4, -16.6):
        fan(m, 0, y, 11.62, 1.7)
    vent_box(m, -1.5, 1.5, -7.6, -1.0, 10.55, 11.35, shade(look, .85))
    if m.middle:
        m.turned(PAINT, (0, -10.6, 10.6), 'z', [(.62, 0), (.62, .9), (.78, 1.0), (.78, 1.35), (.5, 1.35), (.5, .7)][:m.pick(6, 4)], m.pick(12, 6), *FROM_DARK)
        m.box(PAINT, -1.1, 1.1, 2.0, 5.4, 10.6, 11.1, *shade(look, .8), bevel=.1)
    # The cab across the frame, cream above its belt.
    a, b, half, belt = 8.2, 16.6, 4.3, 7.4
    side = [(9.2, 12.2, .16, .80, GLASS, SMOKED), (12.7, 15.4, .16, .80, GLASS, SMOKED)]
    with m.mirrored():
        m.wall(PAINT, (half, deck), (half, belt), a, b, (), *look)
        m.wall(PAINT, (half, belt), (half, 10.6), a, b, side, *trim)
    roof = [(half, 10.6), (half-.35, 11.45), (half-1.3, 12.1), (0, 12.45), (-half+1.3, 12.1), (-half+.35, 11.45), (-half, 10.6)] if m.middle else [(half, 10.6), (half-1.1, 12.1), (0, 12.4), (-half+1.1, 12.1), (-half, 10.6)]
    m.prism(PAINT, roof, 'y', a, b, *trim, skip=(len(roof)-1,), crease=45, bevel=.14)
    for y, s in ((a, -1), (b, 1)):
        m.quad(PAINT, [(-half, y, deck), (half, y, deck), (half, y, belt), (-half, y, belt)][::-s], *look)
        m.quad(PAINT, [(-half, y, belt), (half, y, belt), (half, y, 10.6), (-half, y, 10.6)][::-s], *trim)
    if m.near:
        with m.mirrored():
            m.box(PAINT, half, half+.1, a, b, belt-.12, belt+.12, *shade(trim, .85), omit='l')
            m.box(PAINT, half-.2, half+.28, 8.9, 15.7, 10.35, 10.5, *trim, omit='l')  # The drip rail over the windows.
            m.box(PAINT, half, half+.08, 9.4, 11.6, 4.2, 7.2, *shade(look, .92), bevel=.03, omit='l')
    # Front windows over the short nose, back ones over the hood.
    for x in (-3.05, 0, 3.05):
        wide = 1.1 if x else 1.35
        pane = [(x-wide, b+.03, 8.95), (x+wide, b+.03, 8.95), (x+wide, b+.03, 10.7), (x-wide, b+.03, 10.7)]
        m.quad(GLASS, pane[::-1], SMOKED)
        if m.near:
            for p, q, r, t in ((x-wide-.12, x+wide+.12, 10.7, 10.85), (x-wide-.12, x+wide+.12, 8.8, 8.95), (x-wide-.12, x-wide, 8.9, 10.75), (x+wide, x+wide+.12, 8.9, 10.75)):
                m.box(PAINT, p, q, b, b+.12, r, t, *RUBBER, omit='k')
    # The short nose: chamfered, cream on top.
    nose = []
    for y, h, top in ((b, 2.75, 8.6), (22.9, 2.6, 8.3), (24.3, 2.25, 7.5)):
        nose.append([(h, y, deck-.05), (h, y, 6.5), (h, y, top-.6), (h-.7, y, top), (-h+.7, y, top), (-h, y, top-.6), (-h, y, 6.5), (-h, y, deck-.05)])
    looks = [None, trim, trim, trim, trim, trim, None, None]
    m.loft(PAINT, nose, *look, caps='b', skip=(7,), colours=looks, crease=25)
    if m.near:
        m.box(PAINT, -.9, .9, 24.25, 24.4, 4.2, 6.4, *shade(look, .85), bevel=.05, omit='k')
    lamps(m, ((-1.5, 6.95), (1.5, 6.95)), 24.32, 1, .36)
    lamps(m, ((-3.4, 3.5), (3.4, 3.5)), y1, 1, .28)
    lamps(m, ((-2.2, 9.2), (2.2, 9.2)), -26.0, -1, .3, RED_LENS, RED_LAMP)
    if m.middle:
        for x in (-2.0, 2.0):
            m.turned(lamp(AMBER_LAMP), (x, 14.8, 12.1), 'z', [(.32, -.1), (.3, .28), (0, .42)], m.pick(8, 4), (.95, .55, .12))
    # Walkway railings, steps at the four corners.
    with m.mirrored():
        railing(m, [(4.2, y0+.2+k*4.28, deck) for k in range(9)], 2.5)
        railing(m, [(4.2, 17.2, deck), (4.2, 20.2, deck), (4.2, 23.2, deck), (4.2, 26.2, deck)], 2.5)
        if m.near:
            for y in (y0+.9, y1-.9):
                for z in (1.0, 2.0, 2.95):
                    m.box(TREADPLATE, 3.45, 4.45, y-.75, y+.75, z-.1, z, PLATE, omit='')
                for d in (-.8, .8):
                    m.pipe(PAINT, [(4.5, y+d, .75), (4.5, y+d, 4.1)], .06, 4, *RAILING)
    for s, y in ((-1, y0), (1, y1)):
        railing(m, [(-4.2, y-s*.1, deck), (-1.4, y-s*.1, deck)], 2.5)
        railing(m, [(1.4, y-s*.1, deck), (4.2, y-s*.1, deck)], 2.5)
        if m.middle:
            stripes(m, 4.2, y+s*.02, 3.05, deck-.05, s)
        coupler(m, s*28.0)
    plough(m, 27.6, 3.6, .5, 2.9)
    if m.middle:
        m.prism(PAINT, [(-3.6, 3.0), (-3.6, 1.4), (-2.9, .75), (2.9, .75), (3.6, 1.4), (3.6, 3.0)], 'y', -6.6, 6.6, *FRAME, bevel=.15, skip=(5,), crease=20)
    with m.placed((0, -17.5, 0), (0, 17.5, 0)):
        bogie(m, 5.6, 3)


def buffer_stop(m):
    """The buffer stop at a dead end: a rail-built frame on its sleepers, a striped timber beam, sprung buffers facing
    +y, a red board with a lamp."""
    red, white = (.70, .13, .10), (.88, .87, .82)
    x = 2.1
    with m.mirrored():
        m.box(RUST, x-.28, x+.28, -.62, -.02, -.5, 3.9, *IRONWORK, bevel=.06)
        points = [(-.4, 3.4), (-6.4, -.42), (-5.6, -.42), (-.4, 2.6)]
        m.prism(RUST, points, 'x', x-.2, x+.2, *shade(IRONWORK, .9), bevel=.05, crease=20)
        if m.near:
            m.box(RUST, x-.6, x+.6, -6.59, -5.4, -.5, -.3, *shade(IRONWORK, .8), bevel=.05)
            for y in (-6.3, -5.7):
                m.rod(RUST, (x+.4, y, -.35), (x+.4, y, -.12), .12, 6, *IRONWORK, caps='b')
            m.prism(RUST, [(-.45, 1.2), (-2.6, 1.2), (-.45, 2.6)], 'x', x-.08, x+.08, *shade(IRONWORK, .85))  # The gusset.
        if m.middle:
            m.rod(PAINT, (x, .55, 3.5), (x, 1.15, 3.5), .42, m.pick(12, 6), *FROM_DARK)
        m.turned(STEEL if m.near else PAINT, (x, 0, 3.5), 'y', [(.95, 1.15), (1.02, 1.3), (.95, 1.55), (.5, 1.68), (0, 1.7)] if m.near else [(1.0, 1.15), (.95, 1.6), (0, 1.7)], m.pick(18, 8, 4), (.95, .95, .95) if m.near else (.40, .43, .45), crease=50)
    if m.near:
        m.box(RUST, -2.0, 2.0, -.5, -.2, .5, .8, *IRONWORK)
    parts = m.pick(5, 5, 1)
    for k in range(parts):  # The beam's stripes.
        a, b = -3.3+6.6*k/parts, -3.3+6.6*(k+1)/parts
        m.box(COACH, a, b, -.45, .6, 2.85, 4.2, (.77, .42, .38) if parts == 1 else white if k % 2 else red, omit=('l' if k else '')+('r' if k < parts-1 else ''))
    if m.near:
        with m.mirrored():
            for z in (3.15, 3.9):
                m.rod(RUST, (x+.62, .55, z), (x+.62, .74, z), .13, 6, *IRONWORK, caps='b')
    m.box(COACH, -1.15, 1.15, .04, .18, 4.4, 6.6, white, bevel=.04, omit='')
    if m.middle:
        m.quad(COACH, [(-.95, .2, 4.6), (.95, .2, 4.6), (.95, .2, 6.4), (-.95, .2, 6.4)][::-1], red)
        m.box(PAINT, -.12, .12, -.1, .04, 4.1, 6.3, *FROM_DARK)
    lamps(m, ((0, 5.5),), .2, 1, .36, RED_LENS, RED_LAMP)


def crossing_signal(m):
    """A level crossing's warning, facing +y: a crossbuck over two red lamps on black discs, a bell on the post's head and
    its control case at the back."""
    white, red, lit = (.88, .87, .83), (.68, .10, .08), lamp(RED_LAMP, night=False)
    zinc, sides = GALVANISED[0], m.pick(14, 6, 3)
    m.box(CONCRETE, -.95, .95, -.95, .61, 0, .42, (.80, .79, .76), bevel=.08)
    m.rod(PAINT, (0, 0, .4), (0, 0, 10.3), .19, sides, zinc, caps='')
    if m.middle:
        for k in range(3):  # Red bands round the post's foot, where traffic could strike it.
            m.turned(PAINT, (0, 0, 1.5+1.3*k), 'z', [(.205, 0), (.205, .65)], sides, red, start=360/sides/2)
        m.box(PAINT, -.42, .42, -.72, -.15, 2.0, 3.7, shade(FROM_DARK, 3.4)[0], bevel=.06, omit='f' if m.middle else 'bf')
    m.turned(PAINT, (0, 0, 10.2), 'z', m.pick([(.24, 0), (.24, .12), (.50, .16), (.47, .38), (.32, .60), (0, .70)], [(.5, .1), (.45, .4), (0, .7)]), sides, (.70, .62, .40) if m.near else (.66, .60, .42))
    # The crossbuck: two boards with red ends, one before the other.
    for k, turn in enumerate((45, -45)):
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        y0 = .20+.09*k

        def across(a, b): return a*c-b*q, 9.2+a*q+b*c
        spans = ((-1.94, 1.94, white),) if m.level == 2 else ((-1.30, 1.30, white), (1.30, 1.94, red), (-1.94, -1.30, red))
        for a, b, tint in spans:
            ring = [across(a, -.25), across(b, -.25), across(b, .25), across(a, .25)]
            if m.middle:
                m.prism(PAINT, ring, 'y', y0, y0+.085, tint, caps='ab', skip=(1, 3) if m.near else (0, 1, 2, 3))
            else:
                m.quad(PAINT, [(x, y0+.05, z) for x, z in ring][::-1], tint, both=True)
    if m.near:
        for z in (8.95, 9.45):
            m.box(PAINT, -.24, .24, -.24, .22, z-.07, z+.07, shade(GALVANISED, .7)[0], omit='')
        for x, y in ((-.7, -.7), (.7, -.7), (-.7, .36), (.7, .36)):
            m.rod(PAINT, (x, y, .42), (x, y, .56), .09, 6, shade(GALVANISED, .7)[0], caps='b')
        m.turned(PAINT, (0, 0, .42), 'z', [(.42, 0), (.42, .08), (.26, .14), (.19, .5)], sides, shade(GALVANISED, .8)[0])
        m.box(PAINT, -.33, .33, -.75, -.71, 2.15, 3.55, shade(FROM_DARK, 3.0)[0], bevel=.015, omit='f')
        m.pipe(PAINT, [(.2, -.2, 3.7), (.2, -.24, 6.2), (.1, -.1, 6.35)], .05, 4, *RUBBER)
    # The lamps on their arm.
    z = 6.4
    if m.middle:
        m.box(PAINT, -.85, .85, -.02, .16, z-.09, z+.09, *FROM_DARK, omit='bf' if not m.near else '')
    for x in (-.88, .88):
        m.turned(PAINT, (x, 0, z), 'y', m.pick([(0, .10), (.66, .10), (.66, .17), (.36, .20)], [(0, .1), (.66, .12), (0, .14)], [(.62, .12), (0, .14)]), m.pick(20, 8, 6), *FROM_DARK, start=0 if m.near else 22.5)
        if m.near:
            m.turned(lit, (x, 0, z), 'y', [(.33, .20), (.28, .27), (.15, .32), (0, .335)], 14, (.75, .07, .05), crease=60)
            m.turned(PAINT, (x, 0, z), 'y', [(.40, .17), (.38, .61), (.355, .61), (.37, .17)], 10, *shade(FROM_DARK, 1.2), start=-5, arc=190)
            m.box(PAINT, x-.2, x+.2, -.18, .11, z-.2, z+.2, *shade(FROM_DARK, 1.3), bevel=.05, omit='f')
        else:
            count = m.pick(8, 6, 4)
            m.add(lit, [(x+.35*math.cos(TAU*(i+.5)/count), .2, z+.35*math.sin(TAU*(i+.5)/count)) for i in range(count)], [tuple(range(count))[::-1]], (.75, .07, .05))
            if m.middle:
                m.box(PAINT, x-.37, x+.37, .14, .58, z+.33, z+.38, *FROM_DARK, omit='bk')


# name: (builder, its colour slots)
VEHICLES = {
    'locomotive': (locomotive, (('Body', OLIVE), ('Trim', ORANGE))), 'coach': (coach, (('Body', OLIVE), ('Trim', ORANGE))),
    'box-car': (box_car, (('Body', OLIVE), ('Trim', TAN))), 'tank-car': (tank_car, (('Body', OLIVE), ('Trim', ORANGE))),
    'ore-hopper': (ore_hopper, (('Body', GUNMETAL), ('Trim', YELLOW))), 'heavy-flatbed': (heavy_flatbed, (('Body', OLIVE), ('Trim', ORANGE))),
    'express-power-car': (express_power_car, (('Body', SNOW), ('Trim', BLUE))), 'express-car': (express_car, (('Body', SNOW), ('Trim', BLUE))),
    'colony-locomotive': (colony_locomotive, (('Body', OXIDE), ('Trim', CREAM))),
    'container-wagon': (container_wagon, (('Body', OXIDE), container_slot('Container 1', CREAM), container_slot('Container 2', '#783b3b'))),
    'heavy-hopper': (heavy_hopper, (('Body', OXIDE), ('Trim', CREAM))), 'insulated-tanker': (insulated_tanker, (('Body', OXIDE), ('Trim', CREAM))),
    'equipment-carrier': (equipment_carrier, (('Body', OXIDE), ('Trim', CREAM))),
    'buffer-stop': (buffer_stop, ()), 'crossing-signal': (crossing_signal, ())}

if __name__ == '__main__':
    for name in sys.argv[1:] or VEHICLES:
        builder, colours = VEHICLES[name]
        write('scenery/rail/'+name, builder, extras=slots(*colours, presets=PRESETS) if colours else None)
