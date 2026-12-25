"""The swimming pools, their deck slabs and the garden ponds. A pool is a white stone coping round tiled walls and clear
water, on a flagged deck where it has one, with steel ladders and lane ropes; loungers and parasols stand on the long
deck slab. A pond is a turf bank and a pebble shore round dark water, with rocks, reeds and lilies. The pools keep the
outlines they were first made to (pool_outlines.json, from pool_outlines.py), which the layouts that place them rely on,
and their colour slots.

Run: blender -b --factory-startup --python pool_props.py -- [name ...]   (none: all)
Writes data/models/board/scenery/pools/<name>.glb and scenery/parks/pond-<n>.glb with every level they draw at. The parts
they share with the park props, and the levels, are park_props.py's.
"""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import park_props as pp
from park_props import CLOTH, PAINT, TAU, add, at, box, f, hk, la, u

OUTLINES = json.loads((HERE/'pool_outlines.json').read_text(encoding='utf-8'))
STONE = u.STONE  # White stone: the coping.
PAVERS = hk.STONE  # Limestone flags: a deck.
COPING, TILE, DECK, WATER = (1, .985, .96), (.74, .88, .92), (.86, .86, .84), (.80, .80, .80)
STEEL, LANE_MARK, CANVAS, CANVAS_PALE = (.80, .82, .83), (.07, .17, .34), (.20, .42, .62), (.94, .94, .91)
BANK, PEBBLES, MURK = (.66, .80, .50), (.66, .60, .50), (.80, .34, .20)
TOP, LEVEL, DECK_TOP = 1.5, 1.1, .5  # A pool's coping, its water and its deck, above the ground.
BED = .52  # The water's depth: its floor lies over the deck slab the pool may stand on.
# The colour slots an editor recolours a pool by: the parts by name, and each one's own colour.
SLOTS = (('Wall', TILE), ('Coping', COPING), ('Deck', DECK), ('Water', WATER))


def ends(ring, axis):
    """The lowest and highest coordinate of an outline."""
    return min(p[axis] for p in ring), max(p[axis] for p in ring)


def across(ring, axis, value):
    """Where the line at `value` on an axis enters and leaves an outline, and the direction into it at each end."""
    spots = []
    for p, q in zip(ring, ring[1:]+ring[:1]):
        if (p[axis] > value) != (q[axis] > value):
            t = (value-p[axis])/(q[axis]-p[axis])
            (ox, oy), other = f.outward(p, q), p[1-axis]+(q[1-axis]-p[1-axis])*t
            spots.append((other, (other, value) if axis else (value, other), (-ox, -oy)))
    spots.sort()
    return [spot[1:] for spot in (spots[0], spots[-1])]


def deck(outline, border=0):
    """A slab of flags, its edge rubbed, a darker course laid round it `border` wide."""
    pp.loft('pool deck', [pp.level(f.inset(outline, by) if by else outline, z) for by, z in (((0, 0), (0, DECK_TOP-.12), (.12, DECK_TOP)) if not la.LOD else ((0, 0), (.3, DECK_TOP)))],
            PAVERS, DECK, 9, tones=[.75, .95, 1][:3-bool(la.LOD)], seam=1)
    field = f.inset(outline, .3 if la.LOD else .12)
    if border and la.LOD < 2:
        outer, field = field, f.inset(outline, border)
        pp.loft('pool deck border', [pp.level(outer, DECK_TOP), pp.level(field, DECK_TOP)], PAVERS, pp.mixed(DECK, .8), border*3)
    f.cap('pool deck', field, DECK_TOP, PAVERS, DECK)


