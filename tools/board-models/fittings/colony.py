"""Lunar colony fittings (data/models/board/scenery/colony). What stands against a facade has its back on y = 0 and looks
along +y."""
import math

from shapes import (COMMON, CONCRETE, DARK, GALVANISED, GREY, HAZARD, LAMP, PAINT, PALE, RED_LAMP, bent,
                     fan, finish, flange, lattice, louvre, tint, unit, vessel)


def facing(x0, x1, y, z0, z1):
    """A panel's corners on a wall that looks along +y, its lower left seen from outside first."""
    return [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]


def section(p, look, outline, y0, y1, **how):
    """A section (x, z), from its left foot over its top to its right foot, run along y; `bevel` cuts its front edge."""
    with p.at(0, y0, 0, tilt=-90):
        p.prism(look, [(x, -z) for x, z in outline], 0, y1-y0, **how)


def ladder_cage(p):
    """A caged ladder two storeys up a facade: rungs between two stringers on wall brackets, safety hoops round it."""
    steel, cage = tint(GALVANISED, .62, .63, .64), tint(PAINT, .60, .46, .13)
    for x in (-.95, .95):
        p.tube(steel, [(x, 1.15, 0), (x, 1.15, 36.0)], .18, 4, caps=False, keep=True)
        for z in range(3, 36, 12 if p.level else 6):
            p.box(steel, x-.14, x+.14, .4, 1.05, z-.14, z+.14, omit='fk', upto=1, keep=True)
    if p.level < 2:
        gap = 1.2 if not p.level else 2.4
        for k in range(int(35/gap)):
            z = .9+k*gap
            p.tube(steel, [(-.95, 1.15, z), (.95, 1.15, z)], .1, 4, caps=False, keep=True)
    steps = 7 if not p.level else 4
    hoop = [(-1.62*math.cos(math.pi*k/steps), 1.15+1.55*math.sin(math.pi*k/steps)) for k in range(steps+1)]
    for z in range(8, 37, 4) if p.level < 2 else (8, 36):
        p.tube(cage, [(x, y, z) for x, y in hoop], .09 if not p.level else .11, 4 if not p.level else 3, caps=False, keep=True)
    for a in (40, 65, 90, 115, 140) if not p.level else (45, 90, 135):
        x, y = 1.58*math.cos(math.radians(a)), 1.15+1.51*math.sin(math.radians(a))
        p.tube(cage, [(x, y, 8), (x, y, 36.0)], .08 if not p.level else .13, 4 if not p.level else 3, caps=False, keep=True)


def light_mast(p):
    """A lattice mast with two flood lamps looking along +y and a red obstruction light."""
    steel = tint(GALVANISED, .64, .65, .67)
    p.box(tint(CONCRETE, .72), -1.25, 1.25, -1.08, 1.08, 0, .3, .08)
    feet = [(-.95, -.75, .3), (.95, -.75, .3), (0, .85, .3)]
    lattice(p, steel, feet, [(x*.42, y*.42, 21.6) for x, y, _ in feet], 9, .16, .07)
    p.box(tint(DARK, .30), -.55, .55, -.5, .5, 21.4, 21.9, .06)
    p.tube(steel, [(-1.5, -.1, 22.0), (1.5, -.1, 22.0)], .14, 6, keep=p.level < 2)
    for x in (-.9, .9):
        with p.at(x, .1, 22.3, tilt=-14):
            p.box(DARK, -.68, .68, -.45, .5, -.55, .55, .1, omit='')
            p.quad(LAMP, facing(-.56, .56, .53, -.42, .42))
            for k in range(3):
                p.box(DARK, -.4+k*.35, -.3+k*.35, -.62, -.45, -.4, .4, upto=0)
    p.lathe(tint(DARK, .25), [(.3, 21.9), (.3, 22.95)], 10)
    p.lathe(RED_LAMP, [(.34, 22.95), (.34, 23.4), (.18, 23.6)], 10)


