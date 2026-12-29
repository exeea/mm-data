"""What lies and stands on a kit's flat roofs: the margin along its edge, sections, walks, drains and their stains, plant
yards, roof lights, solar fields, a stair's head, ducts and fans.

Pieces for standard_buildings and theme_kits, each a builder(rng) about its origin, its front to -Y. A kit's `fittings`
lists its layouts: every hex of a roof draws one, about its middle, with nothing cut at the walls. A hex joined on one
side alone is a band a hexside wide; the game turns a layout the way the building runs (+-Y here). A layout keeps within a
hexagon 19.3 from the middle to its sides, which face +-X (REACH), and leaves the middle low: units stand there. What belongs together is one piece, a
cluster, and about half of a kit's layouts hold next to nothing: a roof is mostly empty.
"""
import math

import civic_blocks as c
from civic_habitat import CAST, LOUVRE, PAINT, SLATS, STEEL, add, cuboid, disc, door, round_prism
from civic_habitat import deck as deck_at

MATTE = 'structures/common/matte-steel'
GLASS = 'structures/common/reflective-glass'
SOLAR = 'structures/lunar/solar-cells'
ZINC, ZINC_DARK = (.60, .63, .64), (.40, .43, .44)
PIPE, PIPE_RED = (.52, .55, .56), (.50, .20, .16)
KERB = (.70, .70, .67)

REACH = 19.3
GRAVEL, ASPHALT = 'roads/gravel', 'roads/asphalt'
DECKS = {GRAVEL: 30.0, ASPHALT: 36.0}  # The decks without a grain, their repeats: a patch on them needs no matching seam.
# What tints a deck, sRGB; any other shows its material as it is. (A kit's roof slab carries it as its `tint`.)
TONES = {CAST: (.83, .84, .85), 'structures/buildings/fortress-concrete': (.77, .78, .79), GRAVEL: (.90, .935, 1.0)}
PAVERS = 'structures/buildings/light-sidewalk'  # Slabs of 3 by 3 units.
FLAT = .12  # What lies flat stands this far over what it lies on; where dirt ends it dips under it (SUNK): no edge shows.
SUNK = -.05
SHADE, LEAD = (.46, .47, .46), (.52, .54, .55)
UNIT, UNIT_TOP = (.54, .56, .56), (.58, .60, .60)


# -- What lies flat -------------------------------------------------------------------------------------

def toned(deck, share=1.0):
    return tuple(share*v for v in TONES.get(deck, (1, 1, 1)))


def out(x, y):
    """How far a point lies from the middle, measured as the narrowest roof is (REACH)."""
    return max(abs(x), abs(x)/2+abs(y)*math.sqrt(3)/2)


def inside(*corners):
    assert all(out(*corner) <= REACH+.01 for corner in corners), corners