def ladder(spot, inward):
    """A pool ladder over the coping: two bent steel rails, treads between them down into the water."""
    a = math.degrees(math.atan2(inward[1], inward[0]))-90  # Its own frame: +y into the pool.
    p = lambda px, py, pz: (*at(*spot, a, px, py), pz)
    for side in (-.62, .62) if la.LOD < 2 else (0,):
        path = [(-1.7, TOP-.05), (-1.7, TOP+.95), (-1.5, TOP+1.45), (-1.1, TOP+1.7), (-.45, TOP+1.7), (0, TOP+1.4), (.24, TOP+.8), (.28, LEVEL-.45)]
        la.rod('ladder', [p(side, *q) for q in path], max(.12, .2*la.PIXEL), PAINT, STEEL, 5 if not la.LOD else 3, keep=True)
    for z in (TOP-.05, LEVEL-.2):
        if not la.LOD:
            box('ladder tread', *spot, a, -.56, .56, .14, .46, z, z+.07, PAINT, STEEL, omit='')


def lanes(edge, count):
    """The lanes along the longer way: ropes of floats in red and white, a dark line on the floor down each lane's middle."""
    long = 0 if ends(edge, 0)[1]-ends(edge, 0)[0] > ends(edge, 1)[1]-ends(edge, 1)[0] else 1
    (a0, a1), (b0, b1) = ends(edge, long), ends(edge, 1-long)
    point = lambda along, side: (along, side) if long == 0 else (side, along)
    for lane in range(count) if la.LOD < 2 else ():
        middle, half = b0+(b1-b0)*(lane+.5)/count, .32
        strip = [point(a0+3, middle-half), point(a1-3, middle-half), point(a1-3, middle+half), point(a0+3, middle+half)]
        f.cap('lane mark', strip if long == 0 else strip[::-1], LEVEL-BED+.03, CLOTH, LANE_MARK)
        if not lane:
            continue
        side, start, stop = b0+(b1-b0)*lane/count, a0+.2, a1-.2
        steps = round((stop-start)/(1.5 if not la.LOD else 4.5))
        for k in range(steps):
            p, q = (start+(stop-start)*(k+j)/steps for j in (.04 if not la.LOD else 0, .96 if not la.LOD else 1))
            tone = CANVAS_PALE if k % 2 == 0 else (.78, .16, .15)
            if la.LOD:
                quad = [(*point(p, side-.2), LEVEL+.12), (*point(q, side-.2), LEVEL+.12), (*point(q, side+.2), LEVEL+.12), (*point(p, side+.2), LEVEL+.12)]
                add('lane rope', CLOTH, pp.mixed(tone, .75), quad, [(0, 1, 2, 3) if long == 0 else (3, 2, 1, 0)])
            else:
                la.rod('lane rope', [(*point(p, side), LEVEL+.04), (*point(q, side), LEVEL+.04)], .16, CLOTH, tone, 6)


def pool(name, lane_count=0, ladders=2):
    """One pool of the outlines: its coping and tiled walls, its water, what stands at its edge."""
    entry = {part: pp.coarse(ring) for part, ring in OUTLINES[name].items()}
    if 'deck' in entry:
        deck(entry['deck'])
    coping, wide = entry['coping'], 2.0
    pp.kerb(coping, wide, 0, TOP, TOP-.12, STONE, COPING, edge=.2, name='coping', joint=2.7)
    edge = f.inset(coping, wide)
    if la.LOD < 2:
        pp.loft('pool wall', [pp.level(edge, TOP-.12), pp.level(edge, LEVEL-BED)], STONE, TILE, 10, tones=[1, .82])
    pp.water('pool', edge, LEVEL, BED, WATER)
    if lane_count:
        lanes(edge, lane_count)
    wide_one = ends(edge, 0)[1]-ends(edge, 0)[0] > ends(edge, 1)[1]-ends(edge, 1)[0]
    low, high = ends(edge, 0 if wide_one else 1)
    for k in range(ladders):  # One on each long side, at opposite ends.
        ladder(*across(edge, 0 if wide_one else 1, low+(high-low)*((.24, .76)[k] if ladders > 1 else .5))[k])


