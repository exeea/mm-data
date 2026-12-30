"""The HPG headquarters' reflector: bowl, ribs, hub, booms, feed, fins, its back and its mount, and the sheet units walk on.

All of it but the footing stands on one axis, which leaves the hub and leans LEAN from upright towards AZIMUTH. A quarter
is built once and turned four times, the round bodies lie on the axis; only the tones of panels and wear differ. A point is
(r, a): r out from the axis, a in radians counter-clockwise from above, from the rib that points down the lean.
"""
import math
import random

import numpy as np

from hpg_kit import BLACK, BRONZE, CONC, DECK, GREY, RED, SOOT, STEEL, TAN, frame, inset, noise, tint, unit

RADIUS, DEPTH = 291., 44.  # 210 m across, 16 m deep.
HUB = np.array([-220., -28., 140.5])  # The bowl's lowest point, 47 m over the lawn.
AZIMUTH, LEAN = math.radians(211), math.radians(15)
ROOF = 54.  # The hall's roof, where the axis meets its footing.
RIBS = (0, 45)  # A quarter's ribs, in degrees: a long fin on the first, a boom and a short fin on the second.
BOOM = 45
FEED = 2  # The boom the feed falls with: its foot stands nearest to the middle of a hex.
COLLAR = 262.  # The feed's collar over the hub, along the axis.
RISE = math.radians(24)  # How far a fin rises over the rim's plane.
# The fins' outlines: (out from the rim, across).
LONG = [(5, -19), (14, -34), (37, -34), (103, -18), (103, 18), (37, 34), (14, 34), (5, 19)]
SHORT = [(4, -18), (12, -28), (30, -28), (53, -13), (53, 13), (30, 28), (12, 28), (4, 18)]
RIM = tint(TAN, .98, .995, .925)
WHITE = tint(CONC, .88, .89, .865)
COAL, IRON = tint(STEEL, .12, .125, .14), tint(STEEL, .22, .235, .26)  # The feed's and the hub's dark steel.

down = np.array([math.cos(AZIMUTH), math.sin(AZIMUTH), 0.])
upright = np.array([0, 0, 1.])
along_axis = down*math.sin(LEAN)+upright*math.cos(LEAN)
down_the_lean = down*math.cos(LEAN)-upright*math.sin(LEAN)
AXIS = frame(HUB, down_the_lean, np.cross(along_axis, down_the_lean), along_axis)

layout, tones = random.Random(), random.Random()  # What every quarter repeats, and what may differ.


def deg(*angles):
    return [math.radians(a) for a in angles] if len(angles) > 1 else math.radians(angles[0])


# -- The bowl's surface, in the frame of the axis ----------------------------------------------------------------

def flat(r, a):
    """The bowl's points at (r, a): a parabola turned round the axis."""
    r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float))
    return np.stack([r*np.cos(a), r*np.sin(a), DEPTH*(r/RADIUS)**2], -1)


def normal(r, a):
    r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float))
    slope = 2*DEPTH*r/RADIUS**2
    return np.stack([-slope*np.cos(a), -slope*np.sin(a), np.ones_like(r)], -1)/np.hypot(1, slope)[..., None]


def off(r, a, h=0.):
    """The points `h` off the bowl at (r, a)."""
    return flat(r, a)+normal(r, a)*np.asarray(h, float)[..., None]


def on_bowl(r, a, h=0.):
    """A frame on the bowl: x outwards, z off it."""
    n = normal(r, a)
    x = flat(r+3, a)-flat(r-3, a) if r > 3 else np.array([1., 0, 0])
    x = unit(x-n*(x@n))
    return frame(off(r, a, h), x, np.cross(n, x), n)


def world(points):
    return np.asarray(points, float)@AXIS[:3, :3].T+HUB


# -- Bodies that lie on it -----------------------------------------------------------------------------------------

