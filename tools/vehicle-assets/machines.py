"""The construction machines, port cranes and yard vehicles, modelled part by part (machine_shell.Machine): 3 units to the
metre, front to -y unless said otherwise. Each function builds one level of one model; build.py writes them.
"""
import math

import numpy as np

from machine_shell import BRIGHT, COACH, DARK, GLASS, GRILLE, LOUVRE, PAINT, PANES, PLATE, RUST, SLOTS, STEEL, STRIPES, Machine, rounded

YELLOW, YELLOW_DEEP = (.80, .555, .12), (.62, .42, .10)
BLACK, IRON, GREY, PALE = (.10, .10, .105), (.20, .20, .205), (.40, .41, .42), (.78, .77, .72)
PANE = (.62, .70, .72)
SOIL = (.45, .36, .27)
HOSE = (.05, .05, .055)
WHITE = (1, 1, 1)
FLOOD, BEACON = DARK+'#emission-1-0.88-0.66#night', DARK+'#emission-1-0.09-0.04#night'  # Lit after dark.


# -- Bulldozer --------------------------------------------------------------------------------------

def bulldozer(lod):
    """A large high-drive crawler dozer: a semi-U blade on its push arms and rams, a sloped engine hood with its grille
    and stack, a glazed cab under a rollover roof, tracks carried over raised sprockets, a three-shank ripper."""
    m = Machine(lod)
    m.dust = (5.0, .55, SOIL)
    near, fine = lod == 0, lod < 2
    wheels = [(-4.75, 1.62, 1.12), (5.55, 1.62, 1.12), (3.55, 4.15, 1.2)]  # Front and rear idlers, the sprocket.
    for side in (False, True):
        with m.at(mirror=side):
            m.track(wheels, 2.2, 4.1, 46)
            if near:
                for (y, z, r), n in zip(wheels, (20, 20, 20)):
                    m.turned(STEEL, (.36, .33, .30), [(0, r*.98), (.14, r*.98), (.14, r*.72), (.05, r*.66), (.05, r*.34), (.3, r*.28), (.34, 0)], n,
                             (3.72, y, z), (1, 0, 0))
                for k in range(8):  # The sprocket's bolted segments.
                    a = math.tau*k/8
                    m.turned(DARK, YELLOW_DEEP, [(0, .11), (.1, .09), (.1, 0)], 6, (3.8, 3.55+.86*math.cos(a), 4.15+.86*math.sin(a)), (1, 0, 0))
                for k in range(6):
                    m.turned(STEEL, (.33, .30, .27), [(0, .42), (.1, .42), (.1, .24), (.22, .2), (.22, 0)], 10, (3.74, -2.9+k*1.36, .82), (1, 0, 0))
            if fine:  # The roller frame, and the final drive's cover over it.
                m.prism(PAINT, YELLOW, rounded([(-3.9, 1.15), (4.7, 1.15), (4.7, 2.0), (2.0, 2.55), (-3.9, 2.35)], .25, 1), 2.5, 3.8, 'x', .1, 'a')
                m.turned(PAINT, YELLOW_DEEP, [(0, .62), (.28, .56), (.28, 0)], m.pick(14, 7), (3.8, 3.55, 4.15), (1, 0, 0))
            # The deck beside the hood and cab, a step up to it.
            m.box(PLATE, (.34, .34, .35), 1.7, 3.35, -.9, 3.0, 5.42, 5.6, .05, 'l')
            if near:
                m.box(PAINT, YELLOW, 3.35, 3.5, -.9, 3.0, 5.15, 5.6, .04, 'l')
                m.box(PLATE, (.34, .34, .35), 2.0, 3.1, -1.9, -1.0, 4.62, 4.74, .03)
            # The push arm, from its trunnion on the roller frame to the blade's foot.
            m.beam(PAINT, YELLOW, (4.42, 1.3, 1.95), (4.42, -8.75, 1.25), .5, .95, cut=.1, omit='')
            if fine:
                m.turned(STEEL, (.42, .40, .38), [(0, .62), (.5, .62), (.5, 0)], m.pick(12, 6), (4.3, 1.3, 1.95), (1, 0, 0))
                m.ram((4.35, -4.6, 2.05), (4.1, -8.75, 3.45), .24, .6)
                # The blade's lift ram, from the hood's nose.
                m.ram((1.98, -4.75, 5.05), (1.75, -8.95, 2.75), .27, .55)
            if near:
                m.box(PAINT, YELLOW_DEEP, 1.6, 2.3, -5.1, -4.3, 4.6, 5.4, .08, 'l')
                m.pipe(DARK, HOSE, [(1.62, -3.6, 5.0), (1.9, -4.0, 5.55), (1.98, -4.6, 5.45)], .07, 5)
                m.railing(IRON, [(3.3, -.7, 5.6), (3.3, .55, 5.6)], 1.9, .055, 2.5)
                m.ladder(IRON, (4.18, 1.75, 2.5), (3.5, 1.75, 5.5), (1, 0, 0), .9, .7, .05)
                m.pipe(DARK, IRON, [(3.42, 2.45, 5.6), (3.42, 2.45, 7.6), (2.2, 2.45, 7.6)], .055, 5)
    # The main case between the tracks, the belly pan.
    m.box(PAINT, YELLOW_DEEP, -2.2, 2.2, -5.0, 6.0, 1.7, 3.7, .12, 'b')
    # The engine hood: its top falls to the front; louvred doors, the radiator grille in its frame.
    hood = rounded([(-1.55, 3.6), (1.55, 3.6), (1.55, 5.75), (1.2, 6.1), (-1.2, 6.1), (-1.55, 5.75)], (0, 0, .18, .12, .12, .18), 1)
    rear = [(x, z+(.5 if z > 5 else 0)) for x, z in hood]
    m.prism(PAINT, YELLOW, hood, -5.75, -.4, 'y', .12, '', rear)
    m.box(DARK, BLACK, -1.32, 1.32, -5.86, -5.7, 3.75, 5.62, .04, 'k')
    if fine:
        m.panel(GRILLE, (.55, .55, .56), [(-1.2, -5.875, 3.85), (1.2, -5.875, 3.85), (1.2, -5.875, 5.5), (-1.2, -5.875, 5.5)])
        for x in (1.57, -1.57):  # The engine doors' louvres.
            for y0, y1 in ((-5.1, -3.4), (-3.1, -1.5)):
                y0, y1 = (y0, y1) if x > 0 else (y1, y0)
                m.panel(SLOTS, tuple(c*.92 for c in YELLOW), [(x, y0, 4.25), (x, y1, 4.25), (x, y1, 5.4), (x, y0, 5.4)])
    if near:
        for y in (-3.25, -1.35):
            for x in (1.56, -1.56):
                m.box(DARK, IRON, min(x, x*1.03), max(x, x*1.03), y-.05, y+.05, 4.1, 5.5, 0)
        m.box(PAINT, YELLOW, -.7, .7, -5.0, -3.9, 6.05, 6.3, .08, 'b')
        for x in (-1.15, 1.15):  # The head lamps on the hood's nose.
            m.box(DARK, IRON, x-.28, x+.28, -5.95, -5.6, 5.72, 6.1, .05)
            m.panel(BRIGHT, (1, 1, .96), [(x-.22, -5.96, 5.78), (x+.22, -5.96, 5.78), (x+.22, -5.96, 6.04), (x-.22, -5.96, 6.04)])
    # The exhaust stack beside the air cleaner's bowl.
    n = m.pick(12, 6, 4)
    m.rod(RUST, (.62, .55, .50), (.55, -2.7, 6.0), (.55, -2.7, 8.35), .24, n, 'b')
    if fine:
        m.rod(DARK, IRON, (.55, -2.7, 6.2), (.55, -2.7, 7.55), .38, n, 'ab', .08)
        m.rod(DARK, IRON, (-.6, -2.4, 6.2), (-.6, -2.4, 6.95), .17, m.pick(8, 4))
        m.turned(DARK, BLACK, [(0, .18), (.12, .42), (.5, .42), (.66, .3), (.66, 0)], m.pick(12, 6), (-.6, -2.4, 6.9))
    # The cab: a painted sill, glass between its posts, the rollover roof on two stout legs.
    m.box(PAINT, YELLOW, -1.85, 1.85, -.5, 3.1, 5.0, 6.35, .1, 'b')
    m.box(GLASS, PANE, -1.68, 1.68, -.62, 2.75, 6.3, 8.75, 0, 'tb', (-1.6, 1.6, -.3, 2.75))
    m.box(PAINT, YELLOW, -2.02, 2.02, -.75, 3.35, 8.72, 9.12, .12, '')
    if fine:
        for x in (-1.72, 1.72):
            m.beam(DARK, BLACK, (x, -.6, 6.3), (x*.95, -.3, 8.75), .2, .2, (0, 1, 0))
            m.beam(DARK, BLACK, (x, 1.35, 6.3), (x, 1.35, 8.75), .16, .2, (0, 1, 0))
            m.box(PAINT, YELLOW, x*1.09-.2, x*1.09+.2, 2.6, 3.2, 5.6, 8.8, .07, 'tb')
        m.box(DARK, BLACK, -1.7, 1.7, 2.62, 2.8, 6.3, 6.7, 0, 'bf')
    if near:
        for x in (-1.45, 1.45):  # Work lamps under the eaves, front and rear.
            for y, f in ((-.86, 'f'), (3.46, 'k')):
                m.box(DARK, IRON, x-.24, x+.24, y-.12, y+.12, 8.78, 9.06, .04)
                corners = [(x-.18, y-.13, 8.82), (x+.18, y-.13, 8.82), (x+.18, y-.13, 9.02), (x-.18, y-.13, 9.02)]
                m.panel(BRIGHT, (1, 1, .96), corners if f == 'f' else [(px, y+.13, pz) for px, _, pz in corners[::-1]])
        m.beam(DARK, BLACK, (-.75, -.66, 6.35), (.4, -.42, 8.3), .06, .06, (0, 1, 0))  # The wiper.
        m.rod(DARK, IRON, (1.7, 3.1, 9.1), (1.7, 3.1, 9.75), .035, 4, 'b')
        m.box(PLATE, (.32, .32, .33), -1.6, 1.6, .2, 2.4, 9.1, 9.16, .02, 'b')
    m.box(PAINT, PALE, -1.1, 1.1, .5, 2.2, 9.1, 9.62, .14, 'b')  # The air conditioner on the roof.
    # The fuel tank behind the cab, the hydraulic tank on its flank.
    m.prism(PAINT, YELLOW, rounded([(3.1, 3.6), (6.15, 3.6), (6.15, 5.6), (5.4, 6.5), (3.1, 6.5)], (0, .2, .4, .4, .1), 2 if near else 1), -1.9, 1.9, 'x', .12, '')
    if near:
        m.turned(DARK, IRON, [(0, .3), (.14, .3), (.2, .2), (.2, 0)], 10, (-1.0, 4.4, 6.5))
        m.panel(STRIPES, (1, 1, 1), [(1.7, 6.17, 3.75), (-1.7, 6.17, 3.75), (-1.7, 6.17, 4.25), (1.7, 6.17, 4.25)])
        m.panel(SLOTS, tuple(c*.9 for c in YELLOW), [(1.2, 6.165, 4.45), (-1.2, 6.165, 4.45), (-1.2, 6.165, 5.4), (1.2, 6.165, 5.4)])
    # The blade: a curved moldboard between its end plates, wings turned forward, a bright cutting edge, a ribbed back.
    curve = m.pick([(-9.55, .3), (-9.1, .85), (-8.86, 1.6), (-8.86, 2.5), (-9.05, 3.3), (-9.45, 4.05)], [(-9.55, .3), (-8.95, 1.2), (-8.9, 2.7), (-9.45, 4.05)],
                   [(-9.45, .3), (-8.95, 1.9), (-9.45, 4.05)])
    bends = [(-4.86, -.8), (-2.7, 0), (2.7, 0), (4.86, -.8)]
    for (x0, d0), (x1, d1) in zip(bends, bends[1:]):
        for (ya, za), (yb, zb) in zip(curve, curve[1:]):
            nose = [(x0, ya+d0, za), (x1, ya+d1, za), (x1, yb+d1, zb), (x0, yb+d0, zb)]
            m.panel(PAINT, YELLOW, nose)
        back = [(x0, -9.2+d0, .35), (x1, -9.2+d1, .35), (x1, -8.45+d1, 1.0), (x0, -8.45+d0, 1.0), (x1, -8.45+d1, 3.3), (x0, -8.45+d0, 3.3),
                (x1, -9.25+d1, 4.2), (x0, -9.25+d0, 4.2), (x1, -9.45+d1, 4.05), (x0, -9.45+d0, 4.05)]
        for ring in ((1, 0, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 9, 8)):
            m.panel(PAINT, YELLOW_DEEP if ring != (6, 7, 9, 8) else YELLOW, [back[i] for i in ring])
        # The cutting edge, worn bright.
        m.hexa(BRIGHT, (.62, .60, .57), [(x0, -9.85+d0, 0), (x1, -9.85+d1, 0), (x1, -9.45+d1, .1), (x0, -9.45+d0, .1),
                                         (x0, -9.62+d0, .62), (x1, -9.62+d1, .62), (x1, -9.3+d1, .62), (x0, -9.3+d0, .62)], .04, 'k')
    end = [(-10.4, 0), (-9.9, 0), (-9.2, .9), (-9.2, 3.4), (-10.0, 4.25), (-10.35, 4.1), (-10.0, 2.6), (-9.95, 1.4)]
    for x in (-4.92, 4.92):
        m.prism(PAINT, YELLOW, m.pick(end, end, [(-10.4, 0), (-9.2, .5), (-9.2, 3.4), (-10.2, 4.25)]), x-.04, x+.04, 'x', 0)
    if near:
        for x in (-3.3, -1.75, 0, 1.75, 3.3):
            d = -.8*max(0, abs(x)-2.7)/2.16
            m.prism(PAINT, YELLOW_DEEP, [(-8.5+d, .9), (-8.05+d, 1.2), (-8.05+d, 3.0), (-8.5+d, 3.4)], x-.09, x+.09, 'x', .03)
    # The ripper: a cross beam on its arms and rams, three curved shanks with bright points.
    m.box(PAINT, YELLOW, -2.5, 2.5, 7.7, 8.6, 2.5, 3.5, .12, '')
    for x in (-1.5, 1.5):
        m.beam(PAINT, YELLOW, (x, 5.9, 2.6), (x, 7.9, 2.85), .45, .5, cut=.06)
        if fine:
            m.ram((x, 6.0, 4.6), (x, 8.0, 3.5), .24, .55)
    shank = [(8.6, 4.55), (8.6, 1.9), (9.0, .9), (9.75, .35), (10.4, .5), (9.95, 1.35), (9.7, 2.4), (9.7, 4.55)]
    for x in m.pick((-1.95, 0, 1.95), (-1.95, 0, 1.95), (0,)):
        m.prism(STEEL, (.34, .32, .30), m.pick(shank, shank, shank[::2]), x-.2, x+.2, 'x', .06)
        if near:
            m.box(PAINT, YELLOW, x-.42, x+.42, 8.5, 9.8, 2.55, 3.45, .08)
    return m