def pipe_run(p):
    """Three service pipes along a facade, hung on wall channels: a lagged main, a flanged line with its valve, a gas
    line."""
    steel, channel = tint(GALVANISED, .78, .79, .80), tint(GALVANISED, .46, .47, .49)
    pipes = ((6.22, .64, tint(PALE, .80, .80, .77)), (7.8, .52, steel), (9.4, .42, tint(PAINT, .58, .42, .13)))
    for z, radius, look in pipes:
        p.tube(look, [(-12, 1.4, z), (12, 1.4, z)], radius, 14)
    for x in (-10.8, -6, 0, 6, 10.8):  # Lagging joints, flanges, couplings.
        flange(p, tint(PALE, .56, .56, .54), x, 1.4, 6.22, .68, 'x', .22, 14)
    for x in (-6.2, -1.4, 1.4, 6.2):
        flange(p, tint(GREY, .40, .42, .44), x, 1.4, 7.8, .76, 'x', .36, 14, upto=1)
    for x in (-4.6, 4.6):
        flange(p, tint(PAINT, .44, .32, .10), x, 1.4, 9.4, .52, 'x', .6, 12)
    p.tube(tint(GREY, .40, .42, .44), [(-1.2, 1.4, 7.8), (1.2, 1.4, 7.8)], .68, 12, upto=1)  # The valve.
    with p.at(0, 1.4, 7.8, tilt=-90):
        p.lathe(steel, [(.2, .5), (.2, .8)], 8, upto=0)
        p.lathe(tint(PAINT, .58, .15, .10), [(.75, .75), (.75, .93), (.5, .93), (.5, .75)], 12, caps='bt', upto=1)
    for x in (-9, -3, 3, 9):
        p.box(channel, x-.3, x+.3, 0, .55, 5.3, 9.9, .06)
        for z, radius, _ in pipes:
            p.box(channel, x-.22, x+.22, .5, 2.05, z-radius-.28, z-radius, omit='f', upto=1)
            p.tube(channel, [(x-.13, 1.4, z), (x+.13, 1.4, z)], radius+.07, 12, caps=False, upto=0)


def radiator(p):
    """A heat radiator: three finned panels edge-on to the sky between header pipes, in end frames on a concrete plinth."""
    steel, white = tint(GREY, .46, .48, .51), tint(PALE, .84, .84, .82)
    fins = finish(COMMON+'corrugated-painted', 6, (.86, .86, .84))
    p.box(tint(CONCRETE, .72), -13, 13, -2.8, 2.8, 0, .5, .12)
    for x in (-8.0, 0.0, 8.0):
        p.box(tint(white, .70, .70, .68), x-3.5, x+3.5, -.26, .26, 1.9, 10.1, .08, omit='')
        for side in (-1, 1):
            panel = facing(x-3.2, x+3.2, .30, 2.2, 9.8)
            p.quad(fins, panel if side > 0 else [(a, -b, c) for a, b, c in panel[1::-1]+panel[:1:-1]])
        for dx in (-2.4, 2.4):  # The stubs that feed it.
            for z0, z1 in ((1.4, 1.95), (10.05, 10.7)):
                p.tube(steel, [(x+dx, 0, z0), (x+dx, 0, z1)], .24, 8, caps=False, upto=1)
    for side in (-1, 1):
        x = side*12.4
        for y in (-1, 1):
            p.tube(steel, [(x, y*2.1, .5), (x, y*.42, 10.9)], .48, 4, keep=p.level < 2)
            p.box(tint(steel, .30), x-.55, x+.55, y*2.1-.6, y*2.1+.6, .5, .68, .04, upto=0)
        for z, half in ((4.2, 1.45), (7.8, .9)):
            p.box(steel, x-.18, x+.18, -half, half, z-.2, z+.2, omit='fk', upto=1)
        p.box(steel, x-.42, x+.42, -.8, .8, 10.5, 11.1, .08)
    for z, y in ((1.35, 0), (10.75, 0)):
        p.tube(tint(GALVANISED, .72, .73, .74), [(-12.2, y, z), (12.2, y, z)], .56, 12)
        for x in (-11.6, -4, 4, 11.6):
            flange(p, steel, x, y, z, .57 if z > 9 else .74, 'x', .3, 12)
    p.tube(tint(GALVANISED, .72, .73, .74), bent([(11.0, 0, 1.35), (11.0, 2.0, 1.35), (11.0, 2.0, .4)], .5), .42, 10, caps=False, upto=1)
    with p.at(11.0, 1.35, 1.7):
        p.lathe(tint(PAINT, .58, .15, .10), [(.62, .45), (.62, .6)], 12, caps='bt', upto=0)


