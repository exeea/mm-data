"""The standard buildings as connected building kits: their pieces GLBs and kit JSONs.

Run: blender -b --factory-startup --python standard_buildings.py -- [light|medium|heavy|hard|civilian|castle-brian ...]
Writes data/models/buildings/standard/building-<weight>-pieces.glb and building-<weight>.json, for the game's bays kit
(GeneratedKit, BayKit), as theme_kits writes the looks' (its piece frame, levels of detail and export). Then
`python far_levels.py building-<weight>` (the system Python) selects the visible panels for the distant level.

A weight is told by its walls and by its roof, at any distance, without its colour:
- civilian: thin walls, small windows, stairs and porches; a felt roof without a parapet, laundry and huts on it;
- light (hand-made art): bands of windows between bands of pale wall, the palest of all; a gravel roof;
- medium: a grid of concrete, beams as strong as columns, wide windows deep in it; a grey roof in a pale rim, a glass gallery and plants on it;
- heavy: stone piers over the whole height, dark walls between them; a dark roof in a broad ring of pale stone;
- hardened: battered concrete, embrasures under visors of armour; a parapet of teeth round a sandy roof with
  armoured shutters and vents;
- Castle Brian: no window but slits, slabs of armour between buttresses; one unbroken belt of armour round a black roof.
The stronger a building, the fewer its windows and lights and the thicker its roof's edge. No other weight has its roof
fittings. Every bay is modelled here.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import civic_blocks as c
import civic_habitat as h
import hangar_kits as hk
import roof_fields as rf
import roof_fittings as roof
import theme_kits as k
import weathering
from building_lod import collapsed
from civic_habitat import CAST, PAINT, PANELS, SLATS, STEEL, add, cuboid, disc, round_prism
from glb_geometry import write_glb
from roof_fields import BED, GROOVE, LAID, NIGHT, Quarter, Style
from theme_kits import LEVEL, W

MATTE = hk.MATTE
BUNKER = hk.BUNKER
WHITE = 'structures/common/white-stone'
ASHLAR = 'structures/heritage/limestone'
GRANITE = 'structures/imperial/roof-pavers'  # Dark slabs.
SLABS = 'structures/buildings/armour-deck'  # Slabs of armour, 6 m a side.
SIDEWALK = 'structures/buildings/light-sidewalk'
DARK = (.20, .21, .22)
KERB = (.70, .70, .67)
BACK = (.62, .62, .58)
FLAGS = 'structures/buildings/fortress-roof'  # Large square stone slabs.
ROOF = 'structures/buildings/roof-slabs'  # Pale slabs of 11 by 6 m, which each weight's roof tints.
# A weight's flat roof tells it from above: civilian felt and slabs, light gravel, medium concrete, heavy stone slabs inside
# pale copings, hardened bunker concrete, Castle Brian armour plate: from light on each darker than the one before.
DECKS = {**roof.DECKS, CAST: 18.0, FLAGS: 24.0, BUNKER: 18.0, SLABS: 36.0, ROOF: 62.4}
LOBBY = (.72, .66, .50)  # A lit hall behind a doorway's glass.
WINDOW = 'structures/buildings/window-glass'  # Half a mirror of what is around it.
ROOM, SKY = (.31, .35, .36), (.82, .86, .88)  # A pane over a dark room, and one that catches more of the sky.
SHEET, PLATE = hk.SHEET, hk.PLATE
# Armour, tinted dark, streaked or plain. Painted steel would flash in the sun: these are matte.
ARMOURED, MATT = 'structures/common/bridge-concrete', 'structures/common/painted-render'
AWNINGS = (.52, .30, .24), (.34, .42, .42), (.66, .60, .48), (.36, .40, .34)
BLINDS = (.80, .78, .72), (.66, .66, .62), (.70, .64, .54)


# -- Windows, halls and loggias ---------------------------------------------------------------------------

def lobby(patch):
    """A hall's glass behind a doorway: lit panes between mullions, a transom over its doors."""
    y, x0, x1, z0, z1, whole = patch
    count = max(1, round((x1-x0)/3.2))
    for i in range(count):
        a, b = x0+(x1-x0)*i/count, x0+(x1-x0)*(i+1)/count
        add('lobby glass', WINDOW, LOBBY, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], [(0, 1, 2, 3)], light='night')
        if i:
            cuboid('lobby mullion', a-.15, a+.15, y-.2, y, z0, z1, STEEL, DARK, omit='bkt', detail=True)
    if z1-z0 > 9:
        cuboid('lobby transom', x0, x1, y-.2, y, z0+7.6, z0+8.0, STEEL, DARK, omit='klr', detail=True)


def glazing(rng, lit):
    """A pane's finish (tint, light): most dark, some pale with the sky, some lit at night."""
    pick = rng.random()
    return (SKY, 'off') if lit < pick < lit+.22 else (ROOM, 'night' if pick < lit else 'off')


def panes(patch, rng, lit, pitch=4.4, trim=DARK):
    """A window's panes between mullions in a frame, the blinds of some let down. What the opening's head hides is left out."""
    y, x0, x1, z0, z1, whole = patch
    count = max(1, round((x1-x0)/pitch))
    for i in range(count):
        a, b = x0+(x1-x0)*i/count, x0+(x1-x0)*(i+1)/count
        colour, light = glazing(rng, lit)
        foot = z1-(z1-z0)*rng.choice((0, 0, 0, .22, .4, .65))
        add('window', WINDOW, colour, [(a, y, z0), (b, y, z0), (b, y, foot), (a, y, foot)], [(0, 1, 2, 3)], light=light)
        if foot < z1:
            add('window blind', PAINT, rng.choice(BLINDS), [(a, y, foot), (b, y, foot), (b, y, z1), (a, y, z1)], [(0, 1, 2, 3)],
                light='night' if light == 'night' else None)
        if i:
            cuboid('window mullion', a-.14, a+.14, y-.3, y, z0, z1, STEEL, trim, omit='bkt', detail=True)
    for a, b, omit in ((x0, x0+.24, 'bklt'), (x1-.24, x1, 'bkrt')):
        cuboid('window frame', a, b, y-.35, y, z0, z1, STEEL, trim, omit=omit, detail=True)
    for a, b, omit in ((z0, z0+.26, 'bklr'), (z1-.26, z1, 'tbklr')):
        cuboid('window frame', x0, x1, y-.35, y, a, b, STEEL, trim, omit=omit, detail=True)


def loggia(patch, rng):
    """What makes an open loggia somebody's: a rail along its edge, a wall between neighbours, and on some a trough of
    plants, an awning or an air conditioner."""
    y, x0, x1, z0, z1, whole = patch
    h.rail('loggia rail', (x0, .35, z0), (x1, .35, z0), 3.2, 2.9)
    halves = [(x0, x1)]
    if x1-x0 > 12:
        middle = (x0+x1)/2
        cuboid('loggia wall', middle-.3, middle+.3, .1, y, z0, z1, WHITE, (.80, .79, .75), omit='bkt')
        halves = [(x0, middle-.3), (middle+.3, x1)]
    for a, b in halves:
        kind = rng.choice(('plants', 'awning', 'cooler', 'plants', None, None))
        if kind == 'plants':
            cuboid('loggia trough', a+.5, b-.5, .7, 1.7, z0, z0+1.2, PAINT, (.46, .44, .40), omit='bk')
            for i in range(round((b-a)/1.7)):
                h.foliage_clump(a+1.3+1.7*i, 1.2, z0+1.0, rng.uniform(1.5, 2.3), rng.uniform(1.2, 2.4), rng, depth=.8)
        elif kind == 'awning':
            low, high = z1-2.6, z1-.35
            add('loggia awning', PAINT, rng.choice(AWNINGS), [(a+.2, -.9, low), (b-.2, -.9, low), (b-.2, 2.2, high), (a+.2, 2.2, high),
                                                             (a+.2, -.9, low-.5), (b-.2, -.9, low-.5)], [(0, 1, 2, 3), (4, 5, 1, 0)])
        elif kind == 'cooler':
            h.ac_unit(b-2.2, y, z0+4.2)


# -- Weather ----------------------------------------------------------------------------------------------
STONE = WHITE, ASHLAR, GRANITE, PANELS, CAST, BUNKER  # What soot and rain show on.
SHIFT = .05  # How far a joined face's shade may leave what its corners had, as the eye sees it.
SKYWARD = [(math.sqrt(t)*math.cos(2.39996*i), math.sqrt(t)*math.sin(2.39996*i), math.sqrt(1-t)) for i, t in ((i, (i+.5)/20) for i in range(20))]


def aged(module):
    """Darkens a piece's stone where it lies in the shelter of its ledges and recesses, under the drip of what stands out
    over it and at the ground, cutting its faces where that changes across them."""
    verts, polygons = [], []
    storey = [(dx, dz) for dx in (0, -W, W) for dz in ((0, LEVEL, -LEVEL) if module == 'floor' else (0,))]
    for (_, _, _, detail, _), b in h.bins.items():
        for dx, dz in () if detail else storey:
            at = len(verts)
            verts += [(x+dx, y, z+dz) for x, y, z in b['v']]
            polygons += [tuple(i+at for i in face) for face in b['f']]
    tree = BVHTree.FromPolygons(verts, polygons)
    shades = {}

    def shade(point, n):
        key = tuple(round(v, 2) for v in (*point, *n))
        if key not in shades:
            x, y, z = point
            side = Vector((0, 0, 1)).cross(n).normalized() if abs(n.z) < .9 else Vector((1, 0, 0))
            up, start = n.cross(side), Vector(point)+n*.06
            hits = [tree.ray_cast(start, a*side+b*up+c*n, 9.0)[3] for a, b, c in SKYWARD]
            w = 1-.5*sum(1-d/9 for d in hits if d is not None)/len(hits)
            clear = min(1, max(0, min(x, W-x)/2))  # Bays meet in any order: no stain runs over a bay's ends.
            if abs(n.z) < .7:
                drip = tree.ray_cast(Vector(point)+n*.3, (0, 0, 1), 14.0)[3]
                if drip is not None:
                    w -= clear*.34*weathering.noise(x/1.5+y, module == 'base')**2*math.exp(-drip/6)
                if module == 'base':
                    w -= (.10+.14*clear*weathering.noise(x/2.6, 5))*math.exp(-z/2.6)
                w -= .12*clear*weathering.noise(x/9+3, z/7)
            elif n.z > 0:
                w -= .06+.16*clear*weathering.noise(x/3.1, y/2+9)
            shades[key] = max(.42, w)
        return shades[key]

    triangles = []
    for key, b in h.bins.items():
        if key[1] in STONE and not key[3]:
            for face in b['f']:
                for i in range(1, len(face)-1):
                    corners = [b['v'][face[j]] for j in (0, i, i+1)]
                    n = (Vector(corners[1])-Vector(corners[0])).cross(Vector(corners[2])-Vector(corners[0]))
                    if n.length > 1e-6:
                        triangles.append((key, corners, n.normalized()))
            b['v'], b['f'], b['w'] = [], [], []
    name = lambda p, q: tuple(sorted((tuple(round(v, 3) for v in p), tuple(round(v, 3) for v in q))))
    half = lambda p, q: tuple((a+b)/2 for a, b in zip(p, q))
    for _ in range(3):
        cut = set()
        for _, corners, n in triangles:
            for p, q in zip(corners, corners[1:]+corners[:1]):
                length = math.dist(p, q)
                if length > 9 or length > 2.4 and abs(shade(half(p, q), n)-(shade(p, n)+shade(q, n))/2) > .07:
                    cut.add(name(p, q))
        if not cut:
            break
        done = []
        for key, (p, q, r), n in triangles:
            while name(p, q) not in cut and {name(q, r), name(r, p)} & cut:  # Turned until its first side is a cut one.
                p, q, r = q, r, p
            if name(p, q) not in cut:
                done.append((key, [p, q, r], n))
                continue
            m = half(p, q)
            for a, b in ((r, p), (q, r)):  # The two halves, each cut again across its outer side.
                if name(a, b) in cut:
                    o = half(a, b)
                    done += [(key, [m, a, o], n), (key, [m, o, b], n)]
                else:
                    done.append((key, [m, a, b], n))
        triangles = done
    # A cut only stays where the shade needs it: `shift` is what the eye can lose of it.
    keys = [key for key, _, _ in triangles]
    shaded = np.array([[[shade(corner, n)] for corner in corners] for _, corners, n in triangles])
    left, corners, shaded = collapsed(np.array([corners for _, corners, _ in triangles]), keys, .002, True, colours=shaded**.45, shift=SHIFT)
    for t, points, shades in zip(left, corners.tolist(), (shaded[:, :, 0]**(1/.45)).tolist()):
        b = h.bins[keys[t]]
        b['f'].append(tuple(range(len(b['v']), len(b['v'])+3)))
        b['v'] += points
        b['w'] += shades


# What stands together on these roofs besides roof_fittings' own clusters.