# -- Crawler crane ----------------------------------------------------------------------------------

def crawler_crane(lod):
    """A lattice-boom crawler crane, its boom raised to -y: tracks on their side frames, a slewing upper works with its
    engine house, winches, cab and stacked counterweight, a gantry carrying the boom's pendants, a hook block."""
    m = Machine(lod)
    m.dust = (4.0, .5, SOIL)
    near, fine = lod == 0, lod < 2
    for side in (False, True):
        with m.at(mirror=side):
            m.track([(-7.75, 1.6, 1.08), (7.85, 1.6, 1.08)], 3.5, 5.8, 44, thick=.36)
            if fine:
                m.box(PAINT, YELLOW, 3.9, 5.35, -6.9, 7.0, .85, 2.35, .14, 'l')
                for y in (-7.75, 7.85):
                    m.turned(STEEL, (.36, .33, .30), [(0, 1.05), (.12, 1.05), (.12, .8), (.05, .74), (.05, .36), (.22, .3), (.22, 0)], m.pick(18, 8), (5.36, y, 1.6), (1, 0, 0))
            if near:
                for k in range(9):
                    m.turned(STEEL, (.33, .30, .27), [(0, .36), (.09, .36), (.09, .2), (.17, .16), (.17, 0)], 10, (5.36, -5.9+k*1.5, .82), (1, 0, 0))
                for y in (-3.6, 0, 3.6):
                    m.turned(STEEL, (.33, .30, .27), [(0, .26), (.6, .26), (.6, 0)], 8, (4.4, y, 2.5), (1, 0, 0))
            for y in (-3.2, 3.2):  # The car body's beams to the side frames.
                m.beam(PAINT, YELLOW, (1.2, y*.55, 2.5), (4.0, y, 2.2), 1.5, 1.2, cut=.1)
    m.prism(PAINT, YELLOW_DEEP, rounded([(-2.6, -2.9), (2.6, -2.9), (2.6, 2.9), (-2.6, 2.9)], .9, 1), 1.7, 3.2, 'z', .12, 'a')
    m.turned(STEEL, (.42, .40, .38), [(3.2, 2.35), (3.85, 2.35)], m.pick(24, 10, 6))
    # The upper works: a deck frame, the engine house behind, winches before it, the cab at the left front.
    m.box(PAINT, YELLOW, -3.1, 3.1, -5.9, 7.4, 3.85, 4.75, .12, '')
    house = rounded([(-3.4, 4.75), (3.4, 4.75), (3.4, 8.7), (-3.4, 8.7)], (0, 0, .4, .4), 2 if near else 1)
    m.prism(PAINT, YELLOW, house, .1, 6.95, 'y', .12, '')
    if fine:
        for x in (3.42, -3.42):  # The house's doors and their louvres.
            for y0, y1 in ((.6, 2.5), (2.8, 4.7), (5.0, 6.6)):
                a, b = (y0, y1) if x > 0 else (y1, y0)
                m.panel(SLOTS, tuple(c*.93 for c in YELLOW), [(x, a, 5.9), (x, b, 5.9), (x, b, 7.8), (x, a, 7.8)])
        m.rod(RUST, (.62, .55, .50), (-2.3, 5.2, 8.7), (-2.3, 5.2, 10.1), .24, m.pick(12, 5), 'b')
        m.box(PLATE, (.34, .34, .35), -3.0, 3.0, .4, 6.6, 8.68, 8.78, .03, 'b')
    if near:
        for x in (3.41, -3.41):
            for y in (.35, 2.65, 4.85, 6.75):
                m.box(DARK, IRON, x-.03, x+.03, y-.04, y+.04, 5.0, 8.3, 0, 'b')
        m.rod(DARK, IRON, (-2.3, 5.2, 8.7), (-2.3, 5.2, 9.4), .36, 12, 'b', .08)
        m.box(PAINT, YELLOW, .6, 2.4, 4.4, 6.2, 8.75, 9.15, .1, 'b')
        m.panel(LOUVRE, (.5, .5, .5), [(.8, 4.38, 8.8), (2.2, 4.38, 8.8), (2.2, 4.38, 9.1), (.8, 4.38, 9.1)])
        m.railing(IRON, [(3.2, 6.7, 8.75), (3.2, .3, 8.75), (-3.2, .3, 8.75), (-3.2, 6.7, 8.75)], 1.7, .055, 2.4)
        m.ladder(IRON, (-3.62, 1.55, 4.8), (-3.62, 1.55, 9.4), (-1, 0, 0), .9, .7, .05)
    for y, r in ((-.75, .72), (-2.75, .62)):  # The hoist and boom winches, their rope wound on.
        for x in (-1.0, 1.0):
            if fine:
                m.rod(PAINT, YELLOW_DEEP, (x-.1, y, 5.65), (x+.1, y, 5.65), r+.3, m.pick(18, 8), 'ab')
        m.rod(STEEL, (.34, .33, .32), (-1.0, y, 5.65), (1.0, y, 5.65), r, m.pick(14, 6, 4))
    # The cab, its screen raked back.
    m.prism(PAINT, YELLOW, [(-6.55, 4.3), (-2.55, 4.3), (-2.55, 5.75), (-6.55, 5.75)], 1.55, 3.75, 'x', .1, '')
    glass = [(-6.5, 5.75), (-2.7, 5.75), (-2.7, 8.05), (-6.0, 8.05)]
    m.prism(GLASS, PANE, glass, 1.62, 3.68, 'x', 0)
    m.box(PAINT, YELLOW, 1.5, 3.8, -6.15, -2.5, 8.05, 8.4, .1, 'b')
    if fine:
        for x in (1.62, 3.68):
            m.beam(PAINT, YELLOW, (x, -6.5, 5.7), (x, -6.0, 8.1), .16, .16, (0, 1, 0))
            for y in (-4.55, -2.75):
                m.beam(PAINT, YELLOW, (x, y, 5.7), (x, y, 8.1), .16, .18, (0, 1, 0))
    if near:
        m.railing(IRON, [(3.75, -6.6, 5.9), (3.75, -2.6, 5.9)], .8, .05, 1.4, 1)
        for x in (1.9, 3.4):
            m.box(DARK, IRON, x-.2, x+.2, -6.45, -6.15, 8.1, 8.4, .05)
        m.box(PLATE, (.34, .34, .35), 3.7, 4.4, -5.6, -2.6, 4.45, 4.58, .03)
        m.box(PAINT, YELLOW, -3.3, -1.6, -5.7, -3.6, 4.75, 6.0, .12, 'b')
    # The counterweight: slabs stacked on their tray, a striped back.
    slabs = 4 if fine else 1
    for k in range(slabs):
        z0, z1 = 4.2+k*3.7/slabs, 4.2+(k+1)*3.7/slabs-(.1 if fine else 0)
        m.prism(DARK, GREY, rounded([(-3.75, 6.98), (3.75, 6.98), (3.75, 8.5), (2.9, 9.4), (-2.9, 9.4), (-3.75, 8.5)], (0, 0, .2, .2, .2, .2), 1),
                z0, z1, 'z', .1, '')
    if fine:
        m.panel(STRIPES, (1, 1, 1), [(2.6, 9.43, 4.35), (-2.6, 9.43, 4.35), (-2.6, 9.43, 4.95), (2.6, 9.43, 4.95)])
    if near:
        for x in (-2.2, 2.2):
            m.rod(DARK, IRON, (x, 8.0, 7.8), (x, 8.0, 8.5), .14, 8, 'b')
    # The gantry: two legs a side to a sheaved head, over which the pendants run.
    head = (3.75, 14.9)
    for x in (-2.0, 2.0):
        for y, z in ((.9, 8.6), (6.2, 8.6)):
            m.beam(PAINT, YELLOW, (x, y, z), (x*.62, head[0], head[1]), .42, .42, (0, 1, 0), .05)
        if fine:
            m.beam(PAINT, YELLOW, (x*.82, 2.35, 11.6), (x*.82, 4.95, 11.6), .28, .28)
    m.rod(PAINT, YELLOW_DEEP, (-1.55, *head), (1.55, *head), .34, m.pick(12, 6, 4), 'ab')
    if fine:
        for x in (-.8, 0, .8):
            m.turned(DARK, IRON, [(-.12, 0), (-.12, .62), (0, .5), (.12, .62), (.12, 0)], m.pick(14, 6), (x, *head), (1, 0, 0))
        m.beam(PAINT, YELLOW, (-1.62, 2.35, 11.6), (1.62, 2.35, 11.6), .24, .24)
    # The boom: lattice from its foot pins to its head sheaves.
    foot, lift, length = np.array((0, -5.35, 5.6)), math.radians(55), 24.3
    way, up = np.array((0, -math.cos(lift), math.sin(lift))), np.array((0, math.sin(lift), math.cos(lift)))

    def on(t, x=0.0, h=0.0):
        return foot+way*t+np.array((x, 0, 0))+up*h
    m.lattice(PAINT, YELLOW, [(on(1.6), .85, .55), (on(4.8), .92, .95), (on(19.6), .92, .95), (on(23.0), .62, .42)], m.pick(15, 11, 8), up, m.pick(.17, .19, .24), m.pick(.09, .11, .16))
    for x in (-.85, .85):  # The foot's fork and the head's cheeks.
        m.hexa(PAINT, YELLOW,
               [on(-.35, x+.12, -.3), on(-.35, x-.12, -.3), on(1.7, x-.12, -.62), on(1.7, x+.12, -.62),
                on(-.35, x+.12, .3), on(-.35, x-.12, .3), on(1.7, x-.12, .62), on(1.7, x+.12, .62)], .05)
    for x in ((-.5, .5) if fine else (0,)):
        w = .1 if fine else .45
        m.hexa(PAINT, YELLOW, [on(22.8, x+w, -.6), on(22.8, x-w, -.6), on(24.6, x-w, -.75), on(24.6, x+w, -.75),
                               on(22.8, x+w, .55), on(22.8, x-w, .55), on(24.6, x-w, .25), on(24.6, x+w, .25)], .04)
    if fine:
        for t, h in ((23.4, .35), (24.2, -.35)):
            for x in (-.22, .22):
                m.turned(DARK, IRON, [(-.1, 0), (-.1, .62), (0, .5), (.1, .62), (.1, 0)], m.pick(16, 6), on(t, x, h), (1, 0, 0))
        tip = on(23.4, 0, .9)
        rope = m.pick(4, 3)
        for x in (-.75, .75):  # Pendants, hoist rope, the falls to the hook.
            m.pipe(DARK, IRON, [(x*1.6, *head), on(12.0, x, 3.4), on(22.7, x*.9, .6)][::2], m.pick(.07, .09), rope)
        m.pipe(DARK, IRON, [(0, -2.75, 6.2), (0, head[0]+.2, head[1]+.55)], .05, rope)
        m.pipe(DARK, IRON, [(.2, -.75, 6.35), tip], .05, rope)
        drop = on(24.2, 0, -.35)
        for x in m.pick((-.3, -.1, .1, .3), (-.2, .2)):
            m.pipe(DARK, IRON, [(x, drop[1]-.55, drop[2]), (x, drop[1]-.55, 7.0)], m.pick(.045, .07), 3)
    y = float(on(24.2, 0, -.35)[1]-.55)
    m.box(PAINT, YELLOW, -.5, .5, y-.55, y+.55, 5.35, 7.05, .14, '')
    if fine:
        m.rod(DARK, IRON, (-.62, y, 6.35), (.62, y, 6.35), .42, m.pick(12, 6), 'ab')
        m.pipe(STEEL, (.38, .36, .34), [(0, y, 5.4), (0, y, 4.85), (0, y-.42, 4.5), (0, y-.38, 3.95), (0, y+.05, 3.7), (0, y+.45, 3.95), (0, y+.5, 4.3)], .16, m.pick(7, 4))
    return m


