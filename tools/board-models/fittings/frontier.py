"""Frontier accessories: what stands about a settlement's modules (data/models/board/scenery/frontier)."""
import math

import numpy as np

from shapes import (COMMON, CONCRETE, DARK, GALVANISED, GREY, HAZARD, LAMP, PAINT, PALE, RED_LAMP, TAU, beacon, bent, drum, fan, finish,
                     lattice, louvre, solar_panel, tint, vessel)

PLATING = finish('structures/frontier/plating', 9)
CORRUGATED = finish(COMMON+'corrugated-painted', 9, (.34, .43, .52))
CANVAS = finish(CONCRETE[0], 40, (.36, .38, .29))
TIMBER = finish(COMMON+'timber-planks', 11, (.86, .82, .76))
ORANGE = tint(PAINT, .74, .30, .07)
FRAME = tint(GALVANISED, .70, .72, .74)
TEAL = tint(PAINT, .11, .33, .34)
TEAL_LAMP = finish(PAINT[0], 14, (.06, .42, .38), (.06, .42, .37))


def cabinet(p, x, y, wide=2.4, deep=1.6, tall=4.4):
    """An equipment cabinet: a plated case with a rain hood on a plinth, an orange stripe, louvres and a lit lamp on its
    door."""
    x0, x1, y0, y1 = x-wide/2, x+wide/2, y-deep/2, y+deep/2
    p.box(tint(CONCRETE, .68), x0-.05, x1+.05, y0-.05, y1+.05, 0, .35, upto=1)
    p.box(PLATING, x0, x1, y0, y1, .35 if p.level < 2 else 0, tall-.15, .06)
    p.box(FRAME, x0-.06, x1+.06, y0-.08, y1+.06, tall-.15, tall, .05, keep=p.level < 2)
    p.box(ORANGE, x0-.03, x1+.03, y0-.03, y1+.03, tall-1.0, tall-.62, omit='bt', upto=2)
    louvre(p, [(x0+.3, y0-.02, .8), (x1-.3, y0-.02, .8), (x1-.3, y0-.02, tall*.42), (x0+.3, y0-.02, tall*.42)], 6)
    p.box(TEAL_LAMP, x-.2, x+.2, y0-.1, y0, tall*.55, tall*.55+.4, omit='k', upto=2)
    p.box(DARK, x1-.42, x1-.3, y0-.1, y0, tall*.48, tall*.62, omit='k', upto=0)


def comms_mast(p):
    """A communications mast: a lattice tower on its footing, two microwave drums, a whip, a red lamp, its cabinet."""
    pale = tint(PALE, .82, .83, .82)
    p.box(tint(CONCRETE, .72), -2.6, 2.6, -2.6, 2.6, 0, .8, .15)
    feet = [(-2, -2, .8), (2, -2, .8), (2, 2, .8), (-2, 2, .8)]
    lattice(p, FRAME, feet, [(x*.3, y*.3, 32.0) for x, y, _ in feet], 9, .17, .075)
    for x, y, _ in feet:
        p.box(GALVANISED, x-.45, x+.45, y-.45, y+.45, .8, .95, upto=0)
    for z, turn in ((22.6, -30), (28.0, 40)):
        with p.at(0, 0, z, turn=turn-180, tilt=-90):
            p.tube(FRAME, [(0, 0, 0), (0, 0, .7)], .22, 6, keep=p.level < 2)
            p.lathe(tint(FRAME, .5), [(.5, .45), (1.7, .75), (2.0, 1.0)], 18, caps='b')
            p.lathe(pale, [(2.0, .95), (2.0, 1.75), (1.85, 1.86), (0, 1.95)], 18, caps='')
            p.lathe(ORANGE, [(2.03, 1.2), (2.03, 1.4)], 18, caps='', upto=0)
    p.box(FRAME, -.8, .8, -.8, .8, 31.9, 32.1, .05)
    p.tube(FRAME, [(0, 0, 32.0), (0, 0, 38.0)], .09, 5, keep=True)
    p.lathe(RED_LAMP, [(.34, 32.1), (.34, 32.6), (.18, 32.8)], 10)
    for dx in (-.28, .28):  # The feeder cables' ladder up one side.
        p.tube(tint(DARK, .12), [(dx, -2.02+.03, 1.2), (dx, -.62, 31.5)], .07, 4, caps=False, upto=0)
    cabinet(p, 4.4, 0)
    p.tube(tint(DARK, .16), bent([(3.3, 0, 1.2), (1.9, 0, 1.2), (1.9, 0, .8)], .2), .13, 6, caps=False, upto=0)


