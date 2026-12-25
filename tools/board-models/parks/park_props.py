"""The park props: garden squares that fill a hex, a fountain, formal gardens, a grandstand, a bench, a picnic table and
a pillar. Lawn, stone, mulch and water are the board's own materials; hedges are leafy bodies with sprigs standing out of
them, flowers are cards of its plant cutouts. Each keeps the name and the footprint the legacy park layouts
(scenery/layouts.json) place it by.

Run: blender -b --factory-startup --python park_props.py -- [name ...]   (none: all)
Writes data/models/board/scenery/parks/<name>.glb with every level it draws at, standing on the ground about its origin.
A hex is 83 across corners and 72 across flats: 3 units to the metre. The parts and what each sheds with distance are
those of the districts' props (tools/buildings/look_accessories.py, Craft); what only parks and pools have is here.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS), str(TOOLS/'buildings')]
import look_accessories as la
from look_accessories import PAINT, add, f, hk, kb, shared, u
from glb_geometry import linear, write_glb

PARKS = la.SCENERY/'parks'
LEAF, MULCH = la.LEAF, la.MULCH
GRAVEL = 'roads/gravel'
CLOTH = 'structures/common/court-acrylic'  # White and matt: petals far off, canvas, floats.
FILM = 'structures/vehicles/car-glass'  # Clear and glossy: a water surface over what lies under it.
IRON = 'structures/common/matte-steel'
# How many units one repeat covers of the finishes the districts' props do not use.
REPEATS = {GRAVEL: 24, CLOTH: 6, FILM: 18, IRON: 12, la.WATER: 9.5}
LAWN = (.80, .92, .66)  # Mown, greener than the board's meadow.
BOXWOOD, CUSHION = (.80, .90, .58), (.74, .92, .56)
GRAVEL_TINT, FLAGS, FLAGS_DARK = (1, .93, .80), (.94, .92, .88), (.74, .72, .68)
RED, YELLOW, WHITE, PINK, VIOLET = (.80, .16, .15), (1, .80, .25), (1, 1, .98), (.94, .55, .66), (.60, .46, .78)
TIMBER, TIMBER_PALE = hk.TIMBER, (.56, .40, .25)
SLATS, DEAL = (.92, .66, .48), (1, .86, .68)  # Oiled bench slats, a picnic table's pale boards.
TAU = math.tau
# Near-level triangle limits: a prop that fills a hex, a small one.
LIMITS = {'small': 2500, 'hex': 10000}


def at(x, y, a, px, py):
    """The point (px, py) of a part turned by `a` degrees and moved to (x, y)."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return x+px*c-py*s, y+px*s+py*c