# -- Yard vehicles ----------------------------------------------------------------------------------

def straddle_carrier(lod):
    """A container straddle carrier: four legs on eight wheels between side beams, a portal over them with its engine
    house, walkways and corner cab, and the spreader on its hoist chains holding a container between the legs."""
    m = Machine(lod)
    m.dust = (2.6, .4, (.42, .38, .33))
    near, fine = lod == 0, lod < 2
    half = 4.12  # The side frames' centre lines.
    for side in (1, -1):
        x = side*half
        for y in (-10.7, -7.3, 7.6, 11.0):
            m.tyre(x, y, 1.42, 1.25, side, GREY, 18)
            if near:  # The fork of each wheel.
                m.box(PAINT, YELLOW_DEEP, x-.82, x-.68, y-.35, y+.35, 1.2, 2.9, .04, 'tb')
                m.box(PAINT, YELLOW_DEEP, x+.68, x+.82, y-.35, y+.35, 1.2, 2.9, .04, 'tb')
        # The wheel beam, notched over the wheels' arches by its tapered ends.
        m.prism(PAINT, YELLOW, [(-12.6, 3.15), (-11.9, 2.75), (12.0, 2.75), (12.7, 3.15), (12.7, 3.6), (11.9, 4.15), (-11.9, 4.15), (-12.6, 3.6)], x-.95, x+.95, 'x', .14)
        for y in (-9.3, 9.3):
            m.box(PAINT, YELLOW, x-.85, x+.85, y-1.05, y+1.05, 4.1, 13.7, .16, 'tb', (x-.8, x+.8, y-.85, y+.85))
            if near:  # A stiffened foot, a striped band.
                for s in (-1, 1):
                    m.prism(PAINT, YELLOW_DEEP, [(y+s*1.05, 4.1), (y+s*2.2, 4.1), (y+s*1.02, 6.2)][::s], x-.09, x+.09, 'x', .03)
            if fine:
                m.panel(STRIPES, WHITE, [(x+side*.87, y-side*.95, 4.6), (x+side*.87, y+side*.95, 4.6), (x+side*.865, y+side*.95, 5.6), (x+side*.865, y-side*.95, 5.6)])
        m.box(PAINT, YELLOW, x-.9, x+.9, -10.6, 12.6, 13.5, 14.75, .16, '')
        m.box(PLATE, (.36, .36, .37), x-.8, x+.8, -8.6, 12.5, 14.74, 14.84, .03, m.pick('b', 'b', 'lrfkb'))
        if fine:
            m.railing(YELLOW_DEEP, [(x+side*.84, -8.7, 14.8), (x+side*.84, 12.5, 14.8), (x-side*.7, 12.5, 14.8)], 2.1, .07, 2.6)
        if near:
            for y in (-6.3, -2.6, 1.1, 4.8):
                m.box(PAINT, YELLOW_DEEP, x-.96, x+.96, y-.08, y+.08, 13.45, 14.6, .03, 't')
    # The cross beams, the engine house with its grilles, tank and stack.
    for y0, y1 in ((-10.1, -8.8), (8.7, 10.0)):
        m.box(PAINT, YELLOW, -3.3, 3.3, y0, y1, 13.6, 14.7, .12, 'lr')
    house = rounded([(-2.7, 14.7), (2.7, 14.7), (2.7, 17.7), (-2.7, 17.7)], (0, 0, .4, .4), 2 if near else 1)
    m.prism(PAINT, YELLOW, house, 5.0, 10.6, 'y', .12, '')
    if fine:
        for x in (2.72, -2.72):
            a, b = (5.4, 10.2) if x > 0 else (10.2, 5.4)
            m.panel(SLOTS, tuple(c*.92 for c in YELLOW), [(x, a, 15.2), (x, b, 15.2), (x, b, 17.1), (x, a, 17.1)])
        m.panel(GRILLE, (.5, .5, .5), [(2.0, 10.63, 15.1), (-2.0, 10.63, 15.1), (-2.0, 10.63, 17.2), (2.0, 10.63, 17.2)])
        m.box(DARK, IRON, -1.6, 1.6, 7.0, 9.4, 17.68, 17.95, .06, 'b')
        m.box(PAINT, YELLOW_DEEP, -2.2, 2.2, 1.2, 4.4, 14.0, 15.5, .14, '')
        for x in (-1.5, 1.5):  # The hoist drums.
            m.rod(STEEL, (.34, .33, .32), (x-.55, -5.0, 14.8), (x+.55, -5.0, 14.8), .5, m.pick(12, 6), 'ab')
        m.box(PAINT, YELLOW, -3.3, 3.3, -5.7, -4.3, 13.6, 14.35, .1, 'lr')
    m.rod(RUST, (.62, .55, .50), (1.7, 10.0, 17.6), (1.7, 10.0, 18.89), .2, m.pick(10, 5, 3), 'b')
    if fine:
        m.rod(DARK, IRON, (1.7, 10.0, 17.6), (1.7, 10.0, 18.4), .32, m.pick(10, 5), 'b')
    # The cab at the front corner, glazed on every side.
    m.cabin(YELLOW, 2.35, 5.8, -13.05, -9.6, 14.3, 18.2, PANE, .75, .35, rake=.35)
    m.beam(PAINT, YELLOW, (4.0, -9.7, 14.05), (4.0, -11.9, 14.05), 2.2, .7, cut=.08, omit='')
    # The spreader: a telescopic beam and its two heads, hung on chains from the portal.
    m.box(PAINT, YELLOW, -.8, .8, -5.9, 5.9, 7.75, 8.6, .1, '')
    for y in (-6.3, 6.3):
        m.box(PAINT, YELLOW, -2.9, 2.9, y-.4, y+.4, 7.4, 8.35, .1, '')
        if near:
            for x in (-2.65, 2.65):
                m.box(STEEL, (.36, .34, .32), x-.25, x+.25, y-.28, y+.28, 7.05, 7.45, .05)
    if fine:
        for x in (-1.5, 1.5):
            for y in (-5.0, 5.0):
                m.beam(DARK, IRON, (x, y, 8.3), (x, y, 14.0), m.pick(.12, .16), m.pick(.12, .16))
        m.box(PAINT, YELLOW_DEEP, -2.0, 2.0, -5.3, -4.7, 8.3, 8.7, .06, 'b')
        m.box(PAINT, YELLOW_DEEP, -2.0, 2.0, 4.7, 5.3, 8.3, 8.7, .06, 'b')
        m.ladder(YELLOW_DEEP, (-half-.98, -9.3, 3.9), (-half-.98, -9.3, 14.8), (-1, 0, 0), 1.0, .8, .055)
    if near:
        for x, y in ((-half, -12.62), (half, -12.62)):
            m.box(DARK, IRON, x-.6, x+.6, y-.1, y+.06, 3.2, 3.6, .04)
            m.panel(BRIGHT, WHITE, [(x-.5, y-.11, 3.26), (x+.5, y-.11, 3.26), (x+.5, y-.11, 3.54), (x-.5, y-.11, 3.54)])
    return m