def vent_unit(p):
    """An air handler against a facade: panelled casing on rails, a fan in its cowl and an intake on its front, its duct
    up the wall."""
    casing, trim = tint(GALVANISED, .62, .63, .65), tint(GALVANISED, .46, .47, .49)
    for y in (.9, 4.4):
        p.box(DARK, -3.8, 3.8, y-.4, y+.4, 0, .5, omit='bt', upto=2)
    p.box(casing, -3.9, 3.9, 0, 5.25, .45, 5.75, .12)
    p.box(casing, -4.0, 4.0, 0, 5.35, 5.6, 5.92, .06, omit='b', keep=True)
    p.box(trim, -4.0, 4.0, 0, 5.35, .45, .75, .06, upto=1)
    p.strip(trim, (-.95, 5.25, .7), (-.95, 5.25, 5.6), (0, 1, 0), .22, .06, upto=0)
    louvre(p, facing(-3.6, -1.3, 5.29, 1.5, 5.3), 9)
    p.box(HAZARD, -3.6, -1.3, 5.25, 5.31, .9, 1.35, omit='fb', upto=0)
    with p.at(1.4, 5.25, 3.2, tilt=-90):
        fan(p, 0, 0, 0, 1.75, casing, .5)
    for side in (-1, 1):  # Service doors in its ends.
        x = side*3.9
        for y0, y1 in ((.4, 2.5), (2.75, 4.85)):
            p.box(tint(casing, .54, .55, .57), min(x, x+side*.08), max(x, x+side*.08), y0, y1, 1.1, 5.2, .04, omit='r' if side < 0 else 'l', upto=0)
            p.box(DARK, min(x, x+side*.1)-.02, max(x, x+side*.1)+.02, y1-.35, y1-.2, 2.9, 3.6, omit='r' if side < 0 else 'l', upto=0)
    p.box(casing, -3.4, -1.4, 0, 2.0, 5.9, 12.0, .1)
    for z in (6.0, 8.0, 10.0):
        p.box(trim, -3.55, -1.25, 0, 2.15, z, z+.25, .05, upto=1)
    p.lathe(trim, [(.7, 5.9), (.7, 6.5), (1.05, 6.5), (1.05, 6.75), (.3, 7.05)], 12, 2.2, 3.0, upto=2)
    p.tube(tint(PALE, .7), bent([(.6, .5, 5.9), (.6, .5, 8.0), (.6, .1, 8.0)], .2), .2, 8, caps=False, upto=1)


def wall_tanks(p):
    """Two pressure bottles strapped to a facade: a manifold over their heads with its relief pipe, a gauge board."""
    steel, white = tint(GREY, .44, .46, .49), tint(PALE, .82, .82, .79)
    p.box(tint(CONCRETE, .72), -5.5, 5.5, 0, 5.3, 0, .5, .1)
    for side, code in ((-1, tint(PAINT, .20, .34, .43)), (1, tint(PAINT, .56, .40, .13))):
        x = side*2.9
        p.lathe(steel, [(1.95, .5), (1.95, 1.7)], 16, x, 2.75, caps='', upto=2)
        vessel(p, white, (x, 2.75, 1.0), (x, 2.75, 13.0), 2.4, 20, .5)
        p.lathe(code, [(2.43, 10.9), (2.43, 11.7)], 20, x, 2.75, caps='')
        for z in (3.4, 8.9):  # Straps, held to the wall.
            p.lathe(steel, [(2.40, z), (2.47, z), (2.47, z+.4), (2.40, z+.4)], 20, x, 2.75, caps='', upto=1)
            for dx in (-1.9, 1.9):
                p.box(steel, x+dx-.25, x+dx+.25, -.1, 1.6, z, z+.4, omit='f', upto=1)
        p.tube(steel, bent([(x, 2.75, 12.7), (x, 2.75, 14.1), (0, 2.75, 14.1)], .6), .26, 8, caps=False, upto=2)
        p.lathe(steel, [(.6, 12.95), (.6, 13.2)], 10, x, 2.75, upto=0)
        with p.at(x-side*1.3, 2.75, 14.1, tilt=-90):
            p.lathe(tint(PAINT, .58, .15, .10), [(.5, .35), (.5, .5)], 10, caps='bt', upto=0)
            p.lathe(steel, [(.1, .1), (.1, .4)], 6, upto=0)
    p.lathe(steel, [(.42, 13.6), (.42, 14.7), (.62, 14.7), (.62, 14.85), (.2, 15.0)], 10, 0, 2.75)
    p.box(tint(PAINT, .34, .38, .41), -.85, .85, .2, 1.1, 2.6, 6.4, .08, upto=1, omit='f')  # The gauge board.
    for z in (3.4, 4.5, 5.6):
        with p.at(0, 1.1, z, tilt=-90):
            p.lathe(PALE, [(.42, 0), (.42, .1)], 12, upto=0)
    p.tube(steel, [(0, .65, .5), (0, .65, 2.6)], .16, 6, caps=False, upto=0)


COLONY = {'ladder-cage': ladder_cage, 'light-mast': light_mast, 'pipe-run': pipe_run, 'radiator': radiator,
          'vent-unit': vent_unit, 'wall-tanks': wall_tanks}