def post(deck):
    """A watch post: an armoured cupola on a ring of concrete, its hatch and a walk to it."""
    def build(rng):
        h.round_prism('post ring', 0, 5.6, 0, 1.0, 8.6, BUNKER, (.84, .82, .78), 12)
        ring = lambda r, z, turn=0.0: [(r*math.cos(math.tau*(i+turn)/12), 5.6+r*math.sin(math.tau*(i+turn)/12), z) for i in range(12)]
        band = [(i, (i+1) % 12, 12+(i+1) % 12, 12+i) for i in range(12)]
        for name, r0, r1, z0, z1, key, colour in (('cupola collar', 6.8, 6.8, 1.0, 1.7, MATT, HARD_PLATE), ('cupola', 6.1, 5.7, 1.7, 3.0, MATT, HARD_PLATE),
                                                  ('cupola blocks', 5.4, 5.4, 3.0, 3.7, PAINT, (.05, .06, .07)), ('cupola', 5.9, 3.4, 3.7, 5.3, MATT, HARD_PLATE)):
            add(name, key, colour, ring(r0, z0)+ring(r1, z1), band+[tuple(range(12, 24))])
        for i in range(0, 12, 2):  # What parts its vision blocks.
            (x0, y0, _), (x1, y1, _) = ring(5.75, 0, -.12)[i], ring(5.75, 0, .12)[i]
            (x2, y2, _), (x3, y3, _) = ring(5.3, 0, .12)[i], ring(5.3, 0, -.12)[i]
            add('cupola post', MATT, HARD_PLATE, [(x, y, z) for z in (3.0, 3.7) for x, y in ((x0, y0), (x1, y1), (x2, y2), (x3, y3))], [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
        round_prism('cupola hatch', 0, 5.6, 5.3, 5.8, 1.9, MATT, HARD_PLATE, 10)
        for x, y, z in ring(7.7, 1.02, .5):
            disc('cupola bolt', x, y, z, .3, 'z', STEEL, DARK, 6, detail=True)
        cuboid('hatch kerb', -13, -8.6, -8.6, -4.2, 0, 1.2, BUNKER, (.84, .82, .78), omit='b')
        h.deck('hatch lid', -12.6, -9, -8.2, -4.6, 1.3, hk.ARMOUR, (1, 1, 1))
        roof.walk((-1.5, 1.5, -14, -3.4))
        roof.drain(rng, deck, 9, -8, 5)
    return build


TWIN = '-b'  # A bay's twin: the same bay built from another seed.


def storeys(bays, count=4):
    """`count` runs of upper-storey bays and their twins, each in an order of its own: the game picks a run a storey, so
    the storeys of one wall differ, and its lit windows do not stand in columns."""
    order = random.Random(len(bays))
    pool = [*bays, *(bay+TWIN for bay in bays)]
    return [order.sample(pool, len(bays)+i % 2) for i in range(count)]


def edged(run, margin='margin', planar={roof.PAVERS: 12.0, **DECKS}):
    """A flat roof's run with its margin laid under its edge."""
    return {**run, 'under': {'piece': margin, 'length': W}, 'planar': {**run['planar'], **planar}}


# -- Civilian ---------------------------------------------------------------------------------------------
CLAP = 'structures/common/clapboard'
PLANKS = 'structures/common/timber-planks'
SHINGLES = 'structures/common/timber-shingles'
FELT = 'structures/buildings/light-roof'  # Strips of roofing felt.
RENDER = 'structures/common/painted-render'
BRICK = 'structures/common/hollow-brick'
TIN = hk.TIN_ROOF
PAINTED = (.96, .95, .92)  # Clapboard and render are near white: a building's tint is their colour.
TRIM = (.97, .96, .93)
TIMBER = (.86, .82, .76)
OLD_TIMBER = (.56, .52, .48)
RAW = (.80, .79, .76)  # A concrete frame's columns and slab edges.
RUSTY = (.66, .64, .62)  # Tin sheet gone dull.
PAVED = 'structures/imperial/roof-pavers'
CLOTHES = ((.88, .88, .86), (.84, .82, .76), (.40, .47, .58), (.56, .30, .27), (.30, .33, .38), (.60, .62, .60))
STOREY = LEVEL/2  # A level is two storeys of rooms.
END = k.ROUND  # A wall-end piece's length: the kit stretches it to the room the bays leave.
MARGIN = 1.9  # How far the modelled kits' bays keep off a wall's ends: a Square hex's 20.8 of wall still takes a bay.


def quad(name, key, colour, a, b, c, d, both=False, **flags):
    """Four corners, counter-clockwise seen from where it faces; `both`: seen from behind too."""
    add(name, key, colour, [a, b, c, d], [(0, 1, 2, 3)]+([(3, 2, 1, 0)] if both else []), **flags)


def pane(x0, x1, z0, z1, y, rng, lit=.3, lean=0.0):
    """A pane at y, its head `lean` further in."""
    colour, light = glazing(rng, lit)
    quad('window', WINDOW, colour, (x0, y, z0), (x1, y, z0), (x1, y+lean, z1), (x0, y+lean, z1), light=light)


def clothesline(x0, x1, y, z, rng, count=4):
    """Washing on a line from x0 to x1."""
    cuboid('washing line', x0, x1, y-.03, y+.03, z-.03, z+.03, PAINT, DARK, omit='lr', detail=True)
    step = (x1-x0-1)/count
    for i in range(count):
        a, colour = x0+.5+i*step+rng.uniform(0, .3), rng.choice(CLOTHES)
        b, drop = a+rng.uniform(.5, .8)*step, rng.uniform(1.8, 2.8)
        middle, wide, sway = (a+b)/2, (b-a)/2, rng.uniform(-.5, .5)
        kind = rng.choice(('shirt', 'trousers', 'towel', 'shirt'))
        shapes = {'shirt': [((-1, -.12), (-.92, -.42), (.92, -.42), (1, -.12), (.3, 0), (-.3, 0)), ((-.55, -.42), (-.6, -1), (.6, -1), (.55, -.42))],
                  'trousers': [((-.5, 0), (-.58, -1), (-.1, -1), (0, -.3)), ((0, -.3), (.1, -1), (.58, -1), (.5, 0)), ((-.5, 0), (0, -.3), (.5, 0))],
                  'towel': [((-.8, 0), (-.8, -1), (.8, -.94), (.8, 0))]}
        for shape in shapes[kind]:  # The wind takes its lower end.
            corners = [(middle+wide*u, y-sway*v, z+drop*v) for u, v in shape]
            add('washing', PAINT, colour, corners, [tuple(range(len(shape))), tuple(range(len(shape)-1, -1, -1))], detail=True)


# Timber: a row of clapboard houses.

def sash(x, z0, z1, rng, width=2.8):
    """A sash window in the clapboard: casing boards, a sill, its meeting rail and glazing bar."""
    x0, x1 = x-width/2, x+width/2
    k.recess('sash', x0, x1, z0, z1, .3, TRIM, RENDER)
    pane(x0, x1, z0, z1, .26, rng)
    for a, b in ((x0-.4, x0), (x1, x1+.4)):
        cuboid('casing', a, b, -.14, 0, z0, z1+.45, RENDER, TRIM, omit='bk')
    cuboid('casing', x0-.5, x1+.5, -.2, 0, z1, z1+.45, RENDER, TRIM, omit='k')
    cuboid('window sill', x0-.55, x1+.55, -.4, 0, z0-.3, z0, RENDER, TRIM, omit='k')
    middle = (z0+z1)/2
    cuboid('sash rail', x0, x1, .12, .26, middle-.12, middle+.12, RENDER, TRIM, omit='klr', detail=True)
    cuboid('sash bar', x-.06, x+.06, .16, .26, z0, z1, RENDER, TRIM, omit='bkt', detail=True)


def plank_door(x, z0, rng, width=3.2, height=7.0):
    """A boarded door in a casing, a small lit pane in it."""
    x0, x1 = x-width/2, x+width/2
    k.recess('door', x0, x1, z0, z0+height, .3, TRIM, RENDER)
    quad('door leaf', PLANKS, OLD_TIMBER, (x0, .25, z0), (x1, .25, z0), (x1, .25, z0+height), (x0, .25, z0+height))
    quad('door pane', WINDOW, LOBBY, (x-.7, .2, z0+4.4), (x+.7, .2, z0+4.4), (x+.7, .2, z0+5.8), (x-.7, .2, z0+5.8), light='night')
    for a, b in ((x0-.4, x0), (x1, x1+.4)):
        cuboid('casing', a, b, -.14, 0, z0, z0+height+.45, RENDER, TRIM, omit='bk')
    cuboid('casing', x0-.5, x1+.5, -.2, 0, z0+height, z0+height+.45, RENDER, TRIM, omit='k')


def timber_rail(x0, x1, y, z, height=2.8):
    """A porch's or a balcony's rail along x: posts, a top rail and balusters."""
    cuboid('rail top', x0, x1, y-.15, y+.15, z+height-.25, z+height, RENDER, TRIM, omit='b')
    cuboid('rail foot', x0, x1, y-.1, y+.1, z+.3, z+.5, RENDER, TRIM, omit='b', detail=True)
    count = max(2, round((x1-x0)/.9))
    for i in range(1, count):
        x = x0+(x1-x0)*i/count
        cuboid('baluster', x-.08, x+.08, y-.08, y+.08, z+.5, z+height-.25, RENDER, TRIM, omit='bt', detail=True)


def porch(z, rng):
    """A porch across the bay's middle: a boarded deck up three steps, posts, a rail and a shingled lean-to roof."""
    x0, x1, out, roof = 3.0, 21.0, 4.4, z+8.2
    cuboid('porch deck', x0, x1, -out, 0, z-.3, z, PLANKS, TIMBER, omit='bk')
    quad('porch skirt', PLANKS, OLD_TIMBER, (x0, -out+.1, 0), (9.6, -out+.1, 0), (9.6, -out+.1, z-.3), (x0, -out+.1, z-.3))
    quad('porch skirt', PLANKS, OLD_TIMBER, (14.4, -out+.1, 0), (x1, -out+.1, 0), (x1, -out+.1, z-.3), (14.4, -out+.1, z-.3))
    for i in range(3):  # Steps up through the deck's front.
        cuboid('porch step', 9.6, 14.4, -out-.2+i*.5, -out+.5+i*.5, 0, (i+1)*z/3-.3*(i == 2), PLANKS, TIMBER, omit='bk')
    for x in (x0+.3, x1-.3):
        cuboid('porch post', x-.25, x+.25, -out+.1, -out+.6, z, roof-.2, RENDER, TRIM, omit='bt')
    timber_rail(x0+.55, 9.4, -out+.35, z)
    timber_rail(14.6, x1-.55, -out+.35, z)
    cuboid('porch beam', x0, x1, -out+.05, -out+.65, roof-.7, roof-.2, RENDER, TRIM, omit='')
    # The lean-to: shingles from the wall down to its beam, a little past it, and its boards from below.
    a, b = (0, roof+1.6), (-out-.5, roof-.3)
    quad('porch roof', SHINGLES, (.95, .93, .90), (x0-.4, b[0], b[1]), (x1+.4, b[0], b[1]), (x1+.4, a[0], a[1]), (x0-.4, a[0], a[1]))
    quad('porch roof boards', PLANKS, OLD_TIMBER, (x0-.4, a[0], a[1]-.15), (x1+.4, a[0], a[1]-.15), (x1+.4, b[0], b[1]-.15), (x0-.4, b[0], b[1]-.15))
    quad('porch roof edge', PLANKS, OLD_TIMBER, (x0-.4, b[0], b[1]-.15), (x1+.4, b[0], b[1]-.15), (x1+.4, b[0], b[1]), (x0-.4, b[0], b[1]))


def balcony(x0, x1, z, rng, out=3.0):
    """A boarded balcony on brackets, a rail round it."""
    cuboid('balcony deck', x0, x1, -out, 0, z-.3, z, PLANKS, TIMBER, omit='k')
    for x in (x0+.3, x1-.3):
        add('balcony bracket', PLANKS, OLD_TIMBER, [(x-.15, 0, z-.3), (x+.15, 0, z-.3), (x+.15, -out+.4, z-.3), (x-.15, -out+.4, z-.3),
                                                   (x-.15, 0, z-2.6), (x+.15, 0, z-2.6)], [(0, 3, 4), (1, 5, 2), (3, 2, 5, 4)], detail=True)
        cuboid('balcony post', x-.2, x+.2, -out+.05, -out+.45, z, z+2.8, RENDER, TRIM, omit='bt')
    timber_rail(x0+.5, x1-.5, -out+.25, z)


def timber_bay(rng, kind, base):
    """A house's front, two storeys of it: clapboard between corner boards, sash windows, a band board at the upper floor;
    on the ground a boarded foundation, and by kind a porch (`porch`), a balcony (`balcony`) or more windows."""
    foot = 1.2 if base else 0.0
    low, high = (foot+2.2, foot+6.8) if base else (2.4, 7.4), (11.4, 16.4)
    rows = {'pair': ((7, 17), (7, 17)), 'triple': ((5, 12, 19), (5, 12, 19)), 'mixed': ((7, 17), (5, 12, 19)),
            'balcony': ((6, 18), (5.5,)), 'porch': ((5.4, 18.6), (7, 17)), 'yard': ((7,), (7, 17))}[kind]
    holes = [(x-1.4, x+1.4, *span) for xs, span in zip(rows, (low, high)) for x in xs]
    if kind == 'porch':
        holes.append((10.4, 13.6, foot, foot+7.0))
    elif kind == 'balcony':
        holes.append((13.4, 16.6, STOREY+.3, STOREY+7.3))
    k.facade('wall clapboard', holes, foot, LEVEL, colour=PAINTED, du=4, dv=6, key=CLAP, amount=.8, **({'foot': foot} if base else {}))
    for xs, span in zip(rows, (low, high)):
        for x in xs:
            sash(x, *span, rng)
    for x0, x1, omit in ((0, .3, 'bkl'), (W-.3, W, 'bkr')):  # Corner boards: with the next bay's, a house's edge.
        cuboid('corner board', x0, x1, -.15, 0, foot, LEVEL, RENDER, TRIM, omit=omit+'t')
    cuboid('band board', .3, W-.3, -.12, 0, STOREY-.3+foot/2, STOREY+.3+foot/2, RENDER, TRIM, omit='klr')
    if base:
        cuboid('foundation', 0, W, -.2, 0, 0, foot, PLANKS, OLD_TIMBER, omit='bklr')
    if kind == 'porch':
        plank_door(12, foot, rng)
        porch(foot, rng)
    elif kind == 'balcony':
        plank_door(15, STOREY+.3, rng, height=7.0)
        balcony(10.5, 21.5, STOREY+.3, rng)
    elif kind == 'yard':
        h.round_prism('water butt', 17.5, -1.6, 0, 3.6, 1.4, PLANKS, OLD_TIMBER, 10)
        cuboid('downpipe', 17.3, 17.7, -.4, 0, 3.6, LEVEL, MATTE, DARK, omit='bkt', detail=True)
        cuboid('crate', 12.4, 14.8, -2.4, -.2, 0, 2.2, PLANKS, TIMBER, omit='b')
    k.back_wall(W, 0, LEVEL, depth=1.0)


def timber_end(rng, base):
    """A wall's end: plain clapboard between corner boards."""
    foot = 1.2 if base else 0.0
    k.facade('wall clapboard', [], foot, LEVEL, length=END, colour=PAINTED, du=6, dv=6, key=CLAP)
    for x0, x1 in ((0, .6), (END-.6, END)):
        cuboid('corner board', x0, x1, -.15, 0, foot, LEVEL, RENDER, TRIM, omit='bkt')
    cuboid('band board', .6, END-.6, -.12, 0, STOREY-.3+foot/2, STOREY+.3+foot/2, RENDER, TRIM, omit='klr')
    if base:
        cuboid('foundation', 0, END, -.2, 0, 0, foot, PLANKS, OLD_TIMBER, omit='bklr')
    k.back_wall(END, 0, LEVEL, depth=1.0)


def timber_eave(rng, kind):
    """The roof's edge: a fascia board on brackets under an eave of felt."""
    cuboid('eave fascia', 0, W, -1.0, -.8, -.6, 1.0, RENDER, TRIM, omit='klr')
    quad('eave boards', PLANKS, OLD_TIMBER, (0, 0, -.6), (W, 0, -.6), (W, -.8, -.6), (0, -.8, -.6))
    quad('eave felt', FELT, (1, 1, 1), (0, -1.0, 1.0), (W, -1.0, 1.0), (W, .6, 1.0), (0, .6, 1.0))
    for x in (3, 9, 15, 21):
        cuboid('eave bracket', x-.2, x+.2, -.8, 0, -1.5, -.6, RENDER, TRIM, omit='kt', detail=True)
    if kind == 'pipe':
        cuboid('downpipe head', 11.6, 12.4, -1.3, -1.0, -1.4, .4, MATTE, DARK, omit='k', detail=True)


def stovepipe(rng):
    cuboid('flashing', -1.2, 1.2, -1.2, 1.2, 0, .2, MATTE, DARK, omit='b', detail=True)
    h.round_prism('stovepipe', 0, 0, 0, 5.4, .5, MATTE, (.30, .30, .30), 8)
    h.round_prism('stovepipe cowl', 0, 0, 5.4, 6.0, .9, MATTE, DARK, 8)


def roof_hatch(rng):
    cuboid('hatch kerb', -2.6, 2.6, -2.6, 2.6, 0, 1.0, PLANKS, OLD_TIMBER, omit='b')
    h.deck('hatch lid', -2.9, 2.9, -2.9, 2.9, 1.05, PLANKS, TIMBER)


def roof_shed(rng):
    """A clapboard shed over the stairs, its roof of felt."""
    cuboid('wall shed', -4.4, 4.4, -3.6, 3.6, 0, 7.6, CLAP, PAINTED, omit='bt')
    for side in (-1, 1):
        add('wall shed gable', CLAP, PAINTED, [(side*4.4, -3.6, 7.6), (side*4.4, 3.6, 7.6), (side*4.4, 0, 10)], [(0, 1, 2)[::side]])
        quad('shed roof', FELT, (1, 1, 1), *[(x*side, y*side, z) for x, y, z in ((-5, -4.2, 7.2), (5, -4.2, 7.2), (5, 0, 10.05), (-5, 0, 10.05))])
        quad('shed roof underside', PLANKS, OLD_TIMBER, *[(x*side, y*side, z) for x, y, z in ((5, -4.2, 7.1), (-5, -4.2, 7.1), (-5, 0, 9.95), (5, 0, 9.95))])
    quad('shed door', PLANKS, TIMBER, (-1.8, -3.68, 0), (1.8, -3.68, 0), (1.8, -3.68, 6.6), (-1.8, -3.68, 6.6))


def barrels(rng):
    for x, y in ((-2, 0), (1.6, 1.2)):
        h.round_prism('barrel', x, y, 0, 3.4, 1.5, PLANKS, OLD_TIMBER, 10)
    cuboid('crate', .2, 3.0, -3.4, -.8, 0, 2.4, PLANKS, TIMBER, omit='b')


def washing(rng):
    """Two posts and the washing between them."""
    for x in (-8, 8):
        cuboid('line post', x-.2, x+.2, -.2, .2, 0, 6.2, PLANKS, OLD_TIMBER, omit='b')
        cuboid('line arm', x-.15, x+.15, -1.6, 1.6, 5.8, 6.1, PLANKS, OLD_TIMBER, omit='', detail=True)
    for y in (-1.3, 1.3):
        clothesline(-8, 8, y, 5.9, rng, 5)


# Masonry: infill in a thin concrete frame, built storey by storey as money allows.

def masonry_window(x, z, width, height, rng, wall, extra=None):
    """A small steel window in a reveal of its wall's finish; extra: `bars`, an `awning` of tin, an `ac` box under it."""
    x0, x1, z1 = x-width/2, x+width/2, z+height
    k.recess('reveal', x0, x1, z, z1, .45, wall[1], wall[0])
    pane(x0, x1, z, z1, .4, rng, .35)
    for a, b, c, d in ((x0, x0+.14, z, z1), (x1-.14, x1, z, z1), (x0, x1, z, z+.14), (x0, x1, z1-.14, z1), (x-.07, x+.07, z, z1)):
        cuboid('window frame', a, b, .3, .4, c, d, MATTE, (.62, .63, .63), omit='k', detail=True)
    cuboid('window sill', x0-.2, x1+.2, -.25, 0, z-.25, z, CAST, RAW, omit='k', detail=True)
    if extra == 'bars':
        for i in range(1, round(width/.55)):
            a = x0+width*i/round(width/.55)
            cuboid('window bars', a-.04, a+.04, -.06, .02, z, z1, MATTE, DARK, omit='bt', detail=True)
        for c in (z+height/3, z+2*height/3):
            cuboid('window bars', x0, x1, -.07, .01, c-.04, c+.04, MATTE, DARK, omit='lr', detail=True)
    elif extra == 'awning':
        a, b = (0, z1+1.1), (-1.9, z1+.35)
        quad('awning', TIN, RUSTY, (x0-.5, b[0], b[1]), (x1+.5, b[0], b[1]), (x1+.5, a[0], a[1]), (x0-.5, a[0], a[1]), both=True)
    elif extra == 'ac':
        h.ac_unit(x, 0, z-2.9)


def steel_door(x, z, rng, width=3.2, height=6.6):
    x0, x1 = x-width/2, x+width/2
    k.recess('reveal', x0, x1, z, z+height, .4, RAW, CAST)
    quad('door leaf', PAINT, rng.choice(((.34, .40, .44), (.42, .30, .24), (.30, .38, .32))), (x0, .35, z), (x1, .35, z), (x1, .35, z+height), (x0, .35, z+height))
    quad('door grille', WINDOW, LOBBY, (x-.8, .3, z+4.2), (x+.8, .3, z+4.2), (x+.8, .3, z+5.6), (x-.8, .3, z+5.6), light='night')


def masonry_bay(rng, kind, base):
    """Two storeys of a self-built block: columns and slab edges of raw concrete, infill of painted render or bare hollow
    brick, small windows as each household could afford them, pipes, air conditioners, dishes and washing."""
    render, brick = (RENDER, rng.choice((PAINTED, (.90, .89, .85), (.93, .90, .84))), 'wall render'), (BRICK, (1, 1, 1), 'brick infill')
    faded = (RENDER, rng.choice(((.86, .85, .81), PAINTED)), 'wall render')
    lower, upper, windows = {
        'render': (render, faded, [(0, 6.5, 2.8, 5.0, 3.2, 'bars'), (0, 17.5, 3.4, 2.6, 2.6, None), (1, 7, 2.6, 3.4, 3.4, 'awning'), (1, 17, 2.9, 3.4, 3.2, 'ac')]),
        'brick': (brick, brick, [(0, 7.5, 2.6, 3.4, 3.4, 'awning'), (0, 18, 4.2, 2.2, 2.2, None), (1, 6, 2.8, 2.6, 3.2, None), (1, 15.5, 2.8, 5.0, 3.2, 'bars')]),
        'mixed': (render, brick, [(0, 12, 2.6, 5.4, 3.4, 'bars'), (1, 6.5, 2.8, 3.4, 3.4, None), (1, 17.5, 2.9, 3.4, 3.2, 'ac')]),
        'patched': (faded, render, [(0, 6, 2.9, 3.4, 3.2, 'ac'), (0, 17, 2.6, 3.4, 3.4, 'bars'), (1, 7.5, 2.8, 5.0, 3.2, 'awning')]),
        'balcony': (render, render, [(0, 6.5, 2.6, 3.4, 3.4, None), (0, 17.5, 2.6, 3.4, 3.4, 'awning'), (1, 17, 2.8, 3.4, 3.4, None)]),
        'door': (render, faded, [(0, 17, 3.0, 3.4, 3.2, 'bars'), (1, 7, 2.6, 3.4, 3.4, None), (1, 17, 2.9, 3.4, 3.2, 'ac')]),
        'shop': (render, brick, [(1, 7, 2.8, 3.4, 3.4, 'awning'), (1, 17, 2.8, 2.6, 3.0, None)]),
        'plain': (brick, render, [(0, 8, 3.0, 3.4, 3.2, 'bars'), (1, 12, 2.6, 5.0, 3.4, 'bars')]),
    }[kind]
    foot = .2 if base else 0.0
    spans = ((foot, STOREY-.7), (STOREY+.1, LEVEL-.9))
    for half, wall in enumerate((lower, upper)):
        z0, z1 = spans[half]
        holes = [(x-w/2, x+w/2, z0+sill, z0+sill+height) for at, x, sill, w, height, extra in windows if at == half]
        if kind == 'door' and half == 0:
            holes.append((5.4, 8.6, foot, foot+6.6))
        elif kind == 'shop' and half == 0:
            holes.append((5, 19, foot, foot+6.4))
        elif kind == 'balcony' and half == 1:
            holes.append((6.4, 9.6, z0, z0+6.6))
        elif kind == 'patched' and half == 1:
            holes.append((14.5, 22.2, z0+1.2, z0+5.4))
        k.facade(wall[2], holes, z0, z1, colour=wall[1], du=4, dv=4, key=wall[0], amount=1.2 if wall[0] == RENDER else .5,
                 **({'foot': z0} if base and half == 0 else {}))
        for at, x, sill, w, height, extra in windows:
            if at == half:
                masonry_window(x, z0+sill, w, height, rng, wall, extra)
    for x0, x1, omit in ((0, .7, 'bkl'), (W-.7, W, 'bkr')):
        cuboid('frame column', x0, x1, -.15, 0, 0, LEVEL, CAST, RAW, omit=omit+'t')
    for z0, z1 in ((STOREY-.7, STOREY+.1), (LEVEL-.9, LEVEL)):
        cuboid('frame slab', 0, W, -.3, 0, z0, z1, CAST, (.74, .73, .70), omit='klr')
    cuboid('waste pipe', 1.2, 1.5, -.3, 0, foot, LEVEL, PAINT, (.74, .74, .70), omit='bkt', detail=True)
    if base:
        cuboid('threshold', 0, W, -.5, 0, 0, foot, CAST, KERB, omit='bklr')
    if kind == 'door':
        steel_door(7, foot, rng)
        h.lamp(7, 0, foot+7.3)
    elif kind == 'shop':
        k.recess('reveal', 5, 19, foot, foot+6.4, .4, RAW, CAST)
        quad('shop shutter', h.SLATS, (.66, .68, .66), (5, .35, foot), (19, .35, foot), (19, .35, foot+6.4), (5, .35, foot+6.4))
        sign = rng.choice(((.62, .26, .20), (.24, .40, .58), (.80, .66, .28)))
        cuboid('shop sign', 4.6, 19.4, -.25, 0, foot+6.6, foot+8.0, PAINT, sign, omit='k')
        a, b = (0, foot+6.6), (-2.6, foot+5.9)
        quad('awning', TIN, RUSTY, (4.6, b[0], b[1]), (19.4, b[0], b[1]), (19.4, a[0], a[1]), (4.6, a[0], a[1]), both=True)
    elif kind == 'balcony':
        z = STOREY+.1
        steel_door(8, z, rng)
        cuboid('balcony slab', 3, 21, -3.2, 0, z-.8, z, CAST, RAW, omit='k')
        h.rail('balcony rail', (3.15, -3.05, z), (20.85, -3.05, z), height=2.9, spacing=4.4)
        for x in (3.15, 20.85):
            cuboid('balcony rail side', x-.1, x+.1, -3.05, 0, z+2.68, z+2.9, STEEL, h.HANDRAIL, omit='b', detail=True)
        clothesline(4, 20, -2.4, z+5.6, rng, 5)
    elif kind == 'patched':  # Where the render has come away: the brick behind it, and a dish.
        z0 = spans[1][0]
        quad('brick infill', BRICK, (1, 1, 1), (14.5, .06, z0+1.2), (22.2, .06, z0+1.2), (22.2, .06, z0+5.4), (14.5, .06, z0+5.4))
        cuboid('dish arm', 18.4, 18.7, -1.1, 0, z0+6.2, z0+6.5, MATTE, DARK, omit='k', detail=True)
        h.disc('dish', 18.55, -1.15, z0+6.6, 1.3, '-y', PAINT, (.84, .84, .82), 10)
    k.back_wall(W, 0, LEVEL, depth=1.0)


def masonry_end(rng, base):
    """A wall's end: render between two columns, the slab edges across it."""
    foot = .2 if base else 0.0
    for z0, z1 in ((foot, STOREY-.7), (STOREY+.1, LEVEL-.9)):
        k.facade('wall render', [], z0, z1, length=END, colour=(.90, .89, .85), du=3, dv=4, key=RENDER, amount=1.2)
    for x0, x1 in ((0, 1.4), (END-1.4, END)):
        cuboid('frame column', x0, x1, -.15, 0, 0, LEVEL, CAST, RAW, omit='bkt')
    for z0, z1 in ((STOREY-.7, STOREY+.1), (LEVEL-.9, LEVEL)):
        cuboid('frame slab', 0, END, -.3, 0, z0, z1, CAST, (.74, .73, .70), omit='klr')
    if base:
        cuboid('threshold', 0, END, -.5, 0, 0, foot, CAST, KERB, omit='bklr')
    k.back_wall(END, 0, LEVEL, depth=1.0)


def masonry_parapet(rng, kind):
    """The roof's edge, never finished: the frame's columns stand on as stubs with their bars out, and brick between them
    as high as it got."""
    for x0, x1, omit in ((0, .7, 'l'), (W-.7, W, 'r')):
        cuboid('frame column', x0, x1, -.15, .6, 0, 2.6, CAST, RAW, omit='b'+omit)
        for x in (x0+.2, x1-.2):
            for y in (0, .4):
                cuboid('starter bars', x-.05, x+.05, y-.05, y+.05, 2.6, 4.6+rng.uniform(-.6, .4), MATTE, (.36, .26, .22), omit='b', detail=True)
    steps = {'low': ((.7, W-.7, 1.2),), 'wall': ((.7, W-.7, 3.0),), 'part': ((.7, 9.4, 3.0), (9.4, 14.2, 1.9), (14.2, W-.7, .8))}[kind]
    for x0, x1, height in steps:
        cuboid('brick infill', x0, x1, 0, .5, 0, height, BRICK, (1, 1, 1), omit='b')


def water_tank(rng):
    cuboid('tank stand', -2.6, 2.6, -2.6, 2.6, 0, 2.2, BRICK, (1, 1, 1), omit='b')
    h.deck('tank stand top', -2.9, 2.9, -2.9, 2.9, 2.22, CAST, RAW)
    h.round_prism('water tank', 0, 0, 2.25, 6.2, 2.5, PAINT, (.16, .36, .66), 12)
    h.round_prism('water tank lid', 0, 0, 6.2, 6.7, 1.9, PAINT, (.14, .31, .58), 12)
    cuboid('tank pipe', -.12, .12, -4.4, -2.5, .1, .34, PAINT, (.74, .74, .70), omit='b', detail=True)


def roof_shack(rng):
    """A room begun on the roof: brick under a tin lean-to."""
    cuboid('brick infill', -6, 6, -4.5, 4.5, 0, 6.6, BRICK, (1, 1, 1), omit='bt')
    quad('shack door', PAINT, (.34, .40, .44), (-1.5, -4.56, 0), (1.5, -4.56, 0), (1.5, -4.56, 5.6), (-1.5, -4.56, 5.6))
    quad('tin roof', TIN, RUSTY, (-6.8, -5.4, 6.4), (6.8, -5.4, 6.4), (6.8, 5.2, 7.6), (-6.8, 5.2, 7.6), both=True)
    for x, y in ((-4, -2), (3, 3), (5, -3)):
        cuboid('roof weight', x-.6, x+.6, y-.4, y+.4, 6.9+.11*(y+5.4)-.4, 7.2+.11*(y+5.4)-.4, BRICK, (.9, .9, .9), omit='b', detail=True)


def patches(key, tones, sheet):
    """Where the roof was mended: lengths of its finish laid over the leaks, one of them `sheet` (material, colour)."""
    def build(rng):
        for (x0, x1, y0, y1), tone in zip(((-13, 1, -11, -2), (-4, 12, -5, 6), (-12, -6, 4, 13)), tones):
            roof.lying('patch', key, (tone,)*3, x0, x1, y0, y1, roof.FLAT*(1 if x0 != -4 else 2))
        roof.lying('patch sheet', *sheet, 4, 10, 8, 12)
    return build


def brick_pile(rng):
    cuboid('brick pile', -2.4, 2.4, -1.4, 1.4, 0, 2.0, BRICK, (1, 1, 1), omit='b')
    cuboid('brick pile', -2.4, .8, -1.4, 1.4, 2.0, 3.0, BRICK, (.94, .94, .94), omit='b')
    h.round_prism('sand heap', 5, .5, 0, .9, 2.2, CAST, (.86, .80, .66), 8)
    h.round_prism('bucket', 3.2, -2.6, 0, 1.1, .5, PAINT, (.22, .24, .26), 8, detail=True)


def dish_mast(rng):
    cuboid('dish mast', -.12, .12, -.12, .12, 0, 4.4, MATTE, DARK, omit='b')
    h.disc('dish', 0, -.3, 4.2, 1.6, '-y', PAINT, (.84, .84, .82), 10)
    h.disc('dish', 0, -.29, 4.2, 1.6, '+y', PAINT, (.60, .60, .58), 10)


def civilian():
    timber_floors = ('pair', 'triple', 'mixed', 'balcony')
    masonry_floors = ('render', 'brick', 'mixed', 'patched', 'balcony')
    pieces = {
        **{f'timber-{kind}{twin}': (lambda rng, kind=kind: timber_bay(rng, kind, False)) for kind in timber_floors for twin in ('', TWIN)},
        **{f'timber-base-{kind}': (lambda rng, kind=kind: timber_bay(rng, kind, True)) for kind in ('porch', 'pair', 'yard')},
        **{f'eave-{kind}': (lambda rng, kind=kind: timber_eave(rng, kind)) for kind in ('plain', 'pipe')},
        'stovepipe': stovepipe, 'roof-hatch': roof_hatch, 'roof-shed': roof_shed, 'barrels': barrels, 'washing': washing,
        'felt-patches': patches(FELT, (.74, .62, .8), (TIN, RUSTY)), 'screed-patches': patches(CAST, (.62, .7, .56), (TIN, RUSTY)),
        'felt-margin': roof.margin(FELT, .6, 1.0, gutter=0, walk=0), 'margin': roof.margin(PAVED, .6, .3, walk=0),
        'timber-end': lambda rng: timber_end(rng, False), 'timber-base-end': lambda rng: timber_end(rng, True),
        'masonry-end': lambda rng: masonry_end(rng, False), 'masonry-base-end': lambda rng: masonry_end(rng, True),
        **{f'masonry-{kind}{twin}': (lambda rng, kind=kind: masonry_bay(rng, kind, False)) for kind in masonry_floors for twin in ('', TWIN)},
        **{f'masonry-base-{kind}': (lambda rng, kind=kind: masonry_bay(rng, kind, True)) for kind in ('door', 'shop', 'plain', 'render')},
        **{f'parapet-{kind}': (lambda rng, kind=kind: masonry_parapet(rng, kind)) for kind in ('low', 'wall', 'part')},
        'water-tank': water_tank, 'roof-shack': roof_shack, 'brick-pile': brick_pile, 'dish-mast': dish_mast,
    }
    timber_planar, masonry_planar = {CLAP: 18.0, RENDER: 18.0}, {RENDER: 18.0, BRICK: 12.0, CAST: 12.0}
    roofs = {
        'felt': {'material': FELT, 'repeat': 36.0, 'inset': k.OFF_WALL, 'heights': [1.0], 'aviationLights': False,
                 'runs': [edged(k.run(['eave-plain', 'eave-pipe', 'eave-plain'], timber_planar), 'felt-margin', {FELT: 36.0})]},
        'slab': {'material': PAVED, 'repeat': 18.0, 'inset': k.OFF_WALL, 'heights': [.3], 'aviationLights': False,
                 'runs': [edged(k.run(['parapet-low', 'parapet-wall', 'parapet-part', 'parapet-low', 'parapet-part'], masonry_planar), planar={PAVED: 18.0})]},
    }
    run = lambda prefix, bays, planar, entrance=None: k.run([prefix+bay for bay in bays], planar, entrance and prefix+entrance, prefix+'end', margin=MARGIN)
    common = {'lone': k.LONE, 'bandEnd': 1.75, 'varyBays': True}
    variants = [
        {'name': 'timber', 'roof': 'felt', **common,
         'floors': {'material': PLANKS, 'repeat': 18.0, 'inset': 1.0, 'heights': [0.05]},
         'fittings': [{'roof-shed': [[-9, 8.5, 0]], 'barrels': [[-.5, 9, 0]], 'washing': [[8.5, 5, 90]]},
                      {'felt-patches': [[0, 0, 0]]},
                      {'washing': [[1, 11, 0], [1, 6.5, 0]], 'roof-hatch': [[-12, 4, 0]]},
                      {'felt-patches': [[0, 0, 180]], 'stovepipe': [[8, 10, 0], [11, 8.5, 0]]},
                      {'stovepipe': [[-9, 10, 0]], 'roof-hatch': [[-12, 5, 0]]}],
         'base': [run('timber-base-', ['pair', 'yard', 'pair', 'porch'], timber_planar, 'porch'),
                  run('timber-base-', ['yard', 'pair', 'porch', 'pair'], timber_planar, 'porch')],
         'floor': [run('timber-', bays, timber_planar) for bays in storeys(timber_floors)]},
        {'name': 'masonry', 'roof': 'slab', **common,
         'floors': {'material': CAST, 'repeat': 12.0, 'inset': 1.0, 'heights': [0.05]},
         'fittings': [{'water-tank': [[-11.5, 9, 0], [-5, 9, 0], [1.5, 9, 0]], 'dish-mast': [[7, 11, 0]]},
                      {'screed-patches': [[0, 0, 0]]},
                      {'roof-shack': [[-6.5, 9, 0]], 'brick-pile': [[5, 9.5, 0]], 'washing': [[13.5, 0, 90]]},
                      {'screed-patches': [[0, 0, 180]], 'roof-hatch': [[-12, 5, 0]]}],
         'base': [run('masonry-base-', ['plain', 'shop', 'render', 'door', 'plain'], masonry_planar, 'door'),
                  run('masonry-base-', ['render', 'plain', 'shop', 'plain'], masonry_planar, 'door')],
         'floor': [run('masonry-', bays, masonry_planar) for bays in storeys(masonry_floors)]},
    ]
    return pieces, roofs, variants


# -- What the stronger buildings share ---------------------------------------------------------------------

def sweep(name, key, colour, profile, x0, x1):
    """The faces along a profile (y, z), listed from the wall's foot up and over, from x0 to x1."""
    for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
        quad(name, key, colour, (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1))


def panel(name, key, colour, x0, x1, z0, z1, y, holes=()):
    """A wall face at y less its holes (x0, x1, z0, z1), side by side."""
    edge = x0
    for a, b, foot, head in [*holes, (x1, x1, z0, z0)]:
        if a > edge:
            quad(name, key, colour, (edge, y, z0), (a, y, z0), (a, y, z1), (edge, y, z1))
        for low, high in ((z0, foot), (head, z1)) if b > a else ():
            if high > low:
                quad(name, key, colour, (a, y, low), (b, y, low), (b, y, high), (a, y, high))
        edge = b


def jambs(name, key, colour, x0, x1, z0, z1, front, back):
    """The two sides of an opening from `front` in to `back`."""
    quad(name, key, colour, (x0, front, z0), (x0, back, z0), (x0, back, z1), (x0, front, z1))
    quad(name, key, colour, (x1, back, z0), (x1, front, z0), (x1, front, z1), (x1, back, z1))


def bolts(points, y, radius=.16):
    for x, z in points:
        disc('bolt', x, y, z, radius, '-y', STEEL, GUN_DARK, 6, detail=True)


def slab(x0, x1, z0, z1, at, key, colour, thick=.9):
    """A slab hung on a leaning wall (its y at a height: `at`), its edges chamfered."""
    front = [(x0+.5, at(z0+.5)-thick, z0+.5), (x1-.5, at(z0+.5)-thick, z0+.5), (x1-.5, at(z1-.5)-thick, z1-.5), (x0+.5, at(z1-.5)-thick, z1-.5)]
    back = [(x0, at(z0), z0), (x1, at(z0), z0), (x1, at(z1), z1), (x0, at(z1), z1)]
    add('slab', key, colour, front, [(0, 1, 2, 3)])
    add('slab edge', key, tuple(min(1, 1.35*v) for v in colour), front+back, [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)])


def kit(planar, deck, inset, height, variants, pieces, corner=MARGIN, tone=None, sill=k.OFF_WALL):
    """A kit of bays with ends: its pieces with the roof's margin, its roof, its variants. variants: (name, prefix, base
    runs, entrance, storeys, plan, solid), the bays' names without their prefix. inset: how deep its walls are. corner: how far
    its roof's end piece goes on from a corner. tone: what tints its deck. sill: how far off the walls the deck begins.
    The roof has a run for each way a building can lie: the deck is laid along it (RoofPlan)."""
    run = lambda bays, end, entrance=None, margin=MARGIN: k.run(bays, planar, entrance, end, margin=margin)
    roofs = {'parapet': {'material': deck, 'repeat': DECKS[deck], 'tint': k.kit_json.colour(tone or roof.toned(deck)), 'inset': sill,
                         'heights': [height], 'aviationLights': True, 'runs': 3*[edged(run(['parapet-plain', 'parapet-lamps', 'parapet-plain'], 'parapet-end', margin=corner))]}}
    return pieces, roofs, [
        {'name': name, 'roof': 'parapet', 'lone': k.LONE, 'bandEnd': 1.75, 'varyBays': True, 'plan': plan,
         'floors': {'material': CAST, 'repeat': 12.0, 'inset': inset, 'heights': [0.05]},
         'sidewalk': {'material': SIDEWALK, 'repeat': 12.0, 'width': 5.0, 'kerb': .25}, 'solid': f'{prefix}-base-{solid}',
         'base': [run([f'{prefix}-base-{bay}' for bay in bays], f'{prefix}-base-end', f'{prefix}-base-{entrance}') for bays in base],
         'floor': [run([f'{prefix}-{bay}' for bay in bays], f'{prefix}-end') for bays in floors]}
        for name, prefix, base, entrance, floors, plan, solid in variants]


def plan(edge, styles, builds, court, standing, alone, courts=3, walls=2):
    """What a building's roof carries (RoofPlan): its pieces beside the walls' and its layouts. edge: how far in from the
    wall line a field or strip ends. styles: the fields'. builds: the strips'. court: how far before a joint a court begins.
    standing: what stands on the roof by its name (RoofPlan), one builder(rng) each: a court's and a field's end about a
    point before its hex's north edge, a corner's about one in the east, a wall's about its hex. alone: a lone hex's, each a
    dict from a standing piece's name to its turns."""
    pieces, layouts = rf.fields(styles, edge, 12.4)
    more, others = rf.strips(builds, edge, court)
    at = {'court': (0, 29.8), 'joint': (0, 30.1), 'bay': (26.2, 0), 'wall': (0, 0)}
    stand = {name: {name: [[*at[name.split('-')[0]], 0]]} for name in standing}
    lone = {f'alone-{i}': {name: [[0, 0, turn] for turn in turns] for name, turns in entry.items()} for i, entry in enumerate(alone)}
    return {**pieces, **more, **standing}, {'courts': courts, 'walls': walls, 'layouts': {**layouts, **others, **stand, **lone}}


def channel(inner, width, c, colour, key=WHITE, height=1.0, rise=.45):
    """What parts a roof's edge from its deck: a dark channel behind the edge's foot `inner`, sunk below the deck, and the
    deck's own pale kerb, up to `c`. All of it lies along the whole wall (a run's `under`)."""
    a, b = inner, inner+width
    sweep('roof channel', PAINT, NIGHT, [(a-.1, height-.7), (b, height-.7), (b, height)], 0, W)
    sweep('roof kerb', key, colour, [(b, height), (b, height+rise-.15), (b+.15, height+rise), (c-.35, height+rise), (c, height)], 0, W)


def bays(prefix, build, floors, base):
    """The pieces of a front: each upper bay and its twin, each ground bay."""
    return {**{f'{prefix}-{kind}{twin}': (lambda rng, kind=kind: build(rng, kind, False)) for kind in floors for twin in ('', TWIN)},
            **{f'{prefix}-base-{kind}': (lambda rng, kind=kind: build(rng, kind, True)) for kind in base}}


# -- Medium: a concrete frame, glazed ---------------------------------------------------------------------
FRAME, FRAME_SHADE, SPANDREL = (.88, .87, .83), (.70, .70, .67), (.46, .50, .52)
POST = 1.1  # Half a column: one stands every 4 m.
BEAM_DEPTH = 1.9  # A floor's beam, as strong as the columns: the front is a grid.
CELLS = (POST, W/2-POST), (W/2+POST, W-POST)  # What a bay's columns part.
REACH = 2.1  # How far the grid stands out of the wall line.
GLAZED, LOGGIA = .3, 3.6  # How far in a window lies, and one behind a loggia.


def cell(x0, x1, z, rng, kind):
    """A storey between two columns, under the next floor's beam. kind: `office` (a wide window over a precast apron),
    `flat` (a loggia), `works` (louvres over the apron), `slab` (a ribbed precast slab, blind)."""
    head = z+STOREY-BEAM_DEPTH
    cuboid('wall beam', x0, x1, -REACH+.15, GLAZED, head, z+STOREY, WHITE, FRAME, omit='klr')
    if kind == 'flat':
        jambs('loggia wall', WHITE, FRAME_SHADE, x0, x1, z, head, -REACH+.15, LOGGIA)
        for name, colour, foot, (near, far) in (('loggia floor', KERB, z+.12, (-REACH+.15, LOGGIA)), ('loggia soffit', FRAME_SHADE, head, (LOGGIA, GLAZED))):
            quad(name, CAST, colour, (x0, near, foot), (x1, near, foot), (x1, far, foot), (x0, far, foot))
        panes((LOGGIA, x0, x1, z+.12, head, True), rng, .3)
        loggia((LOGGIA, x0, x1, z+.12, head, True), rng)
        return
    if kind == 'slab':
        quad('wall slab', WHITE, SPANDREL, (x0, 0, z), (x1, 0, z), (x1, 0, head), (x0, 0, head))
        for i in range(3):
            x = x0+(x1-x0)*(i+.5)/3
            cuboid('wall rib', x-.7, x+.7, -.8, 0, z+.5, head-.5, WHITE, FRAME_SHADE, omit='k')
        return
    sweep('wall apron', WHITE, SPANDREL, [(-.5, z), (-.5, z+1.6), (GLAZED, z+1.6)], x0, x1)
    if kind == 'office':
        panes((GLAZED, x0, x1, z+1.6, head, True), rng, .3)
    else:
        quad('plant louvre', SLATS, h.LOUVRE, (x0, 0, z+1.6), (x1, 0, z+1.6), (x1, 0, head), (x0, 0, head))


def column(x0, x1, z0, z1, omit=''):
    cuboid('wall column', x0, x1, -REACH, GLAZED, z0, z1, WHITE, FRAME, omit='bkt'+omit)


def frame_bay(rng, kind, base):
    """Two storeys of two cells between the columns. kind: `offices`, `flats` (loggias, one over the other), `works` (a
    cell of louvres), `stair` (blind slabs, one over the other); on the ground, under a storey of offices, `shops` (a hall's
    glass under a canopy), `dock` (a goods door), `blank` (slabs), `entrance` (a hall across the bay); `solid` (slabs in
    both storeys) against a slope."""
    column(0, POST, 0, LEVEL, 'l')
    column(W-POST, W, 0, LEVEL, 'r')
    column(W/2-POST, W/2+POST, STOREY-BEAM_DEPTH if base and kind == 'entrance' else 0, LEVEL)
    side = rng.randrange(2)
    if base:
        head = STOREY-BEAM_DEPTH
        for x0, x1 in CELLS:
            cell(x0, x1, STOREY, rng, 'slab' if kind == 'solid' else 'office')
        for x0, x1, omit in ((0, POST+.4, 'l'), (W/2-POST-.4, W/2+POST+.4, ''), (W-POST-.4, W, 'r')):
            if kind != 'entrance' or omit:
                cuboid('column foot', x0, x1, -REACH-.6, GLAZED, 0, 1.6, CAST, KERB, omit='bk'+omit)
        if kind == 'entrance':
            cuboid('wall beam', POST, W-POST, -REACH+.15, GLAZED, head, STOREY, WHITE, FRAME, omit='klr')
            cuboid('step', POST+.4, W-POST-.4, -5.4, GLAZED, 0, .4, CAST, KERB, omit='bk')
            lobby((GLAZED, POST, W-POST, .4, head, True))
            cuboid('canopy', POST+.8, W-POST-.8, -6.2, -REACH, head-.3, head+.4, MATTE, DARK, omit='k')
            for x in (3.6, W-3.6):
                cuboid('canopy post', x-.25, x+.25, -5.7, -5.2, .4, head-.5, STEEL, DARK, omit='bt')
            return
        for i, (x0, x1) in enumerate(CELLS):
            if kind == 'solid':
                cell(x0, x1, 0, rng, 'slab')
                continue
            cuboid('wall beam', x0, x1, -REACH+.15, GLAZED, head, STOREY, WHITE, FRAME, omit='klr')
            if kind == 'blank' or kind == 'dock' and i != side:
                sweep('wall apron', WHITE, SPANDREL, [(0, 0), (0, head)], x0, x1)
                quad('plant louvre', SLATS, h.LOUVRE, (x0+1.4, -.05, 4.2), (x1-1.4, -.05, 4.2), (x1-1.4, -.05, 6.2), (x0+1.4, -.05, 6.2))
            elif kind == 'dock':
                quad('goods door', k.SECTIONAL, (.62, .64, .64), (x0, GLAZED, 0), (x1, GLAZED, 0), (x1, GLAZED, head), (x0, GLAZED, head))
                h.lamp((x0+x1)/2, -REACH+.15, head+.9)
            else:
                sweep('shop plinth', CAST, KERB, [(-.5, 0), (-.5, 1.0), (GLAZED, 1.0)], x0, x1)
                lobby((GLAZED, x0, x1, 1.0, head, True))
                cuboid('canopy', x0, x1, -4.6, -REACH, head-.2, head+.3, MATTE, DARK, omit='k')
    else:
        for z in (0, STOREY):
            for i, (x0, x1) in enumerate(CELLS):
                odd = i == side and (kind != 'works' or z)
                cell(x0, x1, z, rng, {'flats': 'flat', 'works': 'works', 'stair': 'slab'}.get(kind, 'office') if odd else 'office')
    aged('base' if base else 'floor')
    k.back_wall(W, 0, LEVEL, depth=4.0)


def frame_end(base):
    """A wall's end: with the next column, one as broad again."""
    cuboid('wall column', 0, END, -REACH-.3, GLAZED, 0, LEVEL, WHITE, FRAME, omit='bktlr')
    if base:
        cuboid('column foot', 0, END, -REACH-.6, GLAZED, 0, 1.6, CAST, KERB, omit='bklr')
    k.back_wall(END, 0, LEVEL, depth=4.0)


def frame_edge(length=W):
    """A medium building's roof edge: a slim rim of pale concrete over the grid, chamfered to the street and to the roof."""
    sweep('wall rim', WHITE, RIM, [(GLAZED, 0), (-REACH-.2, 0), (-REACH-.2, 2.5), (-1.3, 3.6), (1.1, 3.6), (EDGE, 2.7), (EDGE, .2)], 0, length)


RIM = (.725, .725, .73)
MEMBRANE = (.54, .543, .54)  # What tints a medium roof's slabs.
EDGE, LIP = 2.0, 4.8  # How far in the rim's foot stands, and the deck behind its channel begins.
SILVER = (.50, .525, .53)
SKY_GLASS = (.80, .64, .61), (.64, .51, .49), (.94, .75, .71)  # Clear glass under the sky, its own blue taken back.
PALE_PLATE, MID_PLATE, DARK_PLATE = (.60, .60, .605), (.53, .53, .54), (.42, .425, .435)
TRIM_KERB = WHITE, (.64, .64, .645)
BENCH = (.62, .61, .62)
PLAIN = Quarter()  # What stands at a joint, in a corner or along a wall is drawn about a middle of its own.


def gallery(q, rng):
    """The glass gallery along a medium building's run, 7 m wide: panes sunk in a kerb between their bars, some deeper
    in the shade than others, a hedge and benches along it. A BattleMech stands on it."""
    x1, wide = 10.4, 1.1
    stop = q.run('gallery kerb', *TRIM_KERB, x1-wide, x1, 0, 1.0)-(0 if q.end == 'on' else wide)
    if q.end != 'on':
        q.block('gallery kerb', *TRIM_KERB, 0, x1-wide, stop, stop+wide, 0, 1.0, omit='blr')
    q.cap('gallery side', PAINT, GROOVE, 0, x1-wide, 0, .42)
    q.flat('gallery depth', PAINT, NIGHT, 0, x1-wide, 0, stop, .3)
    count = max(1, round(stop/9))
    for i in range(count):
        y0, y1 = stop*i/count, stop*(i+1)/count
        q.flat('gallery glass', roof.GLASS, rng.choice(SKY_GLASS), .25, 8.7, y0+.25, y1-.25, .42, light='dim')
        if i:
            q.block('gallery bar', roof.MATTE, SILVER, 0, x1-wide, y0-.25, y0+.25, .3, .75, omit='blr')
    for a, b in ((0, .25), (4.35, 4.75)):
        q.block('gallery bar', roof.MATTE, SILVER, a, b, 0, stop, .3, .75, omit='bfk'+('l' if a == 0 else ''))
    q.flat('walk', WHITE, MID_PLATE, x1, 14.8, 0, stop, LAID)
    for y in (18,):
        if q.fits(11.2, 14.4, y+13):
            q.hedge(rng, 11.4, 14.4, y-13, y+13, TRIM_KERB)


def glass_row(q, rng, x0, x1, z):
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+8):
            q.light(x0, x1, y-8, y+8, z, TRIM_KERB, SKY_GLASS, 2)