def lying(name, key, colour, x0, x1, y0, y1, z=FLAT, weights=None):
    """A flat rectangle on the roof."""
    inside((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    add(name, key, colour, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], weights)


def margin(deck, inner, height, gutter=1.5, walk=2.9, dirt=6.5, length=24.0):
    """What runs along a roof's edge, one stretch a wall (a run's `under`): from the parapet's foot `inner` behind the wall
    line a gutter, a walk of pavers (0: none) and the deck dirty from the water that stands there. height: the deck's."""
    def build(rng):
        def strip(name, key, colour, y0, y1, z, end=None, weights=None):
            end = z if end is None else end
            add(name, key, colour, [(0, y0, z), (length, y0, z), (length, y1, end), (0, y1, end)], [(0, 1, 2, 3)], weights)
        y, z = inner, height+FLAT
        if gutter:
            strip('gutter', CAST, (.36, .36, .35), y, y+gutter, z)
            y += gutter
        if walk:
            strip('walk', PAVERS, (.96, .96, .95), y, y+walk, z+.1)
            y += walk
        strip('dirty deck', deck, toned(deck), y, y+dirt, z, height+SUNK, [.66, .66, 1, 1])
    return build


def stain(rng, deck, x, y, radius, dark=.6, z=FLAT, sides=9):
    """Dirt round a point of the deck, gone at its rim, which stops at the narrowest roof's edge."""
    rim = []
    for k in range(sides):
        a, r = math.tau*k/sides, radius*rng.uniform(.72, 1)
        while out(x+r*math.cos(a), y+r*math.sin(a)) > REACH:
            r -= .25
        rim.append((x+r*math.cos(a), y+r*math.sin(a), z-FLAT+SUNK))
    add('stain', deck, toned(deck), [(x, y, z), *rim], [(0, k+1, (k+1) % sides+1) for k in range(sides)], [dark]+[1]*sides)


def drain(rng, deck, x, y, radius=6.5, z=FLAT):
    """A roof drain and the dirt washed to it."""
    stain(rng, deck, x, y, radius, z=z)
    disc('drain', x, y, z+.1, 1.0, 'z', PAINT, (.10, .10, .10), 8)


def section(deck, x0, x1, y0, y1, height=.6, tone=.9, edge=ZINC_DARK):
    """A section of the roof laid by itself: its own deck inside a sheet metal kerb."""
    inside((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    cuboid('section kerb', x0, x1, y0, y1, 0, height, MATTE, edge, omit='b')
    lying('section deck', deck, toned(deck), x0+.6, x1-.6, y0+.6, y1-.6, height+FLAT, [tone*w for w in (1, .9, .97, 1.08)])


def walk(*legs):
    """Paver walks: (x0, x1, y0, y1) each."""
    for leg in legs:
        lying('walk', PAVERS, (.96, .96, .95), *leg)


def vent_pipe(x, y, height=2.6, radius=.55):
    round_prism('vent pipe', x, y, 0, height, radius, PAINT, LEAD, 5)


def layouts(*names):
    """A kit's layouts, each one cluster about the hex's middle: a name, or a name and a turn by sixths."""
    return [{name: [[0, 0, 60*turn]]} for name, turn in (entry if isinstance(entry, tuple) else (entry, 0) for entry in names)]


def quiet(deck, other, tone=.9):
    """Two layouts of next to nothing: a section in the other deck's finish with its drain, and two drains in the open
    beside lengths of the deck laid later than the rest."""
    def patch(rng):
        section(other, -14, 14, -13, 9, tone=tone)
        disc('drain', 7, -6, .6+3*FLAT, 1.0, 'z', PAINT, (.10, .10, .10), 8)
        vent_pipe(-9, 12.6)
        vent_pipe(-6, 12.6, 1.8)

    def drains(rng):
        lying('later deck', deck, toned(deck, .84), -13, 3.4, -11.5, 2.6)
        lying('later deck', deck, toned(deck, .92), 3.4, 14.5, -1.6, 8.6)
        drain(rng, deck, 10, -9, 7)
        drain(rng, deck, -10, 9, 6)
        for x in (4, 6.4):
            vent_pipe(x, 11)
    return {'section': patch, 'drains': drains}


# -- What stands together ---------------------------------------------------------------------------------

def fan_top(x, y, z, radius):
    """A fan's mouth in a unit's top, drawn flat: its ring, the dark in it and its guard."""
    disc('fan ring', x, y, z+.06, radius, 'z', PAINT, (.74, .76, .76), 8)
    disc('fan well', x, y, z+.12, radius*.84, 'z', PAINT, (.08, .09, .09), 8)
    for dx, dy in ((radius*.82, .16), (.16, radius*.82)):
        deck_at('fan guard', x-dx, x+dx, y-dy, y+dy, z+.18+.03*(dx > dy), STEEL, (.60, .62, .62))


def chiller(x0, x1, y0, y1, z, height, fans, rows=1, body=UNIT, top=UNIT_TOP):
    """A cooling unit: coils behind louvres all round, fans in its top."""
    cuboid('unit foot', x0+.3, x1-.3, y0+.3, y1-.3, z, z+.8, CAST, SHADE, omit='bt')
    cuboid('unit coil', x0, x1, y0, y1, z+.8, z+height-1.1, SLATS, LOUVRE, omit='bt')
    cuboid('unit head', x0-.2, x1+.2, y0-.2, y1+.2, z+height-1.1, z+height, PAINT, body, omit='bt')
    deck_at('unit top', x0-.2, x1+.2, y0-.2, y1+.2, z+height, PAINT, top)
    wide, deep = (x1-x0)/fans, (y1-y0)/rows
    for i in range(fans):
        for j in range(rows):
            fan_top(x0+(i+.5)*wide, y0+(j+.5)*deep, z+height, min(wide, deep)/2-.5)


def yard(deck, plinth=KERB, unit=UNIT, top=UNIT_TOP, screen=None, big=False):
    """A plant yard: cooling units on one raised plinth, joined by a duct to the riser that serves the house; a `screen`
    (material, colour) of louvres behind them; `big`: one unit two fans deep. In front, where they drip, a dirty deck."""
    def build(rng):
        x0, x1, y0, y1 = -15.2, 15.2, 1.6, 13.4
        inside((x0, y1), (x1, y1))
        cuboid('plinth', x0, x1, y0, y1, 0, 1.3, CAST, plinth, omit='b')
        if big:
            chiller(-13.8, 3.8, 2.6, 12.4, 1.3, 7.2, 3, 2, unit, top)
        else:
            chiller(-14, -5.4, 2.8, 12.2, 1.3, 6.0, 1, 1, unit, top)
            chiller(-4.4, 4.2, 2.8, 12.2, 1.3, 6.0, 1, 1, unit, top)
        cuboid('duct riser', 9, 13.6, 7.6, 12.2, 1.3, 6.6, MATTE, ZINC, omit='b')
        cuboid('duct', 4, 9, 8.6, 11.2, 3.0, 5.4, MATTE, ZINC, omit='lr')
        cuboid('pump', 7, 9.6, 3.2, 5.2, 1.3, 3.1, PAINT, PIPE_RED, omit='b')
        cuboid('pipe', 4, 7, 3.9, 4.5, 2.2, 2.8, PAINT, PIPE, omit='lr')
        if screen:
            cuboid('screen', x0, x1, y1-.4, y1, 1.3, 8.6, *screen, omit='b')
            for x in (x0, x1-.4):
                cuboid('screen', x, x+.4, y0+3, y1-.4, 1.3, 8.6, *screen, omit='bk')
        stain(rng, deck, -4, -2.4, 9, .66)
        disc('drain', -4, -2.4, 2*FLAT, 1.0, 'z', PAINT, (.10, .10, .10), 8)
    return build


def solar_field(rng):
    """Four rows of solar panels on ballast trays."""
    for k in range(4):
        y0 = -.6+3.8*k
        half = 14.4 if y0 < 6 else 11.4
        low, high = [(x, y0, .5) for x in (-half, half)], [(x, y0+2.6, 1.9) for x in (-half, half)]
        inside((half, y0+2.6))
        add('solar cells', SOLAR, (1, 1, 1), [low[0], low[1], high[1], high[0]], [(0, 1, 2, 3)])
        feet = [(-half, y0+2.9, 0), (half, y0+2.9, 0), (-half, y0, 0), (half, y0, 0)]
        add('solar back', STEEL, ZINC_DARK, [*high, *feet, *low], [(1, 0, 2, 3), (4, 5, 7, 6), (0, 6, 4), (0, 4, 2), (1, 5, 7), (1, 3, 5)])
    cuboid('inverter', -10, -6, -6.4, -4.6, 0, 3.4, PAINT, UNIT, omit='b')
    walk((-1.5, 1.5, -15, -1.4))


def lantern(rng):
    """A long roof light over a hall: a ridge of glass on a kerb, lit from inside at night; walks along it."""
    cuboid('roof light kerb', -14, 14, 2.4, 13, 0, 1.6, CAST, KERB, omit='b')
    v = [(-13.4, 3, 1.6), (13.4, 3, 1.6), (13.4, 12.4, 1.6), (-13.4, 12.4, 1.6), (-13.4, 7.7, 5.2), (13.4, 7.7, 5.2)]
    add('roof light', GLASS, (1, 1, 1), v, [(0, 1, 5, 4), (2, 3, 4, 5)], light='dim')
    add('roof light end', MATTE, ZINC_DARK, v, [(1, 2, 5), (3, 0, 4)])
    for i in range(6):
        x = -13.2+26.4*i/5
        for y, way in ((3, 1), (12.4, -1)):
            bar = [(x-.2, y, 1.75), (x+.2, y, 1.75), (x+.2, 7.7, 5.35), (x-.2, 7.7, 5.35)]
            add('roof light bar', MATTE, ZINC, bar, [(0, 1, 2, 3)[::way]])
    walk((-14, 14, -1.4, 1.6))


def house(key, colour, lid, deck):
    """The head of the building's stair and lifts, in its walls' finish: the stair, the lower machine room beside it, a
    walk from its door across the roof, a drain."""
    def build(rng):
        x0, x1, y0, y1 = -13, -2.6, 4.2, 13
        inside((x0, y1), (12, y1), (12, y0))
        cuboid('wall house', x0, x1, y0, y1, 0, 8.6, key, colour, omit='bt')
        cuboid('house roof', x0-.6, x1+.6, y0-.6, y1+.6, 8.6, 9.4, CAST, lid, omit='')
        cuboid('wall machine room', x1, 11.4, y0+1.8, y1, 0, 5.4, key, colour, omit='btl')
        cuboid('machine room roof', x1, 12, y0+1.2, y1+.6, 5.4, 6.1, CAST, lid, omit='l')
        chiller(1, 8.4, 7.2, 12, 6.1, 2.8, 2)
        door('house', -7.8, y0, 0, c.SOUTH, lit=False)
        c.quad('house lamp', (0, y0, c.SOUTH), -5.4, -4, 6.6, 7.4, .08, PAINT, (.50, .42, .26), light=(1, .72, .35))
        c.quad('machine room louvre', (0, y0+1.8, c.SOUTH), 1, 8.4, 1.2, 4.4, .05, SLATS, LOUVRE)
        walk((-9.3, -6.3, -11, 3.6), (-6.3, 9, -11, -8))
        drain(rng, deck, 9, -4, 5.5)
    return build


def duct(rng):
    """A square duct on feet, from a riser in the roof round a corner to a louvred mouth."""
    cuboid('duct', -9, 5.6, -1.5, 1.5, 1, 3.6, MATTE, ZINC, omit='r')
    cuboid('duct riser', 5.6, 9, -1.7, 1.7, 0, 4.2, MATTE, ZINC, omit='b')
    cuboid('duct', -9, -6, 1.5, 6, 1, 3.6, MATTE, ZINC, omit='f')
    cuboid('duct mouth', -9.5, -5.5, 6, 7.6, .6, 4.2, MATTE, ZINC_DARK, omit='')
    c.quad('duct louvre', (-7.5, 7.6, c.NORTH), -1.7, 1.7, 1, 3.8, .05, SLATS, LOUVRE)
    for x in (-3.4, 1.6):
        cuboid('duct flange', x-.2, x+.2, -1.8, 1.8, .8, 3.9, MATTE, ZINC_DARK, omit='b')
    for x in (-7.5, 3.6):
        cuboid('duct foot', x-.4, x+.4, -1.2, 1.2, 0, 1, STEEL, ZINC_DARK, omit='bt', detail=True)


def pipes(rng):
    """Two mains side by side on sleepers, out of the roof and back into it; one has a red valve."""
    for y, r, colour in ((-1.3, .75, PIPE), (1.2, .5, PIPE_RED)):
        path = [(-9.6, 0), (-9.6, 1.2), (-8.8, 2), (8.8, 2), (9.6, 1.2), (9.6, 0)]
        ring = []
        for i, (x, z) in enumerate(path):
            before, after = path[max(i-1, 0)], path[min(i+1, len(path)-1)]
            run, rise = after[0]-before[0], after[1]-before[1]
            size = math.hypot(run, rise)
            ring += [(x-rise/size*r*math.sin(a), y+r*math.cos(a), z+run/size*r*math.sin(a)) for a in (math.tau*k/6 for k in range(6))]
        add('pipe', PAINT, colour, ring, [(i*6+k, i*6+(k+1) % 6, i*6+(k+1) % 6+6, i*6+k+6) for i in range(len(path)-1) for k in range(6)])
    for x in (-6, 0, 6):
        cuboid('pipe sleeper', x-.5, x+.5, -2.6, 2.3, 0, 1.4, CAST, KERB, omit='b')
    cuboid('pipe valve', 2.2, 3.8, -2.2, -.4, 1.1, 3.1, PAINT, PIPE, omit='b')
    round_prism('pipe valve wheel', 3, -1.3, 3.5, 3.8, 1, PAINT, PIPE_RED, 8, detail=True)


def fans(rng):
    """Three mushroom fans on one kerb."""
    cuboid('fan kerb', -7.4, 7.4, -2.3, 2.3, 0, .9, CAST, KERB, omit='b')
    for x in (-4.8, 0, 4.8):
        round_prism('fan neck', x, 0, .9, 2.2, 1.2, PAINT, (.16, .17, .17), 6)
        low, high = ([(x+r*math.cos(math.tau*k/8), r*math.sin(math.tau*k/8), z) for k in range(8)] for r, z in ((1.95, 2.1), (1.1, 3.3)))
        add('fan hood', MATTE, ZINC, low+high, [(k, (k+1) % 8, 8+(k+1) % 8, 8+k) for k in range(8)]+[tuple(range(8, 16))])


def solar(rng):
    """Two rows of solar panels on their stands."""
    for y in (-4, 4):
        cuboid('solar stand', -8, 8, y-2.6, y+2.4, 0, .6, STEEL, ZINC_DARK, omit='bt')
        low, high = .7, 3.3
        v = [(x, py, z) for x in (-8, 8) for py, z in ((y-2.8, low), (y+2.2, high), (y+2.6, .5))]
        add('solar back', STEEL, ZINC_DARK, v, [(4, 5, 2, 1), (0, 1, 2), (5, 4, 3)])
        for x0 in (-7.8, -2.55, 2.7):
            cells = [(x0, y-2.7, low+.12), (x0+5.1, y-2.7, low+.12), (x0+5.1, y+2.1, high+.06), (x0, y+2.1, high+.06)]
            add('solar cells', SOLAR, (1, 1, 1), cells, [(0, 1, 2, 3)])
        add('solar frame', STEEL, ZINC, [(-8, y-2.8, low), (8, y-2.8, low), (8, y+2.2, high), (-8, y+2.2, high)], [(0, 1, 2, 3)])