def reach_stacker(lod):
    """A reach stacker with a container on its spreader, its front to +y and 1.8 off its origin: twin front wheels, a
    low chassis with its cab, fenders and striped counterweight, the telescopic boom on two rams."""
    m = Machine(lod)
    m.dust = (3.0, .45, (.42, .38, .33))
    near, fine = lod == 0, lod < 2
    with m.at(1.8):
        for s in (1, -1):
            for x in (2.75, 4.5):
                m.tyre(s*x, 3.78, 2.22, 1.55, s, YELLOW_DEEP, 20)
            m.tyre(s*4.35, -13.6, 2.1, 1.6, s, YELLOW_DEEP, 20)
            # The fender over the front wheels, the side tanks and catwalk behind them.
            arch = [(1.25, 4.0), (2.2, 4.75), (5.4, 4.75), (6.35, 4.0), (6.35, 3.75), (5.35, 4.45), (2.25, 4.45), (1.25, 3.7)]
            if fine:
                m.prism(DARK, BLACK, arch, s*1.9, s*5.25, 'x', 0)
            m.box(PAINT, YELLOW, *sorted((s*2.3, s*4.35)), -10.9, 1.0, 1.55, 4.55, .16, 'b')
            if fine:
                m.box(PLATE, (.36, .36, .37), *sorted((s*2.2, s*4.45)), -10.9, 1.1, 4.54, 4.66, .04, 'b')
            if near:
                m.railing(YELLOW_DEEP, [(s*4.35, -10.6, 4.6), (s*4.35, -1.4, 4.6)], 1.9, .06, 2.3)
                m.box(PLATE, (.32, .32, .33), *sorted((s*4.3, s*4.75)), -.9, .7, 2.2, 2.32, .02)
                m.box(PLATE, (.32, .32, .33), *sorted((s*4.3, s*4.65)), -.9, .7, 3.35, 3.47, .02)
                m.box(STEEL, (.34, .33, .32), *sorted((s*4.36, s*4.42)), -8.9, -6.0, 2.1, 4.0, .02)
            # The mast plates that carry the boom's hinge.
            m.prism(PAINT, YELLOW, [(-17.9, 4.4), (-12.6, 4.4), (-15.2, 8.6), (-16.0, 9.0), (-17.2, 9.0), (-17.9, 8.3)], *sorted((s*1.45, s*1.95)), 'x', .08)
            # Rams from the chassis to the boom.
            m.ram((s*1.75, -10.0, 4.9), (s*1.75, -4.6, 12.6), .48, .55, (.22, .22, .23), 12)
        m.box(PAINT, YELLOW, -2.4, 2.4, -17.0, 5.0, 2.0, 4.3, .14, 'b')
        m.box(PAINT, YELLOW, -2.05, 2.05, 4.0, 6.9, 1.7, 4.2, .16, 'b')
        # The counterweight: a rounded casting across the tail, striped, with its grille and lamps.
        tail = rounded([(-4.75, -15.9), (-4.75, -17.6), (-3.8, -18.39), (3.8, -18.39), (4.75, -17.6), (4.75, -15.9)], .3, 2 if near else 1)
        m.prism(PAINT, YELLOW, tail, 1.7, 6.3, 'z', .16, 'a')
        m.box(PAINT, YELLOW, -4.3, 4.3, -16.0, -11.6, 4.3, 6.5, .18, 'b')
        m.panel(STRIPES, WHITE, [(-3.7, -18.42, 2.1), (3.7, -18.42, 2.1), (3.7, -18.42, 3.2), (-3.7, -18.42, 3.2)])
        if fine:
            m.panel(GRILLE, (.5, .5, .5), [(-2.2, -18.42, 3.6), (2.2, -18.42, 3.6), (2.2, -18.42, 5.8), (-2.2, -18.42, 5.8)])
            m.rod(RUST, (.62, .55, .50), (-3.0, -12.6, 6.4), (-3.0, -12.6, 8.6), .22, m.pick(10, 5), 'b')
            m.rod(DARK, IRON, (-3.0, -12.6, 6.4), (-3.0, -12.6, 7.7), .36, m.pick(12, 5), 'b')
            for x in (-4.32, 4.32):
                a, b = (-15.4, -12.2) if x > 0 else (-12.2, -15.4)
                m.panel(SLOTS, tuple(c*.92 for c in YELLOW), [(x, a, 4.8), (x, b, 4.8), (x, b, 6.1), (x, a, 6.1)])
        if near:
            for x in (-4.0, 4.0):
                m.panel(DARK, (.62, .07, .05), [(x-.3, -18.3, 4.7), (x+.3, -18.3, 4.7), (x+.3, -18.3, 5.2), (x-.3, -18.3, 5.2)])
                m.box(DARK, IRON, x-.55, x+.55, 6.7, 6.95, 3.5, 4.1, .05)
                m.beam(DARK, IRON, (x*.5, 6.6, 3.7), (x, 6.8, 3.8), .15, .2)
                m.panel(BRIGHT, WHITE, [(x+.45, 6.96, 3.58), (x-.45, 6.96, 3.58), (x-.45, 6.96, 4.02), (x+.45, 6.96, 4.02)])
        # The cab, on its plinth in the middle of the chassis.
        m.cabin(YELLOW, -1.75, 1.75, -4.6, .4, 4.6, 9.4, PANE, .9, .35, rake=.7, front=1)
        # The boom: outer stage, inner stage, head, at the lift of its rams.
        foot, tip = np.array((0, -16.4, 7.7)), np.array((0, 9.0, 16.85))
        way = (tip-foot)/np.linalg.norm(tip-foot)
        up = np.array((0, -way[2], way[1]))
        m.rod(STEEL, (.40, .38, .36), (-2.0, *foot[1:]), (2.0, *foot[1:]), .55, m.pick(14, 6, 4), 'ab', .08)
        m.beam(PAINT, YELLOW, foot-way*1.0, foot+way*17.4, 2.3, 2.4, up, .18, '')
        m.beam(PAINT, YELLOW, foot+way*17.2, tip, 1.75, 1.8, up, .14, '')
        if fine:
            m.beam(DARK, IRON, foot+way*16.9+up*.01, foot+way*17.6+up*.01, 2.45, 2.56, up, .05, '')
        if near:
            for t in (1.5, 5.5, 11.0):  # Doubler plates and the hose track along the boom.
                m.beam(PAINT, YELLOW_DEEP, foot+way*t, foot+way*(t+.35), 2.4, 2.5, up, .04, '')
            m.beam(DARK, BLACK, foot+way*3+up*1.32, foot+way*16+up*1.32, .7, .26, up, .05, '')
            m.pipe(DARK, HOSE, [foot+way*16+up*1.4, foot+way*20+up*1.6, foot+way*25.4+up*1.1], .08, 5)
        # The head: cheek plates, the rotator, the spreader across the vehicle and its ends.
        for x in ((-1.05, 1.05) if fine else (0,)):
            w = .14 if fine else 1.1
            m.prism(PAINT, YELLOW, [(7.9, 17.6), (7.6, 15.9), (9.2, 14.2), (11.3, 14.2), (11.5, 15.6), (10.4, 18.1), (8.8, 18.1)], x-w, x+w, 'x', .06)
        m.rod(STEEL, (.40, .38, .36), (0, 10.2, 13.2), (0, 10.2, 15.4), .95, m.pick(16, 8, 5), 'b', .1)
        m.rod(PAINT, YELLOW_DEEP, (0, 10.2, 13.3), (0, 10.2, 14.0), 1.5, m.pick(18, 8, 5), 'b', .1)
        m.box(PAINT, YELLOW, -4.4, 4.4, 9.2, 11.2, 12.4, 13.4, .14, '')
        for s in (1, -1):
            if fine:
                for y in (9.65, 10.75):  # The telescoping arms.
                    m.box(PAINT, YELLOW_DEEP, *sorted((s*4.3, s*6.1)), y-.3, y+.3, 12.55, 13.2, .06)
            m.box(PAINT, YELLOW, *sorted((s*5.85, s*6.65)), 7.2, 13.2, 12.3, 13.3, .12, '')
            if near:
                for y in (7.55, 12.85):
                    m.box(STEEL, (.36, .34, .32), *sorted((s*6.0, s*6.55)), y-.3, y+.3, 11.9, 12.4, .05)
                    m.beam(PAINT, YELLOW, (s*6.6, y, 12.9), (s*6.62, y, 11.5), .5, .12, (0, 1, 0), .02, 'f')
    return m