def solar_row(q, rng, x0, x1, z):
    for y in (1.2, 18.6):
        if q.fits(x0, x1, y+16.2):
            q.solar(x0, x1, y, y+16.2, z, 1.6)


def garden_row(q, rng, x0, x1, z):
    if q.fits(x0, x1, 16):
        last = 35 if q.fits(x0, x1, 35) else 17
        q.bed(rng, x0, x1, 1.6, last, z, TRIM_KERB)


def service_row(q, rng, x0, x1, z):
    """A duct along the row, its branches to low units beside it."""
    last = min(36.0, q.top(x0), q.top(x1))-(0 if q.end == 'on' else 1.4)
    q.duct(x0, x0+2.8, 0, last, z, 1.3, omit='bf'+('k' if q.end == 'on' else ''))
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+7.4):
            q.block('unit', PAINT, roof.UNIT, x0+3.8, x1, y-7.4, y+7.4, z, z+1.35)
            q.flat('unit louvre', SLATS, h.LOUVRE, x0+4.4, x1-.6, y-6.8, y+6.8, z+1.42)
            q.block('duct', roof.MATTE, roof.ZINC, x0+2.8, x0+3.8, y-1, y+1, z, z+1.1, omit='blr')


MEDIUM_FIELDS = [Style((WHITE, PALE_PLATE), (WHITE, MID_PLATE), glass_row, TRIM_KERB, 13.4),
                 Style((WHITE, MID_PLATE), (WHITE, DARK_PLATE), solar_row, TRIM_KERB, 13.4),
                 Style((WHITE, PALE_PLATE), (WHITE, PALE_PLATE), garden_row, TRIM_KERB, 13.4),
                 Style((WHITE, MID_PLATE), (WHITE, MID_PLATE), service_row, TRIM_KERB, 13.4)]