def cargo_container(p):
    """A steel cargo container on skids: corrugated walls in a frame with cast corners, orange doors with their lock rods
    at one end."""
    frame, cast = tint(PAINT, .30, .38, .46), tint(GREY, .40, .42, .44)
    p.box(CORRUGATED, -9.75, 9.75, -3.9, 3.9, .8, 8.45, foot=True)
    for x in (-8.5, 8.5):
        p.box(tint(DARK, .20), x-.6, x+.6, -3.8, 3.8, 0, .7, omit='bt')
    for y in (-3.8, 3.8):  # The frame: rails along, posts and sills at the ends.
        for z0, z1 in ((.65, 1.15), (8.2, 8.62)):
            p.box(frame, -9.8, 9.8, y-.22, y+.22, z0, z1, .06, omit='blr', keep=p.level < 2)
        for x in (-9.75, 9.75):
            p.box(frame, x-.3, x+.3, y-.25, y+.25, .65, 8.6, .06, omit='bt', upto=2)
            for z0 in (.6, 7.93):
                p.box(cast, x-.35, x+.35, y-.28, y+.28, z0, z0+.75, .06, omit='', upto=1)
                p.box(tint(DARK, .05), x-.18, x+.18, y-.285, y+.285, z0+.22, z0+.52, omit='lrbt', upto=0)
    for x in (-9.75, 9.75):
        for z0, z1 in ((.65, 1.2), (8.05, 8.62)):
            p.box(frame, x-.3, x+.3, -3.6, 3.6, z0, z1, .06, omit='bfk', upto=1)
    for y0, y1 in ((-3.52, -.05), (.05, 3.52)):  # The doors.
        p.box(ORANGE, -9.98, -9.7, y0, y1, 1.2, 8.05, .08, omit='rb')
        for z in (2.9, 4.6, 6.3):
            p.box(tint(ORANGE, .60, .24, .06), -10.02, -9.9, y0+.3, y1-.3, z-.12, z+.12, omit='r', upto=0)
        for y in (y0+.8, y1-.8):
            p.tube(FRAME, [(-10.1, y, 1.1), (-10.1, y, 8.15)], .11, 6, upto=1)
            for z in (1.5, 7.7):
                p.box(cast, -10.2, -9.95, y-.24, y+.24, z-.15, z+.15, omit='r', upto=0)
        p.box(cast, -10.24, -10.05, (y0+y1)/2-.75, (y0+y1)/2+.75, 3.75, 3.95, omit='r', upto=0)
        for z in (2.0, 4.0, 6.0, 7.4):
            p.box(cast, -10.04, -9.9, *((y0, y0+.25) if y0 < -1 else (y1-.25, y1)), z-.2, z+.2, omit='r', upto=0)
    p.quad(PALE, [(-10.02, -.9, 5.5), (-10.02, -2.6, 5.5), (-10.02, -2.6, 6.1), (-10.02, -.9, 6.1)], upto=0)
    p.box(tint(DARK, .16), 9.75, 9.98, -3.55, 3.55, 1.2, 8.05, .06, omit='lb')
    for y in (-2.4, 0, 2.4):
        p.box(frame, 9.98, 10.1, y-.2, y+.2, 1.2, 8.05, omit='lb', upto=1)
    for y in (-3.93, 3.93):  # Its number, painted on a plate each side.
        plate = [(5.6, y, 6.2), (8.8, y, 6.2), (8.8, y, 7.4), (5.6, y, 7.4)]
        p.quad(tint(PALE, .74), plate if y < 0 else [plate[k] for k in (1, 0, 3, 2)], upto=1)