def pane(m, corners, out, seats):
    """A cab's window: the dark of the cab with the seats' backs in it, and near by the glass over it."""
    if m.lod:
        m.panel(GLASS, (.62, .39, .38), corners)  # Smoke: the material's own teal taken out.
        return
    m.panel(DARK, (.075, .08, .085), corners)
    axis, z0 = 0 if out[1] else 1, min(p[2] for p in corners)
    for middle in seats:
        for half, low, high in ((.62, 0, 1.25), (.32, 1.3, 1.75)):  # A seat's back and its head rest.
            quad = [np.array(p, float)+np.multiply(out, .008) for p in corners[:1]*4]
            lean = (corners[2][1]-corners[0][1])/(corners[2][2]-corners[0][2]) if out[1] else 0
            for q, (a, b) in zip(quad, ((-half, low), (half, low), (half, high), (-half, high))):
                q[axis], q[2] = middle+a, z0+b
                if out[1]:
                    q[1] = min(p[1] for p in corners if p[2] == max(p[2] for p in corners)) - lean*(max(p[2] for p in corners)-z0-b)+.008
            facing = np.cross(quad[1]-quad[0], quad[3]-quad[0]) @ np.array(out)
            m.panel(DARK, (.20, .20, .21), quad if facing > 0 else quad[::-1])
    m.panel(PANES, WHITE, [tuple(np.array(p)+np.multiply(out, .03)) for p in corners])


def yard_truck(lod):
    """A cab-over container truck, its cab to +y: three axles under a skeletal frame that carries a container."""
    m = Machine(lod)
    m.dust = (3.0, .4, (.42, .38, .33))
    near, fine = lod == 0, lod < 2
    white, blue, frame = (.80, .79, .74), (.17, .22, .32), (.15, .16, .18)
    for s in (1, -1):
        m.tyre(s*2.42, 8.17, 1.485, 1.0, s, (.62, .62, .60), 18)
        for y in (-2.56, -6.09):
            m.tyre(s*2.2, y, 1.485, 1.6, s, (.62, .62, .60), 18)
            if fine:  # Mudguards over the drive axles.
                guard = [(y+1.75*math.cos(a), 1.485+1.75*math.sin(a)) for a in (math.radians(d) for d in range(25, 156, m.pick(26, 65)))]
                m.prism(DARK, BLACK, guard+[(p, z+.1) for p, z in guard[::-1]], *sorted((s*1.45, s*3.0)), 'x', 0)
        m.beam(DARK, frame, (s*1.05, -8.1, 2.85), (s*1.05, 11.4, 2.85), .4, .9, omit='', cut=.05)
        # The container's bed: outer rails with twist locks.
        m.box(DARK, blue, *sorted((s*2.35, s*2.75)), -8.2, 5.2, 3.45, 3.9, .06, '')
        if near:
            for y in (-7.7, 4.7):
                m.box(STEEL, (.40, .38, .36), *sorted((s*2.4, s*2.95)), y-.35, y+.35, 3.4, 3.95, .05)
            m.rod(DARK, frame, (s*2.2, 1.0, 2.35), (s*2.2, 4.4, 2.35), .75, 12, 'ab', .12)
            m.box(DARK, frame, *sorted((s*1.3, s*2.6)), 5.0, 5.9, 2.0, 3.1, .08)
        elif fine:
            m.box(DARK, frame, *sorted((s*1.4, s*2.95)), 1.0, 4.4, 1.65, 3.05, 0)
    for y in m.pick((-7.7, -4.3, -.8, 2.2, 4.7), (-7.7, -.8, 4.7), (-7.7, 4.7)):
        m.box(DARK, blue, -2.4, 2.4, y-.25, y+.25, 3.3, 3.8, .05, 'lr')
    m.box(DARK, frame, -2.6, 2.6, -8.3, -8.05, 1.55, 2.3, .06, '')
    if fine:
        m.panel(STRIPES, WHITE, [(-2.5, -8.32, 1.6), (2.5, -8.32, 1.6), (2.5, -8.32, 2.2), (-2.5, -8.32, 2.2)])
        for x in (-2.1, 2.1):
            m.panel(DARK, (.60, .07, .05), [(x-.35, -8.21, 2.6), (x+.35, -8.21, 2.6), (x+.35, -8.21, 2.95), (x-.35, -8.21, 2.95)])
            m.beam(DARK, frame, (x, -8.12, 2.2), (x, -8.12, 3.4), .8, .12, (0, 1, 0))
    # The cab: a raked screen over a painted nose, a dark skirt and bumper.
    side = [(12.5, 3.35), (12.62, 4.9), (12.0, 7.7), (11.3, 8.75), (6.5, 8.75), (6.5, 3.35)]
    m.prism(COACH, white, rounded(side[::-1], (0, .15, .35, .3, .1, 0), 2) if near else side[::-1], -2.95, 2.95, 'x', .22)
    m.prism(DARK, blue, [(12.55, 1.55), (12.66, 3.45), (6.4, 3.45), (6.4, 3.0), (9.6, 3.0), (9.95, 1.95), (10.05, 1.55)][::-1], -2.97, 2.97, 'x', .1)
    if fine:
        glass = [(-2.55, 12.66, 5.05), (2.55, 12.66, 5.05), (2.45, 12.06, 7.6), (-2.45, 12.06, 7.6)][::-1]
        pane(m, [(x, y+.03, z) for x, y, z in glass], (0, 1, 0), (-1.35, 1.35))
        for s in (1, -1):
            window = [(12.1, 5.1), (11.55, 7.55), (8.0, 7.55), (8.0, 5.1)]
            ring = [(s*2.975, y, z) for y, z in window]
            pane(m, ring if s > 0 else ring[::-1], (s, 0, 0), (9.1,))
            if near:
                for y in (7.75, 11.9):
                    m.box(DARK, BLACK, *sorted((s*2.95, s*2.985)), y-.03, y+.03, 3.5, 5.0 if y > 11 else 7.7, 0)
                m.box(DARK, IRON, *sorted((s*2.95, s*3.04)), 8.0, 8.5, 4.6, 4.75, .02)
                m.box(PLATE, (.4, .4, .41), *sorted((s*2.6, s*3.05)), 10.2, 11.5, 1.75, 1.9, .03)
        m.panel(DARK, BLACK, [(1.9, 12.62, 3.6), (-1.9, 12.62, 3.6), (-1.9, 12.655, 4.6), (1.9, 12.655, 4.6)])
        m.box(COACH, white, -2.7, 2.7, 11.75, 12.35, 7.95, 8.15, .05, '')
        m.box(DARK, frame, -2.3, 2.3, 5.95, 6.45, 3.4, 7.9, .1, '')
    if near:
        for z in (3.8, 4.1, 4.4):
            m.box(DARK, GREY, -1.85, 1.85, 12.62, 12.7, z-.05, z+.05, .02)
        for x in (-2.3, 2.3):
            m.box(DARK, IRON, x-.5, x+.5, 12.55, 12.7, 2.5, 3.0, .04)
            m.panel(BRIGHT, WHITE, [(x+.42, 12.71, 2.56), (x-.42, 12.71, 2.56), (x-.42, 12.71, 2.94), (x+.42, 12.71, 2.94)])
        for x in (-.9, .9):
            m.beam(DARK, BLACK, (x, 12.72, 5.15), (x+.9, 12.4, 6.6), .05, .05)
        m.rod(DARK, (.85, .42, .06), (-1.6, 9.0, 8.75), (-1.6, 9.0, 9.2), .24, 10, 'b', .06)
        m.rod(RUST, (.62, .55, .50), (2.1, 6.2, 7.8), (2.1, 6.2, 9.3), .16, 8, 'b')
    for s in (1, -1):  # The mirrors, the truck's widest point at every level.
        m.box(DARK, BLACK, *sorted((s*2.98, s*3.52)), 11.75, 12.05, 5.7, 7.5, .06, '')
        if fine:
            m.beam(DARK, BLACK, (s*2.7, 11.9, 7.65), (s*3.3, 11.9, 7.4), .08, .08)
    return m


# -- Port cranes ------------------------------------------------------------------------------------

CHORD, LOW, HIGH, BAY = 2.4, 40.7, 44.5, 4.5  # The boom's girder: chords this far out and up, a frame every bay.


