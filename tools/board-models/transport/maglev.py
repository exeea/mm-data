"""The maglev's vehicles, gangway and station platform (data/models/board/scenery/maglev), three levels each, built of
the rolling stock's parts (rail.py). Origin on the guideway beam's centre line at its foot, the track along y, the nose
at +y; a body hovers 0.4 over the guide rail (its underside at 4.4), the shoes wrap the beam's sides down to 1.3
(README.md, Maglev).

Run: python maglev.py [name ...]     (none: all; standard library only)
"""
import math
import sys

from rail import (FRAME, FROM_DARK, GALVANISED, GRATING, LENS, LIT, PLATE, RAILING, RED_LENS, RUBBER, SMOKED, SOILED, body, container,
                  container_slot, gutter, hull, ladder, lamps, shade, vent_box)
from shapes import (AMBER_LAMP, CONCRETE, GLASS, GRILLE, LOUVRE, PAINT, RED_LAMP, SATIN, SLOTS, TAU, TREADPLATE, WORN, lamp, paint, rounded,
                    slots, write)

PRESETS = [['Cream', '#dbd1b2'], ['Teal', '#176b70'], ['Navy', '#243357'], ['Orange', '#db6b26'], ['Graphite', '#383b40'], ['White', '#e0e3e0'],
           ['Silver', '#a8adb2'], ['Red', '#9e1c14'], ['Green', '#33663d'], ['Yellow', '#e0ad21'], ['Sand', '#b89e70'], ['Black', '#1a1a1c']]
CREAM, TEAL, NAVY = '#dbd1b2', '#176b70', '#243357'
CITY, COLONY = (('Body', CREAM), ('Trim', TEAL)), (('Body', NAVY), ('Trim', CREAM))
STRIPE, AMBER, CYAN = (paint('#c9601f'), 0), ((.95, .55, .12), 0), ((.45, .85, .92), 0)
CYAN_LIGHT = (.16, .72, .86)
UNDER, FLOOR = 4.4, 5.2


def shoes(m, light, glow, reach=11.4):
    """The suspension at both ends: two magnet housings that wrap the beam, their coils, a running light."""
    long, inner, outer = 2.75, 2.4, 3.75
    if not m.middle:
        with m.mirrored():
            for y in (-reach, reach):
                m.box(PAINT, inner, outer, y-long, y+long, 1.3, UNDER+.3, *FROM_DARK, omit='bt')
        return
    with m.placed((0, -reach, 0), (0, reach, 0)):
        with m.mirrored():
            side = [(-long, UNDER+.3), (-long, 2.1), (-long+.7, 1.3), (long-.7, 1.3), (long, 2.1), (long, UNDER+.3)]
            m.prism(PAINT, side, 'x', inner, outer, *FROM_DARK, bevel=.12, skip=(5,), crease=20)
            face = outer+.02
            if m.near:  # A cover over the coils, bolted on, with cooling slots above the light.
                m.box(PAINT, outer, outer+.12, -1.9, 1.9, 1.75, 3.0, *shade(FROM_DARK, 1.9), bevel=.05, omit='l')
                m.quad(SLOTS, [(face, -2.2, 3.25), (face, 2.2, 3.25), (face, 2.2, 4.2), (face, -2.2, 4.2)], (.55, .56, .58), repeat=1.9)
                for y in (-1.65, 1.65):
                    for z in (1.95, 2.8):
                        m.rod(PAINT, (outer+.1, y, z), (outer+.17, y, z), .1, 6, *GALVANISED, caps='b')
                for y in (-2.45, 2.45):  # The dampers up to the body.
                    m.rod(SATIN, (outer-.25, y, 3.2), (outer-.25, y, UNDER+.3), .13, 6, (.9, .9, .9), caps='')
                face = outer+.13
            m.quad(lamp(light), [(face, -1.35, 2.15), (face, 1.35, 2.15), (face, 1.35, 2.6), (face, -1.35, 2.6)], *glow)
        m.box(PAINT, -2.5, 2.5, -1.6, 1.6, UNDER-.1, UNDER+.4, *FROM_DARK, omit='t')


def belly(m, y0, y1, cases=((-7.6, -4.2), (-3.4, 1.0), (1.8, 4.6), (5.4, 7.8))):
    """The floor pan and the equipment that hangs beside the beam between the shoes."""
    m.box(PAINT, -3.9, 3.9, y0, y1, UNDER, FLOOR, *shade(FROM_DARK, 1.2), omit='t')
    if m.middle:
        with m.mirrored():
            for k, (a, b) in enumerate(cases):
                low = (3.1, 2.85, 3.3, 3.0)[k % 4]
                m.box(PAINT, 2.45, 3.8, a, b, low, UNDER, *shade(FROM_DARK, 1.5), bevel=.09, omit='t')
                if m.near:
                    m.quad(LOUVRE if k % 2 else GRILLE, [(3.82, a+.25, low+.18), (3.82, b-.25, low+.18), (3.82, b-.25, UNDER-.12), (3.82, a+.25, UNDER-.12)], (.62, .63, .65), repeat=.7 if k % 2 else 1.6)


# -- City -------------------------------------------------------------------------------------------

def city_section(top=13.9):
    return dict(half=4.62, sill=4.6, eaves=10.9, top=top, crown=1.5, tuck=.45)


WAIST = (6.25, 6.7, 7.05, 10.35)  # The stripe's edges, the windows' sill and head.


def city_bands(look, trim, windows):
    a, b, c, d = WAIST
    return (0, a, trim, ()), (a, b, STRIPE, ()), (b, c, look, ()), (c, d, look, windows), (d, 10.9, look, ())


def city_door(m, y, trim):
    """A pair of sliding doors in the trim colour, a lamp over them."""
    if m.level == 2:
        return
    x, z0, z1 = 4.62, 5.35, 10.6
    with m.mirrored():
        if m.near:
            m.box(PAINT, x-.02, x+.04, y-1.62, y+1.62, z0-.1, z1+.12, *RUBBER, omit='l')
        for a, b in ((y-1.5, y-.03), (y+.03, y+1.5)):
            m.box(PAINT, x, x+.1, a, b, z0, z1, *trim, bevel=.035, omit='l')
            m.quad(LIT, [(x+.11, a+.28, 7.2), (x+.11, b-.28, 7.2), (x+.11, b-.28, z1-.4), (x+.11, a+.28, z1-.4)], SMOKED)
        if m.near:
            m.box(TREADPLATE, x-.5, x+.12, y-1.5, y+1.5, z0-.28, z0-.12, PLATE, omit='l')
            m.box(lamp(AMBER_LAMP), x, x+.1, y-.35, y+.35, z1+.2, z1+.36, *AMBER, omit='l')


def city_end(m, y, s):
    """A car's end round the gangway: a dark rubber frame and the door within it."""
    ring = rounded(-3.3, 3.3, UNDER+.7, 12.2, .8, m.pick(3, 1)) if m.middle else [(3.3, 12.2), (-3.3, 12.2), (-3.3, 5.1), (3.3, 5.1)]
    m.prism(PAINT, ring, 'y', y-s*.5, y, *RUBBER, caps='b', bevel=.08)
    out = m.pick(.02, .06)
    for x in (-1.1, 1.1):
        m.quad(LIT, [(x-.8, y+s*out, 7.6), (x+.8, y+s*out, 7.6), (x+.8, y+s*out, 10.7), (x-.8, y+s*out, 10.7)][::-s], SMOKED)
    if m.near:
        inner = rounded(-2.3, 2.3, 5.3, 11.4, .5, 2)
        m.add(PAINT, [(x, y+s*.012, z) for x, z in inner], [tuple(range(len(inner)))[::-s]], (.27, .28, .30))
        m.quad(PAINT, [(-.03, y+s*.02, 5.4), (.03, y+s*.02, 5.4), (.03, y+s*.02, 11.3), (-.03, y+s*.02, 11.3)][::-s], *RUBBER)


