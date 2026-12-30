"""What lies and stands on a roof that is planned as a whole (the game's RoofPlan): fields of plates with a row of one
thing along each side, and the fixtures of which standard_buildings makes these rows, its strips, its courts and what
stands at a field's ends and in a hex's corners.

A quarter of a hex's roof (`Quarter`) runs from the hex's middle to its north edge on one side of its middle line, x
always counted outward from it. Every piece stays on its own hex: a hex that falls takes its own and no other's. Rows
repeat every 36 units, so they go on from hex to hex; joints lie where no hexside does. What a unit may stand on stays below
2 units (0.7 m); anything taller stands at a hexside or in a corner.
"""
import math

import civic_habitat as h
import roof_fittings as roof
from civic_habitat import LOUVRE, PAINT, SLATS, STEEL, add
from theme_kits import LAWN, LAWN_TINT

NIGHT = (.07, .075, .08)  # The bottom of a roof's channels.
BED, LAID = .12, .26  # A field's dark bed over the deck, and its plates over that.
ROW = 20.4  # Where a field ends beside the next row of hexes: the bare deck of a street parts it from that row's own.
PAD = 10.6  # Half a field's middle, on which units stand.
GROOVE = (.24, .25, .25)  # Between two plates.
PANEL = (.045, .125, .24)