def lounger(x, y, a, colour):
    """A sun lounger, its head to +y in its own frame: a white frame on legs, a cushion, its back raised."""
    z, p = DECK_TOP, lambda px, py, pz: (*at(x, y, a, px, py), pz)
    if la.LOD < 2:
        for side in (-.86, .86):
            la.rod('lounger', [p(side, -2.5, z+.62), p(side, 2.4, z+.62)], .09, PAINT, CANVAS_PALE, 4, keep=la.LOD == 1)
            for py in (-2.1, 1.7) if not la.LOD else ():
                la.rod('lounger', [p(side, py, z), p(side, py, z+.62)], .08, PAINT, CANVAS_PALE, 4)
    rise = (z+.70, z+.92)
    box('lounger cushion', x, y, a, -.85, .85, -2.5, .9, *(rise if not la.LOD else (z+.1, z+.9)), CLOTH, colour)
    back = [p(px, py+dy, pz+dz) for dy, dz in ((0, 0), (.12, -.2)) for px, py, pz in ((-.85, .92, z+.92), (.85, .92, z+.92), (.85, 2.45, z+2.05), (-.85, 2.45, z+2.05))]
    add('lounger cushion', CLOTH, colour, back, [(0, 1, 2, 3), (7, 6, 5, 4)]+([(3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4)] if not la.LOD else []))
    if not la.LOD:  # A rolled towel for a pillow.
        la.rod('lounger pillow', [p(-.6, 2.05, z+1.92), p(.6, 2.05, z+1.92)], .2, CLOTH, CANVAS_PALE, 6)


def parasol(x, y):
    """A parasol of eight panels in turn blue and white, its canvas a little slack between the ribs, on a weighted foot."""
    z = DECK_TOP
    la.lathe('parasol foot', [(.9, z), (.9, z+.2), (.2, z+.32)], 10, PAINT, (.42, .43, .44), x, y)
    la.lathe('parasol pole', [(max(.12, .15*la.PIXEL), z+.2), (max(.12, .15*la.PIXEL), z+6.6)], 6, PAINT, CANVAS_PALE, x, y, keep=la.LOD < 2)
    rim, low, high, crown = f.regular(x, y, 4.0, 8), z+5.3, z+5.75, (x, y, z+7.0)
    for i in range(8):
        p, q, colour = rim[i], rim[(i+1) % 8], CANVAS if i % 2 else CANVAS_PALE
        mid = (x+(p[0]+q[0]-2*x)*.27, y+(p[1]+q[1]-2*y)*.27, z+6.25)
        top = [(*p, high), (*q, high), crown, mid]
        add('parasol', CLOTH, colour, top, [(0, 1, 3), (1, 2, 3), (2, 0, 3)] if not la.LOD else [(0, 1, 2)])
        add('parasol lining', CLOTH, tuple(v*.62 for v in colour), [(px, py, pz-.06) for px, py, pz in top], [(3, 1, 0), (3, 2, 1), (3, 0, 2)] if not la.LOD else [(2, 1, 0)])
        if not la.LOD:
            add('parasol valance', CLOTH, colour, [(*p, low), (*q, low), (*q, high), (*p, high)], [(0, 1, 2, 3), (3, 2, 1, 0)])


def long_deck():
    """The long pool deck: loungers down both sides of its pools, a parasol at each end of a row."""
    deck(OUTLINES['sport-1-deck']['land@0.3'], 1.8)
    for side in (-1, 1):
        for y in (-3.4, 0, 3.4, 10.2, 13.6, 17.0):
            lounger(side*13.6, y, -90*side, CANVAS)
        for y in (-7.4, 6.8, 21.0):
            parasol(side*13.9, y)


