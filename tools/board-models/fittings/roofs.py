"""Rooftop fittings: glazing, plant, aerials and landing marks (data/models/board/scenery/roofs)."""
import math
import random

import numpy as np

from shapes import (AMBER_LAMP, CHEQUER, CONCRETE, DARK, GALVANISED, GLASS, GREY, HAZARD, LUNAR, PAINT, PALE, SATIN, TAU, beacon, bent,
                     fan, finish, flange, inset, louvre, ring, solar_panel, tint, unit, vessel)


# -- Glazing ------------------------------------------------------------------------------------------------

def glazed(p, a, b, c, d, bays, rows, frame, look=GLASS, bar=.36, high=.3, main=0, seed=1, open_lights=()):
    """A glazed slope: its foot from a to b, its head from d to c, seen from outside a b c d counter-clockwise. Its panes
    differ a little in tint and lean, as set glass does, and lighten towards the head, where they mirror more sky. Bars
    between them, every `main`-th a rafter. `open_lights` names panes (bay, row) propped open. Far off a bay is one pane,
    and where no bar shows the whole slope."""
    corners = [np.asarray(v, float) for v in (a, b, c, d)]
    normal = unit(np.cross(corners[1]-corners[0], corners[3]-corners[0]))
    rng = random.Random(seed)

    def on(u, v, lift=0.0):
        foot, head = corners[0]*(1-u)+corners[1]*u, corners[3]*(1-u)+corners[2]*u
        return foot*(1-v)+head*v+normal*lift
    if not p.shows(bar):
        p.add(look, [on(0, 0), on(1, 0), on(1, 1), on(0, 1)], [[0, 1, 2, 3]], None, False, [.80, .80, 1.0, 1.0])
        return
    lights = 1 if p.level else rows
    for i in range(bays):
        for j in range(lights):
            tone, lean = rng.uniform(.80, 1.10), (rng.uniform(-.04, .04), rng.uniform(-.04, .04), 0)
            u0, u1, v0, v1 = i/bays, (i+1)/bays, j/lights, (j+1)/lights
            shade = [tone*(.80+.30*v) for v in (v0, v0, v1, v1)]
            lifts = (0, 0, 0, 0)
            if (i, j) in open_lights and not p.level:
                lifts = (1.0, 1.0, .12, .12)
                pane = [on(u, v, lift) for (u, v), lift in zip(((u0, v0), (u1, v0), (u1, v1), (u0, v1)), lifts)]
                shut = [on(u, v, .01) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
                p.add(tint(PAINT, .06), shut, [[0, 1, 2, 3]], None, False)
                for q, r in ((pane[0], pane[1]), (pane[1], pane[2]), (pane[2], pane[3]), (pane[3], pane[0])):
                    p.strip(frame, q, r, normal, bar*.9, .12)
                p.add(frame, [*shut, *pane], [[0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7]], None, False)
            p.add(look, [on(u, v, lift) for (u, v), lift in zip(((u0, v0), (u1, v0), (u1, v1), (u0, v1)), lifts)], [[0, 1, 2, 3]], None, False, shade,
                  lean=lean)
    for i in range(1, bays):
        rafter = main and i % main == 0
        p.strip(frame, on(i/bays, 0), on(i/bays, 1), normal, bar*(1.7 if rafter else 1), high*(1.5 if rafter else 1))
    for j in range(1, rows):
        p.strip(frame, on(0, j/rows), on(1, j/rows), normal, bar*.8, high*.7)


def gable_end(p, y, half, foot, top, frame, look=GLASS):
    """The upright glazed triangle at a gable's end (facing away from the origin), in its frame."""
    way = 1 if y > 0 else -1
    tri = [(half*way, y, foot), (-half*way, y, foot), (0, y, top)]
    p.add(look, tri, [[0, 1, 2]], None, False, [.7, .7, .95])
    for x in (-half*.5, 0, half*.5):
        p.strip(frame, (x, y, foot), (x, y, foot+(top-foot)*(1-abs(x)/half)), (0, way, 0), .4, .25, upto=1)


def gable(p, half_x, half_y, frame, kerb, bays, rows, main, open_lights=(), ridge=1.0):
    """A ridged glass roof on a kerb: the ridge runs along y, 5.7 high."""
    outline = [(-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y)]
    p.kerb(kerb, outline, 0, 1.5, 1.0, .18)
    x, y, foot, top = half_x-1.0, half_y-1.1, 1.5, 5.35 if p.level < 2 else 5.7
    for side, seed in ((1, 3), (-1, 8)):
        # Seen from outside: the slope's foot runs with the frame on its left.
        glazed(p, (side*x, -y*side, foot), (side*x, y*side, foot), (0, y*side, top), (0, -y*side, top), bays, rows, frame, main=main, seed=seed,
               open_lights=open_lights if side > 0 else [(bays-1-i, j) for i, j in open_lights])
        slope = (side*(top-foot), 0, x)
        p.strip(frame, (side*(x-.1), -y, foot+.05), (side*(x-.1), y, foot+.05), slope, .9, .3)
        for end in (-1, 1):  # The barge bars down the gable's edge.
            p.strip(frame, (side*x, end*(y-.2), foot), (0, end*(y-.2), top), slope, .9, .34, keep=p.level < 2)
        gable_end(p, side*y, x, foot, top, frame)
    p.box(frame, -ridge/2, ridge/2, -y-.3, y+.3, top-.15, 5.7, .14, keep=p.level < 2)


def skylight(p):
    """A long ridged skylight: slim dark bars on a concrete upstand, a row of its lights propped open."""
    gable(p, 18, 31, DARK, CONCRETE, 10, 3, 5, open_lights=[(1, 2), (4, 2), (5, 2), (8, 2)])


def glass_roof_wide(p):
    """A glazed hall roof: broad panes between white portal frames on a steel kerb."""
    gable(p, 18, 30, tint(PALE, .70, .71, .71), tint(GALVANISED, .62, .63, .65), 8, 2, 2, ridge=1.6)


def glass_dome(p):
    """A shallow glazed dome: twelve ribs and two hoops on a drum's kerb, a vented lantern at its crown."""
    frame = tint(PALE, .66, .67, .67)
    n = (24, 24, 12)[p.level]
    p.kerb(CONCRETE, ring(30, n), 0, 1.7, 1.3, .25)
    p.kerb(tint(GALVANISED, .55, .56, .58), ring(28.7, n), 1.7, 2.3, .9, .15, upto=1)
    rng = random.Random(5)
    steps = (4, 30, 52, 79) if p.level < 2 else (4, 40, 79)

    def on(turn, lift, out=0.0):
        t = math.radians(lift)
        r, z = (28.4+out)*math.cos(t), 1.6+(15.2+out)*math.sin(t)
        return np.array((r*math.cos(turn), r*math.sin(turn), z))
    for k in range(n):
        for low, high in zip(steps, steps[1:]):
            quad = [on(TAU*k/n, low), on(TAU*(k+1)/n, low), on(TAU*(k+1)/n, high), on(TAU*k/n, high)]
            tone = rng.uniform(.84, 1.08) if p.level < 2 else .92
            lean = (rng.uniform(-.04, .04), rng.uniform(-.04, .04), 0) if p.level < 2 else None
            p.add(GLASS, quad, [[0, 1, 2, 3]], None, False, [tone*(.74+.36*math.sin(math.radians(v))) for v in (low, low, high, high)], lean=lean)
    for k in range(n):  # Ribs, every second one a principal.
        turn, chief = TAU*k/n, k % 2 == 0
        if (chief and p.level < 2) or not p.level:
            points = [on(turn, v, .02) for v in steps]
            for q, r in zip(points, points[1:]):
                p.strip(frame, q, r, unit((q+r)/2*np.array((1, 1, 1.6))), .8 if chief else .36, .45 if chief else .25)
        for v in steps[1:-1]:
            q, r = on(turn, v, .02), on(turn+TAU/n, v, .02)
            p.strip(frame, q, r, unit((q+r)/2*np.array((1, 1, 1.6))), .5, .3, upto=0)
    # The lantern: a louvred drum under a flat cone.
    p.lathe(tint(DARK, .22, .23, .25), [(5.0, 16.0), (5.0, 17.3)], 16, caps='', upto=1)
    p.lathe(tint(GALVANISED, .60, .61, .63), [(5.7, 17.1), (5.7, 17.4), (1.0, 18.05), (.9, 18.28)], 16)


def bevel(p):
    """A sloped glass eave, one of the six round a hex's roof: a fan of panes in a steel frame, louvres in its back."""
    frame = tint(PAINT, .46, .49, .52)
    foot = [(-22, -9.5), (22, -9.5), (33, 9.5), (-33, 9.5)]
    top = [(-21.6, -9.1, 1.0), (21.6, -9.1, 1.0), (32.6, 9.3, 5.3), (-32.6, 9.3, 5.3)]
    glass = [(-20.2, -7.6, 1.35), (20.2, -7.6, 1.35), (29.6, 7.9, 4.97), (-29.6, 7.9, 4.97)]
    verts = [(*q, 0) for q in foot]+top+glass
    p.add(frame, verts, [[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)]+[[4+i, 4+(i+1) % 4, 8+(i+1) % 4, 8+i] for i in range(4)], smooth=False)
    glazed(p, *glass, 11, 2, tint(frame, .30, .32, .35), seed=12, bar=.42, high=.26)
    for x in (-18, 0, 18):  # Louvred vents in the back.
        louvre(p, [(x+5, 9.53, 1.2), (x-5, 9.53, 1.2), (x-5, 9.40, 4.2), (x+5, 9.40, 4.2)], 7)


def ledge(p):
    """A roof's concrete glacis, one of the six round a hex: ribbed slabs up the slope, a coping along its edge."""
    body, trim = tint(CONCRETE, .80, .80, .79), tint(CONCRETE, .95, .95, .93)
    verts = [(-21, -14.19, 0), (21, -14.19, 0), (37, 13.8, 0), (-37, 13.8, 0), (-30, 1.8, 10), (30, 1.8, 10), (37, 13.8, 10), (-37, 13.8, 10)]
    p.add(body, verts, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], smooth=False, closed=True)
    slope = (0, -10, 16)
    for k in range(8):  # The ribs between the slabs, fanning out as the slope widens.
        t = k/7*2-1
        reach = .97 if abs(t) == 1 else 1
        p.strip(trim, (21*t*reach, -14.0, .12), (30*t*reach, 1.7, 9.94), slope, 1.1, .4, upto=1)
        p.strip(trim, (30*t*reach, 1.8, 10), (37*t*reach, 12.6, 10), (0, 0, 1), 1.1, .3, upto=0)
    p.strip(trim, (-30.2, 1.75, 9.95), (30.2, 1.75, 9.95), (0, -.35, 1), 1.5, .42)
    p.strip(tint(body, .55), (-19.6, -13.0, .75), (19.6, -13.0, .75), slope, .7, .1, upto=1)  # The drain at its foot.
    p.box(trim, -37, 37, 12.6, 14.19, 9.6, 10.68, .2, omit='b', keep=True)
    for x in (-22, 22):  # Access hatches on the flat.
        p.box(tint(GALVANISED, .52, .53, .55), x-2.2, x+2.2, 5.2, 9.2, 10, 10.55, .12, upto=1)