def crate(p, x, y, z, half, look):
    """A plated case: framed edges, a lid with its latches."""
    p.box(look, x-half+.08, x+half-.08, y-half+.08, y+half-.08, z, z+2*half-.06, omit='b')
    for cx in (-1, 1):
        for cy in (-1, 1):
            p.box(FRAME, x+cx*(half-.13)-.17, x+cx*(half-.13)+.17, y+cy*(half-.13)-.17, y+cy*(half-.13)+.17, z, z+2*half-.2, .05, omit='bt', upto=1)
    for z0 in (z, z+2*half-.62):
        p.box(FRAME, x-half, x+half, y-half, y+half, z0, z0+.24, .04, omit='bt', upto=1)
    loop = [(x-half, y-half), (x+half, y-half), (x+half, y+half), (x-half, y+half)]
    p.kerb(FRAME, loop, z+2*half-.3, z+2*half, .34, .06, .06, keep=p.level < 2)
    for side in (-1, 1):
        for dx in (-half*.45, half*.45):
            p.box(DARK, x+dx-.16, x+dx+.16, y+side*half-.07, y+side*half+.07, z+2*half-.85, z+2*half-.3, upto=0)


def supply_crates(p):
    """Supplies on a pallet: two plated cases, a load under a strapped tarpaulin, two drums standing in front."""
    for x in (-4.7, 0, 4.7):
        p.box(TIMBER, x-.45, x+.45, -2.7, 2.7, 0, .5, omit='bt', upto=1)
    boards = 7 if not p.level else 1
    for k in range(boards):
        y0 = -2.8+5.6*k/boards
        p.box(TIMBER, -5.4, 5.4, y0+(.06 if boards > 1 else 0), y0+5.6/boards-(.06 if boards > 1 else 0), .5 if p.level < 2 else 0, .8, omit='b')
    crate(p, -2.75, .25, .8, 2.2, PLATING)
    crate(p, -2.6, .15, 5.2, 1.7, tint(PLATING, .78, .80, .82))
    # The tarpaulin: drawn over a square load, its hem in folds.
    n = 20 if not p.level else 12 if p.level == 1 else 8
    loops = []
    for z, half_x, half_y, square, fold in ((.8, 2.42, 2.4, .22, .13), (2.6, 2.30, 2.28, .22, .05), (4.35, 2.2, 2.18, .26, 0), (4.95, 1.75, 1.72, .30, 0)):
        loop = []
        for k in range(n):
            a = TAU*(k+.5)/n
            c, s = math.cos(a), math.sin(a)
            reach = 1/max(abs(c), abs(s))*(1-square)+square*1.12  # Between a square and a circle.
            reach *= 1+fold/2.4*(1 if k % 2 else -1)*(p.level == 0)
            loop.append((2.8+half_x*reach*c, .1+half_y*reach*s, z))
        loops.append(loop)
    if p.level > 1:
        loops = [loops[0], loops[2], loops[3]]
    verts = [v for loop in loops for v in loop]+[(2.8, .1, 5.02)]
    faces = [[r*n+k, r*n+(k+1) % n, (r+1)*n+(k+1) % n, (r+1)*n+k] for r in range(len(loops)-1) for k in range(n)]
    faces += [[(len(loops)-1)*n+k, (len(loops)-1)*n+(k+1) % n, len(verts)-1] for k in range(n)]
    p.add(CANVAS, verts, faces)
    for x in (1.7, 3.9):  # Its straps.
        path = [(x, -2.42, .8), (x, -2.27, 4.3), (x, -1.7, 5.04), (x, 1.9, 5.04), (x, 2.47, 4.3), (x, 2.62, .8)]
        for a, b in zip(path, path[1:]):
            out = np.cross(np.subtract(b, a), (-1.0, 0, 0))
            p.strip(ORANGE, a, b, -out if out@np.array((0, (a[1]+b[1])/2-.1, 1.0)) < 0 else out, .34, .07, upto=2, keep=p.level < 2)
    drum(p, -6.6, -4.2, TEAL)
    drum(p, -3.8, -4.6, tint(PAINT, .58, .59, .57))