def coolers(rng, half, deep, floor):
    """Cooling units side by side behind a screen of louvres, their air main before them."""
    s = PLAIN
    for a, b, c0, c1 in ((-half, half, deep-.6, deep), (-half, .6-half, -deep, deep-.6), (half-.6, half, -deep, deep-.6)):
        cuboid('screen', a, b, c0, c1, floor, floor+4.2, SLATS, (.58, .60, .60), omit='b')
        s.flat('screen cap', *TRIM_KERB, a-.15, b+.15, c0-.15, c1+.15, floor+4.35)
    count = round((half-1)/6.5)
    for i in range(count):
        x = -half+1.4+(2*half-2.8)*i/count
        roof.chiller(x+.3, x+(2*half-2.8)/count-.3, 2.8-deep, deep-1.4, floor, 4.4, 1, 1)
    s.block('duct', roof.MATTE, roof.ZINC, -half+1.4, half-1.4, -deep+.3, -deep+2.2, floor, floor+2.0, omit='b')


def garden(rng, half, deep, floor):
    """Beds on both sides of a glass stair head."""
    s = PLAIN
    for a, b in ((-half+.6, -4.2), (4.2, half-.6)):
        s.bed(rng, a, b, -deep+.6, deep-.6, floor, TRIM_KERB, shrubs=.8, tall=3.6)
    cuboid('stair glass', -2.8, 2.8, -4.2, 4.2, floor, floor+5.2, roof.GLASS, SKY_GLASS[1], omit='bt', light='dim')
    for y in (-4.2, 0, 4.2):
        for x in (-2.8, 2.8):
            cuboid('stair post', x-.2, x+.2, y-.2, y+.2, floor, floor+5.2, roof.MATTE, SILVER, omit='bt')
    cuboid('stair roof', -3.4, 3.4, -4.8, 4.8, floor+5.2, floor+5.9, *TRIM_KERB, omit='')


def on_plinth(build, half, deep):
    """Before a joint: one plinth for all that stands there."""
    def made(rng):
        cuboid('plinth', -half, half, -deep, deep, 0, 1.0, WHITE, MID_PLATE, omit='b')
        build(rng, half, deep, 1.0)
    return made


def lights(rng, half, deep, floor):
    """A stair's house and a long roof light beside it."""
    s = PLAIN
    cuboid('stair house', -half+.8, -half+12, -4.4, 4.4, floor, floor+6.4, WHITE, FRAME, omit='bt')
    cuboid('stair roof', -half+.2, -half+12.6, -5, 5, floor+6.4, floor+7.1, *TRIM_KERB, omit='')
    s.light(-half+14, half-1, -4.4, 4.4, floor, TRIM_KERB, SKY_GLASS, 0, high=1.4)


def bay_cooler(rng):
    cuboid('plinth', -4.6, 4.6, -14, 14, 0, 1.2, WHITE, MID_PLATE, omit='b')
    for y in (-13, .6):
        roof.chiller(-3.6, 3.6, y, y+12.4, 1.2, 4.2, 1, 2)


def bay_planter(rng):
    PLAIN.bed(rng, -4.4, 4.4, -13, 13, 0, TRIM_KERB, high=1.7, shrubs=1, tall=4.4)


def wall_garden(rng):
    """A hedge along a wall, before it a paved walk with a bench."""
    s = PLAIN
    s.hedge(rng, 13.0, 15.7, -13, -2.6, TRIM_KERB, high=2.4)
    s.hedge(rng, 13.0, 15.7, 2.6, 13, TRIM_KERB, high=2.4)
    s.block('bench', WHITE, BENCH, 13.2, 14.6, -1.9, 1.9, 0, 1.6)


def wall_lights(rng):
    PLAIN.light(9.8, 15.6, -13, 13, 0, TRIM_KERB, SKY_GLASS, 3, high=1.3)


def wall_coolers(rng):
    s = PLAIN
    s.block('plinth', WHITE, MID_PLATE, 9.8, 15.8, -13, 13, 0, 1.2)
    roof.chiller(10.6, 15.0, -12, 5, 1.2, 3.6, 1, 3)
    s.duct(11.6, 14.4, 6, 12.2, 1.2, 2.0)


def wall_solar(rng):
    for y in (-12.8, -4.2, 4.4):
        PLAIN.solar(9.6, 15.6, y, y+8, 0, 1.8)


MEDIUM_STANDING = {'court-0': on_plinth(garden, 15.4, 5.9), 'court-1': on_plinth(coolers, 15.4, 5.9),
                   'joint-0': on_plinth(coolers, 18.4, 5.6), 'joint-1': on_plinth(garden, 18.4, 5.6), 'joint-2': on_plinth(lights, 18.4, 5.6),
                   'bay-0': bay_cooler, 'bay-1': bay_planter,
                   'wall-0': wall_garden, 'wall-1': wall_lights, 'wall-2': wall_coolers, 'wall-3': wall_solar}