class Quarter:
    """side: 1 for its hex's right, -1 for its mirror image. end: how it ends (RoofPlan). edge: how far in from the wall
    line it stops. gap: how far before a line that parts the roof. wide: whether the roof goes on beside it."""

    def __init__(self, side=1, end='on', edge=0.0, gap=0.0, wide=False):
        self.side, self.end, self.edge, self.gap, self.wide = side, end, edge, gap, wide

    def top(self, x):
        clear = 20.78-self.edge
        return {'on': 36.0, 'cut': 36-self.gap, 'edge': 34.25-self.edge, 'notch': (clear+x/2)/.866, 'slant': (clear-x/2)/.866}[self.end]

    def fits(self, x0, x1, y):
        return y <= min(self.top(x0), self.top(x1))-1.2

    def face(self, name, key, colour, *corners, weights=None, **flags):
        """Three or more corners, counter-clockwise from where they face on the right."""
        verts = [(self.side*x, y, z) for x, y, z in corners]
        add(name, key, colour, verts[::self.side], [tuple(range(len(verts)))], weights and weights[::self.side], **flags)

    def flat(self, name, key, colour, x0, x1, y0, y1, z, **flags):
        self.face(name, key, colour, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), **flags)

    def block(self, name, key, colour, x0, x1, y0, y1, z0, z1, omit='b', **flags):
        a, b = sorted((self.side*x0, self.side*x1))
        h.cuboid(name, a, b, y0, y1, z0, z1, key, colour, omit=omit if self.side > 0 else omit.translate(str.maketrans('lr', 'rl')), **flags)

    def beam(self, name, key, colour, x0, y0, x1, y1, wide, z0, z1):
        """A kerb from one point to another, x0 < x1, `wide` toward the hex's middle."""
        self.face(name, key, colour, (x0, y0-wide, z1), (x1, y1-wide, z1), (x1, y1, z1), (x0, y0, z1))
        self.face(name, key, colour, (x0, y0-wide, z0), (x1, y1-wide, z0), (x1, y1-wide, z1), (x0, y0-wide, z1))
        self.face(name, key, colour, (x1, y1, z0), (x0, y0, z0), (x0, y0, z1), (x1, y1, z1))

    def run(self, name, key, colour, x0, x1, z0, z1, stop=0.0, omit=''):
        """A kerb or the like along the roof, to `stop` before its end. What goes on into the next hex has an end there
        too, a hair lower than its top: seen where that hex has fallen."""
        whole, last = self.end == 'on', min(36.0, self.top(x0), self.top(x1))-(0 if self.end == 'on' else stop)
        self.block(name, key, colour, x0, x1, 0, last, z0, z1, omit='bf'+('k' if whole else '')+omit)
        if whole:
            self.cap(name, key, colour, x0, x1, z0, z1)
        return last

    def cap(self, name, key, colour, x0, x1, z0, z1):
        self.face(name, key, colour, (x1, 36, z0), (x0, 36, z0), (x0, 36, z1-.06), (x1, 36, z1-.06))

    # -- Fixtures ---------------------------------------------------------------------------------------

    def ring(self, name, key, colour, x0, x1, y0, y1, z0, z1, wide=.8):
        """A kerb round a rectangle."""
        out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        inner = [(x0+wide, y0+wide), (x1-wide, y0+wide), (x1-wide, y1-wide), (x0+wide, y1-wide)]
        for i in range(4):
            (a, b), (c, d), (e, f), (g, i1) = out[i], out[(i+1) % 4], inner[(i+1) % 4], inner[i]
            self.face(name, key, colour, (a, b, z0), (c, d, z0), (c, d, z1), (a, b, z1))
            self.face(name, key, colour, (a, b, z1), (c, d, z1), (e, f, z1), (g, i1, z1))
            self.face(name, key, colour, (e, f, z0), (g, i1, z0), (g, i1, z1), (e, f, z1))

    def light(self, x0, x1, y0, y1, z, frame, glass, bars=1, high=.95, light='dim'):
        """A roof light: glass sunk in a kerb, its inner edge dark, a bar or more across it. frame: a material and its tint."""
        self.ring('light kerb', *frame, x0, x1, y0, y1, z, z+high)
        self.flat('light frame', PAINT, NIGHT, x0+.8, x1-.8, y0+.8, y1-.8, z+.25)
        for i in range(bars+1):
            a, b = y0+1.2+(y1-y0-2.4)*i/(bars+1), y0+1.2+(y1-y0-2.4)*(i+1)/(bars+1)
            self.flat('light glass', roof.GLASS, glass[i % len(glass)], x0+1.2, x1-1.2, a+.15*(i > 0), b-.15*(i < bars), z+.4, light=light)
            if i:
                self.block('light bar', *frame, x0+.8, x1-.8, a-.25, a+.25, z+.3, z+high-.2, omit='blr', detail=True)

    def solar(self, x0, x1, y0, y1, z, high=1.1):
        """A table of dark blue solar panels, tilted to the south."""
        def on(name, colour, a, b, c, d, lift=0.0, **flags):  # From a to b along it, from c to d up its slope.
            low, up = (z+.35+(high-.35)*(v-y0)/(y1-y0)+lift for v in (c, d))
            self.face(name, PAINT, colour, (a, c, low), (b, c, low), (b, d, up), (a, d, up), **flags)
        on('solar panel', PANEL, x0, x1, y0, y1)
        count = max(2, round((x1-x0)/2.6))
        for i in range(count+1):
            x = x0+(x1-x0-.16)*i/count
            on('solar bar', roof.ZINC, x, x+.16, y0, y1, .05, detail=True)
        for y in (y0, (y0+y1)/2-.08, y1-.16):
            on('solar bar', roof.ZINC, x0, x1, y, y+.16, .05, detail=True)
        self.face('solar back', STEEL, roof.ZINC_DARK, (x1, y1, z), (x0, y1, z), (x0, y1, z+high), (x1, y1, z+high))
        self.face('solar back', STEEL, roof.ZINC_DARK, (x0, y0, z), (x1, y0, z), (x1, y0, z+.35), (x0, y0, z+.35))
        for x, turn in ((x0, 1), (x1, -1)):
            self.face('solar back', STEEL, roof.ZINC_DARK, *[(x, y1, z), (x, y0, z), (x, y0, z+.35), (x, y1, z+high)][::turn])

    def grille(self, x0, x1, y0, y1, z, frame, blades=(.62, .64, .64), high=.8):
        """An intake: slats in a kerb."""
        self.ring('grille kerb', *frame, x0, x1, y0, y1, z, z+high)
        self.flat('grille', SLATS, blades, x0+.8, x1-.8, y0+.8, y1-.8, z+high-.3)

    def lid(self, x0, x1, y0, y1, z, frame, leaves, ribs=3, high=.9):
        """An armoured shutter: two ribbed leaves in a kerb, each its (material, tint)."""
        self.ring('hatch frame', *frame, x0, x1, y0, y1, z, z+high, 1.0)
        middle = (y0+y1)/2
        self.flat('hatch joint', PAINT, NIGHT, x0+1, x1-1, y0+1, y1-1, z+.2)
        for (a, b), leaf in zip(((y0+1.3, middle-.2), (middle+.2, y1-1.3)), leaves):
            self.block('hatch leaf', *leaf, x0+1.3, x1-1.3, a, b, z+.2, z+high-.3)
            for i in range(ribs):
                x = x0+1.3+(x1-x0-2.6)*(i+.5)/ribs
                self.block('hatch rib', *leaf, x-.4, x+.4, a+.5, b-.5, z+high-.3, z+high+.05, detail=True)

    def drum(self, x, y, r, z, collar, cap, high=1.0, sides=12):
        """A round lid on its collar, bolted down by a cross."""
        h.round_prism('drum collar', self.side*x, y, z, z+.6*high, r, *collar, sides)
        h.round_prism('drum lid', self.side*x, y, z+.6*high, z+high, .8*r, *cap, sides)
        for a, b in ((.8*r, .35), (.35, .8*r)):
            self.flat('drum bar', *collar, x-a, x+a, y-b, y+b, z+high+.06, detail=True)

    def vent(self, x, y, z, r=1.7, high=2.6):
        """A mushroom vent."""
        h.round_prism('vent neck', self.side*x, y, z, z+.6*high, .62*r, PAINT, (.16, .17, .17), 6)
        low, tip = ([(self.side*x+a*math.cos(math.tau*k/8), y+a*math.sin(math.tau*k/8), z+b) for k in range(8)] for a, b in ((r, .55*high), (.55*r, high)))
        add('vent hood', roof.MATTE, roof.ZINC, low+tip, [(k, (k+1) % 8, 8+(k+1) % 8, 8+k) for k in range(8)]+[tuple(range(8, 16))])

    def hood(self, x0, x1, y0, y1, z, shell, high=1.8):
        """A sloped vent: a wedge of plate toward the middle, its louvre outward."""
        self.face('hood', *shell, (x0, y0, z), (x1-.6, y0, z+high), (x1-.6, y1, z+high), (x0, y1, z))
        self.face('hood', *shell, (x1-.6, y0, z+high), (x1, y0, z+high-.4), (x1, y1, z+high-.4), (x1-.6, y1, z+high))
        self.face('hood louvre', SLATS, LOUVRE, (x1, y0, z), (x1, y1, z), (x1, y1, z+high-.4), (x1, y0, z+high-.4))
        self.face('hood cheek', *shell, (x0, y0, z), (x1, y0, z), (x1, y0, z+high-.4), (x1-.6, y0, z+high))
        self.face('hood cheek', *shell, (x1, y1, z), (x0, y1, z), (x1-.6, y1, z+high), (x1, y1, z+high-.4))

    def pipe(self, x, y0, y1, z, r, colour, sides=6):
        """A main along the roof, z its middle."""
        ring = [(x+r*math.cos(math.tau*(k+.5)/sides), z+r*math.sin(math.tau*(k+.5)/sides)) for k in range(sides)]
        for (a, b), (c, d) in zip(ring, ring[1:]+ring[:1]):
            self.face('pipe', PAINT, colour, (a, y1, b), (a, y0, b), (c, y0, d), (c, y1, d))

    def duct(self, x0, x1, y0, y1, z, high, colour=roof.ZINC, flanges=9.0, omit='b'):
        """A sheet metal duct along the roof, a flange at every so many units."""
        if 'k' in omit:
            self.cap('duct', roof.MATTE, colour, x0, x1, z, z+high)
        self.block('duct', roof.MATTE, colour, x0, x1, y0, y1, z, z+high, omit=omit)
        for i in range(math.ceil(y0/flanges), math.floor(y1/flanges)+1):
            if y0+.5 < i*flanges < y1-.5:
                self.block('duct flange', roof.MATTE, tuple(.72*v for v in colour), x0-.2, x1+.2, i*flanges-.2, i*flanges+.2, z, z+high+.2, detail=True)

    def bed(self, rng, x0, x1, y0, y1, z, kerb, high=.8, shrubs=.5, tall=1.4):
        """A planted bed: turf in a kerb, shrubs on it."""
        self.ring('bed kerb', *kerb, x0, x1, y0, y1, z, z+high, .7)
        self.flat('bed turf', LAWN, LAWN_TINT, x0+.7, x1-.7, y0+.7, y1-.7, z+high-.2)
        for i in range(round((x1-x0)*(y1-y0)/14)):
            if rng.random() < shrubs:
                h.foliage_clump(self.side*rng.uniform(x0+1.8, x1-1.8), rng.uniform(y0+1.8, y1-1.8), z+high-.3, rng.uniform(1.8, 3.2), rng.uniform(.6, 1)*tall, rng)

    def hedge(self, rng, x0, x1, y0, y1, trough, z=0.0, high=1.9):
        """A clipped hedge in a trough, bushes standing out of its top."""
        self.block('planter trough', *trough, x0, x1, y0, y1, z, z+.9)
        self.block('hedge', h.BUSH, h.BUSH_COLOURS[1], x0+.35, x1-.35, y0+.35, y1-.35, z+.9, z+high)
        count = round((y1-y0)/2.6)
        for i in range(count):
            if rng.random() < .6:
                h.foliage_clump(self.side*(x0+x1)/2, y0+(y1-y0)*(i+.5)/count, z+high-.3, rng.uniform(2.4, 3.4), rng.uniform(.5, 1.0), rng, depth=(x1-x0)/2-.2)

    def stain(self, rng, key, colour, x, y, r, z, dark=.66, drain=False):
        """Dirt on a plate, washed to a drain or dripped from what stands there: it dips under the plate where it ends."""
        rim = [(x+a*math.cos(math.tau*k/9), y+a*math.sin(math.tau*k/9), z-.05) for k, a in enumerate(r*rng.uniform(.7, 1) for _ in range(9))]
        for k in range(9):
            self.face('stain', key, colour, (x, y, z+.08), rim[k], rim[(k+1) % 9], weights=[dark, 1, 1])
        if drain:
            h.disc('drain', self.side*x, y, z+.16, 1.0, 'z', PAINT, (.10, .10, .10), 8)

    def small(self, rng, x, y, z, frame):
        """What fills a gap: a hatch, a drain or two pipes."""
        kind = rng.randrange(3)
        if kind == 0:
            self.block('hatch', *frame, x-1.4, x+1.4, y-1.4, y+1.4, z, z+.7)
            self.flat('hatch lid', roof.MATTE, roof.ZINC_DARK, x-1.0, x+1.0, y-1.0, y+1.0, z+.78)
        elif kind == 1:
            h.disc('drain', self.side*x, y, z+.1, 1.1, 'z', PAINT, (.10, .10, .10), 8)
        else:
            for dx, high in ((-.9, 1.8), (.9, 1.3)):
                roof_pipe = self.side*(x+dx)
                h.round_prism('vent pipe', roof_pipe, y, z, z+high, .5, PAINT, roof.LEAD, 6)

    # -- Fields -----------------------------------------------------------------------------------------

    def cuts(self, x0, x1):
        """The lines that part a row of plates: one in the middle of a hex's half, unless its end is close."""
        return [0.0, 18.0] if min(self.top(x0), self.top(x1)) > 24 else [0.0]

    def plates(self, rng, key, tone, x0, x1, z, stop=0.0, gap=.22, dirt=.84):
        """A row of plates over the dark bed, washed darker along their joints. stop: how far before the field's end. Where a
        kerb stands they go on under it: no hair of the bed shows beside it."""
        cuts = self.cuts(x0, x1)
        for i, y0 in enumerate(cuts):
            last, low = i == len(cuts)-1, y0 > 0
            shut = not last or self.end != 'on'
            a, b = (self.top(x0)-stop*shut, self.top(x1)-stop*shut) if last else (cuts[i+1], cuts[i+1])
            p, q = x0+gap, x1-gap
            y0, a, b = y0+gap*low, a-gap*shut, b-gap*shut
            if min(a, b) < y0+1:
                continue
            d = min(2.4, (q-p)/3)
            y2, c, e = y0+d*low, max(y0+d*low+.2, a-d*shut), max(y0+d*low+.2, b-d*shut)
            shade = rng.uniform(.93, 1.04)
            outer, inner = [(p, y0), (q, y0), (q, b), (p, a)], [(p+d, y2), (q-d, y2), (q-d, e), (p+d, c)]
            self.face('plate', key, tone, *((x, y, z) for x, y in inner), weights=[shade]*4)
            for k in range(4):
                if (k == 0 and not low) or (k == 2 and not shut):
                    continue
                n, edge = (k+1) % 4, .8*dirt if k == 2 and last else dirt  # Water stands at a field's end.
                self.face('plate', key, tone, *((x, y, z) for x, y in (outer[k], outer[n], inner[n], inner[k])),
                          weights=[*(edge*shade*rng.uniform(.95, 1.05) for _ in range(2)), shade, shade])

    def field(self, rng, s):
        """A quarter of a field: its middle, and where the roof goes on beside it a second row of plates with what its style
        lays along it. s: a Style."""
        x1 = ROW if self.wide else s.wall
        z, end = s.z, x1-1.0
        pad = min(PAD, end)
        self.face('field bed', PAINT, GROOVE, (0, 0, BED), (x1, 0, BED), (x1, self.top(x1), BED), (0, self.top(0), BED))
        self.plates(rng, *s.pad, 0, pad, z, .7)
        if self.end in ('cut', 'edge') and self.side > 0:
            self.stain(rng, *s.pad, pad-4.5, self.top(pad)-6, 5.5, z, drain=True)
        if self.wide:
            self.plates(rng, *s.band, pad, end+.3, z, .7)
            s.row(self, rng, pad+.6, end-.4, z)
        self.run('field kerb', *s.kerb, end, x1, 0, z+.4, .98)
        if self.end == 'on':
            self.cap('field side', *s.pad, 0, end, 0, z)
        else:
            self.beam('field kerb', *s.kerb, 0, self.top(0), x1, self.top(x1), 1.0, 0, z+.4)