def cooler(m, y, long=5.4, wide=3.4, top=14.49, base=13.6):
    """A roof air conditioner: a fairing, its condenser grille with two fans, louvred flanks."""
    h, l = wide/2, long/2
    rings = [[(x*h, y+t*l, base) for x, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x*(h-.12), y+t*(l-.12), top-.18) for x, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
             [(x*(h-.4), y+t*(l-.4), top) for x, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
    m.loft(PAINT, rings if m.near else [rings[0], rings[2]], (.56, .58, .59), 0, caps='b', crease=20)
    if m.middle:
        m.quad(GRILLE, [(-h+.6, y-l+.6, top+.02), (h-.6, y-l+.6, top+.02), (h-.6, y+l-.6, top+.02), (-h+.6, y+l-.6, top+.02)], GRATING, repeat=1.8)
    if m.near:
        for d in (-1, 1):
            r = min(h, l/2)*.62
            m.turned(PAINT, (0, y+d*l*.4, top), 'z', [(r+.12, 0), (r+.12, .12), (r, .12), (r-.1, .03)], 18, (.40, .41, .42))
            for a in (0, 60, 120):
                c, s = r*math.cos(math.radians(a)), r*math.sin(math.radians(a))
                m.pipe(PAINT, [(-c, y+d*l*.4-s, top+.1), (c, y+d*l*.4+s, top+.1)], .035, 3, *FROM_DARK)


def city_car(m, windows, doors, y1=15.04):
    look, trim = (paint(CREAM), 1), (paint(TEAL), 2)
    m.grime = (1.3, 8.5, (.76, .72, .66))
    end = y1-.3
    body(m, -end, end, look, ends=(.5, .5), roof=shade(look, .98), bands=city_bands(look, trim, windows), **city_section())
    for s in (-1, 1):
        city_end(m, s*y1, s)
    gutter(m, 4.62, -end+1, end-1, 10.95, shade(look, .82))
    for y in doors:
        city_door(m, y, trim)
    belly(m, -14.0, 14.0)
    shoes(m, CYAN_LIGHT, CYAN)
    return look, trim


def panes(m, *spans):
    if m.level == 2:
        spans = [(spans[0][0], spans[-1][1])]
    return [(a, b, .04, .96, LIT, SMOKED) for a, b in spans]


def wagon(m):
    """The city maglev's passenger car."""
    look, trim = city_car(m, panes(m, (-14.0, -10.6), (-6.7, -3.5), (-3.3, -.1), (.1, 3.3), (3.5, 6.7), (10.6, 14.0)), (-8.7, 8.7))
    for y in (-7.6, 7.6):
        cooler(m, y)
    if m.near:
        m.box(PAINT, -.75, .75, -.8, .8, 13.7, 14.15, *shade(look, .85), bevel=.12)


def service_car(m):
    """The city maglev's equipment car: radiators in its sides under a long heat exchanger on the roof."""
    look, trim = city_car(m, panes(m, (10.9, 14.0)), (8.6,))
    grey = ((.50, .52, .53), 0)
    if m.middle:
        with m.mirrored():
            for a, b in ((-13.6, -8.2), (-6.2, -.8), (1.0, 5.4)):
                x = 4.62
                m.box(PAINT, x-.02, x+.12, a, b, 7.0, 10.5, *shade(look, .92), bevel=.05, omit='l')
                m.quad(LOUVRE, [(x+.13, a+.35, 7.3), (x+.13, b-.35, 7.3), (x+.13, b-.35, 10.2), (x+.13, a+.35, 10.2)], (.52, .53, .54), repeat=.85)
    ring = [(-2.75, 12.9), (-2.75, 14.2), (-2.3, 14.8), (2.3, 14.8), (2.75, 14.2), (2.75, 12.9)]
    m.prism(PAINT, ring, 'y', -13.0, 3.9, *grey, skip=(5,), bevel=.14, crease=20)
    if m.middle:
        for k in range(5):
            y = -11.2+3.35*k
            m.quad(GRILLE, [(-2.0, y-1.2, 14.82), (2.0, y-1.2, 14.82), (2.0, y+1.2, 14.82), (-2.0, y+1.2, 14.82)], GRATING, repeat=1.9)
            if m.near:
                for t in (-1.35, 1.35):
                    m.box(PAINT, -2.15, 2.15, y+t-.08, y+t+.08, 14.8, 14.99, *shade(grey, .8), omit='bk' if t > 0 else 'bf')
                with m.mirrored():
                    m.quad(LOUVRE, [(2.77, y-1.3, 13.2), (2.77, y+1.3, 13.2), (2.77, y+1.3, 14.1), (2.77, y-1.3, 14.1)], (.60, .61, .62), repeat=.7)
    cooler(m, 9.4, 3.6, 2.6, 14.6)


def cab(m):
    """The city maglev's driving car: the windscreen wraps round a raked nose, the destination over it."""
    look, trim = (paint(CREAM), 1), (paint(TEAL), 2)
    m.grime = (1.3, 8.5, (.76, .72, .66))
    y0, nose, tip = -14.74, 9.6, 15.75
    section = city_section()
    windows = panes(m, (-14.0, -10.6), (-6.7, -3.5), (-3.3, -.1), (.1, 3.3), (3.5, 6.7))
    shoulder = m.pick(6, 3, 1)
    ring = hull(shoulder=shoulder, **section)
    small = hull(shoulder=shoulder, shrink=.5, **section)
    count = len(ring)
    a, b, c, d = WAIST
    low = ring[1][1]

    def at(points, y): return [(x, y, z) for x, z in points]
    m.loft(PAINT, [at(small, y0), at(ring, y0+.55)], *look, caps='a', skip=(count-1,), crease=50)
    m.loft(PAINT, [at(ring, y0+.55), at(ring, nose)], *look, caps='', skip=(count-1, 1, count-3), crease=50)
    with m.mirrored():
        for z0, z1, tint, openings in city_bands(look, trim, windows):
            m.wall(PAINT, (4.62, max(z0, low)), (4.62, z1), y0+.55, nose, openings, *tint)
    # The nose: the sides draw in on a quarter ellipse, the roof comes down over the windscreen.
    side = [(4.62, z) for z in (low, a, b, c, d, 10.9)]
    full = [ring[0]]+side+ring[3:count-3]+[(-x, z) for x, z in side[::-1]]+[ring[-1]]
    n, steps = len(full), m.pick(12, 5, 3)
    rings = []
    for k in range(steps+1):
        t = math.sin(math.pi/2*k/steps)
        wide = 1-.34*(1-math.sqrt(max(0, 1-(t*.985)**2)))
        rows = []
        for x, z in full:
            rise = max(0.0, (z-7.05)/(13.9-7.05))
            back = (tip-nose)*t*(1-.34*rise**1.6*t)  # Raked: the higher, the further back.
            rows.append((x*wide, nose+back, z-(z-8.0)*.10*t*t*(z > 8.0)))
        rings.append(rows)
    screen = ((.055, .06, .07), 0)
    looks = [None]*n
    for k in (0, 1, n-3, n-2):
        looks[k] = trim
    looks[2] = looks[n-4] = STRIPE
    first = max(1, round(steps*.42))  # From here on the glass wraps round.
    m.loft(PAINT, rings, *look, caps='', skip=(n-1,), colours=lambda r, k: (*screen, GLASS) if r >= first and k in (4, n-6) else looks[k], crease=60)
    # The front: the skirt below, the windscreen above it, the sign in its head.
    front = rings[-1]

    def across(i, j, tint, material=PAINT, lift=0.0):
        p, q = front[i], front[j]
        m.quad(material, [(p[0], p[1]+lift, p[2]), (q[0], q[1]+lift, q[2]), (-q[0], q[1]+lift, q[2]), (-p[0], p[1]+lift, p[2])], *tint)
    across(0, 1, trim)
    across(1, 2, trim)
    across(2, 3, STRIPE)
    across(3, 4, look)
    for k in range(4, n//2-1):
        across(k, k+1, screen, GLASS)
    if m.middle:
        z, y = (d+10.9)/2-.35, front[5][1]
        wide = front[5][0]
        m.quad(lamp(AMBER_LAMP), [(-1.7, y+.05, z), (1.7, y+.05, z), (1.7, y-.12, z+.62), (-1.7, y-.12, z+.62)][::-1], *AMBER)
        for s in (-1, 1):
            p = sorted((s*1.5, s*2.7))
            m.quad(lamp((1, .92, .78)), [(p[0], tip+.02, a-.95), (p[1], tip+.02, a-.95), (p[1], tip+.02, a-.4), (p[0], tip+.02, a-.4)][::-1], *LENS)
            if m.near:
                m.quad(lamp(RED_LAMP), [(s*.7-.45, tip+.02, a-.8), (s*.7+.45, tip+.02, a-.8), (s*.7+.45, tip+.02, a-.6), (s*.7-.45, tip+.02, a-.6)][::-1], *RED_LENS)
                m.pipe(PAINT, [(s*.35, front[4][1]+.03, c+.1), (s*1.5, front[5][1]+.05, c+1.9)], .04, 4, *RUBBER)  # Wipers.
    city_end(m, -15.04, -1)
    city_door(m, -8.7, trim)
    gutter(m, 4.62, y0+1, nose-.3, 10.95, shade(look, .82))
    belly(m, -14.0, 13.4)
    shoes(m, CYAN_LIGHT, CYAN)
    cooler(m, -7.6)
    m.pipe(PAINT, [(0, 1.2, 14.1), (0, .75, 15.0)], m.pick(.05, .1), m.pick(4, 3), *FROM_DARK)  # The aerial.
    if m.near:
        m.turned(PAINT, (0, 1.2, 13.8), 'z', [(.45, 0), (.45, .2), (.2, .35), (0, .4)], 12, *FROM_DARK)
        m.box(PAINT, -.75, .75, 4.6, 6.2, 13.7, 14.1, *shade(look, .85), bevel=.12)


def city_freight(m):
    """The city maglev's freight car: two insulated boxes on a low flat."""
    look, trim = (paint(CREAM), 1), (paint(TEAL), 2)
    m.grime = (1.3, 8.0, (.76, .72, .66))
    edge = [(-4.51, 4.6), (-4.51, 6.6), (4.51, 6.6), (4.51, 4.6)]
    m.prism(PAINT, edge, 'y', -15, 15, *trim, skip=(3,), bevel=.12)
    if m.middle:
        with m.mirrored():
            m.quad(PAINT, [(4.53, -14.85, 5.75), (4.53, 14.85, 5.75), (4.53, 14.85, 6.15), (4.53, -14.85, 6.15)], *STRIPE)
    for y in (-7.3, 7.3):
        half, long, z0, z1 = 4.2, 6.75, 6.6, 12.85
        case = [(-half, z0), (half, z0), (half, z1-.75), (half-.75, z1), (-half+.75, z1), (-half, z1-.75)]
        m.prism(PAINT, case, 'y', y-long, y+long, *look, skip=(0,), bevel=.22, crease=20)
        if m.near:
            with m.mirrored():
                for d in (-long+.35, 0, long-.35):  # Aluminium rails round the panels.
                    m.box(PAINT, half-.02, half+.07, y+d-.1, y+d+.1, z0+.1, z1-.8, *GALVANISED, omit='lbt')
                for z in (z0+.12, z1-.92):
                    m.box(PAINT, half-.02, half+.07, y-long+.3, y+long-.3, z-.1, z+.1, *GALVANISED, omit='lkf')
                m.box(PAINT, half, half+.12, y-5.4, y-1.5, z0+.4, z1-1.2, *shade(look, .93), bevel=.05, omit='l')  # The loading door.
                m.pipe(PAINT, [(half+.12, y-1.9, 8.2), (half+.28, y-1.9, 8.3), (half+.28, y-1.9, 9.6), (half+.12, y-1.9, 9.7)], .05, 4, *GALVANISED)
                for z in (7.6, 9.4, 11.0):
                    m.box(PAINT, half+.1, half+.2, y-5.6, y-5.0, z-.12, z+.12, *GALVANISED, omit='l')
            for x in (-2.0, 2.0):
                m.box(PAINT, x-.1, x+.1, y-long+.4, y+long-.4, z1, z1+.06, *shade(look, .85))
        if m.middle:
            with m.mirrored():
                m.quad(PAINT, [(half+.02, y+1.6, 8.7), (half+.02, y+4.8, 8.7), (half+.02, y+4.8, 10.6), (half+.02, y+1.6, 10.6)], *trim)
            s = 1 if y > 0 else -1
            unit = y+s*long
            m.box(PAINT, -2.3, 2.3, *sorted((unit-s*.02, unit+s*.42)), 8.6, 11.9, *GALVANISED, bevel=.1, omit='k' if s > 0 else 'f')  # The refrigerator.
            m.quad(LOUVRE, [(-1.9, unit+s*.44, 9.0), (1.9, unit+s*.44, 9.0), (1.9, unit+s*.44, 11.4), (-1.9, unit+s*.44, 11.4)][::-s], (.5, .51, .53), repeat=.8)
    belly(m, -14.0, 14.0)
    shoes(m, CYAN_LIGHT, CYAN)


def coupler(m):
    """The gangway between two city cars, centred on their gap, and the bars that link their shoes."""
    half, z0, z1, y1 = 3.6, 5.0, 12.3, 2.3
    ring = rounded(-half, half, z0, z1, .9, m.pick(4, 1))
    folds = m.pick(6, 6, 1)
    for skin, out in ((ring, True), ([(x*.86, z0+.55+(z-z0)*.85) for x, z in ring], False)):
        rings = []
        for k in range(2*folds+1):
            deep = (.22 if k % 2 else 0) if m.middle else 0
            rings.append([(x*(1-deep/half), -y1+2*y1*k/(2*folds), z+(deep if z < 8 else -deep)) for x, z in skin])
        start = len(m.groups)
        m.loft(PAINT, rings, *shade(RUBBER, m.pick(1.35, 1.35, .9) if out else 1.0), caps='', crease=20)
        if not out:  # The passage's walls look inward.
            for group in m.groups[start:]:
                group[1] = [[p, tuple(-c for c in nn), col, uv, s] for p, nn, col, uv, s in group[1]]
                group[2] = [t[::-1] for t in group[2]]
    n = len(ring)
    for s in (-1, 1):
        points = [(x, s*y1, z) for x, z in ring]+[(x*.86, s*y1, z0+.55+(z-z0)*.85) for x, z in ring]
        m.add(PAINT, points, [(k, (k+1) % n, n+(k+1) % n, n+k)[::-s] for k in range(n)], *GALVANISED)
    with m.mirrored():
        m.box(PAINT, 2.55, 3.25, -y1, y1, 2.3, 3.1, *FROM_DARK, bevel=.1, omit='')
        if m.near:
            for y in (-1.7, 1.7):
                m.rod(PAINT, (3.2, y, 2.7), (3.4, y, 2.7), .22, 8, *GALVANISED, caps='b')
    if m.near:
        m.box(TREADPLATE, -2.6, 2.6, -y1+.05, y1-.05, 5.75, 5.86, PLATE, omit='')


# -- Colony -----------------------------------------------------------------------------------------

def drawbar(m, y):
    """A colony car's own coupling at its end `y`."""
    s = 1 if y > 0 else -1
    m.box(PAINT, -.38, .38, *sorted((y-s*3.4, y-s*.6)), 4.62, 5.28, *shade(FROM_DARK, 1.2), omit='b' if not m.near else '')
    m.box(PAINT, -.78, .78, *sorted((y-s*.8, y)), 4.5, 5.4, *shade(FROM_DARK, 1.6), bevel=.12, omit='')
    if m.near:
        for x in (-1.2, 1.2):
            m.pipe(PAINT, [(x, y-s*2.4, 5.0), (x, y-s*1.4, 4.6), (x*.7, y-s*.7, 4.8)], .08, 5, *RUBBER)


def mark(m, x, y, z, look, size=1.0):
    """Vector's tick on both sides of a car."""
    if m.middle:
        with m.mirrored():
            m.quad(PAINT, [(x, y-1.1*size, z+.55*size), (x, y-.15*size, z-1.0*size), (x, y+.1*size, z-.25*size), (x, y-.62*size, z+.55*size)], *look)
            m.quad(PAINT, [(x, y-.15*size, z-1.0*size), (x, y+1.35*size, z+1.25*size), (x, y+.95*size, z+1.25*size), (x, y+.1*size, z-.25*size)], *look)


def colony_ends(m, half, y1, z):
    """The amber corner lamps and reflectors of a colony car."""
    for s in (-1, 1):
        for x in (-half+.85, half-.85):
            if m.near:
                m.box(PAINT, x-.6, x+.6, *sorted((s*y1, s*(y1+.1))), z-.34, z+.34, *FROM_DARK, bevel=.03, omit='k' if s > 0 else 'f')
            m.quad(lamp(AMBER_LAMP), [(x-.48, s*(y1+.12), z-.22), (x+.48, s*(y1+.12), z-.22), (x+.48, s*(y1+.12), z+.22), (x-.48, s*(y1+.12), z+.22)][::-s], *AMBER)


def colony_shell(half=4.5, low=4.55, high=12.0, chamfer=1.25):
    return [(-half+.3, low), (-half, low+.5), (-half, high-chamfer), (-half+chamfer, high), (half-chamfer, high), (half, high-chamfer), (half, low+.5), (half-.3, low)]


def colony_flat(m, look):
    """Vector's flatbed: a tray with chamfered rails, a treadplate deck, tie-down rings."""
    half, y1, top = 4.5, 15.25, 6.1
    m.prism(WORN, [(-half+.3, 4.5), (-half, 4.9), (-half, top), (half, top), (half, 4.9), (half-.3, 4.5)], 'y', -y1, y1, *look, skip=(5,), bevel=.12, crease=20)
    if m.near:
        m.quad(TREADPLATE, [(-half+.35, -y1+.35, top+.015), (half-.35, -y1+.35, top+.015), (half-.35, y1-.35, top+.015), (-half+.35, y1-.35, top+.015)], PLATE)
        with m.mirrored():
            for k in range(8):
                y = -13.3+3.8*k
                m.box(PAINT, half, half+.12, y-.45, y+.45, 5.0, 5.75, *shade(FROM_DARK, 1.6), bevel=.04, omit='l')
                m.pipe(PAINT, [(half-.2, y+1.6-.22, top), (half-.2, y+1.6-.22, top+.3), (half-.2, y+1.6+.22, top+.3), (half-.2, y+1.6+.22, top)], .05, 4, *GALVANISED)
    colony_ends(m, half, y1, 5.3)
    colony_running(m)


def colony_running(m):
    belly(m, -14.2, 14.2)
    shoes(m, AMBER_LAMP, AMBER)
    for y in (-17.0, 17.0):
        drawbar(m, y)


def colony_cargo(m):
    """Vector's cargo car: an armoured box with a cream loading door each side and two roof hatches."""
    look, trim = (paint(NAVY), 1), (paint(CREAM), 2)
    m.grime = SOILED
    half, y1 = 4.5, 15.25
    m.prism(PAINT, colony_shell(half, high=11.7), 'y', -y1, y1, *look, skip=(7,), bevel=.35, crease=20)
    with m.mirrored():
        x = half
        m.box(WORN, x, x+.12, -3.9, 3.9, 5.3, 10.5, *trim, bevel=.05, omit='l')
        if m.near:
            for y in (-4.1, 4.1, 0):
                m.box(WORN, x, x+(.2 if y else .15), y-.1, y+.1, 5.2, 10.65, *(shade(look, .85) if y else shade(trim, .8)), omit='l')
            m.box(WORN, x, x+.2, -4.2, 4.2, 10.5, 10.7, *shade(look, .85), omit='l')
            for y in (-2.0, 2.0):
                for d in (-.9, .9):
                    m.rod(PAINT, (x+.2, y+d, 5.4), (x+.2, y+d, 10.4), .07, 5, *GALVANISED)
            for k in (-1, 1):  # Pressed armour panels beside the door.
                for a, b in ((4.8, 9.3), (9.8, 14.4)):
                    y = sorted((k*a, k*b))
                    m.box(WORN, x, x+.11, *y, 6.0, 10.3, *shade(look, 1.06), bevel=.07, omit='l')
                    m.quad(SLOTS, [(x+.12, y[0]+.5, 8.6), (x+.12, y[1]-.5, 8.6), (x+.12, y[1]-.5, 9.9), (x+.12, y[0]+.5, 9.9)], *shade(look, .8), repeat=2.4)
        elif m.middle:
            for k in (-1, 1):
                y = sorted((k*4.8, k*14.4))
                m.quad(WORN, [(x+.02, y[0], 6.0), (x+.02, y[1], 6.0), (x+.02, y[1], 10.3), (x+.02, y[0], 10.3)], *shade(look, 1.06))
    mark(m, half+.17, -.1, 7.8, look, 1.15)
    for y in (-8.2, 8.2):
        m.box(PAINT, -2.75, 2.75, y-4.2, y+4.2, 11.6, 11.9, *trim, bevel=.1)
        if m.near:
            for d in (-2.1, 0, 2.1):
                m.box(PAINT, -2.55, 2.55, y+d-.09, y+d+.09, 11.88, 11.96, *shade(trim, .84))
            for x in (-2.3, 2.3):
                for d in (-3.0, 3.0):
                    m.box(PAINT, x-.2, x+.2, y+d-.35, y+d+.35, 11.88, 12.03, *GALVANISED)
    vent_box(m, -1.45, 1.45, -1.9, 1.9, 11.6, 12.2, shade(look, .8))
    if m.near:
        ladder(m, half, 14.45, 15.05, 4.9, 10.8)
        ladder(m, -half, -15.05, -14.45, 4.9, 10.8)
    colony_ends(m, half, y1, 5.6)
    colony_running(m)


def colony_tanker(m):
    """Vector's tanker: a cream pressure tank in an open cage between two armoured bulkheads."""
    look, trim = (paint(NAVY), 1), (paint(CREAM), 2)
    m.grime = SOILED
    y1, half = 15.25, 4.5
    m.prism(PAINT, [(-half+.3, 4.5), (-half, 4.9), (-half, 6.0), (half, 6.0), (half, 4.9), (half-.3, 4.5)], 'y', -y1, y1, *look, skip=(5,), bevel=.12, crease=20)
    for s in (-1, 1):
        m.prism(PAINT, colony_shell(half-.05, 5.9, 12.55), 'y', *sorted((s*y1, s*12.7)), *look, skip=(7,), bevel=.2, crease=20)
        if m.near:
            m.box(PAINT, -2.2, 2.2, *sorted((s*y1, s*(y1+.12))), 7.0, 11.0, *shade(look, 1.1), bevel=.06, omit='k' if s > 0 else 'f')
            m.quad(SLOTS, [(-1.7, s*(y1+.13), 7.6), (1.7, s*(y1+.13), 7.6), (1.7, s*(y1+.13), 10.4), (-1.7, s*(y1+.13), 10.4)][::-s], *shade(look, .75), repeat=2.6)
    radius, centre = 3.15, 9.2
    sides = m.pick(26, 12, 8)
    if m.near:
        m.turned(PAINT, (0, 0, centre), 'y', [(radius-.35, -12.75), (radius, -12.0), (radius, 12.0), (radius-.35, 12.75)], sides, *trim, crease=50, start=90)
        for y in (-8.0, -3.9, 0, 3.9, 8.0):
            m.turned(PAINT, (0, 0, centre), 'y', [(radius, y-.13), (radius+.06, y-.13), (radius+.06, y+.13), (radius, y+.13)], sides, *shade(trim, .8), start=90)
    else:
        m.turned(PAINT, (0, 0, centre), 'y', [(radius, -12.75), (radius, 12.75)], sides, *trim, crease=50, start=90)
    if m.middle:
        for y in (-7.0, 0, 7.0):  # Hoops of the cage, the rails that join them.
            path = [(4.2, y, 6.0), (4.2, y, 10.9), (2.9, y, 12.55), (-2.9, y, 12.55), (-4.2, y, 10.9), (-4.2, y, 6.0)]
            m.pipe(PAINT, path, m.pick(.2, .24), 4, *look)
        with m.mirrored():
            m.pipe(PAINT, [(4.2, -12.75, 10.9), (4.2, 12.75, 10.9)], m.pick(.17, .22), 4, *look)
            if m.near:
                for y in (-9.9, -3.5, 3.5, 9.9):  # Saddles under the tank.
                    m.prism(PAINT, [(1.2, 6.0), (3.7, 6.0), (3.1, 7.9), (2.2, 6.8)], 'y', y-.25, y+.25, *FRAME)
                    m.rod(PAINT, (4.2, y+math.copysign(2.9, y), 6.1), (4.2, y+math.copysign(.2, y), 10.8), .07, 4, *FRAME)
            r = .85
            m.quad(PAINT, [(radius+.07, 3.5-r, centre), (radius+.04, 3.5, centre-r), (radius+.07, 3.5+r, centre), (radius+.04, 3.5, centre+r)], (.82, .40, .10))
    else:
        m.box(PAINT, -4.2, 4.2, -12.75, 12.75, 10.7, 11.1, *look, omit='tb')
    tank_walk(m, centre+radius)
    colony_ends(m, half, y1, 5.3)
    colony_running(m)


def tank_walk(m, top):
    """The grating along the tank's back, its two domes."""
    if m.middle:
        m.box(PAINT, -.95, .95, -11.0, 11.0, top-.15, top+.14, *FRAME, omit='b')
        m.quad(GRILLE, [(-.9, -10.9, top+.16), (.9, -10.9, top+.16), (.9, 10.9, top+.16), (-.9, 10.9, top+.16)], GRATING, repeat=2.4)
    for y in (-3.4, 3.4):
        m.turned(PAINT, (0, y, top), 'z', [(.8, .1), (.8, .5), (.65, .64), (0, .7)] if m.near else [(.8, .1), (.8, .55), (0, .7)], m.pick(14, 6, 4), *GALVANISED)
        if m.near:
            for k in range(6):
                c, s = .72*math.cos(TAU*k/6), .72*math.sin(TAU*k/6)
                m.rod(PAINT, (c, y+s, top+.35), (c, y+s, top+.66), .08, 5, *FROM_DARK, caps='b')


def colony_containers(m):
    """Vector's container car with two of the port's containers."""
    m.grime = SOILED
    colony_flat(m, (tuple(c*.9 for c in (.115, .125, .15)), 0))
    for y, tint, turn in ((-7.05, (paint(NAVY), 1), 0), (7.05, (paint(CREAM), 2), 1)):
        container(m, y, 6.1, tint, turn)


def colony_cab(m):
    """Vector's locomotive: an armoured wedge, a slit windscreen in its slope, a cooling plant on its back."""
    look, trim = (paint(NAVY), 1), (paint(CREAM), 2)
    m.grime = SOILED
    half = 4.5
    # Stations along the wedge: y, half width, roof height, chamfer.
    stations = ((-15.25, 4.2, 12.3, 1.1), (-14.9, 4.5, 12.7, 1.25), (1.6, 4.5, 12.7, 1.25), (5.4, 4.5, 12.9, 1.35), (10.4, 4.35, 9.9, 1.0), (14.7, 3.95, 8.0, .8), (15.25, 3.7, 7.5, .6))
    if not m.near:
        stations = stations[1:-1]
        stations = ((-15.25, *stations[0][1:]), *stations[1:-1], (15.25, *stations[-1][1:]))
    rings = [[(w-.3, y, 4.55), (w, y, 5.1), (w, y, top-c), (w-c, y, top), (-w+c, y, top), (-w, y, top-c), (-w, y, 5.1), (-w+.3, y, 4.55)] for y, w, top, c in stations]
    m.loft(PAINT, rings, *look, skip=(7,), crease=25)
    # The slope of the windscreen runs from (5.4, 12.9) to (10.4, 9.9).
    length = math.hypot(5.0, 3.0)
    ny, nz = 3.0/length, 5.0/length

    def slope(x, t, out): return x, 5.4+5.0*t+ny*out, 12.9-3.0*t+nz*out

    def slab(x0, x1, x2, x3, t0, t1, out, tint, material=PAINT):
        p = [slope(x0, t1, 0), slope(x1, t1, 0), slope(x2, t0, 0), slope(x3, t0, 0)]
        q = [slope(x0, t1, out), slope(x1, t1, out), slope(x2, t0, out), slope(x3, t0, out)]
        m.solid(material, p+q, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], *tint, drop=(0,))
    m.quad(GLASS, [slope(-3.05, .82, .05), slope(3.05, .82, .05), slope(2.95, .18, .05), slope(-2.95, .18, .05)], (.12, .13, .15))
    if m.near:
        slab(-3.35, 3.35, 3.35, -3.35, .82, .92, .22, shade(look, .85))
        slab(-3.2, 3.2, 3.2, -3.2, .06, .18, .3, shade(look, .85))
        for x in (-3.15, -1.05, 1.05, 3.15):
            slab(x-.13, x+.13, x+.13, x-.13, .17, .83, .2, shade(look, .85))
        with m.mirrored():  # The door, side window and steps of the driver's cab.
            m.box(PAINT, half, half+.1, 1.9, 4.3, 5.2, 11.0, *shade(look, 1.12), bevel=.05, omit='l')
            m.quad(GLASS, [(half+.11, 2.3, 8.9), (half+.11, 3.9, 8.9), (half+.11, 3.9, 10.5), (half+.11, 2.3, 10.5)], (.2, .22, .25))
            for y in (1.6, 4.6):
                m.pipe(PAINT, [(half, y, 5.4), (half+.18, y, 5.5), (half+.18, y, 9.4), (half, y, 9.5)], .055, 4, *RAILING)
            m.box(PAINT, 4.4, 4.55, 6.0, 9.6, 5.5, 8.2, *shade(look, 1.1), bevel=.06, omit='l')
    # The cream panel on each flank: radiator slats and the mark.
    with m.mirrored():
        m.box(PAINT, half, half+.1, -13.6, .6, 6.6, 10.6, *trim, bevel=.04, omit='l')
        if m.middle:
            m.quad(LOUVRE, [(half+.12, -13.0, 7.1), (half+.12, -6.9, 7.1), (half+.12, -6.9, 10.1), (half+.12, -13.0, 10.1)], (.34, .35, .38), repeat=.9)
            if m.near:
                for y in (-13.05, -10.95, -8.95, -6.85):
                    m.box(PAINT, half+.1, half+.18, y-.08, y+.08, 7.0, 10.2, *shade(trim, .85), omit='l')
                m.box(PAINT, half, half+.06, -14.6, -14.0, 5.4, 11.2, *shade(look, .85), omit='l')
    mark(m, half+.13, -3.2, 8.35, look, 1.3)
    # The cooling plant.
    vent_box(m, -2.9, 2.9, -13.6, -6.0, 12.6, 14.3, trim)
    if m.near:
        for y in (-11.7, -7.9):
            m.turned(PAINT, (0, y, 14.3), 'z', [(1.55, 0), (1.55, .22), (1.42, .22), (1.3, .05)], 20, *shade(trim, .8))
            for a in (0, 45, 90, 135):
                c, s = 1.45*math.cos(math.radians(a)), 1.45*math.sin(math.radians(a))
                m.pipe(PAINT, [(-c, y-s, 14.48), (c, y+s, 14.48)], .045, 3, *FROM_DARK)
    if m.middle:
        for k in range(m.pick(6, 3)):  # Heat-sink ribs behind the cab.
            y = -4.8+k*m.pick(1.0, 2.0)
            m.box(PAINT, -2.7, 2.7, y-m.pick(.28, .5), y+m.pick(.28, .5), 12.6, 13.45, *FROM_DARK, bevel=.08)
    m.box(lamp(AMBER_LAMP), -2.2, 2.2, 2.6, 3.1, 12.6, 13.1, *AMBER)
    if m.near:
        m.box(PAINT, -2.4, 2.4, 2.4, 3.3, 12.6, 12.82, *FROM_DARK)
        for x in (-2.4, 2.4):
            m.rod(PAINT, (x, -14.4, 12.6), (x, -14.6, 15.6), .06, 4, *FROM_DARK)
            m.rod(PAINT, (x, -14.4, 12.5), (x, -14.4, 13.0), .2, 8, *FROM_DARK, caps='b')
    else:
        m.box(PAINT, -2.46, -2.34, -14.56, -14.44, 12.6, 15.6, *FROM_DARK)
    for x in (-2.75, 2.75):
        if m.near:
            m.box(PAINT, x-.8, x+.8, 15.0, 15.33, 5.9, 6.8, *FROM_DARK, bevel=.05, omit='k')
        lamps(m, ((x, 6.35),), 15.2, 1, .3, LENS)
        m.quad(lamp(AMBER_LAMP), [(x-.7, 15.27, 5.35), (x+.7, 15.27, 5.35), (x+.7, 15.27, 5.65), (x-.7, 15.27, 5.65)][::-1], *AMBER)
        m.quad(lamp(AMBER_LAMP), [(x-.5, -15.27, 5.4), (x+.5, -15.27, 5.4), (x+.5, -15.27, 5.85), (x-.5, -15.27, 5.85)], *AMBER)
    belly(m, -14.2, 14.2)
    shoes(m, AMBER_LAMP, AMBER)
    drawbar(m, -17.0)


def colony_heavy(m):
    """Vector's heavy transport: a four-legged construction walker folded down on the flatbed and strapped to it."""
    look, trim = (paint(NAVY), 1), (paint(CREAM), 2)
    m.grime = SOILED
    colony_flat(m, look)
    deck, yellow, dark = 6.1, (paint('#c9921d'), 0), FROM_DARK
    # The hull: a chamfered body along the car, its cab at the front.
    side = [(-6.6, deck+1.0), (-7.0, deck+2.0), (-6.3, deck+4.6), (-3.0, deck+5.6), (3.4, deck+5.6), (6.6, deck+4.0), (7.2, deck+2.4), (6.6, deck+1.0)]
    m.prism(WORN, side, 'x', -2.6, 2.6, *yellow, bevel=.4, crease=20)
    if m.middle:
        m.box(PAINT, -1.9, 1.9, -5.6, 5.6, deck, deck+1.05, *shade(dark, 1.3), bevel=.1, omit='bt')
        with m.mirrored():
            m.quad(SLOTS, [(2.62, -4.9, deck+2.2), (2.62, -1.2, deck+2.2), (2.62, -1.2, deck+4.2), (2.62, -4.9, deck+4.2)], *shade(yellow, .8), repeat=2.4)
            m.quad(GLASS, [(2.62, 3.4, deck+2.9), (2.62, 6.2, deck+2.9), (2.62, 6.0, deck+3.95), (2.62, 3.4, deck+4.6)], (.2, .22, .25))
        low, high = (7.2, deck+2.4), (6.6, deck+4.0)
        m.quad(GLASS, [(-2.0, low[0]-.05, low[1]+.35), (2.0, low[0]-.05, low[1]+.35), (2.0, high[0]+.06, high[1]-.05), (-2.0, high[0]+.06, high[1]-.05)][::-1], (.2, .22, .25))
        # Boom on a turntable, folded back over the hull.
        m.turned(PAINT, (0, -2.6, deck+5.5), 'z', [(1.5, 0), (1.5, .5), (1.1, .75), (0, .75)], m.pick(18, 8), *shade(dark, 1.3))
    boom = [(-3.2, deck+6.1), (-2.2, deck+6.0), (4.6, deck+8.4), (4.3, deck+9.2), (3.4, deck+9.1), (-3.2, deck+7.0)]
    m.prism(WORN, boom, 'x', -.55, .55, *yellow, bevel=.08, crease=25)
    if m.middle:
        m.rod(PAINT, (-.95, 4.2, deck+8.8), (.95, 4.2, deck+8.8), .5, m.pick(12, 6), *shade(dark, 1.4), bevel=.08)
        m.prism(WORN, [(4.0, deck+8.6), (4.8, deck+8.7), (8.3, deck+5.6), (7.9, deck+5.0)], 'x', -.42, .42, *shade(yellow, .9), bevel=.07, crease=25)
        for x in (-.95, .95):
            m.rod(SATIN, (x, -1.4, deck+6.2), (x, 1.4, deck+7.7), m.pick(.13, .18), m.pick(7, 4), (.95, .95, .95))
        if m.near:  # A two-tined grab on the stick's end.
            for x in (-.35, .35):
                m.prism(PAINT, [(7.7, deck+5.5), (8.3, deck+5.7), (9.2, deck+4.6), (8.7, deck+3.6), (8.6, deck+4.5), (8.0, deck+4.9)], 'x', x-.14, x+.14, *shade(dark, 1.6))
    # The legs: folded, the knee high beside the hull, the foot on the deck.
    for s in (-1, 1):
        with m.mirrored():
            hip, knee, foot = (2.5, s*5.2, deck+2.2), (3.5, s*9.0, deck+4.4), (3.3, s*11.7, deck+.45)
            beam(m, hip, knee, .62, .5, yellow)
            beam(m, knee, foot, .5, .34, shade(yellow, .94))
            if m.middle:
                m.rod(PAINT, (2.7, knee[1], knee[2]), (4.3, knee[1], knee[2]), .72, m.pick(12, 6), *shade(dark, 1.4), bevel=.1)
                m.box(PAINT, 2.4, 4.25, foot[1]-.95, foot[1]+.95, deck, deck+.5, *shade(dark, 1.3), bevel=.12)
                m.rod(SATIN, (2.95, s*6.2, deck+1.7), (3.5, s*9.9, deck+2.9), m.pick(.12, .16), m.pick(6, 4), (.95, .95, .95))
    # Straps over the hull and the feet.
    if m.middle:
        for y in (-5.2, 2.7):
            path = [(4.2, deck+.1), (2.66, deck+2.0), (2.66, deck+5.25), (2.2, deck+5.68), (-2.2, deck+5.68), (-2.66, deck+5.25), (-2.66, deck+2.0), (-4.2, deck+.1)]
            points = [(x, y+d, z) for d in (-.22, .22) for x, z in path]
            m.add(PAINT, points, [(k+8, k+9, k+1, k) for k in range(7)], *trim, both=m.near)


def beam(m, p, q, a, b, look):
    """A tapering square beam from p to q, `a` and `b` half thick at its ends."""
    m.rod(WORN, p, q, a*1.35, 4, *look, end=b*1.35, bevel=.0)


# -- The platform -----------------------------------------------------------------------------------

def platform(m):
    """The city station's raised deck: tiled paving with a warning strip along both edges, stairs with handrails at both
    ends, benches and signs under a canopy of steel ribs and glass on Y columns."""
    trim = (paint(TEAL), 1)
    deck, half, y1 = 5.2, 8.0, 17.0
    pale, grey = ((.86, .84, .80), 0), ((.70, .69, .66), 0)
    # The deck: a plinth set back under an overhanging slab.
    m.box(CONCRETE, -half+.8, half-.8, -y1+.6, y1-.6, 0, 4.4, *shade(grey, .82), omit='bt')
    m.box(CONCRETE, -9.0, 9.0, -y1, y1, 4.35, deck, *pale, bevel=.08, omit='')
    if m.near:
        with m.mirrored():
            for k in range(7):  # Pilasters of the plinth.
                y = -15.6+5.2*k
                m.box(CONCRETE, half-.8, half-.45, y-.4, y+.4, 0, 4.36, *grey, omit='lbt')
    with m.mirrored():
        m.quad(PAINT, [(7.75, -y1+.1, deck+.015), (8.3, -y1+.1, deck+.015), (8.3, y1-.1, deck+.015), (7.75, y1-.1, deck+.015)], (.80, .62, .16))
        m.quad(PAINT, [(9.01, -y1+.1, 4.5), (9.01, y1-.1, 4.5), (9.01, y1-.1, 4.88), (9.01, -y1+.1, 4.88)], *trim)
        if m.middle:
            m.quad(lamp((.16, .72, .86)), [(9.015, -y1+.3, 4.62), (9.015, y1-.3, 4.62), (9.015, y1-.3, 4.75), (9.015, -y1+.3, 4.75)], *CYAN)
    if m.near:  # Paving joints.
        for k in range(1, 9):
            y = -y1+2*y1*k/9
            m.quad(CONCRETE, [(-7.6, y-.04, deck+.01), (7.6, y-.04, deck+.01), (7.6, y+.04, deck+.01), (-7.6, y+.04, deck+.01)], (.48, .47, .45))
        for x in (-3.8, 0, 3.8):
            m.quad(CONCRETE, [(x-.04, -y1+.1, deck+.01), (x+.04, -y1+.1, deck+.01), (x+.04, y1-.1, deck+.01), (x-.04, y1-.1, deck+.01)], (.48, .47, .45))
    for s in (-1, 1):
        stairs(m, s, y1, deck, pale, grey)
    canopy(m, trim, deck)
    if m.middle:
        for y in (-4.8, 4.8):
            for x in (-.6, .6):
                bench(m, x, y, deck, x > 0)
        for s in (-1, 1):  # The pylon signs, each with a lit name board.
            y = s*14.6
            m.box(PAINT, -3.9, -3.4, y-.75, y+.75, deck, 9.6, *trim, bevel=.08)
            m.box(PAINT, 3.4, 3.9, y-.75, y+.75, deck, 9.6, *trim, bevel=.08)
            for x, t in ((-3.4, 1), (-3.9, -1), (3.9, 1), (3.4, -1)):
                m.quad(lamp((.42, .40, .34)), [(x+t*.02, y-.58, 7.6), (x+t*.02, y+.58, 7.6), (x+t*.02, y+.58, 9.2), (x+t*.02, y-.58, 9.2)][::t], (.93, .92, .88))
                if m.near:
                    m.quad(PAINT, [(x+t*.03, y-.36, 8.6), (x+t*.03, y+.36, 8.6), (x+t*.03, y+.36, 8.85), (x+t*.03, y-.36, 8.85)][::t], *STRIPE)
                    for k in range(3):
                        m.quad(PAINT, [(x+t*.03, y-.42, 8.3-.22*k), (x+t*.03, y+.42-.2*(k == 2), 8.3-.22*k), (x+t*.03, y+.42-.2*(k == 2), 8.38-.22*k), (x+t*.03, y-.42, 8.38-.22*k)][::t], *FROM_DARK)


def stairs(m, s, y1, deck, pale, grey):
    steps, run = 8, 5.6
    wide = 3.4
    for k in range(steps if m.near else 4 if m.middle else 1):
        count = steps if m.near else 4 if m.middle else 1
        if count == 1:  # A ramp.
            points = [(-wide, s*y1, 0), (wide, s*y1, 0), (wide, s*(y1+run), 0), (-wide, s*(y1+run), 0), (-wide, s*y1, deck-.3), (wide, s*y1, deck-.3)]
            m.solid(CONCRETE, points, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5), (0, 1, 5, 4)], *grey, drop=(0, 4))
            break
        far = y1+run*(1-k/count)
        top = deck*(k+1)/(count+(0 if count == 4 else 1))
        near = y1+run*(1-(k+1)/count)
        m.box(CONCRETE, -wide, wide, *sorted((s*far, s*near)), 0, min(top, deck), *pale, omit='b'+('k' if s > 0 else 'f'))
        if m.near:
            m.quad(PAINT, [(-wide+.1, s*(far-.22), top+.01), (wide-.1, s*(far-.22), top+.01), (wide-.1, s*(far-.04), top+.01), (-wide+.1, s*(far-.04), top+.01)][::s], (.78, .62, .20))
    if m.middle:
        with m.mirrored():
            outline = [(s*(y1-.1), 0), (s*(y1+run), 0), (s*(y1+run), 1.0), (s*(y1-.1), deck+.55)]
            m.prism(CONCRETE, outline, 'x', wide, wide+.45, *grey, bevel=.06, skip=(0,), crease=20)
            path = [(wide+.22, s*(y1+run-.2), 1.0), (wide+.22, s*(y1+run-.2), 2.9), (wide+.22, s*(y1+.2), deck+2.3), (wide+.22, s*(y1-1.4), deck+2.3), (wide+.22, s*(y1-1.4), deck)]
            m.pipe(SATIN, path, m.pick(.08, .13), m.pick(6, 3), (1, 1, 1))
            if m.near:
                m.pipe(SATIN, [(wide+.22, s*(y1+run*.55), 2.6), (wide+.22, s*(y1+run*.55), 4.7)], .07, 5, (1, 1, 1))
                m.pipe(SATIN, [(wide+.22, s*(y1+.2), deck+.4), (wide+.22, s*(y1+.2), deck+2.3)], .07, 5, (1, 1, 1))