def medium():
    floors, base = ('offices', 'flats', 'works', 'flats', 'stair'), ('shops', 'dock', 'blank', 'entrance', 'solid')
    laid, roofs = plan(LIP+2.2, MEDIUM_FIELDS, [gallery], 13.0, MEDIUM_STANDING, [{'wall-0': [0], 'wall-2': [180]}, {'wall-1': [60], 'wall-3': [240]}, {'wall-2': [120], 'wall-0': [300]}])
    pieces = {**bays('frame', frame_bay, floors, base), 'frame-end': lambda rng: frame_end(False), 'frame-base-end': lambda rng: frame_end(True),
              'parapet-plain': lambda rng: frame_edge(), 'parapet-lamps': lambda rng: frame_edge(), 'parapet-end': lambda rng: frame_edge(END),
              'margin': lambda rng: channel(EDGE, 1.8, LIP, TRIM_KERB[1]), **laid}
    return kit({WHITE: 18.0, CAST: 12.0}, ROOF, 4.2, 1.0,
               [('default', 'frame', (['shops', 'blank', 'shops', 'dock'], ['shops', 'shops', 'dock']), 'entrance', storeys(floors), roofs, 'solid')],
               pieces, tone=MEMBRANE, sill=LIP-.3)


# -- Heavy: monumental stone ------------------------------------------------------------------------------
PIER, INFILL = (.86, .93, 1), (.62, .64, .68)
CORNICE, COPING = (.72, .71, .67), (.71, .708, .705)
BRONZE, BRONZE_TRIM = (.34, .30, .25), (.62, .59, .53)
FRONT = 2.7  # How far the piers stand out of the wall line.
HALF = 2.2  # Half a pier.
FIELDS = (HALF, 10.7), (13.3, W-HALF)  # What a bay's middle pier parts.
INNER = 1.0  # Its dark walls stand this far in.


def stone_pier(x0, x1, front, z0, z1, courses=False, omit=''):
    """A pier of pale stone, on the ground of rusticated blocks."""
    if not courses:
        cuboid('wall pier', x0, x1, -front, INNER, z0, z1, ASHLAR, PIER, omit='bkt'+omit)
        return
    count = round((z1-z0)/3.1)
    cuboid('pier joint', x0+(0 if 'l' in omit else .3), x1-(0 if 'r' in omit else .3), -front+.35, INNER, z0, z1, ASHLAR, tuple(.6*v for v in PIER), omit='bkt'+omit)
    for i in range(count):
        a, b = z0+(z1-z0)*i/count, z0+(z1-z0)*(i+1)/count
        cuboid('wall pier', x0, x1, -front, INNER, a+.18, b-.18, ASHLAR, PIER, omit='bk'+omit)


def tall_window(x0, x1, z0, z1, rng, lit=.5):
    """A storey's window in the dark infill: bronze-framed, a stone sill."""
    jambs('window reveal', GRANITE, (.50, .52, .55), x0, x1, z0, z1, INNER, INNER+1.0)
    panes((INNER+1.0, x0, x1, z0, z1, True), rng, lit, trim=BRONZE_TRIM)
    cuboid('window sill', x0-.3, x1+.3, INNER-.5, INNER+1.0, z0-.4, z0, ASHLAR, PIER, omit='k')


def heavy_bay(rng, kind, base):
    """A level between two half piers, a slimmer pier in its middle, dark stone behind them. kind: `windows` (a tall
    window a storey in each field), `slits` (two slim ones), `relief` (one field a blank slab of the pale stone), `fins`
    (bronze fins before the glass of one field). On the ground, over a battered plinth, `arches` (grilled arched
    windows), `blank` (niches) and `entrance` (a portal)."""
    for x0, x1, omit in ((0, HALF, 'l'), (W-HALF, W, 'r')):
        stone_pier(x0, x1, FRONT, 0, LEVEL-2.2 if base else LEVEL, base, omit)
    if base:
        heavy_ground(rng, kind)
    else:
        stone_pier(10.7, 13.3, 1.2, 0, LEVEL)
        for i, (a, b) in enumerate(FIELDS):
            middle = (a+b)/2
            if kind == 'relief' and i == rng.randrange(2):
                panel('infill', GRANITE, INFILL, a, b, 0, LEVEL, INNER)
                slab(a+1.0, b-1.0, 1.4, LEVEL-1.4, lambda z: INNER, ASHLAR, PIER, 1.3)
                continue
            widths = ((middle-3.0, middle-1.2), (middle+1.2, middle+3.0)) if kind == 'slits' else ((middle-1.9, middle+1.9),)
            panel('infill', GRANITE, INFILL, a, b, 0, LEVEL, INNER, [(x0, x1, 1.5, LEVEL-1.3) for x0, x1 in widths])
            for x0, x1 in widths:
                tall_window(x0, x1, 1.5, 7.4, rng)
                tall_window(x0, x1, 10.8, LEVEL-1.3, rng)
                cuboid('spandrel', x0, x1, INNER+.3, INNER+1.0, 7.4, 10.4, PAINT, BRONZE, omit='kbtlr')
                quad('infill head', GRANITE, (.40, .42, .44), (x0, INNER+1.0, LEVEL-1.3), (x1, INNER+1.0, LEVEL-1.3), (x1, INNER, LEVEL-1.3), (x0, INNER, LEVEL-1.3))
            if kind == 'fins' and i == 0:
                for n in range(6):
                    x = a+1.0+(b-a-2.0)*n/5
                    cuboid('bronze fin', x-.22, x+.22, -.9, INNER, 1.0, LEVEL-.8, PAINT, BRONZE, omit='k')
                for z in (1.0, 9.0, LEVEL-1.1):
                    cuboid('bronze rail', a+.6, b-.6, -.5, -.2, z, z+.35, PAINT, BRONZE, omit='')
    aged('base' if base else 'floor')
    k.back_wall(W, 0, LEVEL, depth=3.2)


def heavy_ground(rng, kind):
    top = LEVEL-2.2
    a, b = HALF, W-HALF
    if kind == 'entrance':
        x0, x1, head = 6.4, W-6.4, 11.6
        panel('wall portal', ASHLAR, PIER, a, b, 0, top, -1.2, [(x0, x1, 0, head)])
        jambs('portal reveal', ASHLAR, PIER, x0, x1, 0, head, -1.2, 2.4)
        quad('portal soffit', ASHLAR, (.55, .60, .64), (x0, 2.4, head), (x1, 2.4, head), (x1, -1.2, head), (x0, -1.2, head))
        for x, turn in ((x0-1.3, 0), (x1, 0)):  # The portal's frame.
            cuboid('portal frame', x, x+1.3, -1.9, -1.2, 0, head+1.3, WHITE, CORNICE, omit='bk')
        cuboid('portal frame', x0, x1, -1.9, -1.2, head, head+1.3, WHITE, CORNICE, omit='klr')
        for i in range(3):
            cuboid('step', x0-1.0+.0*i, x1+1.0, -4.8+1.0*i, -1.9 if i < 2 else 2.4, .4*i, .4*(i+1), GRANITE, (.80, .82, .84), omit='bk')
        lobby((2.4, x0, x1, 7.4, head, True))
        for x in (x0, (x0+x1)/2):
            cuboid('bronze door', x+.12, x+(x1-x0)/2-.12, 1.9, 2.4, 1.2, 7.2, PAINT, BRONZE, omit='k')
            for z in (1.8, 4.6):
                cuboid('door panel', x+.8, x+(x1-x0)/2-.8, 1.75, 1.9, z, z+2.1, PAINT, (.42, .37, .30), omit='k', detail=True)
        cuboid('door lintel', x0, x1, 1.7, 2.4, 7.2, 7.5, PAINT, BRONZE_TRIM, omit='klr')
        for x in (x0-2.6, x1+2.6):
            h.lamp(x, -1.2, 8.2)
    else:
        plinth = [(-3.6, 0), (-3.6, 2.4), (-1.2, 3.2)]
        sweep('plinth', GRANITE, (.74, .76, .80), plinth, a, b)
        stone_pier(10.7, 13.3, 1.6, 3.2, top, True)
        for x0, x1 in FIELDS:
            middle, half = (x0+x1)/2, 2.7
            for low, high in ((x0, middle-half), (middle+half, x1)):
                panel('wall ground', ASHLAR, PIER, low, high, 3.2, top, -.6)
            panel('wall ground', ASHLAR, PIER, middle-half, middle+half, 3.2, 4.4, -.6)
            curve = k.arch_head('wall arch', middle, half, 4.4, 10.4, top, (ASHLAR, PIER), (ASHLAR, (.62, .67, .72)), 2.0, y=-.6)
            quad('arch sill', ASHLAR, PIER, (middle-half, -.6, 4.4), (middle+half, -.6, 4.4), (middle+half, 1.4, 4.4), (middle-half, 1.4, 4.4))
            cuboid('keystone', middle-.6, middle+.6, -1.1, -.6, 12.9, top, WHITE, CORNICE, omit='kt')
            outline = [(middle-half, 4.4), *curve, (middle+half, 4.4)]
            if kind == 'arches':
                lit = rng.random() < .3
                add('window', WINDOW, ROOM, [(x, 1.4, z) for x, z in outline], [tuple(range(len(outline)-1, -1, -1))], light='night' if lit else 'off')
                for x in (middle-1.35, middle, middle+1.35):
                    cuboid('window grille', x-.14, x+.14, .9, 1.3, 4.4, 10.4+math.sqrt(half**2-(x-middle)**2), STEEL, BRONZE_TRIM, omit='bkt')
                for z in (7.2, 10.2):
                    cuboid('window grille', middle-half, middle+half, .95, 1.25, z, z+.3, STEEL, BRONZE_TRIM, omit='klr')
            else:
                add('niche', GRANITE, INFILL, [(x, 1.4, z) for x, z in outline], [tuple(range(len(outline)-1, -1, -1))])
    sweep('band', WHITE, CORNICE, [(-.6, top), (-FRONT-.9, top), (-FRONT-.9, top+1.5), (-FRONT-.3, LEVEL), (INNER, LEVEL)], 0, W)


def heavy_end(rng, base):
    if base:
        stone_pier(0, END, FRONT+.4, 0, LEVEL-2.2, True, 'lr')
        sweep('band', WHITE, CORNICE, [(-.6, LEVEL-2.2), (-FRONT-.9, LEVEL-2.2), (-FRONT-.9, LEVEL-.7), (-FRONT-.3, LEVEL), (INNER, LEVEL)], 0, END)
    else:
        stone_pier(0, END, FRONT+.4, 0, LEVEL, False, 'lr')
    k.back_wall(END, 0, LEVEL, depth=3.2)


def stone_edge(length=W):
    """A heavy building's roof edge: a broad rim of pale stone, its faces chamfered deep, on a cornice; the heads of its
    piers stand through it."""
    sweep('cornice', WHITE, CORNICE, [(INNER, 0), (-FRONT-.4, 0), (-FRONT-1.2, .9), (-FRONT-1.2, 1.7)], 0, length)
    sweep('wall rim', ASHLAR, PIER, [(-FRONT-1.2, 1.7), (-FRONT-1.2, 3.2), (-1.7, 5.4)], 0, length)
    sweep('rim', WHITE, COPING, [(-1.7, 5.4), (1.0, 5.4), (HEAVY_EDGE, 3.8), (HEAVY_EDGE, .2)], 0, length)
    for x0, x1 in ((0, 3.8), (W-3.8, W)) if length == W else ((0, length),):  # Broad enough to stay a block where an inside corner cuts it.
        h.profile_x('pier head', [(-FRONT-1.7, 1.5), (-FRONT-1.7, 3.6), (-2.3, 5.4), (-1.7, 5.4), (-1.7, 1.5)], x0, x1, WHITE, (.76, .757, .755))


HEAVY_EDGE, HEAVY_LIP = 3.0, 6.2
LACING = (.40, .405, .40)
GRAPHITE = (.385, .39, .395)  # What tints a heavy roof's slabs.


KERB_GREY = WHITE, (.52, .52, .525)  # The roof's own trim; its parapet alone draws the building's pale outline.
SLATE, SLATE_DARK, ASPHALT = (CAST, (.435, .445, .455)), (CAST, (.37, .38, .39)), (CAST, (.295, .305, .315))
BRONZE_GLASS = (.20, .27, .29), (.16, .22, .24), (.24, .32, .34)
HEAVY_UNIT, HEAVY_TOP = (.40, .43, .44), (.44, .47, .48)
DULL_OCHRE = (.50, .38, .19)


def girders(q, x0=10.9, x1=13.6, high=2.0):
    """One of the two low girders along a heavy building's run; at the building's edge and before a court a bearing block
    ends it."""
    for a, b in ((x0, x0+.8), (x1-.8, x1)):
        length = q.run('girder chord', *KERB_GREY, a, b, 0, high)
    length = min(length, q.top(x0))
    q.flat('girder bed', PAINT, NIGHT, x0, x1, 0, length, BED)
    count = max(1, round(length/6))
    for i in range(count):
        c = length*(i+.5)/count
        q.block('girder post', WHITE, LACING, x0+.8, x1-.8, c-.5, c+.5, BED, high-.2, omit='blr')
    if q.end != 'on':
        q.block('bearing block', *KERB_GREY, x0-.6, x1+.6, length-2.6, length, 0, high+.6)
    return length


def trough(q, rng):
    """The band between the girders: a sunk trough, a grating down its middle on which a unit stands, a broad duct on
    each side."""
    length = girders(q)
    whole = q.end == 'on'
    q.flat('trough bed', PAINT, NIGHT, 0, 10.9, 0, length, BED)
    q.flat('grating', SLATS, (.52, .54, .54), 0, 4.0, 0, length-(0 if whole else .8), 1.0)
    q.run('grating edge', roof.MATTE, roof.ZINC_DARK, 4.0, 4.6, BED, 1.2, .8)
    q.duct(5.4, 10.2, 0, length-(0 if whole else 2.4), BED, 1.6, (.46, .49, .50), 9.0, omit='bf'+('k' if whole else ''))
    if not whole:
        q.block('trough end', *KERB_GREY, 0, 10.3, length-.9, length, 0, 1.4, omit='blr')


def glazed_hall(q, rng):
    """Another building's: the glass of its great hall, flush between bars of stone."""
    length = girders(q)
    whole = q.end == 'on'
    stop = length-(0 if whole else 1.0)
    q.flat('hall depth', PAINT, NIGHT, 0, 10.9, 0, length, .3)
    q.cap('hall side', PAINT, NIGHT, 0, 10.9, 0, .45)
    count = max(1, round(stop/12))
    for i in range(count):
        y0, y1 = stop*i/count, stop*(i+1)/count
        q.flat('hall glass', roof.GLASS, rng.choice(BRONZE_GLASS), .2, 10.4, y0+(.5 if i else 0), y1-(.5 if i < count-1 or not whole else 0), .45, light='dim')
        if i:
            q.block('hall bar', *KERB_GREY, 0, 10.9, y0-.5, y0+.5, .3, 1.2, omit='blr')
    for x in (0, 3.6, 7.1):  # Bars of steel along it.
        q.block('hall rib', roof.MATTE, roof.ZINC_DARK, max(0, x-.2), x+.2, 0, stop, .3, .85, omit='bfk'+('l' if not x else ''))
    if not whole:
        q.block('hall end', *KERB_GREY, 0, 10.3, stop, length, 0, 1.4, omit='blr')


def intake_row(q, rng, x0, x1, z):
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+7.8):
            q.grille(x0+.4, x1, y-7.8, y+7.8, z, KERB_GREY, (.50, .52, .52), 1.1)


def shed_row(q, rng, x0, x1, z):
    """A long light over the works below, dark glass between ribs."""
    last = q.run('shed kerb', *KERB_GREY, x0+.4, x1, z, z+.9, 1.6)
    count = max(1, round(last/9))
    for i in range(count):
        y0, y1 = last*i/count, last*(i+1)/count
        q.flat('shed glass', roof.GLASS, rng.choice(BRONZE_GLASS), x0+1.3, x1-.9, y0+.2, y1-.2, z+1.0, light='dim')


def main_row(q, rng, x0, x1, z):
    """Two mains side by side on sleepers, a chest where they part."""
    last = min(36.0, q.top(x0), q.top(x1))-(0 if q.end == 'on' else 1.6)
    for x, r, colour in ((x0+2.2, 1.0, roof.PIPE), (x0+5.2, 1.0, roof.PIPE)):
        q.pipe(x, 0, last, z+1.0, r, colour)
    for y in (6, 30):
        if q.fits(x0, x1, y+.8):
            q.block('main sleeper', *KERB_GREY, x0+.6, x1-.6, y-.7, y+.7, z, z+.7)
    if q.fits(x0, x1, 23):
        q.block('valve chest', PAINT, HEAVY_UNIT, x0+.6, x1-.6, 13.4, 22.6, z, z+1.9)
        q.flat('valve louvre', SLATS, h.LOUVRE, x0+1.3, x1-1.3, 14.1, 21.9, z+1.98)


HEAVY_FIELDS = [Style(ASPHALT, SLATE_DARK, intake_row, KERB_GREY, 12.4),
                Style(SLATE, SLATE, shed_row, KERB_GREY, 12.4),
                Style(SLATE_DARK, SLATE_DARK, main_row, KERB_GREY, 12.4)]


def machine_court(rng, half=13.8, deep=5.9):
    """A heavy roof's machines before a joint: cooling units on a plinth of its stone, a low wall round them."""
    cuboid('plinth', -half, half, -deep, deep, 0, 1.2, *KERB_GREY, omit='b')
    roof.chiller(-half+1.4, half-8, -deep+1.2, deep-1.2, 1.2, 4.8, 3, 1, HEAVY_UNIT, HEAVY_TOP)
    cuboid('riser', half-6.6, half-1.4, -deep+1.6, deep-1.6, 1.2, 6.0, roof.MATTE, roof.ZINC_DARK, omit='b')


def tank_court(rng, half=13.8, deep=5.9):
    """Another's: two long tanks side by side on one bed."""
    cuboid('plinth', -half, half, -deep, deep, 0, 1.2, *KERB_GREY, omit='b')
    ring = [(math.cos(a), math.sin(a)) for a in (math.tau*(i+.5)/12 for i in range(12))]
    for y in (-2.7, 2.7):
        stations = [(s*(half-e), r) for s, ends in ((-1, ((1.2, .8), (1.7, 1.6), (2.6, 2.2))), (1, ((2.6, 2.2), (1.7, 1.6), (1.2, .8)))) for e, r in ends]
        verts = [(x, y+radius*a, 3.7+radius*b) for x, radius in stations for a, b in ring]
        add('tank', PAINT, (.46, .49, .49), verts, [(12*i+j, 12*i+(j+1) % 12, 12*i+12+(j+1) % 12, 12*i+12+j) for i in range(5) for j in range(12)]
            +[tuple(range(11, -1, -1)), tuple(range(60, 72))])
    for x in (-half/2, half/2):
        cuboid('tank saddle', x-.7, x+.7, -deep+1, deep-1, 1.2, 2.7, CAST, BACK, omit='b')