def sawtooth_skylight(p):
    """Three rows of north lights on a steel kerb: glazed slopes rising to insulated backs, a gutter pipe at one side."""
    white, kerb = tint(PALE, .78, .79, .79), tint(GALVANISED, .46, .47, .49)
    p.kerb(kerb, [(-11, -8.2), (11, -8.2), (11, 8.2), (-11, 8.2)], 0, .9, .7, .12)
    p.quad(tint(PAINT, .30, .31, .33), [(-10.4, -7.6, .75), (10.4, -7.6, .75), (10.4, 7.6, .75), (-10.4, 7.6, .75)])
    for k, y in enumerate((-5.1, 0.0, 5.1)):
        low, high = y-2.35, y+1.75
        glazed(p, (-9.8, low, 1.0), (9.8, low, 1.0), (9.8, high, 4.3), (-9.8, high, 4.3), 8, 1, tint(DARK, .30, .31, .33), bar=.28, high=.18, seed=20+k)
        p.box(white, -10.1, 10.1, high, high+.6, .75, 4.52, .1)
        for x in (-9.95, 9.95):  # The cheeks, seen from both sides.
            tri = [(x, low, .8), (x, high, .8), (x, high, 4.35)]
            way = 1 if x > 0 else -1
            p.add(white, [(v[0]+way*.12, *v[1:]) for v in tri], [[0, 1, 2] if x > 0 else [2, 1, 0]], None, False)
            p.strip(white, (x, low, .95), (x, high, 4.3), (0, -3.3, 4.1), .42, .22, upto=1)
    p.tube(kerb, [(-11.4, -7.6, .9), (-11.4, 7.6, .9)], .45, 10)