class Style:
    """How a field looks. pad, band: the plates' (material, tint) of its middle and of the row beside it; row(q, rng, x0,
    x1, z): what stands along that; kerb: its edge's; wall: where a field ends short of a wall; z: how high its plates lie."""

    def __init__(self, pad, band, row, kerb, wall, z=LAID):
        self.pad, self.band, self.row, self.kerb, self.wall, self.z = pad, band, row, kerb, wall, z


SIDES = ('right', 1), ('left', -1)
HALVES = [(a, b) for a, b in ((a, b) for a in ('on', 'cut', 'edge', 'notch', 'slant') for b in ('on', 'cut', 'edge', 'notch', 'slant'))
          if a == b or {a, b} == {'notch', 'slant'}]  # How the two sides of a hex's half can end.


def fields(styles, edge, gap):
    """The pieces and the layouts of a kit's fields (RoofPlan), one of each a Style. edge: how far in from the wall line
    they end. gap: how far before a line that parts the roof, the room of what stands there."""
    pieces, layouts = {}, {}
    room = lambda end: ('wide', 'wall') if end != 'slant' else ('wall',)
    for n, style in enumerate(styles):
        for end in ('on', 'cut', 'edge', 'notch', 'slant'):
            for wide in room(end):
                for name, side in SIDES:
                    pieces[f'field-{n}-{end}-{wide}-{name}'] = (lambda rng, style=style, end=end, wide=wide, side=side:
                        Quarter(side, end, edge, gap, wide == 'wide').field(rng, style))
        for a, b in HALVES:
            for p in room(a):
                for q in room(b):
                    layouts[f'field-{n}-{a}-{p}-{b}-{q}'] = {f'field-{n}-{a}-{p}-right': [[0, 0, 0]], f'field-{n}-{b}-{q}-left': [[0, 0, 0]]}
    return pieces, layouts


def strips(builds, edge, gap):
    """A strip's pieces and layouts, one build(q, rng) a style: q a Quarter."""
    pieces, layouts = {}, {}
    for n, build in enumerate(builds):
        for end in ('on', 'cut', 'edge', 'notch', 'slant'):
            for name, side in SIDES:
                pieces[f'strip-{n}-{end}-{name}'] = lambda rng, build=build, end=end, side=side: build(Quarter(side, end, edge, gap), rng)
        for a, b in HALVES:  # Its two sides end together.
            p, q = (a, b) if a == b else ('slant', 'slant')
            layouts[f'strip-{n}-{a}-{b}'] = {f'strip-{n}-{p}-right': [[0, 0, 0]], f'strip-{n}-{q}-left': [[0, 0, 0]]}
    return pieces, layouts