def bench(m, x, y, deck, right):
    """A bench of timber slats on steel legs, its back to the platform's middle."""
    t = 1 if right else -1
    wood = (.55, .38, .26)
    plank = 'structures/common/bridge-planks'
    if m.near:
        for k in range(3):
            a = sorted((x+t*(.25+.42*k), x+t*(.62+.42*k)))
            m.box(plank, *a, y-1.9, y+1.9, deck+1.25, deck+1.4, wood, omit='')
        for z in (1.75, 2.25):
            m.box(plank, *sorted((x+t*.02, x+t*.14)), y-1.9, y+1.9, deck+z, deck+z+.36, wood, omit='')
        for d in (-1.5, 1.5):
            m.box(PAINT, *sorted((x+t*.1, x+t*1.45)), y+d-.08, y+d+.08, deck+1.1, deck+1.25, *FRAME, omit='')
            m.box(PAINT, *sorted((x+t*.6, x+t*.85)), y+d-.08, y+d+.08, deck, deck+1.1, *FRAME)
            m.box(PAINT, *sorted((x-t*.08, x+t*.02)), y+d-.08, y+d+.08, deck+1.1, deck+2.6, *FRAME, omit='')
    else:
        m.box(plank, *sorted((x, x+t*1.45)), y-1.9, y+1.9, deck+.9, deck+1.4, wood)