def girder(m, y0, y1):
    """The quay crane's boom from y0 to y1: rails on two box chords, a lattice up to the upper pair. The crane's own
    length and the segment over the next hex meet in one line."""
    near, fine = m.lod == 0, m.lod < 2
    bays = round((y1-y0)/BAY)
    for s in (1, -1):
        m.box(PAINT, YELLOW, s*CHORD-.35, s*CHORD+.35, y0, y1, LOW-.3, LOW+.3, .07, '')
        m.box(PAINT, YELLOW, s*CHORD-.28, s*CHORD+.28, y0, y1, HIGH-.25, HIGH+.25, .06, '')
        if near:
            m.box(STEEL, (.42, .40, .38), s*CHORD-.1, s*CHORD+.1, y0, y1, LOW+.29, LOW+.45, 0, 'bfk')
        for k in range(bays+1):
            y = y0+k*BAY
            if fine or k % 2 == 0:
                m.beam(PAINT, YELLOW, (s*CHORD, y, LOW+.2), (s*CHORD, y, HIGH-.2), .3, .3, (0, 1, 0))
            if k < bays and (fine or k % 2 == 0):
                step = BAY if fine else 2*BAY
                rise = k % 2 == 0
                m.beam(PAINT, YELLOW, (s*CHORD, y, LOW if rise else HIGH), (s*CHORD, min(y+step, y1), HIGH if rise else LOW), .26, .26, (1, 0, 0))
    for k in range(0, bays+1, m.pick(1, 1, 4)):
        for z in (LOW, HIGH):
            m.beam(PAINT, YELLOW, (-CHORD, y0+k*BAY, z), (CHORD, y0+k*BAY, z), .3, .3)
        if near and k < bays:
            m.beam(PAINT, YELLOW, (-CHORD, y0+k*BAY, HIGH), (CHORD, y0+(k+1)*BAY, HIGH), .2, .2)


def crane_boom(lod):
    """The quay crane's boom where it reaches over the next hex, at the crane's own height."""
    m = Machine(lod)
    girder(m, -36, 36)
    if lod == 0:  # The walkway beside the girder, its floodlights.
        walkway(m, -36, 36, 1)
        for y in (-22, 0, 22):
            floodlight(m, 0, y, LOW-.2)
        for x in (-1.75, 1.75):  # The tip's buffers.
            m.rod(DARK, BLACK, (x, 35.3, LOW+.75), (x, 36.17, LOW+.75), .22, 8, 'b')
    return m


def walkway(m, y0, y1, side):
    """A grating along the girder's low chord with a handrail."""
    m.box(PLATE, (.40, .40, .41), *sorted((side*1.15, side*2.1)), y0, y1, LOW+.42, LOW+.5, .02, 'b')
    m.railing(YELLOW_DEEP, [(side*1.15, y0+.3, LOW+.5), (side*1.15, y1-.3, LOW+.5)], 2.0, .06, 4.5)


def floodlight(m, x, y, z):
    """A floodlight under a beam, lit after dark."""
    m.box(DARK, IRON, x-.4, x+.4, y-.25, y+.25, z-.5, z, .05)
    m.panel(FLOOD, (1, .97, .9), [(x-.34, y+.2, z-.51), (x+.34, y+.2, z-.51), (x+.34, y-.2, z-.51), (x-.34, y-.2, z-.51)])


def cable_reel(m, p, axis, radius):
    """The reel that takes up a crane's power cable, standing on its sill."""
    m.turned(DARK, IRON, [(-.3, 0), (-.3, radius)]+m.pick([(-.18, radius), (-.18, .8), (.18, .8), (.18, radius)], [])+[(.3, radius), (.3, 0)], m.pick(20, 8), p, axis)


def spreader(m, z, long=6.25, half=2.4, along='x'):
    """A crane's spreader at height z, its length along `along`: a frame, its corner locks, the head block with the
    sheaves of the four falls."""
    def box(material, colour, a0, a1, b0, b1, z0, z1, cut, omit='b'):
        sides = (a0, a1, b0, b1) if along == 'x' else (b0, b1, a0, a1)
        m.box(material, colour, *sides, z0, z1, cut, omit)
    for s in (1, -1):
        box(PAINT, YELLOW, -long, long, s*half-.25, s*half+.25, z, z+.6, .06)
        box(PAINT, YELLOW, s*long-.3, s*long+.3, -half-.4, half+.4, z-.02, z+.64, .07)
        if m.lod < 2:
            box(PAINT, YELLOW, s*1.6-.3, s*1.6+.3, -half, half, z+.05, z+.62, .06)
            for t in (1, -1):
                box(STEEL, (.36, .34, .32), s*(long-.1)-.35, s*(long-.1)+.35, t*(half+.2)-.3, t*(half+.2)+.3, z-.55, z+.05, .05, '')
                if m.lod == 0:
                    box(DARK, IRON, s*1.55-.3, s*1.55+.3, t*1.5-.35, t*1.5+.35, z+.6, z+1.15, .08)


def quay_crane(lod):
    """A ship-to-shore gantry crane, its boom to +y: a portal on rail bogies, the machinery house behind, a trolley with
    its cab and a container on the spreader, the apex that holds the stays."""
    m = Machine(lod)
    m.dust = (6.0, .3, (.42, .38, .33))
    near, fine = lod == 0, lod < 2
    for y in (6.0, 24.0):
        for s in (1, -1):
            x = s*8.5
            # The bogies: two balance beams over four rail wheels.
            m.prism(PAINT, YELLOW, [(x-2.4, m.pick(.75, .75, .1)), (x+2.4, m.pick(.75, .75, .1)), (x+1.7, 1.9), (x+.8, 2.3), (x-.8, 2.3), (x-1.7, 1.9)], y-.85, y+.85, 'y', .1)
            if fine:
                for k in (-1.65, -.55, .55, 1.65):
                    m.rod(STEEL, (.36, .33, .30), (x+k, y-1.0, .52), (x+k, y+1.0, .52), .52, m.pick(12, 6), 'ab')
                m.panel(STRIPES, WHITE, [(x-2.3, y-.87, .85), (x+2.3, y-.87, .85), (x+1.75, y-.87, 1.75), (x-1.75, y-.87, 1.75)])
                m.panel(STRIPES, WHITE, [(x+2.3, y+.87, .85), (x-2.3, y+.87, .85), (x-1.75, y+.87, 1.75), (x+1.75, y+.87, 1.75)])
            # The legs: box columns, narrower at the head.
            m.box(PAINT, YELLOW, x-.85, x+.85, y-.85, y+.85, 2.2, 40.0, .14, 'tb', (x-.62, x+.62, y-.68, y+.68))
            if near:
                for z in (12.5, 20.5, 28.5):  # Flange joints.
                    m.box(PAINT, YELLOW_DEEP, x-.95, x+.95, y-.95, y+.95, z-.12, z+.12, .04, '')
        m.box(PAINT, YELLOW, -8.5, 8.5, y-.6, y+.6, 2.3, 3.8, .12, 'lr')
        m.box(PAINT, YELLOW, -9.15, 9.15, y-.65, y+.65, 39.2, 40.9, .12, '')
    for s in (1, -1):
        x = s*8.5
        m.box(PAINT, YELLOW, x-.65, x+.65, 5.0, 25.0, 39.3, 40.9, .12, '')
        m.box(PAINT, YELLOW, x-.55, x+.55, 6.2, 23.8, 10.2, 11.6, .1, 'fk')
        m.beam(PAINT, YELLOW, (x, 6.6, 11.5), (x, 23.4, 38.9), .62, .62, (1, 0, 0), .06)
        if fine:
            m.beam(PAINT, YELLOW, (x, 23.4, 11.5), (x, 15.0, 25.2), .5, .5, (1, 0, 0), .05)
        # The apex over the seaward legs, its struts and the stays.
        m.beam(PAINT, YELLOW, (x, 24.0, 40.7), (s*2.1, 20.3, 53.0), .8, .8, (0, 1, 0), .08)
        m.beam(PAINT, YELLOW, (x, 6.0, 40.7), (s*2.1, 19.7, 53.0), .62, .62, (0, 1, 0), .06)
        for y in (35.6, -8.6):
            m.beam(PAINT, YELLOW, (s*2.0, 20.0, 53.0), (s*CHORD, y, HIGH+.2), .3, .34, (1, 0, 0))
    m.box(PAINT, YELLOW, -2.75, 2.75, 19.3, 20.7, 52.3, 53.3, .12, '')
    if fine:
        m.rod(BEACON, (.62, .08, .06), (0, 20, 53.25), (0, 20, 53.5), .22, m.pick(8, 4), 'b')
        for y in (6.0, 24.0):  # Hangers from the portal's beams to the girder.
            for s in (1, -1):
                m.box(PAINT, YELLOW_DEEP, s*CHORD-.45, s*CHORD+.45, y-.5, y+.5, LOW-1.0, LOW-.1, .06, 'tb')
    girder(m, -9.0, 36.0)
    # The machinery house on the girder's tail.
    m.box(PAINT, PALE, -4.0, 4.0, -8.1, -.9, HIGH+.35, 49.0, .16, '')
    m.box(PAINT, GREY, -4.25, 4.25, -8.35, -.65, 48.95, 49.3, .1, '')
    if fine:
        for x in (4.03, -4.03):
            for y0, y1 in ((-7.4, -5.2), (-4.4, -2.2)):
                a, b = (y0, y1) if x > 0 else (y1, y0)
                m.panel(LOUVRE, (.62, .62, .60), [(x, a, 46.0), (x, b, 46.0), (x, b, 48.1), (x, a, 48.1)])
        m.panel(DARK, (.34, .37, .40), [(-.8, -.87, 45.0), (-1.9, -.87, 45.0), (-1.9, -.87, 47.6), (-.8, -.87, 47.6)])
        m.box(DARK, GREY, .6, 2.6, -5.8, -3.6, 49.25, 49.95, .1, 'b')
        m.box(PLATE, (.40, .40, .41), -4.9, 4.9, -9.0, 0, HIGH+.1, HIGH+.36, .04, '')
    if near:
        m.railing(YELLOW_DEEP, [(-4.85, -.1, HIGH+.36), (-4.85, -8.95, HIGH+.36), (4.85, -8.95, HIGH+.36), (4.85, -.1, HIGH+.36)], 2.0, .06, 2.8)
        walkway(m, 0, 36, 1)
        for x, y in ((0, 13.0), (0, 22.0), (-7.0, 6.0), (7.0, 6.0)):
            floodlight(m, x, y, 39.25 if y == 6.0 else LOW-.2)
        # The stair tower's ladders up a landward leg, a landing at each stage; the cable reel at its foot.
        for k, (z0, z1) in enumerate(((3.8, 12.6), (12.6, 20.6), (20.6, 28.6), (28.6, 39.2))):
            m.ladder(YELLOW_DEEP, (-9.75, 5.6+.8*(k % 2), z0), (-9.6, 5.6+.8*(k % 2), z1), (-1, 0, 0), .8, .85, .05)
            m.box(PLATE, (.40, .40, .41), -10.6, -9.2, 4.8, 7.2, z1-.1, z1, .02, '')
            m.railing(YELLOW_DEEP, [(-9.3, 4.85, z1), (-10.55, 4.85, z1), (-10.55, 7.15, z1), (-9.3, 7.15, z1)], 1.7, .05, 1.4, 1)
    if fine:
        cable_reel(m, (5.4, 6.0, 5.4), (0, 1, 0), 1.7)
    # The trolley on the low chords, the glazed cab under it, the falls and the spreader with its container.
    m.box(PAINT, GREY, -2.75, 2.75, 28.3, 32.7, 39.55, 40.4, .1, '')
    m.cabin(PALE, 1.5, 4.1, 28.9, 32.0, 36.5, 39.5, PANE, .55, .25, rake=.5, front=1)
    if fine:
        for y in (28.95, 32.05):
            m.rod(DARK, IRON, (-1.9, y, 39.35), (1.9, y, 39.35), .32, m.pick(10, 5), 'ab')
            for x in (-1.5, 1.5):
                m.beam(DARK, IRON, (x, y, 17.7), (x, y, 39.4), m.pick(.11, .16), m.pick(.11, .16))
    with m.at(0, 30.5):
        spreader(m, 17.05)
    return m