def round_deck(rng):
    """The round pool deck, with its two planters where they always stood."""
    deck(OUTLINES['sport-3-deck']['land@0.3'], 2.4)
    for x, y in ((-1.2, 18.95), (16.35, 2.2)):
        pp.kerb(pp.ring(4.4, 28, x, y), .8, DECK_TOP, DECK_TOP+1.5, DECK_TOP+1.0, STONE, COPING, name='planter', joint=2.3)
        f.cap('planter soil', pp.ring(3.6, 28, x, y), DECK_TOP+1.1, pp.MULCH, (1, 1, 1))
        pp.shrub(x, y, DECK_TOP+1.1, 5.13, rng)
        for i, tint in enumerate((pp.PINK, pp.WHITE, pp.YELLOW)*2):
            sx, sy = pp.polar(2.75, i*60)
            pp.shrub(x+sx, y+sy, DECK_TOP+1.1, 1.5, rng, tint)


def pond(source, rng, jetty=False):
    """A garden pond in the outline of a pool: a turf bank up to its lip, a pebble shore down into still water, rocks in
    groups on the lip, reeds and lilies in the shallows."""
    lip = pp.coarse(OUTLINES[source]['coping'])
    ring = lambda by, z: pp.level(f.inset(lip, by), z)
    bank = [ring(-3.4, 0), ring(-2.2, .55), ring(-.9, .88), ring(.3, .86)] if la.LOD < 2 else [ring(-3.4, 0), ring(-.3, .9)]
    pp.loft('pond bank', bank, u.TURF, BANK, 30, tones=[.72, .95, 1, .92][:len(bank)], smooth=62)
    shore = [ring(.3, .86), ring(1.2, .60), ring(3.6, .22)] if la.LOD < 2 else [ring(-.3, .9), ring(1.9, .4)]
    pp.loft('pond shore', shore, la.GRANITE, PEBBLES, 8, tones=[1, .8, .5][:len(shore)], smooth=62)
    pp.water('pond', f.inset(lip, 1.7), .5, .28, MURK)
    lip = OUTLINES[source]['coping']  # What stands on it keeps its place at every level.
    count = len(lip)
    inner = f.inset(lip, 3.0)
    for i in range(0, count, max(1, count//8)):
        x, y = lip[i]
        for size in (rng.uniform(1.3, 2.0), rng.uniform(.7, 1.1), rng.uniform(.5, .8)):
            a, d = rng.uniform(0, TAU), rng.uniform(.4, 1.7)
            la.boulder(x+d*math.cos(a), y+d*math.sin(a), .55, size, size*rng.uniform(.7, 1.0), rng)
    for i in rng.sample(range(count), 5):
        (x, y), (tx, ty) = inner[i], f.unit(inner[i-1], inner[(i+1) % count])
        for by, tall in ((-2.0, 4.0), (0, 5.3), (1.8, 4.6)):
            pp.reeds(x+tx*by+rng.uniform(-.5, .5), y+ty*by+rng.uniform(-.5, .5), .3, rng, count=16, tall=tall, spread=1.1)
    for i in rng.sample(range(count), 4):
        x, y = f.inset(lip, -1.4)[i]
        pp.shrub(x, y, .6, rng.uniform(2.2, 3.4), rng, rng.choice((None, pp.VIOLET, pp.PINK)))
    bank = f.inset(lip, -1.0)
    for _ in range((110, 45, 0)[la.LOD]):  # The bank's longer grass.
        i, t, a = rng.randrange(count), rng.random(), rng.uniform(0, TAU)
        (x, y), (tx, ty) = bank[i], bank[(i+1) % count]
        s = rng.uniform(.7, 1.3)*(1, 1.4)[la.LOD]
        u.tilted(u.SPIKE, pp.mixed(BANK, rng.uniform(1.25, 1.6)), x+(tx-x)*t+rng.uniform(-1.4, 1.0), y+(ty-y)*t+rng.uniform(-1.4, 1.0), .5, s*.8, s, a, math.radians(rng.uniform(10, 45)))
    pads, middle = [], f.inset(lip, 5.0)
    cx, cy = (sum(p[k] for p in lip)/count for k in (0, 1))
    while len(pads) < 22:  # In three drifts.
        x, y = middle[(count//5+len(pads) % 3*count//3) % count]
        x, y = x+(cx-x)*.15+rng.gauss(0, 2.2), y+(cy-y)*.15+rng.gauss(0, 2.2)
        if pp.within(f.inset(lip, 3.2), x, y) and all(math.dist((x, y), pad) > 1.7 for pad in pads):
            pads.append((x, y))
    pp.lilies(pads, .5, rng, .95)
    if jetty:  # A timber jetty from the bank out over the water.
        x, y = max(lip, key=lambda p: p[1])
        a = math.degrees(math.atan2(cy-y, cx-x))-90
        p = lambda px, py, pz: (*at(x, y, a, px, py), pz)
        way = lambda dx, dy, dz: (*at(0, 0, a, dx, dy), dz)
        la.boards('jetty', p(-1.6, -1.6, 1.42), way(3.2, 0, 0), way(0, 1, 0), 24, .45, .40, .14, rng, la.TIMBER, (0, 0, 1))
        for px in (-1.25, 1.25):
            box('jetty beam', x, y, a, px-.14, px+.14, -1.5, 9.0, .98, 1.28, la.PLANK, pp.mixed(la.TIMBER, .7), omit='t')
            for py in (2.6, 5.7, 8.8):
                la.lathe('jetty post', [(.24, .2), (.24, 2.1), (.1, 2.25)], 7, la.PLANK, la.TIMBER, *at(x, y, a, px*1.36, py), keep=la.LOD == 1)


POOLS = {'freeform': {}, 'rectangular-no-deck': {'lane_count': 4}, 'rectangular': {'lane_count': 4}, 'round-no-deck': {}, 'sport-1-main': {'lane_count': 3},
         'sport-1-wading': {'ladders': 1}, 'sport-2': {}, 'sport-3-main': {}, 'sport-3-wading': {'ladders': 1}, 'sport-4': {}, 'sport-5': {'lane_count': 4}}
OTHERS = {'sport-1-deck': lambda rng: long_deck(), 'sport-3-deck': round_deck, 'pond-1': lambda rng: pond('freeform', rng),
          'pond-2': lambda rng: pond('sport-2', rng, jetty=True), 'pond-4': lambda rng: pond('sport-4', rng)}


def colour_slots(level):
    """Marks a pool's parts for recolouring: each vertex's slot by its material, the white stone's by its tint (the
    coping's own, or the tiles'). Gives the file's slots."""
    sizes = {'POSITION': 3, 'NORMAL': 3, 'COLOR': 4, 'TEXCOORD0': 2}
    material = {part['meshpartid']: part['materialid'] for node in level['nodes'] for part in node.get('parts', ())}
    for mesh in level['meshes']:
        stride = sum(sizes[name] for name in mesh['attributes'])
        colour = sum(sizes[name] for name in mesh['attributes'][:mesh['attributes'].index('COLOR')])
        slots = [0]*(len(mesh['vertices'])//stride)
        for part in mesh['parts']:
            key = material.get(part['id'], '')
            for index in part['indices']:
                red, _, blue = mesh['vertices'][index*stride+colour:index*stride+colour+3]
                slots[index] = 4 if key == la.WATER else 3 if key == PAVERS else 0 if key != STONE else 1 if blue > red*1.05 else 2
        mesh['slots'] = slots
    return {'mmColourSlots': [{'name': slot, 'colour': '#%02x%02x%02x' % tuple(round(255*v) for v in colour), 'presets': []} for slot, colour in SLOTS]}


if __name__ == '__main__' and '--' in sys.argv:
    wanted = [arg for arg in sys.argv[sys.argv.index('--')+1:] if arg in POOLS or arg in OTHERS]
    for name, look in POOLS.items():
        if not wanted or name in wanted:
            pp.write(name, lambda rng: pool(name, **look), 'pools', 'hex', la.SCENERY/'pools', colour_slots)
    for name, builder in OTHERS.items():
        if not wanted or name in wanted:
            pp.write(name, builder, 'pools', 'hex', la.SCENERY/('parks' if name.startswith('pond') else 'pools'))