def canopy(m, trim, deck):
    """The lens-shaped roof: two wings of glass between white ribs that rise from a gutter spine, a trim fascia."""
    low, y1 = 13.35, 22.6
    steps = m.pick(14, 7, 4)
    white = ((.82, .83, .82), 0)

    def half(y): return .9+6.0*(1-(abs(y)/y1)**2.4)

    def rise(x, y): return low+.75+.95*(1-(y/y1)**2)*.6+.5*(abs(x)/6.9)
    ys = [-y1+2*y1*k/steps for k in range(steps+1)]
    with m.mirrored():
        # The wing's skin, top and underside, and its edge.
        spine = .8
        points = []
        for y in ys:
            h = half(y)
            for x in (spine, h):
                points.append((x, y, rise(x, y)))
        points += [(x, y, z-.34) for x, y, z in points]
        n = 2*len(ys)
        top, bottom, edge = [], [], []
        for k in range(steps):
            a = 2*k
            top.append((a, a+1, a+3, a+2))
            bottom.append((n+a, n+a+2, n+a+3, n+a+1))
            edge.append((n+a+1, n+a+3, a+3, a+1))
        m.add(PAINT, points, top, *white, crease=30)
        m.add(PAINT, points, bottom, *shade(white, .82), crease=30)
        m.add(PAINT, points, edge, *trim, crease=50)
        if m.level == 2:
            m.quad(GLASS, [(1.6, -9, rise(1.6, 9)+.05), (4.2, -9, rise(4.2, 9)+.05), (4.2, 9, rise(4.2, 9)+.05), (1.6, 9, rise(1.6, 9)+.05)], (.8, .85, .88))
        else:  # Glazed panels let into the wings.
            glass = 7
            for k in range(glass):
                y = -12.6+25.2*k/(glass-1)
                w = 1.5
                a, b = 1.6, min(half(y-w), half(y+w))-.9
                m.quad(GLASS, [(a, y-w, rise(a, y-w)+.03), (b, y-w, rise(b, y-w)+.03), (b, y+w, rise(b, y+w)+.03), (a, y+w, rise(a, y+w)+.03)], (.8, .85, .88))
    cap = [(-1.15, 0), (-.7, .5), (.7, .5), (1.15, 0)]
    m.loft(PAINT, [[(x, y, rise(0, y)+z+.02) for x, z in cap] for y in (ys if m.middle else ys[::2])], *trim, skip=(3,), crease=30)
    for y in (-9.6, 0, 9.6):  # Y columns.
        top = rise(0, y)
        if m.near:
            m.rod(PAINT, (0, y, deck), (0, y, deck+.35), .75, 14, *shade(FRAME, 1.2), caps='b', bevel=.08)
            m.rod(PAINT, (0, y, deck+.3), (0, y, 10.2), .36, 14, *white, caps='')
            for s in (-1, 1):
                m.rod(PAINT, (0, y, 9.9), (s*3.6, y, rise(3.6, y)-.3), .3, 10, *white, end=.2, caps='')
            m.rod(PAINT, (0, y, 10.0), (0, y, top-.2), .24, 8, *white, caps='')
        elif m.middle:
            m.rod(PAINT, (0, y, deck), (0, y, top-.2), .42, 5, *white, caps='')
            for s in (-1, 1):
                m.rod(PAINT, (0, y, 9.9), (s*3.6, y, rise(3.6, y)-.3), .32, 3, *white, caps='')
        else:
            m.box(PAINT, -.4, .4, y-.4, y+.4, deck, top-.2, *white, omit='bt')
    if m.near:  # Light strips under the wings.
        with m.mirrored():
            m.quad(lamp((1, .86, .62)), [(3.4, -11, rise(3.4, 11)-.36), (3.4, 11, rise(3.4, 11)-.36), (3.75, 11, rise(3.75, 11)-.36), (3.75, -11, rise(3.75, 11)-.36)], (.95, .93, .86))


PIECES = {
    'cab': (cab, CITY), 'wagon': (wagon, CITY), 'service-car': (service_car, CITY), 'city-freight': (city_freight, CITY), 'coupler': (coupler, ()),
    'colony-cab': (colony_cab, COLONY), 'colony-cargo': (colony_cargo, COLONY), 'colony-tanker': (colony_tanker, COLONY),
    'colony-containers': (colony_containers, (container_slot('Container 1', NAVY), container_slot('Container 2', CREAM))),
    'colony-heavy': (colony_heavy, COLONY), 'platform': (platform, (('Trim', TEAL),))}

if __name__ == '__main__':
    for name in sys.argv[1:] or PIECES:
        builder, colours = PIECES[name]
        write('scenery/maglev/'+name, builder, extras=slots(*colours, presets=PRESETS) if colours else None)