def stair_hall(rng):
    """The head of a stair in the building's stone, a long intake beside it."""
    cuboid('plinth', -18, 18, -5.6, 5.6, 0, 1.2, *KERB_GREY, omit='b')
    cuboid('stair house', -16.8, -4, -4.6, 4.6, 1.2, 7.8, ASHLAR, (.62, .615, .59), omit='bt')
    cuboid('stair cornice', -17.4, -3.4, -5.2, 5.2, 7.8, 8.8, *KERB_GREY, omit='')
    PLAIN.grille(-2, 16.6, -4.4, 4.4, 1.2, KERB_GREY, (.50, .52, .52))


def bay_chest(rng):
    cuboid('plinth', -4.6, 4.6, -14, 14, 0, 1.2, *KERB_GREY, omit='b')
    roof.chiller(-3.6, 3.6, -13, 4, 1.2, 4.8, 1, 2, HEAVY_UNIT, HEAVY_TOP)
    cuboid('chest', -3.4, 3.4, 5.6, 12.6, 1.2, 3.8, PAINT, HEAVY_UNIT, omit='b')


def bay_stacks(rng):
    cuboid('plinth', -4.4, 4.4, -11, 11, 0, 1.2, *KERB_GREY, omit='b')
    for y in (-5.4, 5.4):
        h.round_prism('stack', 0, y, 1.2, 6.6, 3.2, roof.MATTE, roof.ZINC_DARK, 12)
        disc('stack mouth', 0, y, 6.68, 2.6, 'z', PAINT, NIGHT, 12)


def grille_wall(rng):
    """A long intake sunk in the roof along a wall: dark blades in a frame of stone."""
    PLAIN.grille(8.4, 14.2, -13, 13, 0, KERB_GREY, (.50, .52, .52), 1.5)


def main_wall(rng):
    """Two mains along a wall on their sleepers, a valve chest between them."""
    s = PLAIN
    for x in (9.8, 12.4):
        s.pipe(x, -13, 13, 1.9, 1.0, roof.PIPE, 8)
    for y in (-11, 11):
        s.block('main sleeper', *KERB_GREY, 8.4, 13.8, y-.8, y+.8, 0, 1.6)
    s.block('valve chest', PAINT, HEAVY_UNIT, 8.6, 13.8, -4, 4, 0, 3.6)
    s.flat('valve louvre', SLATS, h.LOUVRE, 9.2, 13.2, -3.4, 3.4, 3.68)


def plant_wall(rng):
    s = PLAIN
    s.block('plinth', *KERB_GREY, 8.4, 14.2, -13, 13, 0, 1.2)
    roof.chiller(9.2, 13.4, -12, 5, 1.2, 3.8, 1, 3, HEAVY_UNIT, HEAVY_TOP)
    s.duct(10, 12.6, 6, 12, 1.2, 2.2, roof.ZINC_DARK, 4.0)


HEAVY_STANDING = {'court-0': machine_court, 'court-1': tank_court,
                  'joint-0': lambda rng: machine_court(rng, 18, 5.6), 'joint-1': stair_hall, 'joint-2': lambda rng: tank_court(rng, 18, 5.6),
                  'bay-0': bay_chest, 'bay-1': bay_stacks, 'wall-0': grille_wall, 'wall-1': main_wall, 'wall-2': plant_wall}


def heavy():
    floors, base = ('windows', 'slits', 'windows', 'relief', 'fins'), ('arches', 'blank', 'entrance')
    laid, roofs = plan(HEAVY_LIP+2.0, HEAVY_FIELDS, [trough, glazed_hall], 13.2, HEAVY_STANDING, [{'wall-0': [0], 'wall-1': [180]}, {'wall-2': [60], 'wall-0': [240]}, {'wall-1': [120], 'wall-2': [300]}])
    pieces = {**bays('stone', heavy_bay, floors, base), 'stone-end': lambda rng: heavy_end(rng, False), 'stone-base-end': lambda rng: heavy_end(rng, True),
              'parapet-plain': lambda rng: stone_edge(), 'parapet-lamps': lambda rng: stone_edge(), 'parapet-end': lambda rng: stone_edge(END),
              'margin': lambda rng: channel(HEAVY_EDGE, 2.0, HEAVY_LIP, KERB_GREY[1]), **laid}
    return kit({ASHLAR: 18.0, GRANITE: 18.0, WHITE: 18.0, CAST: 12.0}, ROOF, 3.4, 1.0,
               [('default', 'stone', (['arches', 'arches', 'blank', 'arches'], ['arches', 'blank', 'arches']), 'entrance', storeys(floors), roofs, 'blank')],
               pieces, tone=GRAPHITE, sill=HEAVY_LIP-.3)


# -- Hardened: a bunker people live in --------------------------------------------------------------------
CONCRETE, CONCRETE_SHADE, HARD_PLATE = (.90, .89, .86), (.76, .75, .71), (.41, .45, .45)
SHOULDER = 2.6  # Half a buttress.
STAND = 3.2  # How far the buttresses stand out.
APRON = 1.9  # How far the walls between them do, at a storey's foot.
DEEP = .4  # Its closed embrasures are this deep; the glass of the open ones lies near the front, where a view from above meets it.


def concrete_buttress(base):
    """Half a buttress at each end of the bay, its flank splayed; a battered foot on the ground, a steel collar a level."""
    levels = [(0, 5.0), (4.8, 4.2), (LEVEL, STAND)] if base else [(0, STAND), (LEVEL, STAND)]
    for side in (0, 1):
        at = lambda x: W-x if side else x
        for (z0, y0), (z1, y1) in zip(levels, levels[1:]):
            for (xa, ia), (xb, ib) in (((0, 0), (SHOULDER-.9, 0)), ((SHOULDER-.9, 0), (SHOULDER, .9)), ((SHOULDER, .9), (SHOULDER, None))):
                y = lambda out, inset: 0 if inset is None else -out+inset
                corners = [(at(xa), y(y0, ia), z0), (at(xb), y(y0, ib), z0), (at(xb), y(y1, ib), z1), (at(xa), y(y1, ia), z1)]
                quad('wall buttress', BUNKER, CONCRETE, *(corners[::-1] if side else corners))
        x0, x1 = sorted((at(0), at(SHOULDER+.15)))
        cuboid('collar', x0, x1, -STAND-.35, -APRON+.4, LEVEL-2.0, LEVEL-.6, MATT, HARD_PLATE, omit='k'+('r' if side else 'l'))


def visor(x0, x1, foot, head, rng):
    """An embrasure's armour: a cast hood over it that leaves a slot at its foot, a strip of glass in some."""
    open_ = rng.random() < .5
    out, low, high = -APRON-(.2 if open_ else 1.0), foot+(2.4 if open_ else .5), head+.7
    x0, x1 = x0-.4, x1+.4
    h.profile_x('visor', [(-APRON, high), (-APRON-.8, high), (out-1.0, low+1.1), (out-1.0, low), (out, low-.2), (-APRON, low+.6)], x0, x1, MATT, HARD_PLATE)
    count = round((x1-x0)/4.4)
    for i in range(1, count):  # Its ribs, along the slope and down over the lip.
        x = x0+(x1-x0)*i/count
        for (y0, z0), (y1, z1) in (((out-1.15, low), (out-1.15, low+1.15)), ((out-1.15, low+1.15), (-APRON-.95, high))):
            quad('visor rib', MATT, (.34, .37, .38), (x-.28, y0, z0), (x+.28, y0, z0), (x+.28, y1, z1), (x-.28, y1, z1))
    if open_:
        panes((-APRON+.4, x0+.4, x1-.4, foot, head, True), rng, .45, pitch=2.9)


def bunker_storey(z, rng, kind='shutters'):
    """A storey between the buttresses: battered concrete, a long embrasure in it under one armoured visor. kind:
    `shutters`, `vent` (two short ones, louvres in one), `blank` (none), `plate` (none, but a plate of armour let into the wall)."""
    a, b, foot, head = SHOULDER, W-SHOULDER, z+4.4, z+7.6
    if kind in ('blank', 'plate'):
        sweep('wall apron', BUNKER, CONCRETE, [(-APRON, z), (-APRON, z+9)], a, b)
        if kind == 'plate':
            slab(a+1.0, b-1.0, z+1.6, z+8.2, lambda _: -APRON, MATT, HARD_PLATE, .5)
            bolts([(x, z+h) for x in (a+2.2, W/2, b-2.2) for h in (2.8, 7.0)], -APRON-.56, .3)
        return
    holes = ((a+.7, W/2-.7), (W/2+.7, b-.7)) if kind == 'vent' else ((a+1.2, b-1.2),)
    panel('wall apron', BUNKER, CONCRETE, a, b, z, z+9, -APRON, [(*hole, foot, head) for hole in holes])
    cuboid('sill course', a, b, -APRON-.5, -APRON, foot-.9, foot-.2, BUNKER, CONCRETE_SHADE, omit='bklr')
    for i, (x0, x1) in enumerate(holes):
        jambs('embrasure', BUNKER, CONCRETE_SHADE, x0, x1, foot, head, -APRON, DEEP)
        sweep('embrasure', BUNKER, CONCRETE_SHADE, [(-APRON, foot), (DEEP, foot)], x0, x1)
        if kind == 'vent' and i == 0:
            for n in range(3):
                quad('vent louvre', h.SLATS, (.40, .42, .42), *[(x, y, foot+1.05*n+d) for x, y, d in ((x0, -APRON-.6, 0), (x1, -APRON-.6, 0), (x1, -APRON+.5, 1.2), (x0, -APRON+.5, 1.2))])
        else:
            visor(x0, x1, foot, head, rng)


def hard_bay(rng, kind, base):
    """A level of the bunker's front. kind: `shutters`, `vent` and `plate` (one storey of its two), `slab` (one hung slab of armour over both); on
    the ground a blank battered storey under one with shutters: `plain`, `vent` (an air intake in it), `entrance` (a blast
    door); under a blank one `solid`, against a slope."""
    concrete_buttress(base)
    a, b = SHOULDER, W-SHOULDER
    if base:
        head, at = STOREY, lambda z: -4.6+(4.6-APRON)*z/STOREY
        gap = (7.2, W-7.2) if kind == 'entrance' else None
        for x0, x1 in ((a, gap[0]), (gap[1], b)) if gap else ((a, b),):
            sweep('wall foot', BUNKER, CONCRETE, [(at(0), 0), (at(head), head)], x0, x1)
        if gap:
            x0, x1, door = *gap, 7.2
            jambs('door reveal', BUNKER, CONCRETE_SHADE, x0, x1, 0, door, -4.0, 2.2)
            for x, flip in ((x0, False), (x1, True)):  # What the battered wall leaves open beside the porch.
                corners = [(x, -4.0, 0), (x, at(0), 0), (x, at(head), head), (x, -4.0, head)]
                quad('wall porch', BUNKER, CONCRETE, *(corners if flip else corners[::-1]))
            sweep('wall porch', BUNKER, CONCRETE, [(2.2, door), (-4.0, door), (-4.0, head), (at(head), head)], x0, x1)
            quad('door hazard', hk.HAZARD, (1, 1, 1), (x0, -4.03, door), (x1, -4.03, door), (x1, -4.03, door+.9), (x0, -4.03, door+.9))
            middle = (x0+x1)/2
            for p, q in ((x0, middle-.08), (middle+.08, x1)):
                cuboid('blast door', p, q, 1.2, 2.2, 0, door, MATT, HARD_PLATE, omit='kb')
                for z in (1.4, 4.4):
                    cuboid('door rib', p+.5, q-.5, .8, 1.2, z, z+.8, MATT, (.52, .56, .56), omit='k')
            for x in (x0-1.3, x1+1.3):
                h.lamp(x, -3.6, 6.4)
        elif kind == 'vent':
            cuboid('intake hood', 6.6, W-6.6, -4.9, -2.0, 3.0, 7.0, BUNKER, CONCRETE_SHADE, omit='bk')
            quad('intake louvre', h.SLATS, (.40, .42, .42), (7.3, -4.93, 3.4), (W-7.3, -4.93, 3.4), (W-7.3, -4.93, 6.4), (7.3, -4.93, 6.4))
        bunker_storey(STOREY, rng, 'blank' if kind == 'solid' else 'shutters')
    elif kind == 'slab':
        for z in (0, STOREY):
            bunker_storey(z, rng, 'blank')
        slab(a+1.4, b-1.4, 2.2, LEVEL-2.6, lambda z: -APRON, MATT, HARD_PLATE, 1.0)
        bolts([(x, z) for x in (a+2.8, b-2.8) for z in (3.7, LEVEL-4.1)], -APRON-1.06, .34)
        for x in (W/2-4.6, W/2+4.6):
            cuboid('slab rib', x-.35, x+.35, -APRON-1.4, -APRON-1.0, 3.2, LEVEL-3.6, MATT, (.52, .56, .56), omit='k')
    else:
        for z, what in zip((0, STOREY), rng.sample(['shutters', kind], 2)):
            bunker_storey(z, rng, what)
    aged('base' if base else 'floor')
    k.back_wall(W, 0, LEVEL, depth=3.6)


def hard_end(rng, base):
    """A wall's end: a mass of concrete as far out as the buttresses, its collar round it."""
    foot = [(-5.0, 0), (-4.2, 4.8)] if base else [(-STAND, 0)]
    sweep('wall corner', BUNKER, CONCRETE, [*foot, (-STAND, LEVEL)], 0, END)
    sweep('collar', MATT, HARD_PLATE, [(-STAND, LEVEL-2.0), (-STAND-.35, LEVEL-2.0), (-STAND-.35, LEVEL-.6), (-STAND, LEVEL-.6)], 0, END)
    k.back_wall(END, 0, LEVEL, depth=3.6)


def bunker_edge(length=W):
    """A hardened building's roof edge: one deep shoulder of concrete, battered to the street and sheathed in plate to the
    roof; the buttresses run on up its slope."""
    sweep('wall shoulder', BUNKER, CONCRETE, [(0, 0), (-STAND-.4, 0), (-STAND-.4, 1.6), (.4, 5.8), (5.2, 5.8)], 0, length)
    sweep('shoulder plate', MATT, HARD_PLATE, [(5.2, 5.8), (HARD_EDGE, 3.0), (HARD_EDGE, .2)], 0, length)
    for x0, x1 in ((0, 4.2), (W-4.2, W)) if length == W else ((0, length),):
        h.profile_x('shoulder rib', [(-STAND-1.0, .8), (-STAND-1.0, 2.0), (.1, 6.5), (5.4, 6.5), (6.4, 5.6), (6.4, .8)], x0, x1, BUNKER, CONCRETE)
    if length == W:
        for x0, x1 in ((4.7, 11.6), (12.4, 19.3)):  # Armour over the slope and its top: from above the teeth stand pale between green.
            add('slope plate', MATT, HARD_PLATE, [(x, y, z) for y, z in ((-3.2, 2.12), (.35, 5.9), (5.2, 5.9)) for x in (x0, x1)], [(0, 1, 3, 2), (2, 3, 5, 4)])


HARD_EDGE, HARD_LIP = 7.6, 9.8
OXIDE = (.46, .19, .13)
SAND = (.400, .385, .361)  # What tints a hardened roof's slabs.


# On the sandy deck stands pale concrete, and armour in the parapet's green, a step darker than the deck.
BUNKER_KERB, PALE_CONCRETE, SHELL = (BUNKER, (.56, .555, .545)), (BUNKER, (.61, .605, .595)), (MATT, HARD_PLATE)
ARMOUR_LEAF, ARMOUR_PLATE, OXIDE_LEAF = (MATT, (.235, .26, .25)), (MATT, (.26, .285, .275)), (MATT, (.37, .17, .135))


def armoured(q, x1=10.0):
    """The band of an armoured strip: a bed between two broad kerbs, its end closed. Returns how far it goes."""
    length = min(q.run('strip kerb', *BUNKER_KERB, x1-1.4, x1, 0, 1.2), q.top(0))
    q.flat('strip bed', PAINT, NIGHT, 0, x1-1.4, 0, length, BED)
    if q.end == 'on':
        return length
    q.block('strip kerb', *BUNKER_KERB, 0, x1-1.4, length-1.4, length, 0, 1.2, omit='blr')
    return length-1.4


def shutters(q, rng):
    """Along a hardened building's run: a row of armoured shutters between piers of concrete, the last before the roof's edge in red lead."""
    stop = armoured(q)
    if stop < 9:
        q.block('shutter pier', *PALE_CONCRETE, 0, 8.6, 0, stop, BED, 1.1)
        return
    count = max(1, round(stop/18))
    red = count-1 if q.end == 'edge' else -1
    for i in range(count):
        low, high = stop*i/count, stop*(i+1)/count
        y0, y1 = low+1.5, high-1.5
        leaf = OXIDE_LEAF if i == red else ARMOUR_LEAF
        for a, b in ((low, y0-.3), (y1+.3, high)):
            q.block('shutter pier', *PALE_CONCRETE, 0, 8.6, a, b, BED, 1.1)
        q.block('shutter', *leaf, .3, 8.3, y0, y1, BED, .9)
        for x in (2.0, 4.6, 7.0):
            q.block('shutter rib', *leaf, x-.5, x+.5, y0+.9, y1-.9, .9, 1.4)


def blast_vents(q, rng):
    """Another building's: sloped vents on both sides of a walk of plate, round lids in it."""
    stop = armoured(q)
    q.flat('vent walk', *PALE_CONCRETE, 0, 4.2, 0, stop, .5)
    count = max(1, round(stop/12))
    for i in range(count):
        y0, y1 = stop*i/count+.5, stop*(i+1)/count-.5
        q.hood(4.4, 8.3, y0, y1, BED, ARMOUR_LEAF, 1.7)
    if q.side > 0 and q.fits(0, 5, 22):
        h.round_prism('blast lid', 0, 18, .5, 1.1, 3.4, *ARMOUR_LEAF, 12)
        h.round_prism('blast cap', 0, 18, 1.1, 1.4, 1.4, *OXIDE_LEAF, 8)