def yard_gantry(lift):
    """A rail-mounted yard gantry over the container rows, its girders along x; the tall one stands `lift` higher."""
    def build(lod):
        m = Machine(lod)
        m.dust = (6.0, .3, (.42, .38, .33))
        near, fine = lod == 0, lod < 2
        top = 44.5+lift
        for s in (1, -1):
            x = s*20.0
            m.box(PAINT, YELLOW, x-.75, x+.75, -7.9, 7.9, 1.25, 2.9, .14, '')
            for t in (1, -1):
                y = t*6.8
                m.prism(PAINT, YELLOW, [(y-1.7, m.pick(.7, .7, .1)), (y+1.7, m.pick(.7, .7, .1)), (y+1.2, 1.7), (y-1.2, 1.7)], x-.6, x+.6, 'x', .08, '')
                if fine:
                    for k in (-.95, .95):
                        m.rod(STEEL, (.36, .33, .30), (x-.75, y+k, .6), (x+.75, y+k, .6), .6, m.pick(14, 6), 'ab')
                    for e in (1, -1):
                        ring = [(x+e*.765, y-e*1.05, 1.45), (x+e*.765, y+e*1.05, 1.45), (x+e*.765, y+e*1.05, 2.7), (x+e*.765, y-e*1.05, 2.7)]
                        m.panel(STRIPES, WHITE, ring)
                # The legs, narrower at the foot; the brace that stiffens the end frame.
                m.box(PAINT, YELLOW, x-.6, x+.6, t*6.0-.65, t*6.0+.65, 2.8, top+.2, .12, 'tb', (x-.78, x+.78, t*6.45-.72, t*6.45+.72))
                m.beam(PAINT, YELLOW, (x, t*5.6, top*.52), (x, 0, top-2.4), .5, .5, (1, 0, 0), .05)
            m.box(PAINT, YELLOW, x-.5, x+.5, -5.8, 5.8, top*.5-.6, top*.5+.6, .1, 'fk')
            m.box(PAINT, YELLOW, x-.65, x+.65, -6.2, 6.2, top-2.6, top-1.0, .1, 'fk')
        for t in (1, -1):  # The girders with their trolley rails, stiffeners and walkways.
            y = t*6.5
            m.box(PAINT, YELLOW, -20.9, 20.9, y-.75, y+.75, top, top+3.0, .14, '')
            if fine:
                m.box(PLATE, (.40, .40, .41), -20.4, 20.4, *sorted((t*7.25, t*8.2)), top+2.2, top+2.32, .02, '')
                m.railing(YELLOW_DEEP, [(-20.4, t*8.15, top+2.3), (20.4, t*8.15, top+2.3)], 2.0, .07, 3.4)
            if near:
                m.box(STEEL, (.42, .40, .38), -20.3, 20.3, y-.12, y+.12, top+2.98, top+3.2, 0, 'b')
                for k in range(9):
                    px = -18.0+4.5*k
                    m.box(PAINT, YELLOW_DEEP, px-.08, px+.08, y-.82, y+.82, top-.05, top+2.9, .03, 't')
                for px in (-14.0, 0, 14.0):
                    floodlight(m, px, y, top)
        for x in (-20.3, 20.3):
            m.box(PAINT, YELLOW, x-.5, x+.5, -5.8, 5.8, top+.8, top+2.8, .1, 'fk')
        # The trolley: a frame across the girders, its hoist, the cab under it, the falls and the spreader.
        with m.at(-8.7):
            for x in (-2.0, 2.0):
                m.box(PAINT, GREY, x-.45, x+.45, -7.3, 7.3, top+3.15, top+3.95, .08, '')
            m.box(PAINT, GREY, -2.4, 2.4, -4.6, 4.6, top+3.3, top+3.9, .08, '')
            m.box(PAINT, PALE, -1.7, 1.7, -.5, 3.9, top+3.9, top+5.6, .14, 'b')
            if fine:
                m.rod(STEEL, (.36, .34, .32), (-1.6, -2.2, top+4.5), (1.6, -2.2, top+4.5), .65, m.pick(14, 6), 'ab')
                for x in (-1.5, 1.5):
                    for y in (-3.0, 3.0):
                        m.beam(DARK, IRON, (x, y, 38.9+lift), (x, y, top+3.4), m.pick(.11, .16), m.pick(.11, .16))
                for y in (-4.5, -2.4):
                    m.beam(DARK, IRON, (3.0, y, top-.3), (2.1, y, top+3.4), .2, .2)
            m.cabin(PALE, 1.7, 4.3, -4.9, -2.1, 41.5+lift, 44.3+lift, PANE, .55, .25, rake=-.35)
        with m.at(-8.7, 0, 0, rz=90):
            spreader(m, 37.85+lift)
        # The electrical house over one leg, the ladder up it, the cable reel at the sill.
        m.box(PAINT, PALE, 16.4, 20.6, -4.0, 4.0, top+2.9, top+5.5, .14, 'b')
        if fine:
            m.panel(LOUVRE, (.62, .62, .60), [(16.38, 3.0, top+3.6), (16.38, .6, top+3.6), (16.38, .6, top+5.0), (16.38, 3.0, top+5.0)])
            m.panel(DARK, (.34, .37, .40), [(16.38, -1.0, top+3.25), (16.38, -2.2, top+3.25), (16.38, -2.2, top+5.1), (16.38, -1.0, top+5.1)])
            m.box(PAINT, GREY, 16.2, 20.8, -4.2, 4.2, top+5.45, top+5.7, .08, '')
            m.ladder(YELLOW_DEEP, (19.2, 6.0, 2.9), (19.0, 6.4, top), (-1, 0, 0), .8, .85, .055)
            cable_reel(m, (20.0, 0, 4.5), (1, 0, 0), 1.6)
        if near:
            for z in (top*.33, top*.66):
                m.box(PLATE, (.40, .40, .41), 18.0, 19.3, 5.2, 7.2, z-.1, z, .02, '')
                m.railing(YELLOW_DEEP, [(19.2, 5.25, z), (18.05, 5.25, z), (18.05, 7.15, z), (19.2, 7.15, z)], 1.7, .05, 1.4, 1)
        return m
    return build


# -- Under a mobile structure -----------------------------------------------------------------------
# What the game stands under each hex of one (BoardFeatures#structure), its front to +y. What meets the body stays within
# 18 of the hex's middle, so that it is under it whatever the hex's outline.

HULL = 'structures/turret/turret-paint'  # As the structure's own armour (tools/buildings/mobile_structures.py).
RIG, RIG_DARK = (.34, .35, .36), (.21, .22, .23)
DOWNWASH = STEEL+'#emission-0.62-0.84-1'  # Lit day and night, as the flames, from the nozzle to the tip.
FLAMES = [STEEL+'#emission-'+glow for glow in ('1-0.82-0.5', '0.9-0.34-0.09', '0.3-0.06-0.02')]