def storage_tank(p):
    """A pressure tank lying on two saddles: domed ends, an orange band, a ladder to the manway on its top, its outlet
    and valve at one end."""
    white, steel = tint(PALE, .80, .81, .79), tint(GREY, .42, .44, .47)
    r, up = 3.4, 4.6
    vessel(p, white, (-8.6, 0, up), (8.6, 0, up), r, 24, .58)
    p.tube(ORANGE, [(-.65, 0, up), (.65, 0, up)], r+.05, 24, caps=False)
    for x in (-6.3, -3.4, 3.4, 6.3):
        p.tube(tint(white, .62), [(x-.09, 0, up), (x+.09, 0, up)], r+.03, 24, caps=False, upto=0)
    for x in (-4.6, 4.6):  # Saddles, cut to the shell, on their pads.
        p.box(tint(CONCRETE, .70), x-1.1, x+1.1, -3.3, 3.3, 0, .45, .1, upto=1)
        p.box(steel, x-.5, x+.5, -2.9, 2.9, .45 if p.level < 2 else 0, 2.95, .08, keep=p.level < 2)
        p.tube(tint(steel, .56, .57, .59), [(x-.35, 0, up), (x+.35, 0, up)], r+.06, 24, caps=False, upto=2)
    rail = [(-3.9, 0), (-3.9, up+.6), (-3.0, up+2.35), (-1.6, up+r+.02)]
    for x in (2.2, 3.4):
        p.tube(FRAME, bent([(x, y, z) for y, z in rail], .8), .1, 5, upto=1, keep=True)
    for k in range(9):
        z = .7+k*.75
        y = -3.9 if z < up+.6 else -3.9+(z-up-.6)*.5
        p.tube(FRAME, [(2.2, y, z), (3.4, y, z)], .075, 4, caps=False, upto=0)
    p.lathe(steel, [(1.05, up+r-.2), (1.05, up+r+.45), (1.3, up+r+.45), (1.3, up+r+.75), (1.1, up+r+.85)], 14, -2.4, 0)
    p.lathe(steel, [(.3, up+r+.85), (.3, up+r+1.3)], 8, -2.4, 0, keep=True)
    p.tube(steel, bent([(6.6, 0, up-r+.2), (6.6, 0, .6), (8.2, 0, .6)], .4), .3, 8, upto=1)
    p.lathe(tint(PAINT, .58, .15, .10), [(.6, 1.0), (.6, 1.15)], 10, 7.6, 0, caps='bt', upto=0)