def box(name, x, y, a, x0, x1, y0, y1, z0, z1, key, colour, omit='b', **flags):
    """A box in a part's own frame (turned by `a`, at (x, y)); `omit` names faces left out (b t f r k l)."""
    v = [(*at(x, y, a, px, py), z) for z in (z0, z1) for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    faces = {'b': (3, 2, 1, 0), 't': (4, 5, 6, 7), 'f': (0, 1, 5, 4), 'r': (1, 2, 6, 5), 'k': (2, 3, 7, 6), 'l': (3, 0, 4, 7)}
    add(name, key, colour, v, [face for k, face in faces.items() if k not in omit], **flags)


def polar(radius, degrees):
    return radius*math.cos(math.radians(degrees)), radius*math.sin(math.radians(degrees))


def ring_band(name, inner, outer, z, key, colour, **flags):
    """A flat band between two rings of as many points."""
    count = len(inner)
    for i in range(count):
        j = (i+1) % count
        add(name, key, colour, [(*inner[i], z), (*outer[i], z), (*outer[j], z), (*inner[j], z)], [(0, 1, 2, 3)], **flags)


# -- Surfaces ---------------------------------------------------------------------------------------

def ring(radius, count=48, x=0.0, y=0.0):
    """A circle, with no more sides than the level needs, always a multiple of four: its box stays."""
    count = la.sides(radius, count)
    return f.regular(x, y, radius, count+-count % 4)


def jointed(rows, pitch):
    """A loft's rows with a joint every `pitch` along the first one: more points on the same outlines, and each one's tone."""
    count, run, gap = len(rows[0]), 0.0, .05
    length = sum(math.dist(p, q) for p, q in zip(rows[0], rows[0][1:]+rows[0][:1]))
    pitch, spots, tones = length/round(length/pitch), [], []
    for i in range(count):
        step = math.dist(rows[0][i], rows[0][(i+1) % count])
        spots.append((i, 0))
        tones.append(1)
        for k in range(math.ceil((run+gap)/pitch), math.floor((run+step-gap)/pitch)+1):
            spots += [(i, (k*pitch-run+by)/step) for by in (-gap, 0, gap)]
            tones += [1, .5, 1]
        run += step
    return [[tuple(a+(b-a)*t for a, b in zip(row[i], row[(i+1) % count])) for i, t in spots] for row in rows], tones


def loft(name, rows, key, colour, repeat, closed=True, tones=None, smooth=40, seam=0, joint=0):
    """A skin over rows of as many points each, its texture running along the rows and across them: a joint of stones
    follows a round kerb as its masons lay it. `seam` is the row where the texture's own edge lies, `tones` darkens rows,
    `joint` cuts a stone without joints of its own into lengths."""
    rows, marks = jointed(rows, joint) if joint and not la.LOD else (rows, [1]*len(rows[0]))
    count = len(rows[0])
    span = count if closed else count-1
    steps = [max(math.dist(row[i], row[(i+1) % count]) for row in rows) for i in range(span)]
    along = np.concatenate(([0], np.cumsum(steps)))/repeat
    if closed and along[-1] > .5:
        along *= round(along[-1])/along[-1] if along[-1] > 1 else 1/along[-1]
    across = np.concatenate(([0], np.cumsum([np.mean([math.dist(p, q) for p, q in zip(a, b)]) for a, b in zip(rows, rows[1:])])))/repeat
    across -= across[seam]
    faces, uvs = [], []
    for r in range(len(rows)-1):
        for i in range(span):
            j = (i+1) % count
            faces.append((r*count+i, r*count+j, (r+1)*count+j, (r+1)*count+i))
            uvs.append(((along[i], across[r]), (along[i+1], across[r]), (along[i+1], across[r+1]), (along[i], across[r+1])))
    obj = u.add_mesh(name, key, colour, [p for row in rows for p in row], faces, smooth=smooth, stone_uv=False)
    layer = obj.data.uv_layers.new(name='UVMap')
    for face, corners in zip(obj.data.polygons, uvs):
        for li, uv in zip(face.loop_indices, corners):
            layer.data[li].uv = uv
    if tones or joint:
        tones = tones or [1]*len(rows)
        attribute = obj.data.color_attributes.new('weather', 'FLOAT_COLOR', 'POINT')
        for i, item in enumerate(attribute.data):
            item.color = (*[linear(tones[i//count]*marks[i % count])]*3, 1)
    obj['own'] = True
    return obj


def within(ring, x, y):
    """Whether (x, y) lies in an outline of any shape."""
    return sum((q[1] > y) != (p[1] > y) and x < p[0]+(y-p[1])*(q[0]-p[0])/(q[1]-p[1]) for p, q in zip(ring, ring[1:]+ring[:1])) % 2 == 1


def coarse(ring):
    """An outline without the points this level does not show."""
    half = len(ring)//2
    return la.thin(ring[:half+1])[:-1]+la.thin(ring[half:]+ring[:1])[:-1]


def level(points, z):
    return [(x, y, z) for x, y in points]


def kerb(outline, wide, z0, z1, inside, key=hk.STONE, colour=hk.DRESSING, edge=.16, name='kerb', joint=0):
    """A course of stones round an outline, its arrises rubbed, down to `inside` on its inner face."""
    if la.shows(edge):
        profile = [(0, z0), (0, z1-edge), (edge, z1), (wide-edge, z1), (wide, z1-edge), (wide, inside)]
        tones, seam = [.74, 1, 1, 1, .96, .70], 1
    else:
        profile, tones, seam = [(0, z0), (0, z1), (wide, z1)], [.84, 1, 1], 1
        if la.shows((z1-inside)*1.5):
            profile, tones = profile+[(wide, inside)], tones+[.8]
    loft(name, [level(f.inset(outline, by) if by else outline, z) for by, z in profile], key, colour, wide*5, tones=tones, seam=seam, joint=joint)


def paving(r0, r1, z, tints, wide=2.4, count=48):
    """Flags laid in rings from r1 in to r0, two courses to a ring."""
    rings = max(1, round((r1-r0)/wide)) if la.LOD < 2 else 1
    for i in range(rings):
        a, b = (r1+(r0-r1)*(i+j)/rings for j in (0, 1))
        outer = ring(r1, count)
        loft('paving', [level(f.scaled(outer, a/r1), z), level(f.scaled(outer, b/r1), z)], hk.STONE, tints[i % len(tints)], (a-b)*2.5 if la.LOD < 2 else 8)


def lawn(outline, z):
    """A mown lawn: the mower's stripes, one way and back."""
    left, right, wide = min(p[0] for p in outline), max(p[0] for p in outline), 3.2
    count = math.ceil((right-left)/wide) if la.LOD < 2 else 1
    for i in range(count):
        a, b = left+(right-left)*i/count, left+(right-left)*(i+1)/count
        part = f.clip([((x, y, z), 1) for x, y in outline], lambda x, y: x-a)
        part = part and f.clip(part, lambda x, y: b-x)
        if part:
            tone = (.93, 1.07)[i % 2] if count > 1 else 1
            add('lawn', u.TURF, tuple(v*tone for v in LAWN), [p for p, _ in part], [tuple(range(len(part)))])


def water(name, outline, z, bed, tint):
    """Still water: a clear surface over a lit floor `bed` below it."""
    f.cap(name+' water', outline, z-bed, la.WATER, tint)
    f.cap(name+' water film', outline, z, FILM, (1, 1, 1))


# -- Planting ---------------------------------------------------------------------------------------

def mixed(tint, by):
    return tuple(min(1, v*by) for v in tint)


SPRIG = mixed(BOXWOOD, 1.12)


def hedge(path, wide, tall, rng, z=0.0, closed=False, sprigs=.55, step=1.8, name='hedge'):
    """A clipped hedge along a path: a leafy body with rounded shoulders, not quite even, sprigs the shears missed."""
    section = [[(.50, 0), (.53, .46), (.48, .86), (.29, 1), (-.29, 1), (-.48, .86), (-.53, .46), (-.50, 0)],
               [(.50, 0), (.51, .84), (.32, 1), (-.32, 1), (-.51, .84), (-.50, 0)], [(.5, 0), (.5, 1), (-.5, 1), (-.5, 0)]][min(la.LOD, 2)]
    shade = [[.52, .80, .98, 1.0, 1.0, .98, .80, .52], [.6, .95, 1, 1, .95, .6], [.75, 1, 1, .75]][min(la.LOD, 2)]
    corners = [np.array(p, float) for p in path]
    if closed:
        corners.append(corners[0])
    points = []  # (point, unit side, stretch at a mitre)
    ways = [(b-a)/np.linalg.norm(b-a) for a, b in zip(corners, corners[1:])]
    for i, p in enumerate(corners):
        before = ways[i-1] if i or closed else ways[0]
        after = ways[i] if i < len(ways) else ways[0] if closed else ways[-1]
        mean = (before+after)/np.linalg.norm(before+after)
        points.append((p, np.array((-mean[1], mean[0])), 1/max(.5, float(mean @ after)), 1))
        if i < len(ways) and not la.LOD:
            length = np.linalg.norm(corners[i+1]-p)
            side = np.array((-ways[i][1], ways[i][0]))
            cuts = max(1, round(length/step))
            points += [(p+(corners[i+1]-p)*k/cuts, side, 1, 1) for k in range(1, cuts)]
    if not closed and not la.LOD:  # Rounded ends.
        first, last = points[0], points[-1]
        points = [(first[0], first[1], 1, .84), (first[0]+ways[0]*.3, first[1], 1, 1)]+points[1:-1]+[(last[0]-ways[-1]*.3, last[1], 1, 1), (last[0], last[1], 1, .84)]
    rows = []
    for p, side, mitre, size in points:
        bump = [1 if la.LOD else rng.uniform(.94, 1.05) for _ in section]
        rows.append([(*(p+side*s*wide*mitre*size*b), z+tall*h*(size*.5+.5)*(b*.5+.5 if h else 1)) for (s, h), b in zip(section, bump)])
    if closed:
        rows[-1] = rows[0]
    # The rows lie along the path; their shade runs across it.
    turned = [[row[i] for row in rows] for i in range(len(section))][::-1]
    loft(name, turned, LEAF, BOXWOOD, 4.2, closed=False, tones=shade[::-1], smooth=62)
    if not closed:
        for row, face in ((rows[0], 1), (rows[-1], -1)):
            add(name, LEAF, mixed(BOXWOOD, .86), row, [tuple(range(len(row)))[::face]])
    if la.LOD or not sprigs:
        return
    for a, b, way in zip(corners, corners[1:], ways):
        length, side = np.linalg.norm(b-a), np.array((-way[1], way[0]))
        for _ in range(round(length/sprigs)):
            s, out = rng.uniform(-.5, .5), rng.choice((-1, 1))
            high = rng.random() < .62
            p = a+(b-a)*rng.random()+side*wide*(s*.9 if high else out*.47)
            turn = math.atan2(*(side*(s if high else out))[::-1])+rng.uniform(-.9, .9)
            size = rng.uniform(.55, .95)
            u.tilted(u.SPIKE, SPRIG, p[0], p[1], z+tall*(.93 if high else rng.uniform(.3, .85)), size*.7, size, turn, math.radians(rng.uniform(15, 50) if high else rng.uniform(50, 80)))


def shrub(x, y, z, size, rng, flowers=None):
    """A round shrub of `size` across, in flower when given a tint."""
    la.shrub(x, y, z, size*.44, size*.72, rng, leaves=26)
    if flowers and la.LOD < 2:
        for i in range((16, 5)[la.LOD]):
            a, h, s = i*2.4, 1-(i+.5)/(16, 5)[la.LOD]*.8, (.62, 1.0)[la.LOD]
            out = size*.44*math.sqrt(max(0.0, 1-h*h))
            px, py = x+out*math.cos(a), y+out*math.sin(a)
            u.tilted(u.FLOWER, flowers, px-.3*s*math.cos(a), py-.3*s*math.sin(a), z+size*(.08+.62*h), s, s, a, math.radians(30+50*h))


def cone(x, y, z, half, tall, rng):
    """A clipped cone of box."""
    la.lathe('cone', [(half*.8, z), (half, z+tall*.13), (half*.78, z+tall*.42), (half*.42, z+tall*.75), (half*.16, z+tall*.94), (0, z+tall)], 11, LEAF, BOXWOOD, x, y)
    for _ in range(0 if la.LOD else round(tall*4)):
        a, h = rng.uniform(0, TAU), rng.uniform(.05, .9)
        out = half*(1-h)*.96
        u.tilted(u.SPIKE, SPRIG, x+out*math.cos(a), y+out*math.sin(a), z+tall*h, .45, .7, a, math.radians(rng.uniform(25, 55)))


def flowers(outline, z, tint, rng, step=.70, soil=True):
    """A bed in flower inside an outline: soil, a cushion of foliage, blossoms close together over it."""
    if la.LOD >= 2:
        f.cap('bed', f.inset(outline, .3), z+.5, CLOTH, tuple(.40*t+.60*g for t, g in zip(tint, (.24, .31, .13))))
        return
    if soil:
        f.cap('bed', outline, z, MULCH, (1, 1, 1))
    top = f.inset(outline, .95)
    loft('flower foliage', [level(f.inset(outline, .35), z), level(f.inset(outline, .5), z+.5), level(top, z+.72)], LEAF, CUSHION, 4.2, tones=[.5, .85, 1], smooth=62)
    f.cap('flower foliage', top, z+.72, LEAF, CUSHION)
    field, step, size = f.inset(outline, .6), step*(1, 1.9)[la.LOD], (.72, 1.35)[la.LOD]
    xs, ys = zip(*field)
    rows, columns = (math.ceil((max(v)-min(v))/step) for v in (ys, xs))
    for i in range(rows+1):
        for j in range(columns+1):
            x, y = min(xs)+(j+(i % 2)/2+rng.uniform(-.3, .3))*step, min(ys)+(i+rng.uniform(-.3, .3))*step
            if not within(field, x, y):
                continue
            s, turn = size*rng.uniform(.78, 1.1), rng.uniform(0, TAU)
            if la.LOD == 0 and rng.random() < .3:
                u.tilted(u.SPIKE, SPRIG, x, y, z+.5, .55, .8, turn, math.radians(rng.uniform(25, 60)))
            u.tilted(u.FLOWER, mixed(tint, rng.choice((1, .86))), x-.5*s*math.cos(turn), y-.5*s*math.sin(turn), z+rng.uniform(.68, 1.05), s, s, turn, math.radians(rng.uniform(62, 84)))


# -- Furniture --------------------------------------------------------------------------------------

def bench(x, y, a, rng):
    """A park bench, its back to +y in its own frame: three cast iron frames that carry timber slats, scrolled arms."""
    p = lambda px, py, pz: (*at(x, y, a, px, py), pz)
    v = lambda dx, dy, dz: np.array((*at(0, 0, a, dx, dy), dz))
    near = la.PIXEL < .2  # Whether its iron shows as bars.
    slats = mixed(SLATS, .85) if la.LOD else SLATS  # One sheet far off, with the gaps' shade in it.
    for side in (-2.95, 0, 2.95) if near else ():
        la.rod('bench frame', [p(side, -.88, .08), p(side, -.82, .55), p(side, -.80, 1.36), p(side, .60, 1.24)], .12, IRON, hk.IRON, 4-la.LOD)
        la.rod('bench frame', [p(side, .88, .08), p(side, .72, .62), p(side, .66, 1.30), p(side, .88, 3.02)], .12, IRON, hk.IRON, 4-la.LOD)
    for side in (-2.95, 2.95):
        la.rod('bench arm', [p(side, -.80, 1.36), p(side, -.89, 1.95), p(side, -.84, 2.28), p(side, -.2, 2.34), p(side, .76, 2.22)], .11, IRON, hk.IRON, 4 if not la.LOD else 3)
        if not near:
            box('bench frame', x, y, a, side-.15, side+.15, -.9, .8, 0, 1.3, IRON, hk.IRON, omit='bt')
    la.boards('bench seat', p(-3.3, -.99, 1.52), v(6.6, 0, 0), v(0, .998, -.06), 5, .36, .30, .14, rng, slats, out=(0, 0, 1))
    la.boards('bench back', p(-3.3, .72, 1.78), v(6.6, 0, 0), v(0, .165, .986), 4, .37, .31, .12, rng, slats, out=v(0, -1, .2), back=True)


LIGHTS = []  # The lamps of the prop in hand, as the game reads them: Y-up, with the buildings' lamps' own light.


def lamp(x, y):
    """A cast iron lamp post: a stepped foot, a fluted shaft, a ladder rest, a lantern lit after dark."""
    LIGHTS.append({'position': [round(x, 3), 11.6, round(-y, 3)], 'color': [1, .64, .29], 'power': .65, 'size': 13})
    la.lathe('lamp post', [(1.0, .5), (1.0, .95), (.78, 1.1), (.62, 2.1), (.40, 2.4), (.46, 2.6), (.30, 2.9), (max(.22, .5*la.PIXEL), 9.9), (.40, 10.1), (.24, 10.35), (.52, 10.9)],
             10, IRON, hk.IRON, x, y)
    la.rod('lamp rest', [(x-1.0, y, 9.5), (x+1.0, y, 9.5)], .09, IRON, hk.IRON, 4)
    low, high = f.regular(x, y, .50, 6), f.regular(x, y, .80, 6)
    f.frustum('lamp light', low, 10.9, high, 12.4, PAINT, la.LAMP_GLASS, light='night')
    for (ax, ay), (bx, by) in zip(low, high):
        la.rod('lamp cage', [(ax, ay, 10.9), (bx, by, 12.4)], .06, IRON, hk.IRON, 3)
    la.lathe('lamp cap', [(.98, 12.36), (.98, 12.5), (.62, 12.85), (.24, 13.1), (.14, 13.3), (.18, 13.42), (0, 13.6)], 6, IRON, hk.IRON, x, y)


def pier(x, y, tall=7.4, half=1.5):
    """A stone pier on a plinth, a moulded cap over it and a ball finial."""
    square = f.rect(x-half, x+half, y-half, y+half)
    moulded = [(.3, 0), (.3, 1.3), (.05, 1.6), (0, tall-.9), (.12, tall-.8), (.12, tall-.6), (.34, tall-.35), (.34, tall), (-half+.62, tall+.38)]
    tones = [.70, .92, .96, 1, .9, .9, 1, 1, 1]
    rows = [k for k in range(len(moulded)) if la.LOD == 0 or k in ((0, 1, 2, 3, 6, 7, 8), (0, 7, 8))[min(la.LOD, 2)-1]]
    loft('pier', [level(f.inset(square, -moulded[k][0]) if moulded[k][0] else square, moulded[k][1]) for k in rows], hk.STONE, hk.DRESSING, 9, tones=[tones[k] for k in rows], seam=len(rows)-2)
    f.cap('pier', f.inset(square, half-.62), tall+.38, hk.STONE, hk.DRESSING)
    top = tall+.3
    la.lathe('pier ball', [(.55, top), (.40, top+.2), (.62, top+.42), (.78, top+.80), (.62, top+1.2), (.3, top+1.42), (0, top+1.5)], 10, hk.STONE, hk.DRESSING, x, y)


def railings(p, q, z0, z1):
    """Wrought iron railings from p to q: two rails, close upright bars with spear heads; far off the rails stand for all."""
    (px, py), (qx, qy) = p, q
    length = math.dist(p, q)
    a = math.degrees(math.atan2(qy-py, qx-px))
    for z in (z0+.5, z1-.7):
        la.rod('railing', [(px, py, z), (qx, qy, z)], max(.13, .16*la.PIXEL), IRON, hk.IRON, 4 if la.LOD < 2 else 3, keep=True)
    count = round(length/1.05)
    for i in range(count if la.LOD == 0 else count//2 if la.LOD == 1 else 0):
        x, y = at(px, py, a, length*(i+.5)/(count if la.LOD == 0 else count//2), 0)
        base = f.regular(x, y, .105, 4, a) if la.LOD == 0 else f.regular(x, y, .13, 3, a)
        f.wall_ring('railing bar', base, z0, z1, IRON, hk.IRON)
        if la.LOD == 0:
            head = f.regular(x, y, .19, 4, a)
            f.frustum('railing bar', base, z1, head, z1+.16, IRON, hk.IRON)
            for i in range(4):
                add('railing bar', IRON, hk.IRON, [(*head[i], z1+.16), (*head[(i+1) % 4], z1+.16), (x, y, z1+.75)], [(0, 1, 2)])


def basin(name, outline, z0, z1, wide, surface, tint, bed=.8, colour=hk.DRESSING, foot=0.0):
    """A stone basin: a moulded kerb, its inner face going down under the water. `foot` sets a plinth out round it."""
    e = .18
    profile = [(0, z0), (0, z1-.75), (-.28, z1-.55), (-.28, z1-e), (-.28+e, z1), (wide-e, z1), (wide, z1-e), (wide, surface-bed)]
    tones, seam = [.70, .92, .92, 1, 1, 1, .95, .55], 4
    if la.LOD:
        profile = [(0, z0), (-.2, z1), (wide, z1), (wide, surface)]
        tones, seam = [.8, 1, 1, .7], 1
    if foot:
        loft(name+' foot', [level(f.inset(outline, by), z) for by, z in ((-foot, z0), (-foot, z0+.3), (0, z0+.3))], hk.STONE, FLAGS_DARK, 5*foot, tones=[.7, .95, .8], seam=1)
    loft(name+' kerb', [level(f.inset(outline, by) if by else outline, z) for by, z in profile], hk.STONE, colour, 5*(wide+.28), tones=tones, seam=seam)
    water(name, f.inset(outline, wide), surface, bed, tint)


def thread(path, radius):
    """A thread of falling water: it glows with the light that falls on it from above, whichever side is seen."""
    obj = u.tube('fall', path, radius, CLOTH, SPRAY_WATER, sides=3)
    obj.data.normals_split_custom_set_from_vertices([(0, 0, 1)]*len(obj.data.vertices))
    obj['own'] = True


def falls(radius, z0, z1, count, spread, thick):
    """Water spilling over a bowl's lip in thin streams, each breaking into foam where it lands."""
    count //= la.LOD+1
    for i in range(count):
        a = TAU*(i+.5)/count
        c, s = math.cos(a), math.sin(a)
        path = [(c*(radius+spread*t), s*(radius+spread*t), z0+(z1-z0)*t*t) for t in ((0, .35, .7, 1) if la.LOD == 0 else (0, 1))]
        thread(path, max(thick, .27*la.PIXEL))
        if la.LOD == 0:
            foam = f.regular(path[-1][0], path[-1][1], thick*4.2, 6, i*17)
            f.cap('foam', foam, z1+.03, CLOTH, (.80, .90, .92))


SPRAY_WATER = (.90, .96, .98)


# -- Garden squares ---------------------------------------------------------------------------------

LAWN_TOP = .7


def square(turf=True):
    """A garden square's base: the hex's stone kerb, and its lawn. Gives the lawn's level."""
    outline = f.regular(0, 0, 26, 6)
    kerb(outline, 1.5, 0, 1.0, LAWN_TOP-.1)
    if turf:
        lawn(f.inset(outline, 1.5), LAWN_TOP)
    return LAWN_TOP


def plaza(rng):
    """A paved court in a lawn: flags laid in rings inside a dark border course, a rose of darker stone in the middle
    (where a fountain may stand), benches and lamps facing it, a shrub in flower in each corner of the lawn."""
    z = square()
    paving(20.4, 21.6, z+.06, [FLAGS_DARK], 1.2)
    paving(6.0, 20.4, z+.06, [FLAGS, mixed(FLAGS, .955)])
    paving(4.8, 6.0, z+.06, [FLAGS_DARK], 1.2)
    f.cap('paving', ring(4.8), z+.06, hk.STONE, FLAGS)
    for a in (90, 210, 330):
        bench(*polar(18.0, a), a-90, rng)
    for a in (30, 150, 270):
        lamp(*polar(19.6, a))
    for i, a in enumerate(range(0, 360, 60)):
        shrub(*polar(22.9, a), z, 3.2, rng, (PINK, WHITE)[i % 2])


def plaza_pillars(rng):
    """A railed lawn: a pier on each corner, iron railings between them but for the two gateways, a round bed with a
    clipped cone among flowers in the middle, two benches. No tree: the board's trees are placed as trees."""
    z = square()
    corners = [polar(24.0, a) for a in range(0, 360, 60)]
    for x, y in corners:
        pier(x, y)
    for i in range(6):
        if i not in (1, 4):
            p, q = corners[i], corners[(i+1) % 6]
            ux, uy = f.unit(p, q)
            railings((p[0]+ux*1.8, p[1]+uy*1.8), (q[0]-ux*1.8, q[1]-uy*1.8), 1.0, 5.0)
    kerb(ring(6.4, 32), .7, z-.1, z+.75, z+.3, name='bed kerb')
    flowers(ring(5.7, 20), z+.35, PINK, rng)
    cone(0, 0, z+.5, 2.1, 6.7, rng)
    for a in (0, 180):
        bench(*polar(11.5, a), a-90, rng)


def plaza_hedge(rng):
    """A hedged lawn: a clipped hedge round it, open at two gateways; inside, a planted urn and two benches."""
    z = square()
    corners = f.regular(0, 0, 21.4, 6)
    part = lambda i, t: (corners[i][0]+(corners[(i+1) % 6][0]-corners[i][0])*t, corners[i][1]+(corners[(i+1) % 6][1]-corners[i][1])*t)
    for i in (1, 4):  # From one gateway round to the other: they lie in the middle of a side.
        hedge([part(i, .66), corners[(i+1) % 6], corners[(i+2) % 6], corners[(i+3) % 6], part((i+3) % 6, .34)], 2.6, 3.6, rng, z-.05, sprigs=.42)
    la.block('urn foot', -1.9, 1.9, -1.9, 1.9, z-.1, z+.7, hk.STONE, hk.DRESSING)
    la.lathe('urn', [(1.5, z+.7), (1.5, z+.95), (.75, z+1.3), (.62, z+1.7), (1.0, z+1.95), (1.75, z+2.6), (2.0, z+3.4), (2.3, z+3.7), (2.3, z+3.9), (1.95, z+3.9)],
             16, hk.STONE, hk.DRESSING)
    shrub(0, 0, z+3.6, 4.78, rng, PINK)
    for a in (0, 180):
        shrub(*polar(12.5, a+90), z, 3.0, rng, WHITE)
        bench(*polar(13.0, a), a-90, rng)


def reeds(x, y, z, rng, count=24, tall=4.2, spread=1.3):
    """A clump of reeds: bent blades and a few brown heads."""
    count = (count, count//2, count//6, 0)[la.LOD]
    verts, faces = [], []
    for i in range(count):
        a, d, lean = rng.uniform(0, TAU), spread*math.sqrt(rng.random()), rng.uniform(.2, 1.1)
        bx, by, h = x+d*math.cos(a), y+d*math.sin(a), tall*rng.uniform(.6, 1)
        turn, w = rng.uniform(0, TAU), (.11, .22, .5)[la.LOD]
        wx, wy, lx, ly = math.cos(turn)*w, math.sin(turn)*w, math.cos(a)*lean, math.sin(a)*lean
        n = len(verts)
        verts += [(bx-wx, by-wy, z), (bx+wx, by+wy, z), (bx+wx*.8+lx*.35, by+wy*.8+ly*.35, z+h*.6), (bx-wx*.8+lx*.35, by-wy*.8+ly*.35, z+h*.6), (bx+lx, by+ly, z+h)]
        blade = [(n, n+1, n+2, n+3), (n+3, n+2, n+4)]
        faces += blade+[face[::-1] for face in blade]
        if i % 5 == 0 and la.LOD == 0:
            la.lathe('reed head', [(.05, z+h*.72), (.13, z+h*.75), (.13, z+h*.94), (0, z+h)], 5, CLOTH, (.30, .19, .11), bx+lx*.7, by+ly*.7)
    if verts:
        add('reeds', 'vegetation/dry-grass', (.66, .82, .42), verts, faces)


def lilies(spots, z, rng, size=1.0):
    """Lily pads, a white flower on some."""
    for x, y in spots if la.LOD < 2 else ():
        s, spin = size*rng.uniform(.7, 1.15), rng.uniform(0, TAU)
        n = (9, 5)[la.LOD]
        rim = [(x+s*math.cos(spin+(TAU-.5)*k/n), y+s*math.sin(spin+(TAU-.5)*k/n), z+.05) for k in range(n+1)]
        add('lily pad', CLOTH, mixed((.30, .44, .20), rng.uniform(.85, 1.2)), rim+[(x, y, z+.03)], [(k, k+1, n+1) for k in range(n)])
        if rng.random() < .4 and la.LOD == 0:
            for k in range(3):
                u.tilted(u.FLOWER, WHITE, x, y, z+.05, .7*size, .7*size, spin+k*TAU/3, math.radians(50))


def plaza_pond(rng):
    """A lily pond in a lawn: a six-sided stone basin in a flagged walk, reeds in two corners, two benches."""
    z = square()
    walk, pool = f.regular(0, 0, 16.2, 6), f.regular(0, 0, 12.6, 6)
    loft('pond walk', [level(f.inset(walk, by), z+.06) for by in (((0, 1.4, 3.2), (0, 3.2))[min(la.LOD, 1)])], hk.STONE, FLAGS, 5)
    basin('pond', pool, z, z+1.5, 1.2, z+1.0, POND)
    spots = []
    while len(spots) < 13:
        x, y = polar(rng.uniform(1.5, 8.8), rng.uniform(0, 360))
        if all(math.dist((x, y), s) > 2.1 for s in spots):
            spots.append((x, y))
    lilies(spots, z+1.0, rng)
    for a in (40, 75, 220, 255):
        reeds(*polar(8.6, a), z+.8, rng, tall=4.52)
    for a in (90, 270):
        bench(*polar(19.4, a), a-90, rng)
    for i, a in enumerate(range(0, 360, 60)):
        shrub(*polar(23.0, a), z, 2.9, rng, (VIOLET, None)[i % 2])


POND = (1, .42, .24)  # A planted pond's floor, green with weed.


def flower_beds(z, rng):
    """A round bed and a ring of six beds round it, in mulch, each in one colour."""
    flowers(ring(5.4, 20), z+.05, YELLOW, rng)
    for i in range(6):
        flowers(sector(10.2, 16.6, i*60+7, i*60+53, 4), z+.05, (RED, WHITE, PINK)[i % 3], rng)


def plaza_flowers(rng):
    """A flower garden: beds of colour in a lawn."""
    flower_beds(square(), rng)


def plaza_flowers_pillars(rng):
    """The flower garden behind corner piers."""
    z = square()
    for a in range(0, 360, 60):
        pier(*polar(24.0, a))
    flower_beds(z, rng)


def garden_bed(rng):
    """A garden plot: a stone edging round a lawn, a long bed of shrubs and flowers down each side."""
    half_x, half_y = 20.5, 17.5
    outline = f.rect(-half_x, half_x, -half_y, half_y)
    kerb(outline, 1.0, 0, .9, .5)
    lawn(f.inset(outline, 1.0), .6)
    for side in (-1, 1):
        y0, y1 = sorted((side*8.4, side*15.9))
        f.cap('bed', f.rect(-18.9, 18.9, y0, y1), .66, MULCH, (1, 1, 1))
        for i, x in enumerate((-15.2, 0, 15.2)):
            shrub(x, side*13.0, .66, 5.25 if i == 1 else 4.5, rng, (None, PINK, None)[i])
        y0, y1 = sorted((side*8.8, side*11.2))
        flowers(f.rect(-18.4, 18.4, y0, y1), .66, (RED, YELLOW)[side > 0], rng, soil=False)
        y0, y1 = sorted((side*11.8, side*15.4))
        for x in (-7.6, 7.6):
            flowers(f.rect(x-4.2, x+4.2, y0, y1), .66, (WHITE, VIOLET)[side > 0], rng, soil=False)


# -- Fountain ---------------------------------------------------------------------------------------

def fountain(rng):
    """A stone fountain on a flagged apron: a round basin, a baluster under two bowls that spill, a jet."""
    loft('apron edge', [level(ring(18.0), 0), level(f.scaled(ring(18.0), 16.8/18), .12)], hk.STONE, FLAGS_DARK, 6)
    paving(13.0, 16.8, .12, [FLAGS], 1.9)
    basin('basin', ring(13.0), 0, 2.6, 1.4, 2.0, CLEAR, 1.2, foot=.8)
    stone, count = hk.DRESSING, 24
    la.lathe('pedestal', [(3.0, .8), (3.0, 2.3), (2.5, 2.5), (1.7, 2.8), (1.5, 3.3), (1.75, 4.1), (1.55, 4.9), (1.05, 5.6), (1.0, 6.0), (1.35, 6.2), (1.35, 6.45), (1.9, 6.7)], 16, hk.STONE, hk.WALL, top=False)
    la.lathe('bowl', [(1.9, 6.7), (3.2, 6.95), (4.6, 7.45), (5.4, 8.05), (5.75, 8.3), (5.75, 8.55), (5.45, 8.6), (5.2, 8.42)], count, hk.STONE, stone, top=False)
    water('bowl', ring(5.2, count), 8.42, .2, CLEAR)
    la.lathe('stem', [(1.3, 8.35), (1.0, 8.8), (.72, 9.3), (.85, 9.9), (.6, 10.5), (.8, 10.8), (1.2, 11.0)], 12, hk.STONE, hk.WALL, top=False)
    la.lathe('top bowl', [(1.2, 11.0), (2.1, 11.25), (2.8, 11.7), (3.05, 11.95), (3.05, 12.15), (2.85, 12.2), (2.7, 12.06)], 20, hk.STONE, stone, top=False)
    water('top', ring(2.7, 20), 12.06, .15, CLEAR)
    la.lathe('finial', [(.8, 12.0), (.45, 12.4), (.35, 12.9), (.62, 13.2), (.4, 13.5)], 10, hk.STONE, hk.WALL)
    la.lathe('jet', [(max(.16, .2*la.PIXEL), 13.5), (.13, 15.0), (.22, 15.5), (.12, 15.8), (0, 15.9)], 6, CLOTH, SPRAY_WATER, keep=True)
    falls(5.7, 8.5, 2.0, 20, 1.3, .10)
    falls(3.0, 12.1, 8.45, 10, .9, .08)
    if la.LOD == 0:
        for i in range(6):  # The jet's drops, falling back round it.
            a = TAU*i/6
            thread([(.1*math.cos(a), .1*math.sin(a), 15.4), (.6*math.cos(a), .6*math.sin(a), 15.2), (1.1*math.cos(a), 1.1*math.sin(a), 14.0), (1.4*math.cos(a), 1.4*math.sin(a), 12.1)], .06)


CLEAR = (1, .52, .46)  # A stone basin's floor under water.


# -- Formal gardens ---------------------------------------------------------------------------------

def parterre(outline, beds, rng):
    """A formal garden: a gravel floor to its stone edging, beds edged with low box hedges and filled with flowers, a
    round pool with a jet in the middle, a clipped cone at each bed's outer corner."""
    kerb(outline, 1.2, 0, .85, .4, name='edging')
    f.cap('gravel', f.inset(outline, 1.2), .5, GRAVEL, GRAVEL_TINT)
    basin('pool', ring(6.2, 32), .5, 2.1, 1.0, 1.6, CLEAR, .7, foot=.6)
    la.lathe('nozzle', [(.5, 1.0), (.4, 1.9), (.22, 2.1), (.22, 2.4)], 8, hk.STONE, hk.WALL)
    la.lathe('jet', [(.12, 2.4), (.10, 4.4), (.18, 5.1), (.1, 5.45), (0, 5.6)], 5, CLOTH, SPRAY_WATER)
    falls(.1, 5.2, 1.6, 8, 2.0, .05)
    for i, bed in enumerate(beds):
        centre = (sum(p[0] for p in bed)/len(bed), sum(p[1] for p in bed)/len(bed))
        hedge(f.inset(bed, .6), 1.2, 1.75, rng, .5, closed=True, sprigs=.8, step=2.6, name='box edging')
        flowers(f.inset(bed, 1.15), .52, (RED, YELLOW, WHITE)[i % 3], rng, step=.78)
        tip = max(bed, key=lambda p: math.hypot(*p))
        tx, ty = tip[0]*.9, tip[1]*.9
        cone(tx+(centre[0]-tx)*.25, ty+(centre[1]-ty)*.25, .6, 1.6, 4.7, rng)


def sector(r0, r1, a0, a1, steps):
    """A bed between two radii and two angles, anticlockwise; with `steps` its sides follow the circle."""
    steps = steps if la.LOD < 2 else min(steps, 2)
    inner = [polar(r0, a0+(a1-a0)*t/steps) for t in range(steps+1)]
    outer = [polar(r1, a0+(a1-a0)*t/steps) for t in range(steps+1)]
    return outer+inner[::-1]


def formal_garden_hex(rng):
    """Six straight-sided beds inside a six-sided edging."""
    parterre(f.regular(0, 0, 32, 6), [sector(11.0, 24.5, i*60+9, i*60+51, 1) for i in range(6)], rng)


def formal_garden_round(rng):
    """Six curved beds inside a round edging."""
    parterre(ring(32), [sector(11.0, 26.5, i*60+8, i*60+52, 4) for i in range(6)], rng)


def formal_garden_star(rng):
    """Six kite beds that make a star inside a round edging."""
    beds = [[polar(10.0, i*60), polar(18.0, i*60-22), polar(28.5, i*60), polar(18.0, i*60+22)] for i in range(6)]
    parterre(ring(32), beds, rng)


# -- Small props ------------------------------------------------------------------------------------

def grandstand(rng):
    """A bleacher along y, facing -x: four rows of aluminium seats and footboards on braced steel frames, an aisle in the
    middle, a guard rail behind and at each end."""
    half, rows, steel, seat, plate = 14.0, 4, (.46, .48, .50), (.64, .66, .67), (.50, .51, .52)
    for row in range(rows):
        x, z = -3.4+row*1.75, 1.3+row*1.25
        for y0, y1 in ((-half, -1.1), (1.1, half)) if la.shows(1.1) else ((-half, half),):
            la.block('seat', x, x+.95, y0, y1, z, z+.18, PAINT, seat, edge=.05)
            add('seat', PAINT, mixed(seat, .5), [(x, y0, z), (x, y1, z), (x+.95, y1, z), (x+.95, y0, z)], [(0, 1, 2, 3)])
        deep = 1.75 if row else .85
        add('footboard', PAINT, plate, [(x-deep, -half, z-1.13), (x, -half, z-1.13), (x, half, z-1.13), (x-deep, half, z-1.13)], [(0, 1, 2, 3), (3, 2, 1, 0)])
        add('riser', PAINT, (.36, .38, .39), [(x, -half, z-1.13), (x, half, z-1.13), (x, half, z-.1), (x, -half, z-.1)], [(3, 2, 1, 0), (0, 1, 2, 3)])
        if la.shows(.5):
            box('aisle step', 0, 0, 0, x, x+.95, -1.0, 1.0, z-1.13, z-.5, PAINT, plate)
            add('aisle nosing', PAINT, (.78, .62, .20), [(x, -1.0, z-.49), (x+.18, -1.0, z-.49), (x+.18, 1.0, z-.49), (x, 1.0, z-.49)], [(0, 1, 2, 3)])
    top = (2.8, 5.05)
    add('footboard', PAINT, plate, [(1.85+.95, -half, 5.0), (top[0], -half, 5.0), (top[0], half, 5.0), (2.8, half, 5.0)], [(0, 1, 2, 3)])
    frames = [-half+.3+i*(2*half-.6)/6 for i in range(7)]
    for i, y in enumerate(frames if la.LOD < 2 else ()):
        bar = lambda path, r=.13: la.rod('stand frame', path, r, PAINT, steel, 4, keep=la.LOD == 1)
        bar([(-4.1, y, .1), (2.75, y, .1)])
        bar([(-4.1, y, .1), (2.75, y, 4.95)])
        bar([(2.75, y, 0), (2.75, y, 8.3)])
        if la.LOD == 0:
            bar([(-.6, y, .1), (-.6, y, 2.5)], .10)
            bar([(-.6, y, .2), (2.75, y, 4.3)], .09)
            if i % 2 == 0 and i < 6:
                bar([(2.75, y, .3), (2.75, frames[i+1], 4.7)], .08)
                bar([(2.75, y, 4.7), (2.75, frames[i+1], .3)], .08)
    for z in (6.0, 7.15, 8.3):
        la.rod('stand rail', [(2.75, -half+.3, z), (2.75, half-.3, z)], .11, PAINT, steel, 5, keep=la.LOD == 1 and z != 7.15 or la.LOD == 2 and z == 8.3)
    for y in (-half+.3, half-.3):
        la.rod('stand rail', [(-3.9, y, .2), (-3.9, y, 3.8), (2.75, y, 8.3)], .11, PAINT, steel, 5, keep=la.LOD == 1)
        la.rod('stand rail', [(-3.9, y, 2.5), (2.75, y, 6.9)], .08, PAINT, steel, 4)
        if la.LOD == 2:  # The frames are one dark plane from far off.
            add('stand frame', PAINT, (.20, .21, .22), [(-4.2, y, 0), (2.75, y, 0), (2.75, y, 4.9)], [(0, 1, 2), (2, 1, 0)])
    if la.LOD == 2:
        add('stand frame', PAINT, (.17, .18, .19), [(2.6, -half+.4, 0), (2.6, half-.4, 0), (2.6, half-.4, 4.9), (2.6, -half+.4, 4.9)], [(0, 1, 2, 3)])


def park_bench(rng):
    bench(0, 0, 0, rng)


def picnic_table(rng):
    """A timber picnic table along y: five boards on two braced A-frames, a two-board bench fixed to each side."""
    board = lambda name, start, along, across, count, pitch, wide, thick, out, back=False: la.boards(name, start, along, across, count, pitch, wide, thick, rng, DEAL, out=out, back=back)
    board('table top', (-1.25, -3.3, 2.45), (0, 6.6, 0), (1, 0, 0), 5, .51, .46, .17, (0, 0, 1))
    for side in (-1, 1):
        board('table seat', (side*2.18-.42, -3.3, 1.5), (0, 6.6, 0), (1, 0, 0), 2, .44, .40, .16, (0, 0, 1))
    if la.LOD == 1:  # The boards' own edges, where they still take the light.
        box('table edge', 0, 0, 0, -1.25, 1.24, -3.3, 3.3, 2.28, 2.449, la.PLANK, DEAL, omit='tb')
        for side in (-2.6, 1.76):
            box('table edge', 0, 0, 0, side, side+.84, -3.3, 3.3, 1.34, 1.499, la.PLANK, DEAL, omit='tb')
    if la.LOD > 2:  # Its shade underneath.
        add('table leg', la.PLANK, mixed(DEAL, .5), [(0, -2.5, 0), (0, 2.5, 0), (0, 2.5, 2.3), (0, -2.5, 2.3)], [(0, 1, 2, 3), (3, 2, 1, 0)])
        return
    for y in (-2.45, 2.45):
        out = math.copysign(1, y)
        for side in (-1, 1):  # Legs, seat bearer and top cleat: planks on edge, bolted face to face.
            foot, head = np.array((side*2.44, y+out*.09, 0)), np.array((side*.62, y+out*.09, 2.28))
            board('table leg', foot-np.array((side*.17, 0, 0)), head-foot, (side, 0, .0), 1, .36, .36, .15, (0, out, 0), la.LOD == 0)
        board('table bearer', (-2.6, y-out*.02, 1.02), (5.2, 0, 0), (0, 0, 1), 1, .32, .32, .14, (0, out, 0), la.LOD == 0)
        if la.LOD == 0:
            board('table cleat', (-1.1, y-out*.02, 2.0), (2.2, 0, 0), (0, 0, 1), 1, .28, .28, .14, (0, out, 0), True)
            board('table brace', (-.11, y-out*.1, 1.2), (0, -out*1.75, 1.05), (1, 0, 0), 1, .22, .22, .12, (0, 0, 1))
            for side in (-1, 1):
                for bx, bz in ((side*1.72, 1.18), (side*.86, 2.14)):
                    hub = f.regular(bx, bz, .07, 6)
                    order = hub[::-1] if out > 0 else hub
                    add('table bolt', PAINT, (.42, .42, .43), [(px, y+out*.262, pz) for px, pz in order], [tuple(range(6))])


def pillar(rng):
    """A stone column: a chamfered square plinth, a moulded base, a round shaft that narrows, a capital under a square slab."""
    la.block('plinth', -3.4, 3.4, -3.4, 3.4, 0, 1.3, hk.STONE, hk.RUSTIC, edge=.16)
    la.lathe('column', [(2.95, 1.3), (3.05, 1.5), (3.0, 1.72), (2.7, 1.85), (2.55, 1.98), (2.72, 2.14), (2.62, 2.32), (2.36, 2.42), (2.3, 2.9), (2.08, 5.7), (2.06, 5.95),
                        (2.26, 6.05), (2.26, 6.2), (2.12, 6.28), (2.3, 6.5), (2.75, 6.8), (2.95, 6.9), (2.95, 7.0)], 32, hk.STONE, hk.DRESSING, top=False)
    la.block('abacus', -3.1, 3.1, -3.1, 3.1, 7.0, 7.7, hk.STONE, hk.DRESSING, edge=.12, foot=.9)
    add('abacus', hk.STONE, mixed(hk.DRESSING, .55), level(f.rect(-3.1, 3.1, -3.1, 3.1), 7.0), [(3, 2, 1, 0)])


PROPS = {'plaza': (plaza, 'hex'), 'plaza-pillars': (plaza_pillars, 'hex'), 'plaza-hedge': (plaza_hedge, 'hex'),
         'plaza-pond': (plaza_pond, 'hex'), 'plaza-flowers': (plaza_flowers, 'hex'), 'plaza-flowers-pillars': (plaza_flowers_pillars, 'hex'),
         'garden-bed': (garden_bed, 'hex'), 'fountain': (fountain, 'hex'), 'formal-garden-hex': (formal_garden_hex, 'hex'),
         'formal-garden-round': (formal_garden_round, 'hex'), 'formal-garden-star': (formal_garden_star, 'hex'),
         'grandstand': (grandstand, 'small'), 'bench': (park_bench, 'small'), 'picnic-table': (picnic_table, 'small'),
         'pillar': (pillar, 'small')}


def finished(obj):
    """A part's shading and its finish's scale."""
    la.crafted(obj)
    if obj['board_material'] in REPEATS and not obj.get('own'):
        u.wrap_uv(obj, REPEATS[obj['board_material']])


def write(name, builder, seed, size, folder, marked=None):
    """Writes one prop in its levels: builder(rng) makes the level la.LOD, for the zoom where a pixel is la.PIXEL wide;
    marked(level) marks a level's colour slots and gives the file's extras."""
    levels, la.LOD, la.PIXEL, count = {}, 0, 0.0, 3
    while la.LOD < count:
        LIGHTS.clear()
        kb.build_scene(name, lambda: builder(random.Random(sum(map(ord, seed+name)))), finished, lambda obj: False)
        built = levels[la.LOD] = shared.export_model(shared.objects, f'{name}-lod{la.LOD}', level=0, exact=True)
        for material in built['materials']:
            for texture in material.get('textures', ()):
                # The exporter names textures from a building's folder; a prop's lies two under models/board.
                texture['filename'] = texture['filename'].replace('../../board/textures/', '../../textures/')
        if not la.LOD:
            low, high = la.box_of(built)
            count = 4 if np.linalg.norm(high-low) < la.SMALL else 3
        la.PIXEL = max(high-low)/(*la.SWITCHES, 1)[la.LOD]
        la.LOD += 1
    extras = [marked(built) for built in levels.values()][0] if marked else {}
    if LIGHTS:
        extras['mmNightLights'] = LIGHTS
    triangles = [sum(len(part['indices'])//3 for mesh in built['meshes'] for part in mesh['parts']) for built in levels.values()]
    assert triangles[0] <= LIMITS[size], (name, triangles)
    folder = Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else folder
    folder.mkdir(parents=True, exist_ok=True)
    write_glb(folder/(name+'.glb'), levels=levels, **({'extras': extras} if extras else {}))
    print('RESULT', name, 'triangles', *triangles, 'box', *(high-low).round(2),
          'far boxes', *(max(abs(np.concatenate(la.box_of(built))-np.concatenate((low, high)))/max(high-low)).round(3) for built in levels.values()))


if __name__ == '__main__' and '--' in sys.argv:
    wanted = [arg for arg in sys.argv[sys.argv.index('--')+1:] if arg in PROPS]
    for name, (builder, size) in PROPS.items():
        if not wanted or name in wanted:
            write(name, builder, 'parks', size, PARKS)