def lid_row(q, rng, x0, x1, z):
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+7.8):
            q.lid(x0, x1, y-7.8, y+7.8, z, BUNKER_KERB, (ARMOUR_LEAF, ARMOUR_LEAF), 3, 1.1)


def drum_row(q, rng, x0, x1, z):
    for y in (8, 28):
        if q.fits(x0, x1, y+4.6):
            q.drum((x0+x1)/2, y, 4.3, z, BUNKER_KERB, SHELL, 1.3)


def hood_row(q, rng, x0, x1, z):
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+7.8):
            q.hood(x0+3, x1, y-7.8, y+7.8, z, SHELL, 1.8)


HARD_FIELDS = [Style(PALE_CONCRETE, PALE_CONCRETE, lid_row, BUNKER_KERB, 8.4),
               Style(ARMOUR_PLATE, ARMOUR_PLATE, hood_row, BUNKER_KERB, 8.4),
               Style(PALE_CONCRETE, ARMOUR_PLATE, drum_row, BUNKER_KERB, 8.4)]


def lids(half, depth, key, frame, leaf, closed=None):
    """An armoured hatch flush in the roof: two ribbed leaves in a frame, `closed` the colour of one that differs."""
    x0, x1, y0, y1 = -half, half, -depth, depth
    h.deck('hatch joint', x0+1, x1-1, y0+1, y1-1, .5, PAINT, NIGHT)
    for a, b, c0, c1 in ((x0, x1, y0, y0+1.4), (x0, x1, y1-1.4, y1), (x0, x0+1.4, y0+1.4, y1-1.4), (x1-1.4, x1, y0+1.4, y1-1.4)):
        cuboid('hatch frame', a, b, c0, c1, 0, 1.8, key, frame, omit='b')
    for low, high, colour in ((x0+1.8, -.3, leaf), (.3, x1-1.8, closed or leaf)):
        cuboid('hatch leaf', low, high, y0+1.8, y1-1.8, 0, 1.2, key, colour, omit='b')
        for i in range(3):
            y = y0+1.8+(y1-y0-3.6)*(i+.5)/3
            cuboid('hatch rib', low+.8, high-.8, y-.5, y+.5, 1.2, 1.8, key, colour, omit='b')


def vent_block(half, depth, high=5.0):
    """Four sloped vents back to back on a block of concrete."""
    def build(rng):
        cuboid('vent block', -half, half, -depth, depth, 0, 1.5, *PALE_CONCRETE, omit='b')
        for side in (1, -1):
            for a, b in ((-depth+.8, -.4), (.4, depth-.8)):
                Quarter(side).hood(.6, half-.8, a, b, 1.5, SHELL, high-1.5)
    return build


def cupola(half, depth, r):
    """A low watch cupola on a block of concrete."""
    def build(rng):
        cuboid('post', -half, half, -depth, depth, 0, 1.5, *PALE_CONCRETE, omit='b')
        round_prism('cupola collar', 0, 0, 1.5, 2.3, r, *SHELL, 12)
        round_prism('cupola blocks', 0, 0, 2.3, 3.1, .85*r, PAINT, NIGHT, 12)
        round_prism('cupola', 0, 0, 3.1, 4.6, .93*r, *ARMOUR_LEAF, 12)
        round_prism('cupola hatch', 0, 0, 4.6, 5.1, .4*r, *SHELL, 8)
    return build


def louvre_wall(rng):
    """A low armoured louvre bank along a wall."""
    s = PLAIN
    s.block('louvre bed', *BUNKER_KERB, 4.4, 10.4, -13, 13, 0, 1.2)
    for y in (-6.4, 6.4):
        s.hood(5, 9.8, y-5.8, y+5.8, 1.2, SHELL, 1.6)


def shutter_wall(rng):
    PLAIN.lid(4.4, 10.4, -13, 13, 0, BUNKER_KERB, (ARMOUR_LEAF, ARMOUR_LEAF), 2, 1.5)


def drum_wall(rng):
    s = PLAIN
    for y in (-8, 8):
        s.drum(7.2, y, 3.6, 0, BUNKER_KERB, ARMOUR_LEAF, 1.7)
    s.block('cable chest', *SHELL, 5, 9.6, -2.8, 2.8, 0, 1.8)


HARD_STANDING = {'court-0': lambda rng: lids(10.2, 5.9, MATT, HARD_PLATE, ARMOUR_LEAF[1], OXIDE_LEAF[1]), 'court-1': vent_block(10.2, 5.6), 'court-2': cupola(10.2, 5.9, 5.6),
                 'joint-0': vent_block(18, 5.6), 'joint-1': lambda rng: lids(18, 5.6, MATT, HARD_PLATE, ARMOUR_LEAF[1]), 'bay-0': cupola(5, 7, 4.6), 'bay-1': vent_block(4.8, 12, 4.4),
                 'wall-0': louvre_wall, 'wall-1': shutter_wall, 'wall-2': drum_wall}


def hardened():
    floors, base = ('shutters', 'slab', 'plate', 'vent'), ('plain', 'vent', 'entrance', 'solid')
    laid, roofs = plan(HARD_LIP+1.2, HARD_FIELDS, [shutters, blast_vents], 12.6, HARD_STANDING, [{'wall-0': [0], 'wall-1': [180]}, {'wall-2': [60], 'wall-1': [240]}])
    pieces = {**bays('bunker', hard_bay, floors, base), 'bunker-end': lambda rng: hard_end(rng, False), 'bunker-base-end': lambda rng: hard_end(rng, True),
              'parapet-plain': lambda rng: bunker_edge(), 'parapet-lamps': lambda rng: bunker_edge(), 'parapet-end': lambda rng: bunker_edge(END),
              'margin': lambda rng: channel(HARD_EDGE, 1.4, HARD_LIP, BUNKER_KERB[1], BUNKER), **laid}
    return kit({BUNKER: 18.0, CAST: 12.0}, ROOF, 4.0, 1.0,
               [('default', 'bunker', (['plain', 'vent', 'plain', 'plain'], ['vent', 'plain', 'plain']), 'entrance', storeys(floors), roofs, 'solid')],
               pieces, tone=SAND, sill=HARD_LIP-.3)


# -- Castle Brian: a habitat built to outlast a siege ------------------------------------------------------
GUNMETAL = (.44, .47, .52)  # The Castle Brian walls' steel (satin steel in their armour's tone).
GUN_DARK = (.31, .33, .37)
PALE = (.76, .80, .84)  # Its concrete, cast in slabs as large as a room.
SHADE = (.62, .66, .69)
PLATING = (.38, .41, .46)  # Its armour: painted plate, darker and bluer than the hardened building's.
BELT = (.47, .48, .49)  # Its roof's armour belt, which the sky lights.
DECK_TONE = (.65, .65, .65)  # What tints its deck, the darkest of all.
OUT, LEDGE, GLASS = 3.0, .7, .9  # A hood's lip stands OUT; on it a LEDGE, then a wall battered back. A hall's glass lies GLASS in.
HOOD = 1.6  # A hood's fascia.
BEAM = .2  # How far its edge beam lies in over its lip: the ledge on it starts behind.
RIB = 3.4  # Half a buttress, at each end of a bay.
PROUD = 4.3  # How far the buttresses and the roof's belt stand out.
A, B = RIB, W-RIB


def strip(z0, z1, rng, shutters=0.0, x0=A, x1=B, y=GLASS, lit=.35, lean=0.0):
    """A strip of armoured glass between steel mullions, some panes behind closed steel shutters; its head `lean` further in."""
    count = round((x1-x0)/3.75)
    for i in range(count):
        a, b = x0+(x1-x0)*i/count, x0+(x1-x0)*(i+1)/count
        if rng.random() < shutters:
            quad('shutter', h.SLATS, (.42, .45, .50), (a, y-.3, z0), (b, y-.3, z0), (b, y+lean-.3, z1), (a, y+lean-.3, z1))
        else:
            pane(a, b, z0, z1, y, rng, lit, lean)
        if i:
            front = [(a-.18, y-.45, z0), (a+.18, y-.45, z0), (a+.18, y+lean-.45, z1), (a-.18, y+lean-.45, z1)]
            back = [(x, v+.45, z) for x, v, z in front]
            add('mullion', STEEL, GUN_DARK, front+back, [(0, 1, 2, 3), (4, 0, 3, 7), (1, 5, 6, 2)], detail=True)


def buttress(base=False):
    """Half an armoured buttress at each end of the bay, its flank splayed, on the ground on a battered foot."""
    levels = [(0, 5.0), (.8, 5.0), (STOREY+3, PROUD), (LEVEL, PROUD)] if base else [(0, PROUD), (LEVEL, PROUD)]
    for side in (0, 1):
        at = lambda x: W-x if side else x
        for (z0, y0), (z1, y1) in zip(levels, levels[1:]):
            for (xa, ya), (xb, yb) in (((0, 0), (RIB-1.0, 0)), ((RIB-1.0, 0), (RIB, 1.0)), ((RIB, 1.0), (RIB, None))):
                y = lambda out, inset: GLASS if inset is None else -out+inset
                corners = [(at(xa), y(y0, ya), z0), (at(xb), y(y0, yb), z0), (at(xb), y(y1, yb), z1), (at(xa), y(y1, ya), z1)]
                quad('buttress', ARMOURED, PLATING, *(corners[::-1] if side else corners))
    bolts([(x, z) for x in (1.6, W-1.6) for z in (4.5, 13.5)], -PROUD-.02 if not base else -PROUD-.6, .2)


def hood(top):
    """The ferrocrete lip over a battered wall, a steel edge on it, its underside in shadow."""
    head = top-HOOD-.6
    quad('hood soffit', CAST, (.55, .55, .53), (A, GLASS, head), (B, GLASS, head), (B, -OUT+.6, head), (A, -OUT+.6, head))
    quad('hood soffit', CAST, (.66, .66, .64), (A, -OUT+.6, head), (B, -OUT+.6, head), (B, -OUT, top-HOOD), (A, -OUT, top-HOOD))
    lip(top)


def lip(top):
    quad('wall hood', CAST, SHADE, (A, -OUT, top-HOOD), (B, -OUT, top-HOOD), (B, -OUT, top-.5), (A, -OUT, top-.5))
    cuboid('edge beam', A, B, -OUT-.15, -OUT+BEAM, top-.5, top, ARMOURED, PLATING, omit='bklr')


def scarp(z, top, rng, kind):
    """A battered wall of ferrocrete between two buttresses from z to `top`, blind: no window tells a storey. kind:
    `blank`; `plates` (two slabs of armour hung on it); `slit` (one narrow slit in a deep armoured hood, for a lookout);
    `intake` (armoured louvres)."""
    head = top-HOOD-.6
    foot, crest = -OUT+LEDGE, .7
    at = lambda height: foot+(crest-foot)*(height-z)/(head-z)  # The leaning wall's y at a height.
    quad('ledge', CAST, (.80, .80, .77), (A, -OUT+BEAM, z), (B, -OUT+BEAM, z), (B, foot, z), (A, foot, z))
    quad('wall scarp', CAST, PALE, (A, foot, z), (B, foot, z), (B, at(head), head), (A, at(head), head))
    middle = (z+head)/2
    if kind == 'plates':
        for x0, x1 in ((A+.9, W/2-.35), (W/2+.35, B-.9)):
            slab(x0, x1, z+1.6, head-1.2, at, ARMOURED, PLATING)
            for height in (z+3.1, head-2.7):
                bolts([(x0+1.4, height), (x1-1.4, height)], at(height)-.96, .34)
    elif kind == 'slit':
        x0, x1, y = 6.6, W-6.6, foot-.2
        z0, z1 = middle-1.9, middle+1.9
        h.profile_x('slit hood', [(crest, z1+.6), (y+.8, z1+.6), (y, z1), (y, middle+.55), (crest, middle+.55)], x0, x1, ARMOURED, PLATING)
        h.profile_x('slit sill', [(crest, z0), (y+.4, z0), (y, z0+.5), (y, middle-.55), (crest, middle-.55)], x0, x1, ARMOURED, PLATING)
        for a, b in ((x0, x0+1.1), (x1-1.1, x1)):
            cuboid('slit cheek', a, b, y+.05, crest, middle-.55, middle+.55, ARMOURED, PLATING, omit='bkt')
        pane(x0+1.1, x1-1.1, middle-.55, middle+.55, y+1.3, rng, .3)
    elif kind == 'intake':
        x0, x1, y = 5.8, W-5.8, foot-.3
        h.profile_x('intake hood', [(crest, middle+3.6), (y+1.6, middle+3.6), (y, middle+2.6), (y, middle-3.0), (crest, middle-3.0)], x0, x1, ARMOURED, PLATING)
        for i in range(4):
            z0 = middle-2.6+1.3*i
            quad('intake louvre', h.SLATS, (.40, .42, .46), (x0+.9, y-.05, z0), (x1-.9, y-.05, z0), (x1-.9, y-.05, z0+1.0), (x0+.9, y-.05, z0+1.0))
    hood(top)


def glacis(gap=None):
    """The lowest storey: a blank battered foot, open across `gap` (a porch's width)."""
    for a, b in ((A, gap[0]), (gap[1], B)) if gap else ((A, B),):
        quad('wall glacis', CAST, PALE, (a, -5.0, 0), (b, -5.0, 0), (b, -5.0, .8), (a, -5.0, .8))
        quad('wall glacis', CAST, PALE, (a, -5.0, .8), (b, -5.0, .8), (b, -OUT, STOREY-HOOD), (a, -OUT, STOREY-HOOD))
    lip(STOREY)


def tower(rng, base):
    """A stair core in place of the terraces: a tower's sheer face between the ribs, a slit of glass up it."""
    y = -OUT-.3
    for x0, x1 in ((A, 10.2), (13.8, B)):
        quad('wall tower', CAST, PALE, (x0, y, 0), (x1, y, 0), (x1, y, LEVEL), (x0, y, LEVEL))
    z0 = 8.4 if base else 0
    for x in (10.2, 13.8):
        quad('tower reveal', CAST, SHADE, *((x, y, z0), (x, y+1.2, z0), (x, y+1.2, LEVEL), (x, y, LEVEL))[::1 if x < 12 else -1])
        cuboid('slit frame', x-.25, x+.25, y-.2, y, z0, LEVEL, STEEL, GUNMETAL, omit='bkt', detail=True)
    # The levels over and under it can be scarps, which stand further in.
    quad('tower top', CAST, SHADE, (A, y, LEVEL), (B, y, LEVEL), (B, -OUT+LEDGE, LEVEL), (A, -OUT+LEDGE, LEVEL))
    quad('slit sill', CAST, SHADE, (10.2, y, z0), (13.8, y, z0), (13.8, y+1.2, z0), (10.2, y+1.2, z0))
    count = 2 if base else 3
    for i in range(count):
        a, b = z0+(LEVEL-z0)*i/count, z0+(LEVEL-z0)*(i+1)/count
        pane(10.2, 13.8, a, b, y+1.2, rng, .2)
        if i:
            cuboid('slit transom', 10.2, 13.8, y+.9, y+1.2, a-.15, a+.15, STEEL, GUN_DARK, omit='klr', detail=True)
    if base:
        quad('wall tower', CAST, PALE, (10.2, y, 0), (13.8, y, 0), (13.8, y, z0), (10.2, y, z0))


GATE = 4.6, W-4.6  # The porch's width, open in the glacis.


def portal(rng):
    """The way in: a porch of concrete standing out of the glacis, two leaves of armour deep in its mouth under a lintel as
    thick as they are."""
    (x0, x1), y, top = GATE, -5.0, STOREY-HOOD
    a, b, head, deep = 6.8, W-6.8, 6.0, -.8
    for p, q, r, s in (((x0, 0), (a, 0), (a, top), (x0, top)), ((b, 0), (x1, 0), (x1, top), (b, top)), ((a, head), (b, head), (b, top), (a, top))):
        quad('wall porch', CAST, PALE, *((x, y, z) for x, z in (p, q, r, s)))
    for x, flip in ((x0, False), (x1, True)):
        corners = [(x, y, 0), (x, -OUT+2.2, 0), (x, -OUT+.2, top), (x, y, top)]
        quad('wall porch', CAST, SHADE, *(corners if flip else corners[::-1]))
    quad('porch top', CAST, SHADE, (x0, y, top), (x1, y, top), (x1, -OUT, top), (x0, -OUT, top))
    jambs('porch reveal', CAST, SHADE, a, b, 0, head, y, deep)
    quad('porch floor', CAST, KERB, (a, y, .12), (b, y, .12), (b, deep, .12), (a, deep, .12))
    h.profile_x('lintel', [(-OUT, head), (y-1.6, head), (y-1.6, head+1.3), (y-.4, head+2.4), (-OUT, head+2.4)], a-1.4, b+1.4, ARMOURED, PLATING)
    quad('door hazard', hk.HAZARD, (1, 1, 1), (a, y-1.64, head+.2), (b, y-1.64, head+.2), (b, y-1.64, head+1.1), (a, y-1.64, head+1.1))
    for p, q in ((a, W/2-.1), (W/2+.1, b)):
        cuboid('blast door', p, q, deep-.8, deep, .12, head, ARMOURED, PLATING, omit='kb')
        for z in (1.0, 3.8):
            cuboid('door rib', p+.6, q-.6, deep-1.2, deep-.8, z, z+1.2, ARMOURED, BELT, omit='k')
    for x in (a-1.1, b+1.1):
        h.lamp(x, y, 4.8)


def castle_bay(rng, kind, base):
    """A level of the fortress's front between two buttresses: scarp's kinds and `core` (a stair tower); on the ground
    `glacis` (a blank battered foot), `louvre` (an armoured vent in it), `entrance` (the portal)."""
    buttress(base)
    if kind == 'core':
        tower(rng, base)
    elif base:
        glacis(GATE if kind == 'entrance' else None)
        if kind == 'entrance':
            portal(rng)
        elif kind == 'louvre':
            cuboid('vent hood', 6, 18, -5.0, -3.0, 2.4, 6.4, ARMOURED, PLATING, omit='bk')
            quad('vent louvre', h.SLATS, (.42, .45, .50), (6.6, -5.03, 3.0), (17.4, -5.03, 3.0), (17.4, -5.03, 5.8), (6.6, -5.03, 5.8))
        scarp(STOREY, LEVEL, rng, 'blank')
    else:
        scarp(0, LEVEL, rng, kind)
    aged('base' if base else 'floor')
    k.back_wall(W, 0, LEVEL, depth=3.0)