def floodlight(p):
    """A floodlight mast: a lattice tower on its footing, four flood lamps in a yoke looking along -y."""
    p.box(tint(CONCRETE, .72), -2.4, 2.4, -2.4, 2.4, 0, .8, .15)
    feet = [(-1.8, -1.8, .8), (1.8, -1.8, .8), (1.8, 1.8, .8), (-1.8, 1.8, .8)]
    lattice(p, FRAME, feet, [(x/3, y/3, 20.0) for x, y, _ in feet], 6, .16, .075)
    for x, y, _ in feet:
        p.box(GALVANISED, x-.4, x+.4, y-.4, y+.4, .8, .95, upto=0)
    p.box(FRAME, -3.3, 3.3, -.3, .3, 19.9, 20.25, .05)
    for x in (-3.3, 3.3):
        p.box(FRAME, min(x, x*.96), max(x, x*.96), -.2, .2, 20.2, 21.6, upto=1)
    for k in range(4):
        with p.at(-2.46+1.64*k, 0, 21.4, tilt=16):
            p.box(tint(DARK, .22), -.77, .77, -.42, .42, -1.1, 1.1, .1, omit='')
            p.quad(LAMP, [(-.64, -.45, -.95), (.64, -.45, -.95), (.64, -.45, .95), (-.64, -.45, .95)])
            p.box(tint(DARK, .22), -.77, .77, -.72, -.42, .98, 1.1, omit='k', upto=0)
            for f in range(4):
                p.box(tint(DARK, .22), -.55+f*.33, -.45+f*.33, .42, .68, -.8, .8, omit='f', upto=0)
    p.box(tint(PALE, .70), -.55, .55, -2.2, -1.6, 1.6, 3.4, .08, upto=1)
    p.box(DARK, -.35, -.2, -2.28, -2.2, 2.2, 2.7, upto=0)


def solar_array(p):
    """Three solar panels tilted to the sun on a braced frame, their cabinet beside them."""
    for x in (-6.3, 0, 6.3):
        with p.at(x, 0, 5.0, tilt=35.4):
            solar_panel(p, 5.95, 9.4, 2, 3)
    for x in (-9.1, -3.15, 3.15, 9.1):
        for y, top in ((-3.2, 2.45), (3.2, 7.0)):
            p.tube(FRAME, [(x, y, 0), (x, y, top)], .17, 6, caps=False, keep=True)
            p.box(tint(CONCRETE, .70), x-.45, x+.45, y-.45, y+.45, 0, .3, .05, upto=1)
        p.tube(FRAME, [(x, -3.2, .8), (x, 3.2, 4.8)], .12, 5, caps=False, upto=1)
        p.tube(FRAME, [(x, -3.75, 2.05), (x, 3.75, 7.38)], .14, 4, upto=1)
    for y, z in ((3.2, 3.2), (3.2, 6.6), (-3.2, 1.9)):
        p.tube(FRAME, [(-9.1, y, z), (9.1, y, z)], .12, 5, upto=1)
    cabinet(p, -11.4, 2.0, 1.8, 1.4, 3.4)


def beacon_mast(p):
    """A marker beacon: a tapered steel post bolted to its footing, banded, a caged amber lamp on top, always lit."""
    p.box(tint(CONCRETE, .70), -1.4, 1.4, -1.21, 1.21, 0, .7, .12)
    p.lathe(FRAME, [(.85, .7), (.85, .9), (.5, 1.2)], 12, caps='', upto=1)
    p.bolts(GALVANISED, [(.68*math.cos(TAU*k/6), .68*math.sin(TAU*k/6), .9) for k in range(6)], .1, .14)
    wide = 1.4 if p.level > 1 else 1  # Still a pixel wide far off.
    p.lathe(FRAME, [(.42*wide, 1.1), (.30*wide, 10.8)], 12, caps='', keep=True)
    for z, look in ((6.0, ORANGE), (7.0, PALE), (8.0, ORANGE)):
        w = (.42-.12*(z-1.1)/9.7)*wide+.03
        p.lathe(look, [(w, z), (w-.012, z+1.0)], 12, caps='', upto=1 if look is PALE else 2)
    p.box(tint(PALE, .62), -.32, .32, -.75, -.3, 2.2, 3.7, .06, upto=1)
    beacon(p, 10.75, .995, finish(PAINT[0], 14, (.86, .58, .22), (.60, .38, .13)))