def panel(p, look, r0, r1, a0, a1, h=0., drop=3., bevel=1., gap=.55, step=25., shade=None, wall=True):
    """A panel of the bowl between two radii and two angles, its edges cut."""
    nu, nv = max(1, round((r1-r0)/step)), max(1, round((a1-a0)*(r0+r1)/2*.9/step))

    def grid(e):
        """Its points, the edges moved in by e."""
        low, high = r0+e, r1-e
        points = []
        for i in range(nu+1):
            r = low+(high-low)*i/nu
            points += [(r, a0+(a1-a0)*j/nv+(e if j == 0 else -e if j == nv else 0)/max(r, 24)) for j in range(nv+1)]
        return np.array(points)

    def at(i, j):
        return i*(nv+1)+j
    top = grid(gap+bevel)
    verts = list(off(top[:, 0], top[:, 1], h))
    faces = [[at(i+1, j), at(i+1, j+1), at(i, j+1), at(i, j)] for i in range(nu) for j in range(nv)]
    edge = ([at(0, j) for j in range(nv)]+[at(i, nv) for i in range(nu)]+[at(nu, j) for j in range(nv, 0, -1)]
            + [at(i, 0) for i in range(nu, 0, -1)])
    rim, m, b = grid(gap)[edge], len(edge), len(verts)
    verts += list(off(rim[:, 0], rim[:, 1], h-(bevel if wall else drop)))
    if wall:
        verts += list(off(rim[:, 0], rim[:, 1], h-drop))
    for k in range(m):
        j = (k+1) % m
        faces.append([edge[j], b+j, b+k, edge[k]])
        if wall:
            faces.append([b+j, b+m+j, b+m+k, b+k])
    dark = np.ones(len(verts))
    dark[b+m if wall else b:] = .6
    if shade is not None:
        dark[:b] *= [shade(*q) for q in top]
    uvs = None if wall else [[(verts[i][0], -verts[i][1]) for i in f] for f in faces]
    p.add(look, verts, faces, uvs, shade=dark)


def along(p, look, a, sections, fade=None):
    """A chamfered body lying along a radius: (radius, half width, height[, half width of its top]) each; `fade` lightens
    it by place."""
    rows, shade = [], []
    for r, w, h, *top in sections:
        m, t = on_bowl(r, a), top[0] if top else w*.62
        rows.append([(m[:3, :3]@(0, y, z))+m[:3, 3] for y, z in ((-w, -2.), (w, -2.), (w, h*.42), (t, h), (-t, h), (-w, h*.42))])
        if fade:
            shade.append([fade(r, a, y) for y in (-w, w, w, w*.62, -w*.62, -w)])
    p.loft(look, rows, under=False, shade=shade or None)


def lattice(p, a, b, wide, deep, bay, look):
    """A square lattice girder: four rails, a zigzag of flat bars on each side."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = np.linalg.norm(b-a)
    way = (b-a)/length
    side = unit(np.cross(way, (0, 0, 1.)))
    up = np.cross(side, way)
    n = max(2, round(length/bay))
    corners = [(x*wide/2, y*deep/2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    dark = tint(look, *(.80*x for x in look[2]))

    def at(k, i):
        return a+way*length*i/n+side*corners[k % 4][0]+up*corners[k % 4][1]
    for k in range(4):
        p.beam(look, at(k, 0), at(k, n), 2.9, 2.9, up)
    for i in range(n):
        for k in range(4):
            level = k % 2 == 0
            x, y = (at(k, i), at(k+1, i+1)) if (i+k//2) % 2 else (at(k, i+1), at(k+1, i))
            face = up if level else side
            across, lift = unit(np.cross(y-x, face))*1.5, face*(1. if k in (1, 2) else -1.)
            bar = [x-across+lift, x+across+lift, y+across+lift, y-across+lift, x-across-lift, x+across-lift, y+across-lift, y-across-lift]
            sides = [[0, 1, 2, 3], [7, 6, 5, 4]] if np.cross(y-x, across)@lift < 0 else [[3, 2, 1, 0], [4, 5, 6, 7]]
            if level:  # Of a level bar the outer side alone.
                sides = sides[:1] if lift[2] > 0 else sides[1:]
            p.add(look if level else dark, bar, sides, smooth=False, closed=True)


def plate(p, look, points, z0, z1, **how):
    """A flat plate from its outline's points in space, either way round."""
    q = np.array(points)
    middle = q.mean(0)
    n = sum(np.cross(q[i]-middle, q[(i+1) % len(q)]-middle) for i in range(len(q)))
    if n[2] <= 0:
        q, n = q[::-1], -n
    n, x = unit(n), unit(q[1]-q[0])
    y = np.cross(n, x)
    with p.within(frame(middle, x, y, n)):
        p.prism(look, [((v-middle)@x, (v-middle)@y) for v in q], z0, z1, smooth=False, **how)


# -- What a quarter holds: `turned` tells how far it is turned, for its wear ------------------------------------------