def mobile_tracks(lod):
    """A tracked structure's undercarriage, two levels high: two long crawler tracks under their fenders and skirts, the
    chassis between them with its bolster, a slewing ring and king-pin drum, four levelling jacks, the mount's flange."""
    m = Machine(lod)
    m.dust = (10.0, .5, SOIL)
    near, fine = lod == 0, lod < 2
    for side in (False, True):
        with m.at(mirror=side):
            m.track([(-16, 11, 10.2), (16, 11, 10.2)], 7, 19, 46, .55, grouser=.25)
            wheels = [(-16, 11, 9.7), (16, 11, 9.7), *((-7.35+4.9*k, 3.15, 2.35) for k in range(4))]
            for k, (y, z, r) in enumerate(wheels if fine else wheels[:2]):
                n = m.pick(24, 12, 8) if k < 2 else m.pick(14, 8)
                dish = [(0, r), (.55, r), (.55, r*.82), (.12, r*.74), (.12, r*.38), (.62, r*.30), (.62, 0)] if k < 2 else [(0, r), (.55, r), (.12, r*.72), (.12, r*.36), (.55, r*.28), (.55, 0)]
                m.turned(STEEL, (.37, .39, .34), dish if near else [(.55, r), (.1, r*.6), (.4, 0)] if fine else [(.3, r), (.3, 0)], n, (17.75+(.3 if k > 1 else 0), y, z), (1, 0, 0))
                if near:
                    for t in range(8 if k < 2 else 0):
                        a = math.tau*t/8
                        m.rod(DARK, IRON, (17.9, y+r*.55*math.cos(a), z+r*.55*math.sin(a)), (18.2, y+r*.55*math.cos(a), z+r*.55*math.sin(a)), .42, 5, 'b')
            if fine:  # The roller frame behind the wheels.
                m.prism(PAINT, RIG, [(-9.5, 5.0), (9.5, 5.0), (7.0, 13.5), (-7.0, 13.5)], 17.1, 18.0, 'x', .15, 'a')
            # The fender over the track, bent down at its ends, and the skirt in its plates.
            m.prism(HULL, WHITE, [(-27, 18.6), (-24.2, 22.4), (24.2, 22.4), (27, 18.6), (27, 19.2), (24.5, 23), (-24.5, 23), (-27, 19.2)][::-1], 6.6, 19.3, 'x', .12, '')
            cuts = m.pick((-25, -12.7, 0, 12.7, 25), (-25, 0, 25), (-25, 25))
            for a, b in zip(cuts, cuts[1:]):
                gap = .14 if fine else 0
                low = [max(-21, a+gap), min(21, b-gap)]
                m.prism(HULL, (.93, .94, .95), [(a+gap, 23), (low[0], 11), (low[1], 11), (b-gap, 23)], 19.25, 20.2, 'x', .18, 'a')
                if near:
                    for y in (a+(3.2 if a == -25 else 1.4), b-(3.2 if b == 25 else 1.4)):
                        for z in (15.4, 21.4):
                            m.rod(STEEL, (.50, .50, .49), (20.2, y, z), (20.2+.18, y, z), .34, 5, 'b')
                    m.box(PAINT, RIG_DARK, 20.12, 20.3, (a+b)/2-1.3, (a+b)/2+1.3, 19.4, 19.9, .05, 'l')
    # The chassis: a deep box between the tracks, its end plates with their tow points and lamps, the bolster over it.
    m.box(PAINT, RIG_DARK, -6.5, 6.5, -16, 16, 6, 23, .3, 'b')
    if fine:
        for way in (1, -1):
            y = way*16
            m.box(PAINT, RIG, -4.6, 4.6, *sorted((y, y+way*.8)), 9.0, 15.5, .2, 'f' if way > 0 else 'k')
            if near:
                for x in (-3, 3):
                    m.pipe(STEEL, (.45, .45, .44), [(x-.8, y+way*.8, 10.4), (x-.8, y+way*2.1, 10.4), (x+.8, y+way*2.1, 10.4), (x+.8, y+way*.8, 10.4)], .32, 6)
                m.panel(LOUVRE, (.40, .41, .42), [(way*4.8, y+way*.03, 17.2), (-way*4.8, y+way*.03, 17.2), (-way*4.8, y+way*.03, 21.6), (way*4.8, y+way*.03, 21.6)])
        for x in (-4.6, 4.6):
            m.box(DARK, IRON, x-.9, x+.9, 16.0, 16.9, 15.9, 17.0, .12, 'f')
            m.panel(FLOOD, (1, .97, .9), [(x+.65, 16.93, 16.1), (x-.65, 16.93, 16.1), (x-.65, 16.93, 16.8), (x+.65, 16.93, 16.8)])
    m.box(PAINT, RIG, -20.2, 20.2, -9, 9, 23, 25.4, .3, 'b')
    n = m.pick(36, 18, 10)
    m.turned(STEEL, (.36, .36, .36), [(25.4, 15.6), (27.0, 15.6), (27.6, 15.0), (27.6, 10.4)], n)
    m.turned(PAINT, RIG, [(27.6, 10.6), (33.6, 10.6)], n)
    m.turned(HULL, WHITE, [(33.6, 11.0), (33.6, 17.0), (36.0, 17.0), (36.0, 0)] if fine else [(33.6, 17.0), (36.0, 17.0), (36.0, 0)], n)
    if near:
        for k in range(16):
            a = math.tau*(k+.5)/16
            m.rod(STEEL, (.52, .52, .51), (14.0*math.cos(a), 14.0*math.sin(a), 27.6), (14.0*math.cos(a), 14.0*math.sin(a), 28.0), .42, 6, 'b')
        for k in range(12):
            with m.at(rz=30*k):  # The drum's ribs, gusseted out under the flange.
                m.prism(PAINT, RIG, [(10.5, 27.7), (11.3, 27.7), (11.3, 31.0), (15.8, 33.55), (10.5, 33.55)], -.2, .2, 'y', 0, '')
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = (sx*17.5, sy*6.5, 25.4)
            m.ram(foot, (sx*11, sy*11, 33.6), 1.3, .55, (.24, .25, .26), 14)
            if fine:
                m.box(PAINT, RIG_DARK, foot[0]-1.9, foot[0]+1.9, foot[1]-1.7, foot[1]+1.7, 25.3, 26.5, .15, 'b')
    return m


def mobile_jets(lod):
    """A flying structure's lift jets, one level high: a ducted fan hung by its gearbox, its downwash under it, and three
    vectoring thrusters round it, each in its gimbal on a pylon of its own, their flames thin, bright at the nozzle and
    dim at the tip."""
    m = Machine(lod)
    near, fine = lod == 0, lod < 2
    n, small = m.pick(36, 16, 8), m.pick(16, 8, 5)
    m.turned(DOWNWASH, WHITE, [(0, 5.4), (1.6, 6.9), (4.0, 9.2)], n)
    if fine:
        m.turned(STEEL, RIG_DARK, [(4.0, 9.2), (4.0, 10.3)], n)
    m.turned(PAINT, RIG, [(4.0, 10.3), (4.5, 10.7), (7.2, 11.0)] if near else [(4.0, 10.3), (7.2, 11.0)], n)
    m.turned(HULL, WHITE, [(7.2, 11.0), (10.6, 11.0), (11.5, 10.4), (13.7, 5.4)] if fine else [(7.2, 11.0), (11.0, 11.0), (13.7, 5.4)], n)
    if fine:
        m.turned(STEEL, (.42, .43, .43), [(7.0, 11.0), (7.05, 11.12), (7.55, 11.12), (7.6, 11.0)] if near else [(7.05, 11.0), (7.3, 11.1), (7.6, 11.0)], n)
        for k in range(12):  # Intakes round the fairing, ribs between them.
            with m.at(rz=30*k+15):
                m.panel(LOUVRE, (.36, .37, .38), [(9.93, -1.7, 11.78), (9.93, 1.7, 11.78), (7.05, 1.15, 13.06), (7.05, -1.15, 13.06)])
        for k in range(m.pick(12, 0)):
            with m.at(rz=30*k):
                m.prism(PAINT, RIG, [(11.0, 8.2), (11.35, 8.4), (11.3, 10.7), (10.55, 11.9), (6.2, 13.75), (5.6, 13.4), (10.3, 11.4), (11.0, 10.4)], -.16, .16, 'y', 0, '')
    m.turned(PAINT, RIG_DARK, [(13.4, 5.5), (15.0, 5.5), (15.3, 5.0), (16.6, 5.0)] if fine else [(13.4, 5.4), (16.6, 5.2)], n)
    m.turned(HULL, WHITE, [(16.6, 5.0), (16.6, 8.0), (18.0, 8.0), (18.0, 0)] if fine else [(16.6, 8.0), (18.0, 8.0), (18.0, 0)], n)
    for k in range(3):
        a = math.pi/2+math.tau*k/3
        cx, cy = 16*math.cos(a), 16*math.sin(a)
        m.turned(FLAMES[0], WHITE, [(3.5, 1.02), (5.0, 1.4), (5.05, 2.2)], small, (cx, cy, 0))
        m.turned(FLAMES[1], WHITE, [(1.9, .55), (3.5, 1.02)], small, (cx, cy, 0))
        if fine:
            m.turned(FLAMES[2], WHITE, [(.3, .06), (1.9, .55)], small, (cx, cy, 0))
        with m.at(cx, cy, 0, rz=math.degrees(a)):
            m.turned(STEEL, RIG_DARK, [(5.0, 2.2), (5.0, 2.55), (6.4, 3.05)], small)
            if near:  # The nozzle's petals.
                for t in range(10):
                    with m.at(rz=36*t):
                        m.beam(STEEL, (.40, .37, .35), (2.62, 0, 4.95), (3.12, 0, 6.5), 1.1, .14, (1, 0, 0), 0, 'f')
            m.turned(PAINT, RIG, [(6.4, 3.25), (7.0, 3.4), (10.2, 3.4), (11.6, 2.7), (12.2, 1.7)] if near else [(6.4, 3.3), (10.6, 3.4), (12.0, 1.8)] if fine else [(6.4, 3.3), (12.0, 2.6)], small)
            m.turned(STEEL, (.42, .43, .43), [(9.0, 3.5), (9.0, 3.9), (10.2, 3.9), (10.2, 3.4)] if fine else [(9.0, 3.9), (10.4, 3.9), (11.4, 2.6)], small)
            m.turned(PAINT, RIG_DARK, [(11.8, 1.7), (16.6, 1.7)], m.pick(14, 8, 4))
            m.turned(HULL, WHITE, [(16.6, 1.7), (16.6, 3.4), (18.0, 3.4), (18.0, 0)] if fine else [(16.6, 3.4), (18.0, 3.4), (18.0, 0)], small)
            if fine:
                for y in (-1, 1):  # The gimbal's arms, up the pylon.
                    m.beam(PAINT, RIG, (0, y*3.7, 9.6), (0, y*1.9, 14.6), 1.1, .7, (1, 0, 0), .08, '')
                m.pipe(DARK, IRON, [(-9.5, .9, 14.4), (-6.5, .9, 15.4), (-1.5, .9, 15.4)], .42, m.pick(8, 4))
            if near:
                m.pipe(DARK, (.44, .16, .12), [(-9.5, -.9, 14.2), (-6.5, -.9, 15.0), (-3.0, -.9, 14.6), (-2.2, -.9, 11.6)], .24, 6)
                for z in (12.6, 13.6, 14.6):
                    m.turned(PAINT, RIG, [(z, 1.7), (z, 1.95), (z+.4, 1.95), (z+.4, 1.7)], 14)
    return m