def castle_end(rng, base):
    """A wall's end: a mass of armour as far out as the buttresses, from its battered foot to the roof."""
    foot = [(-5, 0), (-5, .8), (-PROUD, STOREY+3)] if base else [(-PROUD, 0)]
    h.profile_x('corner armour', [(GLASS, 0), *foot, (-PROUD, LEVEL), (GLASS, LEVEL)], 0, END, ARMOURED, PLATING)
    k.back_wall(END, 0, LEVEL, depth=3.0)


def belt(length):
    """The roof's edge: the outer of two crowns of armour round the whole building, unbroken so that it tells the fortress
    from above; behind a black slot follows the inner one (`crown`)."""
    sweep('belt foot', ARMOURED, PLATING, [(0, 0), (-PROUD, 0), (-PROUD, 2.4)], 0, length)
    sweep('belt', CAST, BELT, [(-PROUD, 2.4), (-2.7, 6.2), (1.6, 6.2), (2.8, 5.0), (2.8, 0)], 0, length)


CASTLE_LIP = 10.2


def crown():
    """The slot behind the outer crown and the inner one, a bright steel lip on its shoulder."""
    sweep('crown slot', PAINT, (.02, .02, .025), [(2.7, .05), (5.2, .05)], 0, W)
    sweep('crown', CAST, BELT, [(5.2, .05), (5.2, 3.4), (6.2, 4.4), (8.2, 4.4)], 0, W)
    sweep('crown lip', roof.MATTE, (.42, .43, .445), [(8.2, 4.4), (8.2, 4.75), (9.0, 4.75), (9.0, 4.2)], 0, W)
    sweep('crown', ARMOURED, PLATING, [(9.0, 4.2), (CASTLE_LIP, .3)], 0, W)


BELT_KERB, PLATE_LEAF, BRIGHT_LEAF, BLACK_PLATE = (CAST, (.44, .45, .465)), (ARMOURED, (.33, .34, .35)), (ARMOURED, (.47, .48, .49)), (ARMOURED, (.18, .185, .195))
SIGNAL, DULL_KERB = (.62, .24, .14), (ARMOURED, (.42, .43, .44))


def spine(q, rng):
    """Half of the armoured spine along a Castle Brian's run: a low ridge of pale plates between two black slots, a round
    hatch in it at every joint of its plates."""
    x1 = 9.2
    whole = q.end == 'on'
    length = min(q.run('spine lip', *BELT_KERB, x1-1.2, x1, 0, 1.3), q.top(0))
    stop = length if whole else length-1.2
    q.flat('spine slot', PAINT, (.02, .02, .025), 0, x1-1.2, 0, stop, BED)
    if not whole:
        q.block('spine lip', *BELT_KERB, 0, x1-1.2, stop, length, 0, 1.3, omit='blr')
    count = max(1, round(stop/18))
    for i in range(count):
        y0, y1 = stop*i/count+(.3 if i else 0), stop*(i+1)/count-(0 if whole and i == count-1 else .3)
        q.flat('spine plate', *BRIGHT_LEAF, 0, 3.4, y0, y1, 1.7)
        q.face('spine flank', *PLATE_LEAF, (3.4, y0, 1.7), (5.6, y0, .3), (5.6, y1, .3), (3.4, y1, 1.7))
        for y, turn in ((y0, 1), (y1, -1)):
            q.face('spine joint', *PLATE_LEAF, *((0, y, 0), (5.6, y, 0), (5.6, y, .3), (3.4, y, 1.7), (0, y, 1.7))[::turn])
        q.block('slot rib', *PLATE_LEAF, 5.6, x1-1.2, (y0+y1)/2-.8, (y0+y1)/2+.8, BED, 1.0, omit='blr')
        if q.side > 0 and y1-y0 > 8:
            y = (y0+y1)/2
            h.round_prism('spine hatch', 0, y, 1.7, 2.0, 2.7, *PLATE_LEAF, 12)
            h.round_prism('spine hatch cap', 0, y, 2.0, 2.15, 1.7, *((MATT, SIGNAL) if i == count-1 and q.end in ('cut', 'edge') else BRIGHT_LEAF), 12)


def silo_row(q, rng, x0, x1, z):
    for y in (8, 28):
        if q.fits(x0, x1, y+4.6):
            q.drum((x0+x1)/2, y, 4.3, z, BELT_KERB, PLATE_LEAF, 1.4)


def slot_row(q, rng, x0, x1, z):
    """Heat slots: black gaps under bars of armour."""
    for y in (9.2, 26.8):
        if q.fits(x0, x1, y+7.8):
            q.ring('slot frame', *DULL_KERB, x0, x1, y-7.8, y+7.8, z, z+1.2, 1.0)
            q.flat('slot', PAINT, (.02, .02, .025), x0+1, x1-1, y-6.8, y+6.8, z+.15)
            for i in range(3):
                q.block('slot bar', *PLATE_LEAF, x0+1, x1-1, y-5.6+4*i, y-2.6+4*i, z+.3, z+1.0, omit='blr')


CASTLE_FIELDS = [Style(PLATE_LEAF, PLATE_LEAF, silo_row, DULL_KERB, 7.6),
                 Style(BLACK_PLATE, PLATE_LEAF, slot_row, DULL_KERB, 7.6)]


def dome_post(rng):
    """A sensor dome on its armoured ring, in a hex's corner."""
    round_prism('dome ring', 0, 0, 0, 1.8, 6.4, *BRIGHT_LEAF, 12)
    ring = lambda r, z: [(r*math.cos(math.tau*i/12), r*math.sin(math.tau*i/12), z) for i in range(12)]
    levels = [ring(5.0, 1.8), ring(4.6, 3.6), ring(3.2, 5.0), ring(1.2, 5.6)]
    add('dome', *PLATE_LEAF, [v for level in levels for v in level], [(12*k+i, 12*k+(i+1) % 12, 12*k+12+(i+1) % 12, 12*k+12+i) for k in range(3) for i in range(12)]+[tuple(range(36, 48))])
    cuboid('dome slit', -.8, .8, -5.2, -3.4, 2.4, 3.6, PAINT, NIGHT, omit='b')


def silo_wall(rng):
    """Two silo lids along a wall, a bar of armour between them."""
    s = PLAIN
    for y in (-8, 8):
        s.drum(6.4, y, 4.0, 0, BELT_KERB, PLATE_LEAF, 1.7)
    s.block('clamp', *BRIGHT_LEAF, 3.4, 9.4, -2, 2, 0, 1.6)


def slot_wall(rng):
    s = PLAIN
    s.ring('slot frame', *DULL_KERB, 3.6, 9.6, -13, 13, 0, 1.5, 1.0)
    s.flat('slot', PAINT, (.02, .02, .025), 4.6, 8.6, -12, 12, .4)
    for i in range(5):
        s.block('slot bar', *PLATE_LEAF, 4.6, 8.6, -11.2+4.8*i, -8+4.8*i, .5, 1.4, omit='blr')


CASTLE_STANDING = {'court-0': lambda rng: lids(9.4, 5.9, ARMOURED, DULL_KERB[1], PLATE_LEAF[1], BRIGHT_LEAF[1]), 'joint-0': lambda rng: lids(18, 5.6, ARMOURED, DULL_KERB[1], PLATE_LEAF[1]),
                   'bay-0': dome_post, 'bay-1': lambda rng: lids(4.8, 11, ARMOURED, DULL_KERB[1], PLATE_LEAF[1]), 'wall-0': silo_wall, 'wall-1': slot_wall}


def castle_parapet(rng, kind):
    belt(W)
    bolts([(x, 1.2) for x in range(2, 24, 4)], -PROUD-.02, .22)
    if kind == 'lamps':
        for x in (6, 18):
            hk.work_light(x, 1.2, -PROUD-.05)


def exo_end(rng, base):
    """A wall's end: ferrocrete between two columns, the beams across it."""
    for x0, x1 in ((0, 2.4), (END-2.4, END)):
        cuboid('column', x0, x1, -3.4, 0, 0, LEVEL, ARMOURED, PLATING, omit='bkt')
    k.facade('wall ferrocrete', [], 0, LEVEL, length=END, colour=PALE, du=6, dv=4.5, key=CAST)
    for z0, z1 in ((LEVEL-1.5, LEVEL), (STOREY-.6, STOREY+.3)):
        cuboid('beam', 2.4, END-2.4, -1.3, 0, z0, z1, STEEL, GUNMETAL, omit='klr')
    k.back_wall(END, 0, LEVEL, depth=3.0)


# The exoskeleton: ferrocrete walls inside a frame of gunmetal columns, beams and braces.
COLUMN = 2.4  # Half a column, at each end of a bay.


def frame(base=False):
    for x0, x1, omit, f0, f1 in ((0, COLUMN, 'l', 0, COLUMN+.5), (W-COLUMN, W, 'r', W-COLUMN-.5, W)):
        cuboid('column', x0, x1, -3.0, 0, 0, LEVEL, ARMOURED, PLATING, omit='bkt'+omit)
        cuboid('column flange', f0, f1, -3.4, -3.0, 0, LEVEL, ARMOURED, PLATING, omit='bt'+omit)
        if base:
            c.extrude('column boot', [(3.4, 0), (4.8, 0), (3.4, 4.6)], k.front, f0, f1, ARMOURED, PLATING)


def beam(z0, z1, out=1.3):
    cuboid('beam', COLUMN, W-COLUMN, -out, 0, z0, z1, STEEL, GUNMETAL, omit='klr')
    for z in (z0, z1-.25):
        cuboid('beam flange', COLUMN, W-COLUMN, -out-.25, -out, z, z+.25, STEEL, GUN_DARK, omit='klr')


def brace(rising, z0=.8, z1=LEVEL-2.3):
    """A diagonal across the bay, from one column's foot to the other's head, and the gussets that bolt it on."""
    x0, x1 = (COLUMN, W-COLUMN) if rising else (W-COLUMN, COLUMN)
    length = math.hypot(x1-x0, z1-z0)
    ux, uz = (x1-x0)/length, (z1-z0)/length
    nx, nz = -uz*.8, ux*.8
    low, high = [(x0+nx, z0+nz), (x0-nx, z0-nz)], [(x1+nx, z1+nz), (x1-nx, z1-nz)]
    y0, y1 = -1.55, -.9
    corners = [low[0], low[1], high[1], high[0]]
    quad('brace', STEEL, GUNMETAL, *((x, y0, z) for x, z in (corners if rising else corners[::-1])[::-1]))
    for p, q in ((low[0], high[0]), (high[1], low[1])):  # Its two sides.
        quad('brace', STEEL, GUN_DARK, (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1]))
    for x, z, sx, sz in ((x0, z0, 1 if rising else -1, 1), (x1, z1, -1 if rising else 1, -1)):
        plate = [(x, z), (x+sx*5.2, z), (x+sx*5.2, z+sz*1.4), (x+sx*1.6, z+sz*4.6), (x, z+sz*4.6)]
        plate = plate if sx*sz > 0 else plate[::-1]
        add('gusset', STEEL, GUN_DARK, [(px, y0-.06, pz) for px, pz in plate], [(0, 1, 2, 3, 4)])
        bolts([(x+sx*a, z+sz*b) for a, b in ((.8, .7), (2.6, .7), (4.4, .7), (.8, 2.4), (.8, 4.0), (2.4, 2.2))], y0-.08)


def band(z0, z1, rng, shutters):
    """A band deep in the ferrocrete behind armoured louvres, the odd pane of it open."""
    k.recess('band', 2.8, 21.2, z0, z1, 1.0, SHADE, CAST)
    strip(z0, z1, rng, shutters, 2.8, 21.2, .95, .4)


def vault_door(rng):
    """A round vault door in a ferrocrete portal, its steel collar bolted on."""
    cx, cz, r, y = 12, 4.6, 3.7, -1.3
    cuboid('wall portal', 5.6, 18.4, y, 0, 0, 9.6, CAST, PALE, omit='bk')
    ring = [(math.cos(math.tau*i/16), math.sin(math.tau*i/16)) for i in range(16)]
    for i, (p, q) in enumerate(zip(ring, ring[1:]+ring[:1])):
        outer, inner = [(cx+(r+.8)*s, cz+(r+.8)*t) for s, t in (p, q)], [(cx+r*s, cz+r*t) for s, t in (p, q)]
        quad('door collar', STEEL, GUNMETAL, (outer[0][0], y-.25, outer[0][1]), (outer[1][0], y-.25, outer[1][1]),
             (inner[1][0], y-.25, inner[1][1]), (inner[0][0], y-.25, inner[0][1]))
        quad('door collar', STEEL, GUN_DARK, (inner[0][0], y-.25, inner[0][1]), (inner[1][0], y-.25, inner[1][1]),
             (inner[1][0], y-.05, inner[1][1]), (inner[0][0], y-.05, inner[0][1]))
    add('vault door', hk.ARMOUR, (1, 1, 1), [(cx+r*s, y-.05, cz+r*t) for s, t in ring], [tuple(range(16))])
    h.disc('door boss', cx, y-.2, cz, 1.2, '-y', STEEL, GUNMETAL, 10)
    cuboid('door bar', cx-r+.5, cx+r-.5, y-.17, y-.05, cz-.25, cz+.25, STEEL, GUN_DARK, omit='k', detail=True)
    bolts([(cx+(r+.4)*s, cz+(r+.4)*t) for s, t in ring[::2]], y-.27)
    for x in (cx-r-1.4, cx+r+1.4):
        h.lamp(x, y, 7.4)


def exo_bay(rng, kind, base):
    """Two storeys inside the frame: bands of glass in ferrocrete behind the columns and beams. kind: `frame`, `shutter`,
    `brace-up` and `brace-down`; on the ground `plinth` (a blank lower storey over a battered foot), `vault` (the door), `solid` (the
    plinth without its glass, against a slope)."""
    frame(base)
    bands = () if kind == 'solid' else ((11.4, 15.4),) if base else ((11.4, 15.4), (2.4, 6.4))
    k.facade('wall ferrocrete', [(2.8, 21.2, *span) for span in bands], 0, LEVEL, colour=PALE, du=4, dv=4.5, key=CAST, amount=.7)
    for z0, z1 in bands:
        band(z0, z1, rng, 1.0 if kind == 'shutter' else .88)
    beam(LEVEL-1.5, LEVEL)
    beam(STOREY-.6, STOREY+.3, 1.0)
    if kind in ('brace-up', 'brace-down'):
        brace(kind == 'brace-up')
    if base:
        if kind == 'vault':
            vault_door(rng)
        else:
            c.extrude('wall plinth', [(0, 0), (2.4, 0), (1.9, .8), (0, 3.4)], k.front, COLUMN+.5, W-COLUMN-.5, CAST, SHADE)
    aged('base' if base else 'floor')
    k.back_wall(W, 0, LEVEL, depth=3.0)


def castle_brian():
    laid, roofs = plan(CASTLE_LIP+.8, CASTLE_FIELDS, [spine], 12.0, CASTLE_STANDING, [{'wall-0': [0], 'wall-1': [180]}, {'wall-1': [60], 'wall-0': [240]}])
    scarps, frames = ('blank', 'plates', 'slit', 'plates', 'intake'), ('frame', 'shutter', 'brace-up', 'brace-down')
    pieces = {
        **bays('terrace', castle_bay, (*scarps, 'core'), ('glacis', 'louvre', 'entrance', 'core')),
        **bays('frame', exo_bay, frames, ('plinth', 'vault', 'brace-up', 'brace-down', 'solid')),
        **{f'parapet-{kind}': (lambda rng, kind=kind: castle_parapet(rng, kind)) for kind in ('plain', 'lamps')}, 'parapet-end': lambda rng: belt(END),
        'terrace-end': lambda rng: castle_end(rng, False), 'terrace-base-end': lambda rng: castle_end(rng, True),
        'frame-end': lambda rng: exo_end(rng, False), 'frame-base-end': lambda rng: exo_end(rng, True),
        'margin': lambda rng: crown(), **laid,
    }
    return kit({CAST: 18.0}, SLABS, 3.0, .3, [
        ('terraces', 'terrace', (['glacis', 'louvre', 'glacis', 'core'], ['louvre', 'glacis', 'glacis']), 'entrance',
         [[*run, 'core'] if i % 2 else run for i, run in enumerate(storeys(scarps))], roofs, 'glacis'),
        ('exoskeleton', 'frame', (['plinth', 'brace-up', 'plinth', 'brace-down'], ['brace-down', 'plinth', 'brace-up', 'plinth']), 'vault',
         storeys(frames), roofs, 'solid')], pieces, corner=END, tone=DECK_TONE, sill=CASTLE_LIP-.3)


KITS = {'civilian': civilian, 'medium': medium, 'heavy': heavy, 'hard': hardened, 'castle-brian': castle_brian}

# -- Light: its walls are hand-made art (art/building_light_00.glb); this builds what stands on its roofs --------
LIGHT_ROOF = {'margin': roof.margin(roof.GRAVEL, 0, 1.0), 'yard': roof.yard(roof.GRAVEL), 'lantern': roof.lantern,
              'house': roof.house(RENDER, (.78, .77, .74), (.46, .45, .42), roof.GRAVEL), **roof.quiet(roof.GRAVEL, roof.ASPHALT),
              'fortress-margin': roof.margin(roof.ASPHALT, 2.6, .65, walk=0), 'fortress-post': post(roof.ASPHALT),
              'fortress-house': roof.house(BUNKER, hk.RAW, (.84, .82, .78), roof.ASPHALT),
              'fortress-section': roof.quiet(roof.ASPHALT, roof.GRAVEL)['section']}


def build(weight):
    """Writes a weight's kit: a designers' building dressed, or one of the kits modelled here. The light one's roof pieces
    go to art/building_light_roof.glb, which far_levels.py puts into its kit."""
    name = f'building-{weight}'
    # Walls take a building's tint; frames, slab edges, trims, glass, doors and roofs keep theirs.
    painted = lambda obj: obj.name.startswith('wall')
    if weight == 'light':
        art, model = Path(__file__).resolve().parent/'art', k.models(name, LIGHT_ROOF, painted)[0]
        k.kit_json.rebased(model['materials'], k.shared.DATA/'models/buildings/standard', art)  # The file opens with its textures.
        write_glb(art/'building_light_roof.glb', levels={0: model})
        return
    k.KITS[name] = KITS[weight]()
    k.build(name, folder='standard', painted=painted, decks=DECKS)


if __name__ == '__main__' and '--' in sys.argv:
    for weight in sys.argv[sys.argv.index('--')+1:] or ['light', *KITS]:
        build(weight)