def lit_glass(p, x0, x1, y0, y1, columns, rows, z=.95):
    """Panes over a lit room, laid flat in a kerb: glass that glows a little by day and lights the roof by night."""
    glow = finish('structures/buildings/tower-glass', 12, (.56, .80, .92), (.10, .19, .25))
    frame = tint(DARK, .26, .28, .31)
    p.kerb(tint(GALVANISED, .50, .52, .55), [(x0-1.2, y0-1.2), (x1+1.2, y0-1.2), (x1+1.2, y1+1.2), (x0-1.2, y1+1.2)], 0, 1.1 if p.level < 2 else 1.2, 1.2, .2, .3)
    glazed(p, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), columns, rows, frame, look=glow, bar=.32, high=.22, seed=columns*7+rows)
    p.bolts(GALVANISED, [(x, y, 1.1) for x in np.linspace(x0-.5, x1+.5, columns//2+1) for y in (y0-.5, y1+.5)], .2, .1)


def light_well(p):
    """A square roof light over a lit room."""
    lit_glass(p, -5.8, 5.8, -5.8, 5.8, 3, 3)


def light_strip(p):
    """A long roof light over a lit corridor."""
    lit_glass(p, -15.8, 15.8, -2.3, 2.3, 10, 2)


# -- Plant --------------------------------------------------------------------------------------------------

def grille(p):
    """A rooftop chiller on its concrete kerb: louvred coils down both sides, three fans in cowls on top, a service
    panel, its pipework along one flank."""
    sheet, post = tint(GALVANISED, .60, .61, .62), tint(GALVANISED, .46, .47, .49)
    p.box(tint(CONCRETE, .66), -7.5, 7.5, -11, 11, 0, .75, .15)
    p.box(sheet, -6.7, 6.7, -10.2, 10.2, .75, 4.9, foot=False, omit='bt')
    p.box(sheet, -7.05, 7.05, -10.55, 10.55, 4.85, 5.35, .16, omit='b')
    for side in (-1, 1):
        x = side*6.76
        for y0, y1 in ((-9.6, -3.6), (-3.0, 3.0), (3.6, 9.6)):
            corners = [(x, y0, 1.15), (x, y1, 1.15), (x, y1, 4.6), (x, y0, 4.6)]
            louvre(p, corners if side > 0 else [corners[1], corners[0], corners[3], corners[2]], 9)
        for y in (-9.95, -3.3, 3.3, 9.95):
            p.box(post, x-.12, x+.12, y-.28, y+.28, .75, 4.85, omit='bt', upto=1)
        y = side*10.26
        corners = [(-5.9, y, 1.15), (-.4, y, 1.15), (-.4, y, 4.6), (-5.9, y, 4.6)]
        louvre(p, corners if side < 0 else [corners[1], corners[0], corners[3], corners[2]], 9)
        p.box(tint(PAINT, .60, .62, .64), .5, 5.9, min(y, y-side*.1), max(y, y-side*.1)+(.02 if side > 0 else 0), 1.15, 4.6, omit='b', upto=1)
        p.box(DARK, 1.0, 1.25, y-.16, y+.16, 2.5, 3.4, upto=0)
    for y in (-6.7, 0, 6.7):
        fan(p, .4, y, 5.35, 2.75, sheet, 1.33)
    p.box(tint(PAINT, .42, .45, .48), -6.3, -3.9, -9.6, -7.0, 5.35, 6.2, .1, upto=1)  # The controls.
    p.tube(post, bent([(-7.2, 10.2, 1.2), (-7.2, -9.2, 1.2), (-7.2, -10.4, 1.2), (-6.0, -10.7, 1.2)], .5), .28, 6, upto=1)


def chimney_stack(p):
    """A brick stack on a concrete footing: iron bands, soot under a corbelled crown, a steel flue, climbing rungs."""
    brick = finish('structures/heritage/brick', 8, (1, .97, .94))
    crown = tint(CONCRETE, .74, .73, .70)
    p.lathe(tint(CONCRETE, .64), [(7.0, 0), (7.0, 1.0), (6.2, 1.7), (5.5, 1.7)], 20, caps='')
    p.lathe(brick, [(5.35, 1.7), (4.95, 9.6)], 20, caps='')
    p.lathe(tint(brick, .62, .57, .54), [(4.95, 9.6), (4.85, 11.6), (5.2, 11.6), (5.2, 12.2), (5.5, 12.2), (5.5, 12.8)], 20, caps='', smooth=False)
    p.lathe(crown, [(5.9, 12.8), (5.9, 13.6), (5.6, 13.9), (3.9, 14.5)], 20, caps='')
    p.lathe(tint(PAINT, .30, .28, .27), [(3.7, 14.3), (3.7, 16.05), (3.85, 16.05), (3.85, 16.4), (3.35, 16.4), (3.3, 14.6)], 20, caps='')
    p.disc(tint(PAINT, .03), 3.32, 16, 14.7, uvs=False)
    for z, r in ((3.9, 5.27), (6.6, 5.13), (9.3, 4.99)):
        p.lathe(tint(PAINT, .20, .18, .17), [(r, z), (r+.14, z+.02), (r+.14, z+.5), (r-.02, z+.52)], 20, caps='', upto=1)
    for x in (-.75, .75):  # Rungs between two rails, standing off the brick.
        p.tube(tint(PAINT, .22), [(x, -6.0, 1.0), (x, -5.55, 13.0)], .13, 4, upto=1)
    for k in range(12):
        z = 1.9+k*.95
        p.tube(tint(PAINT, .22), [(-.75, -6.0+(z-1)*.0375, z), (.75, -6.0+(z-1)*.0375, z)], .09, 4, upto=0)


def capsule_tanks(p):
    """Three pressure vessels side by side on saddles in a steel cradle: weld seams, a lit gauge glass round each end,
    valves on a manifold."""
    white, steel = tint(PALE, .84, .84, .81), tint(GREY, .46, .48, .51)
    gauge = finish('structures/buildings/tower-glass', 12, (.40, .66, .80), (.15, .30, .40))
    for y in (-7.4, 0.0, 7.4):
        z = 4.62
        vessel(p, white, (-11, y, z), (11, y, z), 3.43, 20)
        for x in (-5.0, 5.0):
            p.tube(steel, [(x-.7, y, z), (x+.7, y, z)], 3.49, 20, upto=0)
            p.tube(gauge, [(x-.42, y, z), (x+.42, y, z)], 3.53, 20, caps=False)
        p.tube(tint(white, .62), [(-.09, y, z), (.09, y, z)], 3.47, 20, caps=False, upto=0)
        for x in (-7.6, 7.6):  # Saddles, cut to the shell.
            p.box(steel, x-.55, x+.55, y-2.9, y+2.9, .5, 2.9, .1, omit='b', keep=p.level < 2)
        p.lathe(steel, [(.55, z+3.3), (.55, z+3.5)], 10, 1.8, y, upto=0)
    for y in (-7.4, 0, 7.4):
        p.tube(tint(PAINT, .55, .16, .10), [(9.0, y, 4.0), (12.0, y, 4.0)], .3, 8, upto=0)
        p.tube(steel, bent([(10.6, y, 4.62), (12.0, y, 4.62), (12.0, y, 1.5)], .7), .36, 8, upto=1)
        p.lathe(tint(PAINT, .58, .15, .10), [(.75, 3.0), (.75, 3.25)], 10, 12.0, y, upto=0)
    p.tube(steel, [(12.0, -9.4, 1.4), (12.0, 9.4, 1.4)], .6, 10, upto=2)
    for x in (-12.5, 12.5):
        for y in (-10.45, 10.45):
            p.box(steel, x-.5, x+.5, y-.5, y+.5, 0, 4.2, .08, keep=p.level < 2)
        p.box(steel, x-.4, x+.4, -10.0, 10.0, 3.3, 4.1, .08, omit='bfk')
    for y in (-10.45, 10.45):
        p.box(steel, -12.0, 12.0, y-.4, y+.4, .0, .8, .08, omit='blr')
    for x in (-7.6, 7.6):
        p.box(steel, x-.7, x+.7, -10.1, 10.1, 0, .55, omit='bfk', upto=1)


def twin_pipes(p):
    """Two lagged roof pipes along y beside a generator bank: flanged joints, two expansion vessels across them on
    plinths, risers down through the roof at each end."""
    lagging, steel, plinth = tint(GALVANISED, .84, .84, .82), tint(GREY, .40, .42, .44), tint(CONCRETE, .60)
    z = 4.5
    for x in (-3.2, 3.2):
        p.tube(lagging, bent([(x, -44, .4), (x, -44, z), (x, 44, z), (x, 44, .4)], 1.9, 4), 1.0, 12, caps=False)
        for y in (-38, -22, -14, 8, 16, 24, 32, 40):
            flange(p, steel, x, y, z, 1.28, upto=0)
        for y in (-44, 44):
            p.lathe(steel, [(1.9, 0), (1.9, .4), (1.5, .8), (1.0, .8)], 12, x, y, caps='')
        p.lathe(lagging, [(1.7, 0), (1.7, 5.3), (1.3, 5.9), (0, 6.1)], 12, x, 44)
    for y in (0.0, -31.5):
        vessel(p, lagging, (-7, y, z), (7, y, z), 2.4, 16, .5)
        for x in (-4.9, 0, 4.9):
            p.tube(steel, [(x-.16, y, z), (x+.16, y, z)], 2.5, 16, caps=False, upto=0)
        for x in (-4.9, 4.9):
            p.box(plinth, x-.8, x+.8, y-1.5, y+1.5, 0, 2.9, .12, upto=2)
        p.lathe(steel, [(.45, 6.7), (.45, 6.9)], 8, 0, y, upto=0)
    for y in (-18, 13, 28):  # Sleepers under the long runs.
        p.box(plinth, -5.0, 5.0, y-.7, y+.7, 0, .9, .12, upto=1)
        for x in (-3.2, 3.2):
            p.box(steel, x-.55, x+.55, y-.35, y+.35, .9, 3.7, omit='bt', upto=1)


def edge_spike(p):
    """A pointed sensor boom on a roof's edge: a bolted housing on the roof, its probe out along +y past the wall."""
    shell, dark, bright = tint(PAINT, .30, .32, .35), tint(PAINT, .16, .17, .19), tint(SATIN, .80, .82, .86)
    p.box(dark, -3.5, 3.5, -3.0, 3.0, 0, .6, .1, keep=True)
    p.bolts(bright, [(x, y, .6) for x in (-3.1, 3.1) for y in (-2.5, 0, 2.5)], .22, .2)
    p.prism(shell, [(-2.9, -2.7), (2.9, -2.7), (2.9, 2.0), (2.2, 2.9), (-2.2, 2.9), (-2.9, 2.0)], .6, 3.9, .45, keep=True)
    for k in range(4):
        p.box(dark, -1.9, 1.9, -2.2+k*1.05, -1.75+k*1.05, 3.9, 4.1, upto=0)
    louvre(p, [(-2.0, -2.73, 1.2), (2.0, -2.73, 1.2), (2.0, -2.73, 3.1), (-2.0, -2.73, 3.1)], 5)
    with p.at(0, 2.9, 2.35, tilt=-90):  # Turned about the boom: its z runs out along +y.
        p.lathe(dark, [(2.45, -.4), (2.45, .9), (2.1, 1.2)], 14, upto=1)
        p.lathe(shell, [(2.05 if p.level < 2 else 2.42, .3), (1.75, 3.6), (1.55, 5.2)], 14, caps='')
        for h, r in ((3.4, 1.95), (5.0, 1.78)):
            p.lathe(bright, [(r, h), (r, h+.4)], 14, upto=0)
        p.lathe(bright, [(1.5, 5.2), (.95, 9.0), (.35, 12.6), (.0, 14.1)], 14, caps='')


def generator(p, slit):
    """A generator under a low armoured arch, its axis along y: seven cuts across it, or one along it, show the lit core.
    Shell and glow are colour slots."""
    half, high = 10.5, 3.6
    radius = (half*half+high*high)/(2*high)
    shell, core = finish(PAINT[0], 14, SHELL), finish('core', 1, CORE, CORE)

    def rise(x):
        return math.sqrt(max(0, radius*radius-x*x))-(radius-high)
    seen = .7 if p.level > 1 else 1  # A cut's walls hide some of its glow; far off it is flush, and narrower instead.
    if slit:
        cuts, inner = [(-7.8, 7.8)], .62*seen
        stops = [-10.5, -7.8, -5.2, -2.6, 0, 2.6, 5.2, 7.8, 10.5] if p.level < 2 else [-10.5, -7.8, -4, 0, 4, 7.8, 10.5]
    else:
        centres, inner = (-6.6, -4.55, -2.35, 0, 2.35, 4.55, 6.6), 1.95
        cuts = [(c-w*seen, c+w*seen) for c, w in zip(centres, (.40, .48, .55, .62, .55, .48, .40))]
        stops = sorted({-10.5, -8.7, 8.7, 10.5}.union(*cuts))
    # The arch's section across y: its crown flat round the cuts, a shoulder, a skirt.
    across = [(-3.0, 0), (-3.0, -.95), (-2.45, -.12), (-inner, 0)] if not p.level else [(-3.0, 0), (-3.0, -.75), (-inner, 0)]
    across += [(-y, drop) for y, drop in across[::-1]]
    rows = len(across)
    cut_row = rows//2-1

    def skin(x, row, floor=0.0):
        y, drop = across[row]
        return x, y, 0 if row in (0, rows-1) else max(0, rise(x)+drop*min(1, rise(x)/1.2)-floor)
    verts = [skin(x, row) for x in stops for row in range(rows)]
    faces = [[row for row in range(rows)], [len(verts)-1-row for row in range(rows)]]  # The arch's two ends.
    for i, (a, b) in enumerate(zip(stops, stops[1:])):
        cut = any(c0-1e-6 <= a and b <= c1+1e-6 for c0, c1 in cuts)
        faces += [[i*rows+row, (i+1)*rows+row, (i+1)*rows+row+1, i*rows+row+1] for row in range(rows-1) if not (cut and row == cut_row)]
    p.add(shell, verts, faces, None, True, slot=1)
    deep, near, far, well = .5 if p.level < 2 else 0, cut_row, cut_row+1, tint(shell, *(.45*c for c in SHELL))
    for c0, c1 in cuts:
        steps = [x for x in stops if c0-1e-6 <= x <= c1+1e-6]
        walls = []
        if p.level < 2:  # The cut's walls, in shade.
            walls += [[skin(c0, near), skin(c0, near, deep), skin(c0, far, deep), skin(c0, far)],
                      [skin(c1, far), skin(c1, far, deep), skin(c1, near, deep), skin(c1, near)]]
        for a, b in zip(steps, steps[1:]):
            if slit and p.level < 2 or not p.level:
                walls += [[skin(b, near), skin(b, near, deep), skin(a, near, deep), skin(a, near)],
                          [skin(a, far), skin(a, far, deep), skin(b, far, deep), skin(b, far)]]
            p.quad(core, [skin(a, near, deep), skin(b, near, deep), skin(b, far, deep), skin(a, far, deep)], slot=2)
        for wall in walls:
            p.quad(well, wall, slot=1)
    rib = tint(shell, *(min(1, 1.35*c) for c in SHELL))
    for side in (-1, 1):  # Bolted sills under the arch's ends.
        x0, x1 = sorted((side*9.35, side*10.5))
        p.box(rib, x0, x1, -3.0, 3.0, 0, .6, .12, upto=1, slot=1)
        for y in (-2.3, 0, 2.3):
            p.lathe(rib, [(.24, .6), (.2, .78)], 6, side*10.15, y, upto=0, slot=1)
    for side in (-1, 1):  # The shaft's bearing in each face.
        with p.at(0, side*3.0, 0, tilt=-90*side):
            reach = .75 if slit else .5
            p.lathe(tint(shell, *(.8*c for c in SHELL)), [(2.35, 0), (2.35, reach*.6), (2.0, reach)], 20, start=0 if side < 0 else math.pi, turns=math.pi, slot=1, caps='t')
            p.lathe(rib, [(1.1, reach*.7), (1.0, reach)], 12, start=0 if side < 0 else math.pi, turns=math.pi, slot=1, upto=1, caps='t')


# -- Dishes -------------------------------------------------------------------------------------------------

def dish(p, radius, focus, look, steel, stand, struts=3):
    """A reflector looking up the frame's z, its hub's back at the origin: a shallow bowl `stand` ahead on a ribbed
    ring, its feed at `focus` ahead of the bowl on struts from the rim."""
    deep = radius*radius/(4*focus)

    def bowl(r):
        return stand+deep*(r/radius)**2
    steps = (0, .34, .68, 1)
    p.lathe(tint(look, .80, .81, .81), [(radius*.12, stand-.1)]+[(radius*t, bowl(radius*t)-.18) for t in steps[1:]]+[(radius*1.0, bowl(radius)+.1)], 24, caps='', keep=True)
    p.lathe(look, [(radius, bowl(radius)+.1), (radius*.965, bowl(radius)+.1)]+[(radius*t*.965, bowl(radius*t*.965)) for t in steps[::-1]], 24, caps='', keep=True)
    p.lathe(steel, [(radius*.30, 0), (radius*.34, stand*.55), (radius*.34, bowl(radius*.34)-.12)], 14, caps='b')
    for k in range(12):  # The back's ribs.
        c, s = math.cos(TAU*k/12), math.sin(TAU*k/12)
        path = [(radius*t*c, radius*t*s, bowl(radius*t)-.2) for t in (.98, .68, .34)]
        for q, r in zip(path, path[1:]):
            p.strip(steel, q, r, (c*.3, s*.3, -1), radius*.035, radius*.05, upto=0)
    tip = stand+focus
    thick = radius*.02
    for k in range(struts):
        a = TAU*(k+.25)/struts
        p.tube(steel, [(radius*.94*math.cos(a), radius*.94*math.sin(a), bowl(radius*.94)), (radius*.05*math.cos(a), radius*.05*math.sin(a), tip)],
               thick, 6, caps=False, keep=p.level < 2)
    p.lathe(steel, [(radius*.10, tip-radius*.10), (radius*.10, tip+radius*.05), (radius*.05, tip+radius*.10)], 12, caps='bt', keep=p.level < 2)
    p.lathe(tint(look, .9), [(radius*.075, tip-radius*.17), (radius*.09, tip-radius*.10)], 12, caps='b', upto=0)
    p.lathe(steel, [(radius*.05, bowl(0)), (radius*.03, bowl(0)+focus*.28)], 8, upto=0)


def tracker(p):
    """A tracking dish on its drum: a turntable, a fork with the dish between its arms, looking up along +y, its
    counterweights behind."""
    white, steel, dark = tint(PALE, .84, .84, .82), tint(GREY, .54, .56, .59), tint(DARK, .28, .29, .31)
    p.lathe(tint(CONCRETE, .72), [(7.0, 0), (7.0, .7), (6.8, .9)], 28, caps='', keep=True)
    p.lathe(white, [(6.8, .9), (6.8, 4.7), (6.5, 5.0), (0, 5.0)], 28, caps='')
    for z in (.9, 4.1):
        p.lathe(tint(white, .62), [(6.88, z), (6.88, z+.35)], 28, caps='', upto=0)
    p.lathe(dark, [(5.9, 5.0), (5.9, 5.5)], 28, caps='', upto=1)
    p.lathe(steel, [(6.1, 5.5), (6.1, 6.1), (5.9, 6.25), (0, 6.25)], 28, caps='')
    with p.at(turn=-52):  # A door in the drum, its step and lamp.
        p.box(tint(steel, .30, .33, .37), 6.55, 6.95, -.95, .95, .8, 3.9, .08, omit='lb', upto=1)
        p.box(CONCRETE, 6.8, 7.6, -1.1, 1.1, 0, .5, .06, omit='lb', upto=0)
        p.box(AMBER_LAMP, 6.8, 7.1, -.3, .3, 4.1, 4.35, upto=0)
    axis, y0 = 14.2, -1.5
    p.box(white, -3.0, 3.0, -4.6, 2.2, 6.25, 9.6, .3)
    louvre(p, [(1.6, -4.63, 7.0), (-1.6, -4.63, 7.0), (-1.6, -4.63, 8.9), (1.6, -4.63, 8.9)][::-1], 6)
    for side in (-1, 1):  # The fork's arms, tapering to their bearings.
        x0, x1 = sorted((side*3.0, side*4.5))
        profile = [(-5.0, 6.25), (2.6, 6.25), (y0+1.5, axis+.4), (y0+.8, axis+1.3), (y0-.8, axis+1.3), (y0-1.5, axis+.4)]
        verts = [(x, *q) for x in (x0, x1) for q in profile]
        n = len(profile)
        p.add(steel, verts, [[i, i+n, (i+1) % n+n, (i+1) % n][::-1] for i in range(n)]+[list(range(n))[::-1], [i+n for i in range(n)]], smooth=False)
        with p.at(side*4.5, y0, axis, roll=90*side):
            p.lathe(dark, [(1.15, 0), (1.15, .35), (.9, .55)], 14, upto=1)
    with p.at(0, y0, axis, tilt=-62):  # Tipped back from the zenith to 28 degrees above the horizon.
        p.tube(dark, [(-3.0, 0, 0), (3.0, 0, 0)], .8, 10, caps=False)
        p.box(white, -1.9, 1.9, -1.9, 1.9, -1.5, 1.5, .25, omit='', keep=p.level < 2)
        with p.at(0, 0, 1.4):
            dish(p, 9.35, 10.9, white, steel, 1.0)
        for side in (-1, 1):  # The counterweights, on arms that pass the bearings inside the fork.
            x = side*2.35
            p.box(steel, x-.45, x+.45, -.75, .75, -9.6, 0, .1, omit='t', upto=2)
        p.box(dark, -3.4, 3.4, -1.5, 1.5, -12.8, -9.6, .3, omit='', keep=p.level < 2)
    p.tube(dark, bent([(2.4, 1.6, 9.6), (2.4, 1.6, 11.2), (1.4, -.6, 13.0)], .8), .22, 6, upto=0)


def radar_station(p):
    """The lunar base's radar: the roof's tracking dish, a third larger, on a deck inside a raised kerb with a railed
    walk round it."""
    pale = tint(finish(LUNAR+'dome-deck', 14), .86, .86, .84)
    n = (44, 32, 20)[p.level]
    p.prism(tint(PAINT, .40, .42, .44), ring(25, n), 0, 3.0, top=False)
    p.kerb(pale, ring(25, n), 3.0, 3.8, 6.2, .3, .5)
    p.prism(tint(GREY, .34, .36, .38), ring(18.8, n), 3.3, 3.35, walls=False)
    p.lathe(tint(GREY, .44, .46, .48), [(18, 3.3), (18, 4.6), (17.8, 4.8), (0, 4.8)], 44, caps='')
    for k in range(12):  # Plate joints, hazard sills and pad lamps round the kerb.
        a = TAU*(k+.5)/12
        c, s = math.cos(a), math.sin(a)
        p.strip(tint(DARK, .20), (19.0*c, 19.0*s, 3.8), (24.6*c, 24.6*s, 3.8), (0, 0, 1), .22, .03, upto=0)
        a = TAU*k/12
        c, s = math.cos(a), math.sin(a)
        p.lathe(AMBER_LAMP, [(.5, 3.8), (.35, 4.3)], 6, 22.6*c, 22.6*s, upto=1)
        p.strip(tint(DARK, .22), (9.6*c, 9.6*s, 4.8), (17.4*c, 17.4*s, 4.8), (0, 0, 1), .2, .03, upto=0)
        with p.at(turn=360*(k+.5)/12):
            p.box(tint(PAINT, .30, .32, .34), 24.9, 25.0, -1.6, 1.6, .7, 2.3, omit='lb', upto=0)
    with p.at(z=4.8, scale=1.3):
        tracker(p)


def dish_antenna(p):
    """A small dish on a braced tripod: its feed on a boom, its receiver behind."""
    white, steel, dark = tint(PALE, .84, .84, .82), tint(GREY, .54, .56, .59), tint(DARK, .28, .29, .31)
    for x, y in ((0, -4.3), (2.75, 2.1), (-2.75, 2.1)):
        p.box(tint(CONCRETE, .72), x-.6, x+.6, y-.54, y+.54, 0, .4, .08)
        p.tube(steel, [(x, y, .3), (x*.12, y*.12, 12.4)], .26, 8, caps=False, keep=True)
        p.tube(steel, [(x*.62, y*.62, 5.0), (0, 0, 7.6)], .12, 5, caps=False, upto=0)
    p.tube(steel, [(0, 0, 6.8), (0, 0, 15.2)], .5, 10, keep=True)
    for z in (7.2, 12.2):
        p.lathe(dark, [(.8, z), (.8, z+.6)], 12, upto=1, caps='bt')
    p.box(tint(PALE, .70), -.52, .52, .45, 1.4, 8.6, 11.0, .1, upto=1)  # The junction box and its cable.
    p.tube(dark, [(0, .8, 8.6), (0, .8, 0)], .1, 4, caps=False, upto=0)
    for side in (-1, 1):
        p.box(steel, side*.75-.15, side*.75+.15, -1.3, .2, 14.6, 17.0, .05, upto=1)
    p.box(steel, -.9, .9, -1.2, .6, 14.4, 15.3, .1)
    with p.at(0, -.5, 16.25, tilt=-55):
        p.box(dark, -.6, .6, -.7, .7, -4.85, -2.6, .1, omit='', upto=1)
        p.tube(steel, [(0, 0, -3.2), (0, 0, .2)], .34, 8, keep=p.level < 2)
        dish(p, 3.35, 4.2, white, steel, .9)


def solar_array(p):
    """Two solar panels on a braced rack, tilted up towards +y: framed modules, their cables along the rail."""
    steel = tint(GREY, .42, .44, .46)
    for x in (-7.05, 7.05):
        with p.at(x, 0, 4.0, tilt=28):
            solar_panel(p, 13.7, 7.24, 4, 2)
            for y in (-2.3, 2.3):
                p.box(steel, -6.6, 6.6, y-.18, y+.18, -.6, -.22, omit='tlr', upto=1)
        for px in (x-5.0, x+5.0):
            for y, top in ((-2.4, 2.5), (2.4, 5.0)):
                p.tube(steel, [(px, y, 0), (px, y, top)], .22, 6, caps=False, keep=True)
                p.box(tint(CONCRETE, .7), px-.6, px+.6, y-.6, y+.6, 0, .35, .06, upto=1)
            p.tube(steel, [(px, -2.4, .7), (px, 2.4, 4.4)], .12, 4, upto=0)
    p.box(tint(PALE, .72), -.75, .75, 1.6, 2.8, .4, 2.6, .08, upto=1)  # The inverter between them.
    p.tube(tint(DARK, .16), [(-2.05, 2.4, .6), (2.05, 2.4, .6)], .12, 4, upto=0)


# -- Landing marks ------------------------------------------------------------------------------------------

def landing_pad(p, outline, lamps):
    """A landing mark: a steel deck of plates in a bevelled kerb, a hazard band round it, small lamps at its edge, its
    beacon on a concrete plinth in the middle."""
    deck, seam = tint(CHEQUER, .36, .37, .39), tint(DARK, .10)
    p.kerb(tint(PAINT, .42, .44, .46), outline, 0, 1.1, 1.0, .3, .3)
    band, inner = inset(outline, 1.0), inset(outline, 3.3)
    n, side = len(outline), math.dist(band[0], band[1])
    stripes = max(1, round(side/HAZARD[1]*1.5)) if n < 12 else None
    run = 0.0
    for i in range(n):  # The band, its stripes whole on every side.
        j = (i+1) % n
        reach = stripes/1.5 if stripes else side/HAZARD[1]
        p.quad(HAZARD, [(*band[i], .82), (*band[j], .82), (*inner[j], .82), (*inner[i], .82)],
               [(run, .383), (run+reach, .383), (run+reach-.03*bool(stripes), 0), (run+.03*bool(stripes), 0)])
        run += 0 if stripes else reach
    p.quad(deck, [(*q, .82) for q in inner])
    for i in range(lamps):  # The plates' joints run out from the plinth to the lamps.
        a, k = TAU*i/lamps, round(i*n/lamps)
        c, s = math.cos(a), math.sin(a)
        x, y = inset(outline, 4.1)[k]
        p.strip(seam, (5*c, 5*s, .82), (x*.985, y*.985, .82), (0, 0, 1), .22, .03, upto=0)
        p.lathe(tint(DARK, .22), [(.66, .82), (.55, 1.15)], 8, x, y, upto=0)
        p.lathe(AMBER_LAMP, [(.45, 1.1), (.28, 1.6)], 8, x, y, upto=1)
    p.kerb(seam, inset(outline, 11.2 if n < 12 else 10.6), .8, .85, .22, upto=0)
    p.lathe(tint(CONCRETE, .74), [(4.6, .82), (4.6, 1.5), (4.3, 1.8), (0, 1.8)], 20, caps='')
    p.bolts(GALVANISED, [(3.5*math.cos(TAU*k/8), 3.5*math.sin(TAU*k/8), 1.8) for k in range(8)], .24, .22)
    beacon(p, 1.8, 1.67)


def landing_beacon_hex(p):
    landing_pad(p, ring(22, 6), 6)


def landing_beacon_round(p):
    landing_pad(p, ring(22, (36, 24, 16)[p.level]), 6)


def landing_light(p):
    """A pad's edge light: a beacon bolted to a concrete foot, its cable in a conduit."""
    p.box(tint(CONCRETE, .74), -3.2, 3.2, -3.2, 3.2, 0, .75, .18, keep=True)
    p.box(tint(PAINT, .62, .47, .12), -2.0, 2.0, -2.0, 2.0, .75, .95, .05)
    p.bolts(GALVANISED, [(x, y, .95) for x in (-1.65, 1.65) for y in (-1.65, 1.65)], .16, .12)
    beacon(p, .95, 1.0)
    p.tube(tint(DARK, .2), bent([(1.1, 0, 1.3), (2.5, 0, 1.3), (2.5, 0, .4)], .4), .16, 6, upto=0)


SHELL, CORE = tuple(int('3c3f44'[i:i+2], 16)/255 for i in (0, 2, 4)), tuple(int('366383'[i:i+2], 16)/255 for i in (0, 2, 4))
GENERATOR_SLOTS = [
    {'name': 'Shell', 'colour': '#3c3f44', 'presets': [['Charcoal', '#3c3f44'], ['Steel', '#c4c8cc'], ['Roof', '#b0a997']]},
    {'name': 'Glow', 'colour': '#366383', 'presets': [['Blue', '#366383'], ['Cyan', '#478a98'], ['Amber', '#8a5a18'], ['Red', '#8a241c'], ['Green', '#2c7a44']]}]


ROOFS = {
    'bevel': bevel, 'capsule-tanks': capsule_tanks, 'chimney-stack': chimney_stack, 'dish-antenna': dish_antenna, 'edge-spike': edge_spike,
    'generator-ring': lambda p: generator(p, slit=False), 'generator-slit': lambda p: generator(p, slit=True),
    'glass-dome': glass_dome, 'glass-roof-wide': glass_roof_wide, 'grille': grille, 'landing-beacon-hex': landing_beacon_hex,
    'landing-beacon-round': landing_beacon_round, 'landing-light': landing_light, 'ledge': ledge, 'light-strip': light_strip,
    'light-well': light_well, 'radar-dish': tracker, 'radar-station': radar_station, 'sawtooth-skylight': sawtooth_skylight,
    'skylight': skylight, 'solar-array': solar_array, 'twin-pipes': twin_pipes}