def worn(turned):
    """How far a rib's paint is rubbed off to pale metal: whole at the hub, gone in patches further out."""
    def fade(r, a, y):
        a += turned
        near = min(1., max(0., (172-r)/118))
        return 1+.82*min(1., max(0., 1.35*near-.85*noise(r/11+a*7, y/7+a*3+r/50)*(1-.45*near)))
    return fade


def bowl(p, turned):
    # What lies under the panels and shows in their joints.
    a, radii = np.linspace(0, math.pi/2, 13), [30, 62, 103, 142, 157, 184, 198, 232, 265, 288]
    verts = [x for r in radii for x in off(r, a, -1.8)]
    p.add(tint(TAN, .62, .62, .545), verts, [[(i+1)*13+j, (i+1)*13+j+1, i*13+j+1, i*13+j] for i in range(len(radii)-1) for j in range(12)],
          shade=np.full(len(verts), .8))

    def dirt(r, a):
        """Darker beside the conduits and the ribs, streaks outwards."""
        s = 1-.20*math.exp(-abs(r-191)/7)-.18*math.exp(-abs(r-149.5)/7)-.12*math.exp(-abs(r-268)/6)
        rib = abs((a+deg(22.5)) % deg(45)-deg(22.5))*r
        a += turned
        return s-.20*math.exp(-max(0, rib-16)/9)-.10*noise(a*14, r/60)*(noise(a*40+9, r/140) > .55)

    def tone():
        k, w = tones.choice((1, 1, .95, .90, 1.04, .86)), tones.choice((0, 0, .02, -.02))
        return tint(TAN, *(min(1, c*k+d) for c, d in zip(TAN[2], (w, 0, -w))))
    for r0, r1, counts, h in ((103.5, 126, (1, 2), 0), (126, 141, (2, 1), -.5), (158, 171, (2, 1), 0), (171, 184, (1, 2), -.6),
                              (207, 236, (2, 3), 0), (236, 264, (3, 2), .4)):
        for k, n in zip(RIBS, counts):
            for j in range(n):
                panel(p, tone(), r0, r1, deg(k+45*j/n), deg(k+45*(j+1)/n), h+(.0, .35, -.3)[(j+n+k//45) % 3], 2., shade=dirt,
                      wall=False, bevel=1.3)
    for k in RIBS:
        a0, a1 = deg(k, k+45)
        for r0, r1, h in ((198.5, 206.5, 2.6), (99, 104, 2.2)):  # Low steps: the bowl's rings.
            panel(p, tint(TAN, .97, .985, .90), r0, r1, a0, a1, h, 4.4, bevel=2.6, shade=dirt, wall=False)
        # The rim: a pale walkway, a groove, and three outer blocks from rib to rib. Their foot, which leans out, stands on RADIUS.
        panel(p, tint(RIM, .89, .90, .81), 265.5, 278.5, a0, a1, 1.4, 5, shade=dirt)
        for j in range(3):
            g = tones.choice((1, .96, .92))
            panel(p, tint(RIM, *(c*g for c in RIM[2])), 280.5, RADIUS-3.45, *deg(k+15*j, k+15*j+15), 3.2, 17, bevel=1.6, gap=.7)
    # The wall under the rim: a dark channel with brackets between the ribs.
    verts = [x for r, h in ((286.5, -1.8), (286.5, -11), (285, -15), (262, -17)) for x in off(r, a, h)]
    p.add(BLACK, verts, [[(i+1)*13+j, (i+1)*13+j+1, i*13+j+1, i*13+j] for i in range(3) for j in range(12)], closed=True)
    for k in range(12):
        if k % 6 not in (0, 5):
            with p.within(on_bowl(290, deg(k*7.5+3.75))):
                p.box(GREY if k % 2 else STEEL, -13, -4.2, -2.2, 2.2, -16.5, -8, omit='t')


def furniture(p):
    """What lies on the panels: slots, wedges, hatches, boxes. None stands on a hex's middle."""
    for k in RIBS:
        for u, r in ((.18, 247), (.42, 222), (.66, 252), (.83, 226), (.30, 165), (.72, 178), (.5, 116), (.24, 132), (.80, 108)):
            if layout.random() < .18:
                continue
            a = deg(k+45*(u+layout.uniform(-.05, .05)))
            t = layout.choice((0, .5, -.6, 1.57, 1.2))
            spin = frame((0, 0, 0), (math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1))
            with p.within(on_bowl(r, a)@spin):
                kind, s = layout.randrange(4), layout.uniform(.8, 1.25)
                if kind == 0:
                    p.box(SOOT, -9*s, 9*s, -.9, .9, -1, .75)
                if u in (.42, .66, .72):  # An angled groove in the paint.
                    groove, x, y, w, z = tint(TAN, .62, .625, .55), 16*s, -11*s, 1.5, .42
                    p.quad(groove, [(-x, 0, z), (x, 0, z), (x-w, w, z), (-x, w, z)])
                    p.quad(groove, [(x-7*s, y, z), (x-w-7*s, y+w, z), (x-w, w, z), (x, 0, z)])
                elif kind == 1:  # A raised flap.
                    verts = [(-7*s, -4, .2), (7*s, -4, .2), (7*s, 4, .2), (-7*s, 4, .2), (7*s, 4, 2.4), (-7*s, 4, 2.4)]
                    p.add(tint(TAN, .88, .90, .835), verts, [[0, 1, 4, 5], [1, 2, 4], [3, 0, 5], [2, 3, 5, 4]], smooth=False)
                elif kind == 2:
                    p.box(tint(TAN, .74, .745, .67), -6*s, 6*s, -4.5, 4.5, -1, 1.9, .6)
                    p.box(SOOT, -3*s, 3*s, -.5, .5, 1.8, 2.25)
                else:
                    p.box(GREY, -4, 4, -2.6, 2.6, -1, 3.2)
                    p.box(BLACK, 4, 11, -1, 1, -1, 1.4, omit='bl')
    for k in RIBS:  # A cable duct along the seam where the panels are longest.
        a = deg(k+22.5)
        p.strip(tint(STEEL, .30, .31, .31), off(208, a, .3), off(263, a, .7), normal(236, a), 2.2, 1.5)


def ribs(p, turned):
    fade = worn(turned)
    for k in RIBS:
        a = deg(k)
        along(p, STEEL, a, [(46, 12, 22), (66, 13.5, 17), (82, 13.5, 15), (98, 13.5, 13), (103, 16.5, 14.5), (117, 16.5, 14.5), (122, 12.5, 11),
                            (138, 12.3, 10.9), (155, 12.1, 10.7), (174, 11.8, 10.4), (222, 11, 10), (244, 18, 13), (283, 18, 14), (287, 20, 16),
                            (299, 19, 15.5), (301, 16, 11)], fade)
        if k != BOOM:
            along(p, tint(STEEL, .47, .51, .555), a, [(249, 9.5, 14.4, 8.6), (279, 9.5, 14.9, 8.6)])  # A cover plate.
        for s in (-1, 1):  # Side plates, a cable along the flank.
            for r, w in ((111, 16.5), (263, 18)):
                with p.within(on_bowl(r, a)):
                    p.box(tint(STEEL, .27, .305, .36), -4, 4, min(s*w, s*(w+1.6)), max(s*w, s*(w+1.6)), -1, 6)
            p.tube(SOOT, [(on_bowl(r, a)@(0, s*(w+1.6), 1.2, 1))[:3]
                          for r, w in ((100, 14), (112, 17.5), (124, 12.5), (224, 11), (246, 18.5), (276, 18.5))], .9, 4)
        with p.within(on_bowl(293, a)):  # The block over the rim, its fin's hinge.
            p.box(tint(STEEL, .43, .475, .54), -7, 9, -21, 21, -14, 17.5, 2.2)
            p.box(tint(STEEL, .52, .56, .60), -3, 5, -15, 15, 17, 18.6, .6)
            for y in (-13, 13):
                p.box(BLACK, 8, 15, y-4, y+4, -9, 7, omit='l')


def gusset(p):
    """The web that carries the boom: broad at the foot, a box for the boom's root on top."""
    a = deg(BOOM)
    along(p, tint(STEEL, .30, .335, .40), a, [(172, 9, 10, 4), (196, 12, 20, 5), (222, 14, 31, 6), (262, 15.5, 44, 7), (286, 15.5, 47, 7.5),
                                              (292, 14, 40, 7)])
    for s in (-1, 1):  # Dark recesses in its flanks.
        for r0, r1, h0, h1 in ((200, 217, 17, 23), (222, 240, 24, 29), (245, 262, 30, 33)):
            m0, m1 = on_bowl(r0, a), on_bowl(r1, a)
            quad = [(m@(0, s*y, z, 1))[:3] for m, y, z in ((m0, 14.2, 7), (m1, 16, 7), (m1, 11.6, h1*.93), (m0, 10.6, h0*.93))]
            out = unit(np.cross(quad[1]-quad[0], quad[2]-quad[0]))*s
            quad = [q+out*.5 for q in quad]
            p.quad(SOOT, quad if s > 0 else quad[::-1])
    with p.within(on_bowl(275, a, 44)):
        p.box(STEEL, -14, 15, -10.5, 10.5, -4, 8, 1.6)
        p.box(BLACK, -15.5, 16.5, -3, 3, 1, 10.5, 1)


def housings(p, turned):
    """Worn white housings between the ribs."""
    fade = worn(turned)

    def rubbed(r, a):
        return 1-.26*min(1, max(0, (r-66)/30+.5*noise((a+turned)*9, r/12)-.25))
    for k in RIBS:
        a = deg(k+22.5)
        along(p, STEEL, a, [(38, 11, 26), (57, 13, 19), (73, 14, 10), (88, 10, 3)], lambda r, a, y: fade(r+18, a, y))
        with p.within(on_bowl(60, a)):
            p.box(tint(STEEL, .60, .64, .675), -7, 7, -4.5, 4.5, 15, 20.4, 1)
        for a0, a1, middle in ((1, 22, 11.), (23, 44, 34.)):
            panel(p, WHITE, 62, 98.5, *deg(k+a0, k+a1), .6, 5, step=12, shade=rubbed)
            with p.within(on_bowl(83, deg(k+middle))):
                p.box(tint(STEEL, .50, .55, .60), -9, 8, -4, 4, -1, 6.5, 1.2)
                p.box(SOOT, -6, 5, -2.2, 2.2, 5.6, 7.3)


def boom(p):
    """A leg of the quadpod: from its web near the rim to the collar's side."""
    a = deg(BOOM)
    foot, head = off(276, a, 50), np.array([27*math.cos(a), 27*math.sin(a), COLLAR-2])
    lattice(p, foot, head, 17, 13.5, 14., tint(STEEL, .285, .315, .365))
    # Two rails under it, from its web's inner end, that run into it past its middle.
    way, length = unit(head-foot), np.linalg.norm(head-foot)
    side = unit(np.cross(way, (0, 0, 1.)))
    up = np.cross(side, way)
    for e in (-5.4, 5.4):
        start = (on_bowl(205, a, 23)@(0, e*.8, 0, 1))[:3]
        reach = (start-foot)@way+max(40, .42*length)
        knee, end = foot+way*reach+side*e-up*23, foot+way*(reach+17)+side*e-up*5
        for x, y in ((start, knee), (knee, end)):
            p.beam(tint(STEEL, .28, .31, .36), x, y, 3.2, 3.2, up)
    with p.within(frame(head+way*2, side, up, np.cross(side, up))):
        p.box(GREY, -10, 10, -8.5, 8.5, -9, 7, 1.5, omit='')
    p.beam(BLACK, foot-way*3, foot+way*9, 19, 15.5, up, 1.5)


def fins(p):
    for k in RIBS:
        outline, long = (SHORT, False) if k % 90 else (LONG, True)
        inner = inset(outline, 6.5)
        turn = deg(k)

        def at(s, w):
            """A point of the fin: s out from the rim, w across."""
            x = RADIUS+s*math.cos(RISE)
            return np.array([x*math.cos(turn)-w*math.sin(turn), x*math.sin(turn)+w*math.cos(turn), DEPTH+2+s*math.sin(RISE)])
        n = len(outline)
        for i in range(n):  # The pale frame, piece by piece.
            j = (i+1) % n
            plate(p, tint(RIM, .90, .925, .86) if i % 2 else RIM, [at(*outline[i]), at(*outline[j]), at(*inner[j]), at(*inner[i])], -4, 3.4)
        # Dark planks along it.
        near, far = min(s for s, _ in inner)+.2, max(s for s, _ in inner)-.2
        wide, planks = max(w for _, w in inner), 5 if long else 4
        upper = sorted((s, w) for s, w in inner if w > 0)

        def half(s):
            """The frame's inner half width at s."""
            return float(np.interp(s, [q[0] for q in upper], [q[1] for q in upper]))
        stations = sorted({near, far, *(s for s, _ in inner if near < s < far), *np.linspace(near, far, 5)})
        for i in range(planks):
            w0, w1 = -wide+2*wide*i/planks+.55, -wide+2*wide*(i+1)/planks-.55
            cuts = [(s, max(w0, -half(s)), min(w1, half(s))) for s in stations]
            cuts = [q for q in cuts if q[2]-q[1] > .4]
            if len(cuts) < 2:
                continue
            g, lift, c = .9+.2*((i*7+k) % 5)/5, (0, 0, 1.0+.5*(i % 2)), len(cuts)
            verts = [at(s, w)+lift for s, w, _ in cuts]+[at(s, w)+lift for s, _, w in cuts]
            up = np.cross(verts[1]-verts[0], verts[c]-verts[0])[2] > 0
            p.add(tint(STEEL, .135*g, .14*g, .155*g), verts, [[j, j+1, c+j+1, c+j] if up else [c+j, c+j+1, j+1, j] for j in range(c-1)],
                  smooth=False)
        plate(p, SOOT, [at(*q) for q in inner], -3, -.4, walls=False)
        # A spar behind it, its struts back to the rim, ties across.
        p.beam(STEEL, at(-8, 0)-(0, 0, 11), at(far-6, 0)-(0, 0, 5), 9, 7, chamfer=1.5, taper=.6)
        for w in (-1, 1):
            p.beam(GREY, at(-6, w*14)-(0, 0, 12), at(34, w*22)-(0, 0, 5), 4, 4)
        for s in (40, 68) if long else (32,):
            p.beam(GREY, at(s, -half(s)+1)-(0, 0, 5), at(s, half(s)-1)-(0, 0, 5), 4, 3.4)


def back(p):
    """The bowl from behind: its skin, tapering box girders under the ribs and between them."""
    a = np.linspace(0, math.pi/2, 13)
    verts = [x for r, h in ((28, -13), (110, -12), (190, -13), (268, -15)) for x in off(r, a, h)]
    p.add(tint(STEEL, .27, .29, .32), verts, [[i*13+j, i*13+j+1, i*13+14+j, i*13+13+j] for i in range(3) for j in range(12)], closed=True)

    def girder(a, look, d0, d1, w):
        rows = []
        for r, d in ((64, d0), (130, d0*.92), (200, d0*.4+d1*.6), (272, d1)):
            foot = [(w, -d+2), (w-2, -d), (-w+2, -d), (-w, -d+2)] if w > 5 else [(w, -d), (-w, -d)]
            rows.append([(on_bowl(r, a)@(0, y, z, 1))[:3] for y, z in [(-w, -11), (w, -11), *foot]])
        p.loft(look, rows, under=False, ends='b')
    for k in RIBS:
        girder(deg(k), STEEL, 38, 16.5, 6)
        girder(deg(k+22.5), tint(STEEL, .29, .32, .37), 29, 15.5, 3.6)


# -- The round bodies on the axis ------------------------------------------------------------------------------------

def conduits(p):
    """The two thick rings, a joint between each pair of ribs."""
    for r, w, h in ((149.5, 3.7, 3.4), (191., 4.0, 3.7)):
        a = np.linspace(0, math.tau, 65)[:-1]
        p.tube(tint(BRONZE, .41, .41, .365), list(off(r, a, h)), w, 7, closed=True)
        # The flat bed under it.
        n, q = 40, np.linspace(0, math.tau, 41)
        verts = [x for e, z in ((-6.5, -2.2), (-5.9, -1.5), (5.9, -1.5), (6.5, -2.2)) for x in off(r+e, q, z)]
        p.add(tint(TAN, .40, .40, .35), verts, [[(k+1)*(n+1)+i, (k+1)*(n+1)+i+1, k*(n+1)+i+1, k*(n+1)+i] for k in range(3) for i in range(n)])
        for k in range(8):
            with p.within(on_bowl(r, deg(k*45+22.5))):
                p.box(tint(BRONZE, .36, .36, .335), -5.6, 5.6, -1.8, 1.8, -2, h+w+1., .9)
        if r > 160:
            p.tube(tint(STEEL, .42, .43, .43), list(off(r-8.4, a[::2], 1.2)), 1.15, 4, closed=True)  # A thin line beside it.


def hub(p):
    """A dark star between the housings and the cone that points at the feed."""
    p.lathe(tint(STEEL, .21, .23, .265), [(47, -3), (47, 15), (42, 19), (33, 20), (33, 15), (30, 14)], 32)
    for k in range(16):
        with p.at(turn=22.5*k+11.25):
            p.box(SOOT if k % 2 else BLACK, 15, 34, -1.5, 1.5, 12, 25-3*(k % 2))
    for k in range(8):
        with p.at(turn=45*k+22.5):
            p.box(tint(STEEL, .33, .36, .41), 34, 44, -4, 4, 18, 22, .8)
    with p.at(z=6):
        p.lathe(IRON, [(24, -8), (24, 4), (20, 9), (13, 12), (13, 20)], 20, caps='')
        p.lathe(COAL, [(13, 18), (11, 22), (11, 40), (8.8, 43), (8.8, 60), (10.4, 61), (10.4, 70), (7, 73), (7, 88), (9.2, 89.5), (9.2, 97),
                        (6, 99), (4.2, 99), (4.2, 90)], 12, caps='')
        for z, w in ((28, 13), (35, 13), (51, 10.8), (81, 9)):
            p.lathe(IRON, [(w-3, z-1.3), (w, z-.9), (w, z+.9), (w-3, z+1.3)], 12, caps='')


def feed(p):
    """What the booms carry: the collar, the spike and the horn that looks at the hub."""
    with p.at(z=COLLAR):
        p.lathe(STEEL, [(21, -8), (28.5, -8), (31, -5), (31, 6), (28.5, 9), (21, 9), (21, -8)], 24, caps='')
        p.lathe(GREY, [(31, -2.4), (32.2, -1.6), (32.2, 2.8), (31, 3.6)], 24, caps='')
        for k in range(8):
            with p.at(turn=22.5+45*k):
                p.box(IRON, 10, 22, -1.8, 1.8, -6, 7, omit='lr')
                p.box(GREY, 24, 32.6, -2.6, 2.6, -9, 10)
        p.lathe(COAL, [(0, -84), (3.4, -84), (4.6, -81), (4.6, -66), (7.4, -62), (7.4, -46), (9.6, -43), (9.6, -26), (13.5, -20), (15, -10),
                        (15, 12), (17.5, 14), (17.5, 22), (14, 25), (14, 38), (11.5, 41), (11.5, 52), (8.2, 57), (8.2, 88), (6, 90), (6, 106),
                        (4.4, 112), (2.2, 112), (2.2, 104)], 16, caps='')
        for z, r, w in ((-75, 4.6, 9.), (-55, 7.4, 10.2), (-36, 9.6, 12.4)):
            p.lathe(IRON, [(r, z-1.4), (w, z-1), (w, z+1), (r, z+1.4)], 16, caps='')
        for z, w in ((31, 17), (45, 14), (62, 10.6), (68, 10.6), (74, 10.6), (80, 10.6), (97, 7.6)):
            p.lathe(IRON, [(w-4, z-1.5), (w, z-.8), (w, z+.8), (w-4, z+1.5)], 16, caps='')
        for k in range(8):
            with p.at(turn=45*k):
                p.box(GREY, 13, 19, -2.4, 2.4, -22, 24, omit='l')
        for k in range(4):
            with p.at(turn=90*k+22.5):
                p.tube(IRON, [(19, 0, -30), (19, 0, 46)], 2.1, 7)
        p.box(RED, -1.7, 1.7, -1.7, 1.7, 108, 114.5)


def mount(p):
    """What carries the bowl: two rings behind it, a turned pedestal down the axis, eight struts between."""
    a = np.linspace(0, math.tau, 33)
    for r, h, w, t in ((112, -33, 12, 20), (200, -22, 10, 9)):
        verts = [x for z, e in ((h+t, -w/2), (h, -w/2), (h, w/2), (h+t, w/2)) for x in off(r+e, a, z)]
        p.add(GREY if r > 200 else tint(STEEL, .30, .33, .37), verts, [[k*33+j, k*33+j+1, k*33+34+j, k*33+33+j] for k in range(3) for j in range(32)],
              closed=True)
    foot = (HUB[2]-ROOF)/math.cos(LEAN)
    p.lathe(BLACK, [(46, -foot-14), (46, -68), (50, -66), (50, -60), (46, -58), (46, -54), (40, -50), (40, -40), (58, -26), (58, -10)], 24, caps='')
    p.lathe(STEEL, [(47, -78), (51.5, -77), (51.5, -70), (47, -69)], 24, caps='')
    for k in range(8):
        a = deg(45*k+22.5)
        p.beam(STEEL if k % 2 else tint(STEEL, .29, .32, .37), (44*math.cos(a), 44*math.sin(a), -63), off(112, a, -31), 11, 9)
        with p.at(turn=45*k):
            p.box(GREY, 38, 43.5, -4, 4, -52, -34, omit='l')


def footing(p):
    """The round footing on the roof, upright, where the axis meets it."""
    x, y, _ = world((0, 0, -(HUB[2]-ROOF)/math.cos(LEAN)))
    with p.at(x, y, ROOF):
        p.lathe(DECK, [(64, 0), (64, 5), (61, 7), (47, 7)], 32, caps='')
        p.lathe(tint(STEEL, .29, .32, .37), [(57, 6.5), (57, 13), (54, 15), (46, 15)], 32, caps='')
        p.bolts(GREY, [(60*math.cos(t), 60*math.sin(t), 6.8) for t in np.linspace(0, math.tau, 17)[:-1]], 1.3, 1.5)


def dish(p):
    with p.within(AXIS):
        p.whole = True
        for quarter in range(4):
            layout.seed(3)
            tones.seed(quarter)
            turned = quarter*math.pi/2
            with p.at(turn=90*quarter):
                bowl(p, turned)
                furniture(p)
                ribs(p, turned)
                gusset(p)
                housings(p, turned)
                boom(p)
                fins(p)
                back(p)
        conduits(p)
        hub(p)
        feed(p)
        mount(p)
        p.whole = False
    footing(p)


def walking_surface():
    """The sheet that units walk on and that stops a line of sight: the bowl to its rim, facing up. (Points, triangles.)"""
    radii, m = [42, 84, 126, 166, 206, 240, 270, RADIUS], 48
    points = [flat(0., 0.)]+[flat(r, math.tau*j/m) for r in radii for j in range(m)]
    faces = [(0, 1+j, 1+(j+1) % m) for j in range(m)]
    for i in range(len(radii)-1):
        for j in range(m):
            a, b = 1+i*m+j, 1+i*m+(j+1) % m
            faces += [(a, b+m, b), (a, a+m, b+m)]
    return world(points), faces


def lathed(profile, n=24):
    """A closed body round the axis from its rings (r, z), lowest first: (points, triangles facing outwards)."""
    turns = np.linspace(0, math.tau, n, endpoint=False)
    points = [(r*math.cos(a), r*math.sin(a), z) for r, z in profile for a in turns]
    faces = []
    for i in range(len(profile)-1):
        for j in range(n):
            a, b = i*n+j, i*n+(j+1) % n
            faces += [(a, b, b+n), (a, b+n, a+n)]
    top = (len(profile)-1)*n
    for j in range(1, n-1):
        faces += [(0, j+1, j), (top, top+j, top+j+1)]
    return points, faces


def carried():
    """What of the model falls with the dish and not with the hall under it: {node: (points, triangles[, the foot it stands
    on])}, convex. The dish's hexes share the bowl, its mount and its footing. Each boom falls whole with the hex of its foot, the
    feed with one of them: the first helper round a triangle's middle has it, and the game reads the masts first."""
    solids, side = {}, [(193, 41), (285, 95), (27, 283), (20, 250)]  # A boom from its side: out from the axis, along it.
    points, faces = lathed([(36, 172), (36, 380)])
    solids['building_mast-feed'] = world(points), faces, world(off(276, deg(BOOM+90*FEED)))
    for k in range(4):
        a = deg(BOOM+90*k)
        out, across = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        points = [out*r+across*w+(0, 0, z) for w in (-12, 12) for r, z in side]
        faces = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]+[q for i in range(4) for q in ((i, 4+i, 4+(i+1) % 4), (i, 4+(i+1) % 4, (i+1) % 4))]
        solids[f'building_mast-boom{k}'] = world(points), faces, world(off(276, a))
    foot = (HUB[2]-ROOF)/math.cos(LEAN)
    for name, profile in (('bowl', [(118, -34), (302, 7), (402, 30), (402, 112)]),
                          ('mount', [(55, -72), (124, -30), (124, -20)]),
                          ('pedestal', [(53.5, -foot-4), (53.5, -60)])):
        points, faces = lathed(profile)
        solids['building_deck-'+name] = world(points), faces
    x, y, _ = world((0, 0, -foot))
    points, faces = lathed([(65.5, ROOF+.2), (65.5, ROOF+16)])
    solids['building_deck-footing'] = np.array(points)+(x, y, 0), faces
    return solids