def generator(p):
    """A field generator on a skid: a plated housing, louvred, a cooling fan and an exhaust on its roof, its control box
    with a lit lamp, two fuel drums."""
    p.box(tint(DARK, .17), -6.4, 6.4, -3.0, -2.2, 0, .7, .08)
    p.box(tint(DARK, .17), -6.4, 6.4, 2.2, 3.0, 0, .7, .08)
    p.box(tint(DARK, .10), -6.0, 5.9, -2.2, 2.2, .35, .7, omit='bfk', upto=1)
    p.box(PLATING, -6.0, 3.6, -3.0, 3.0, .7, 6.4, .1, foot=True)
    for x in (-6.0, 3.6):
        for y in (-3.0, 3.0):
            p.box(FRAME, x-.16, x+.16, y-.12, y+.12, .7, 6.4, omit='bt', upto=1)
    for y in (-3.03, 3.03):
        corners = [(-5.2, y, 1.6), (2.8, y, 1.6), (2.8, y, 5.6), (-5.2, y, 5.6)]
        louvre(p, corners if y < 0 else [corners[k] for k in (1, 0, 3, 2)], 10)
        for x in (-5.3, -2.6, .1, 2.8):
            p.box(FRAME, x-.1, x+.1, min(y, y*1.03), max(y, y*1.03), 1.5, 5.7, upto=1)
    p.box(FRAME, -6.2, 3.8, -3.2, 3.2, 6.4, 6.8, .1)
    fan(p, 1.0, 0, 6.8, 1.9, tint(GALVANISED, .56, .57, .59), .8)
    for x in (-5.6, 3.2):
        p.tube(DARK, bent([(x, -2.6, 6.75), (x, -2.6, 7.2), (x, -2.0, 7.2), (x, -2.0, 6.75)], .2), .09, 5, upto=0)
    p.lathe(tint(DARK, .30), [(.95, 6.8), (.95, 7.7), (.5, 8.0), (.5, 10.0), (.62, 10.0), (.62, 10.35)], 14, -4.0, 1.2, caps='')
    p.lathe(tint(DARK, .22), [(.8, 10.5), (.8, 10.58), (.1, 10.8)], 14, -4.0, 1.2, keep=True)
    p.lathe(tint(DARK, .05), [(.45, 10.3), (.45, 10.5)], 10, -4.0, 1.2, caps='')
    p.box(ORANGE, 3.6, 6.0, -2.4, 2.4, .7, 5.0, .14, omit='bl')  # The control box.
    p.box(FRAME, 3.6, 6.1, -2.5, 2.5, 5.0, 5.18, .05, omit='l', upto=1)
    p.box(tint(DARK, .12), 3.95, 5.65, -2.44, -2.38, 1.5, 4.5, omit='k', upto=1)
    p.box(TEAL_LAMP, 4.15, 4.65, -2.5, -2.4, 3.75, 4.2, omit='k', upto=2)
    for x in (4.95, 5.35):
        p.box(PALE, x-.13, x+.13, -2.49, -2.4, 3.8, 4.15, omit='k', upto=0)
    for z in (2.0, 2.8):
        for x in (4.3, 5.3):
            p.box(FRAME, x-.3, x+.3, -2.49, -2.4, z, z+.5, omit='k', upto=0)
    louvre(p, [(6.02, -1.6, 1.4), (6.02, 1.6, 1.4), (6.02, 1.6, 4.2), (6.02, -1.6, 4.2)], 7)
    drum(p, 8.4, -1.6, TEAL)
    drum(p, 8.75, 1.4, tint(PAINT, .58, .59, .57))
    p.tube(tint(DARK, .12), bent([(8.4, -1.0, 3.4), (8.4, -1.0, 4.0), (6.6, -.6, 4.0), (6.0, -.6, 3.6)], .5), .11, 5, upto=0)


FRONTIER = {'beacon-mast': beacon_mast, 'cargo-container': cargo_container, 'comms-mast': comms_mast, 'floodlight': floodlight,
            'generator': generator, 'solar-array': solar_array, 'storage-tank': storage_tank, 'supply-crates': supply_crates}
