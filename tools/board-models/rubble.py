"""Builds scenery/rubble/*.glb: what a collapsed building leaves in its hex, by structure type (light: timber, sheet and
brick; medium: brick and concrete; heavy: concrete and steel; hardened: armoured blocks; wall: a fallen wall, north to
south as the game's walls run), and `-path`, what stays at the hex's corners when ways are cleared to its six sides.

Run: python tools/board-models/rubble.py [name ...]

A pile is a bed of crushed debris with pieces dropped on it, the largest first; each comes to rest on what lies there
already. Every level draws the same pieces, the farther ones without the small. Each pile fills the box the game fits to
its hex (BoardGroundCut#fitted). 83.125 units to the hex, 2.77 to the metre, z up.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS), str(TOOLS/'vehicle-assets')]
import face_overlaps  # noqa: E402
from glb_geometry import write_glb  # noqa: E402
from machine_shell import CONCRETE, DARK, REPEAT, RUST, Machine, belt, unit  # noqa: E402
from photo_shell import BOARD  # noqa: E402

COMMON, SCENERY = 'structures/common/', 'scenery/'
CRUSHED, MASONRY = SCENERY+'rubble-debris-concrete', SCENERY+'rubble-debris-masonry'
BRICK, RENDER, SHEET = COMMON+'hollow-brick', COMMON+'painted-render', COMMON+'corrugated'
TIMBER, PLANKS, STEEL, PANELS = SCENERY+'rubble-timber', COMMON+'bridge-planks', SCENERY+'rubble-steel', COMMON+'concrete-panels'
REPEAT.update({CRUSHED: 13.0, MASONRY: 13.0, BRICK: 7.5, RENDER: 14.0, TIMBER: 9.0, PLANKS: 9.0, STEEL: 9.0})
CELL, HALF = .5, 44.0
BOX = 38.9, 35.2  # How far a pile reaches from its hex's middle.


def tone(colour, rng, spread=.12):
    k = rng.uniform(1-spread, 1)
    return tuple(c*k for c in colour)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def ripple(rng, size, count=9):
    """An uneven surface about 0, within -1 to 1, its bumps about `size` across."""
    waves = [(a, math.tau/(size*rng.uniform(1.1, 2.6)), rng.uniform(0, math.tau)) for a in (rng.uniform(0, math.pi) for _ in range(count))]
    return lambda x, y: sum(np.sin((x*math.cos(a)+y*math.sin(a))*k+p) for a, k, p in waves)/count**.5/1.6


def hex_distance(x, y):
    """From the hex's centre toward the nearest of its sides, 36 units off; its corners lie on x."""
    return np.maximum(abs(y), .866*abs(x)+.5*abs(y))


class Pile:
    """The surface pieces come to rest on: the bed of crushed debris, then whatever has landed on it."""

    def __init__(self, rng, base, crests, ways=(), ridge=None):
        self.base, self.crests, self.ways, self.ridge, self.fall = base, crests, ways, ridge, 9 if ways else 15
        self.lumps, self.grit, self.edge, self.tint = (ripple(rng, size) for size in (9, 3.2, 11, 14))
        across = np.arange(-HALF, HALF+CELL/2, CELL)
        self.x, self.y = np.meshgrid(across, across)
        self.top = self.bed(self.x, self.y)

    def cover(self, x, y):
        """How much debris lies at a point, 1 in the pile's middle to 0 past its ragged edge and on a cleared way."""
        ragged = 1+.16*self.edge(x, y)
        share = smooth((35*ragged-hex_distance(x, y))/self.fall)
        for k, half in enumerate(self.ways):
            c, s = math.cos((k+.5)*math.pi/3), math.sin((k+.5)*math.pi/3)
            share = share*np.where(x*c+y*s > 0, smooth((abs(y*c-x*s)-half*ragged)/5), 1)*smooth((np.hypot(x, y)-half)/5)
        if self.ridge:
            share = share*(.05+.95*smooth((self.ridge*ragged-abs(x))/13))
        return share

    def bed(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        cover = self.cover(x, y)
        rise = sum(h*np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2) for cx, cy, rx, ry, h in self.crests)
        return cover*(self.base+rise)*(1+.35*self.lumps(x, y))+.30*np.minimum(1, 3*cover)*self.grit(x, y)-.45*(1-cover)**2

    def rest(self, x, y, long, wide, thick, turn, wild):
        """Lays a piece down: its middle's height and its tilts, off the lie of what is under it by up to `wild` degrees."""
        c, s = math.cos(turn), math.sin(turn)
        u, v = (self.x-x)*c+(self.y-y)*s, (self.y-y)*c-(self.x-x)*s
        under = (abs(u) <= max(long/2, CELL)) & (abs(v) <= max(wide/2, CELL))
        u, v, z = u[under], v[under], self.top[under]
        lie = np.linalg.lstsq(np.stack([u, v, np.ones_like(u)], 1), z, rcond=None)[0] if len(z) > 8 else (0, 0, z.mean())
        along, across = (max(-1.1, min(1.1, lie[i]*.85+math.tan(math.radians(wild[i])))) for i in (0, 1))
        height = lie[2]+.25*z.std()
        self.top[under] = np.maximum(z, height+along*u+across*v+thick)
        return height, math.degrees(math.atan(across)), -math.degrees(math.atan(along))


class Rubble(Machine):
    """One level of a pile; what lies deep between the pieces is shaded."""

    def __init__(self, lod, pile):
        super().__init__(lod)
        self.pile, self.corners = pile, []  # What has been drawn of the piece at hand.

    def emit(self, material, colour, points, normals, rings, uvs=None, facing=None):
        points = np.asarray(points, float)
        world = points @ self.frame[:3, :3].T+self.frame[:3, 3]
        self.corners.append(world)
        depth = np.clip((world[:, 2]-self.pile.bed(world[:, 0], world[:, 1]))/1.2, 0, 1)
        super().emit(material, np.broadcast_to(colour, points.shape)*(.68+.32*depth)[:, None], points, normals, rings, uvs, facing)

    def flat(self, material, colour, corners, facing=None):
        n = unit(sum(np.cross(np.subtract(corners[i-1], corners[0]), np.subtract(corners[i], corners[0])) for i in range(len(corners))))
        self.emit(material, colour, corners, [n]*len(corners), [range(len(corners))], None, facing)

    def crush(self, light, dark, seed):
        """The bed: crushed debris in broken facets, paler where it stands clear and dark in the pits between the pieces."""
        rng, step = np.random.default_rng(seed), self.pick(2.5, 4.2, 7.5)
        rows, n = int(HALF/(step*.866))+1, int(HALF/step)+1
        points = np.array([((i+(j % 2)/2)*step, j*step*.866) for j in range(-rows, rows+1) for i in range(-n, n+1)])
        points += rng.uniform(-.3, .3, points.shape)*step
        pile = self.pile
        cover = pile.cover(points[:, 0], points[:, 1])
        # Toward its edge the bed breaks up into islands: no line runs round the pile.
        z = pile.bed(points[:, 0], points[:, 1])+rng.uniform(-.42, .42, len(points))*np.minimum(1, 4*cover)-rng.uniform(0, .9, len(points))*(cover < .3)
        corners = np.column_stack([points, z])
        wide = 2*n+1
        faces = []
        for j in range(2*rows):
            for i in range(2*n):
                a, b, c, d = j*wide+i, j*wide+i+1, (j+1)*wide+i, (j+1)*wide+i+1
                faces += [(a, b, c), (b, d, c)] if j % 2 == rows % 2 else [(a, b, d), (a, d, c)]
        faces = np.array([f for f in faces if z[list(f)].max() > 0 and cover[list(f)].max() > .02])
        a, b, c = (corners[faces[:, k]] for k in range(3))
        flat = np.cross(b-a, c-a)
        round_ = np.zeros_like(corners)
        for k in range(3):
            np.add.at(round_, faces[:, k], flat)
        flat, round_ = (v/np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None] for v in (flat, round_))
        normals = np.repeat(flat, 3, 0)*.6+round_[faces.ravel()]*.4
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        # Pits: how far the pieces round a point stand above it.
        cells, k = np.pad(pile.top, 4, mode='edge'), 9
        total = np.pad(np.cumsum(np.cumsum(cells, 0), 1), ((1, 0), (1, 0)))
        about = (total[k:, k:]-total[:-k, k:]-total[k:, :-k]+total[:-k, :-k])/k**2
        at = np.clip(np.round((corners[:, :2]+HALF)/CELL).astype(int), 0, about.shape[0]-1)
        shade = 1-.42*np.clip((about[at[:, 1], at[:, 0]]-z)/2.4, 0, 1)
        mix = smooth(.5+.8*pile.tint(points[:, 0], points[:, 1]))[:, None]
        colour = (np.array(light)*(1-mix)+np.array(dark)*mix)*(shade*rng.uniform(.86, 1, len(z)))[:, None]
        thin = smooth(1-cover/.45)[:, None]  # Fine dust round it all.
        colour = colour*(1-.75*thin)+np.array((1, .98, .94))*.75*thin
        self.count += 1
        Machine.emit(self, CRUSHED, colour[faces.ravel()], corners[faces.ravel()], normals, np.arange(faces.size).reshape(-1, 3), facing=(0, 0, 1))

    def settle(self, near, high):
        """Stretches the near level to the box (`fit`), the others across just as much, and draws in what then reaches past
        the near one's outline, by which the game keeps a pile on its hex. `near` holds that stretch and outline."""
        meshes = {key: np.array(vertices).reshape(-1, 12) for key, (vertices, _) in self.parts.items()}
        points = np.concatenate([v[:, :3] for v in meshes.values()])
        if not near:
            least, most = points.min(0), points.max(0)
            self.fit((-BOX[0], -BOX[1], -.35), (*BOX, high))
            now = np.concatenate([np.array(v).reshape(-1, 12)[:, :2] for v, _ in self.parts.values()])
            near += [least[:2], 2*np.array(BOX)/(most-least)[:2], np.array(belt([(*p, 0) for p in now], 1))]
            return
        least, scale, hull = near
        edge = np.roll(hull, -1, 0)-hull
        out = np.stack([edge[:, 1], -edge[:, 0]], 1)
        for key, v in meshes.items():
            v[:, :2] = (v[:, :2]-least)*scale-BOX
            v[:, :2] /= np.maximum(1, (v[:, :2] @ out.T/(hull*out).sum(1)).max(1))[:, None]
            v[:, 2] = np.where(v[:, 2] < -.2, -.35, v[:, 2]*high/points[:, 2].max())
            self.parts[key] = v.ravel().tolist(), self.parts[key][1]


# -- Pieces, each in its own frame: its long side along x, resting on z 0 ------------------------------------------

def outline(rng, long, wide, cast, step):
    """A broken panel's outline: a list per side of its corner and the points of its break; a side in `cast` is whole.
    With `step`, the break follows a brick wall's courses."""
    corners = [(-long/2, -wide/2), (long/2, -wide/2), (long/2, wide/2), (-long/2, wide/2)]
    whole = [side in cast for side in range(4)]
    for i, (x, y) in enumerate(corners):  # A corner between two breaks is gone.
        if not whole[i] and not whole[i-1]:
            corners[i] = (x*rng.uniform(.72, 1), y*rng.uniform(.62, 1))
    sides = []
    for i, a in enumerate(corners):
        b, points = corners[(i+1) % 4], [a]
        length = math.dist(a, b)
        way = ((b[0]-a[0])/length, (b[1]-a[1])/length)
        count = max(1, min(4, round(length/2.6)))
        stops = sorted((k+rng.uniform(.25, .75))/count for k in range(count))
        insets = [rng.uniform(-.03, .20)*min(long, wide, 7) for _ in range(count+1)]
        for k, t in enumerate(stops if not whole[i] else ()):
            for inset in (insets[k], insets[k+1]) if step else (insets[k],):
                points.append((a[0]+way[0]*length*t-way[1]*inset, a[1]+way[1]*length*t+way[0]*inset))
        sides.append(points)
    return sides


def slab(m, rng, long, wide, thick, face, colour, edge=CRUSHED, cast=(), bars=0, step=False, bar=.075, gap=1.6, edge_colour=(.80, .78, .75)):
    """A piece of a floor, wall, column or block: cast faces, a rough break, `bars` rows of reinforcement out of it."""
    sides = outline(rng, long, wide, cast, step)
    lean = [[rng.uniform(-.16, .30) for _ in side] for side in sides]
    steel = [[(rng.uniform(.5, 2.3), rng.gauss(0, .5), rng.gauss(0, .5), rng.uniform(-.25, .25)) for _ in range(12)] for _ in sides]
    droop = [rng.uniform(-.7, .7) for _ in sides]
    if m.lod:
        sides = [side[:1] if m.lod > 1 or len(side) < 2 else [side[0], side[1+len(side)//2]] if len(side) > 2 else side for side in sides]
    flat, breaks = [p for side in sides for p in side], []
    for i, side in enumerate(sides):
        breaks += [i not in cast]*len(side)
    n, spread = len(flat), [v for i, side in enumerate(sides) for v in lean[i][:len(side)]]
    middle = np.mean(flat, 0)

    def ring(z, out=0.0):
        return [(*(np.array(p)+unit(np.subtract(p, middle))*(out*spread[k]*thick)), z) for k, p in enumerate(flat)]
    low, high = ring(0, 1.6), ring(thick)
    rim = [(*(np.array(p[:2])-unit(np.subtract(p[:2], middle))*.13), thick) for p in high] if m.lod == 0 and thick > .4 and long > 3 else high
    waist = ring(thick*.55, -1.4)
    m.count += 1
    m.flat(face, colour, rim)
    for k in range(n):
        j = (k+1) % n
        rows = [low, waist, high] if breaks[k] and m.lod == 0 and thick > .5 else [low, high]
        for a, b in zip(rows, rows[1:]):
            m.flat(edge if breaks[k] else face, edge_colour if breaks[k] else colour, [a[k], a[j], b[j], b[k]])
        if rim is not high:
            shine = tuple(min(1, 1.12*c) for c in (edge_colour if breaks[k] else colour))
            m.flat(edge if breaks[k] else face, shine, [(*high[k][:2], thick-.12), (*high[j][:2], thick-.12), rim[j], rim[k]])
    if not bars or m.lod > 1:
        return
    corners = [side[0] for side in sides]
    for i, a in enumerate(corners):
        b = corners[(i+1) % 4]
        length = math.dist(a, b)
        if i in cast or length < 1:
            continue
        way = np.array(((b[0]-a[0])/length, (b[1]-a[1])/length, 0))
        out, count = np.array((way[1], -way[0], 0)), min(8, max(2, round(length/gap)))
        for k in range(0, count, m.pick(1, 3)):
            reach, aside, rise, drift = steel[i][k]
            for row in range(bars):
                root = np.array((*a, thick*((row+.5)/bars*.7+.15)))+way*length*(k+.5+drift)/count-out*.5
                bend = droop[i]+rise*(1 if row else .6)
                path = [root, root+out*(.9+.35*reach), root+out*(.8+.95*reach)+way*aside+np.array((0, 0, bend*reach))]
                m.pipe(STEEL, (.55, .42, .36), path[::1 if m.lod == 0 else 2], m.pick(bar, bar*1.7), 3)


def chunk(m, rng, size, material, colour, cap=None):
    """A tumbled lump of broken masonry: a skewed block with a corner or two knocked off, seldom two sides alike."""
    long, wide, high = size*rng.uniform(.8, 1.15), size*rng.uniform(.45, .8), size*rng.uniform(.35, .65)
    turns = rng.gauss(0, 22), rng.gauss(0, 22)
    points = [(sx*long/2*rng.uniform(.6, 1.08), sy*wide/2*rng.uniform(.6, 1.08), h*high*rng.uniform(.72, 1.1)-.12*high)
              for h in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    chip, way = rng.randrange(4), rng.uniform(.3, .6)
    m.count += 1
    with m.at(rx=turns[0], ry=turns[1]):
        foot, head = [np.array(p) for p in points[:4]], [np.array(p) for p in points[4:]]
        if m.lod == 0 and size > 1.4:  # The corner that struck first.
            j, k = (chip+1) % 4, (chip-1) % 4
            for ring in (foot, head):
                ring[chip:chip+1] = [ring[chip]+(ring[k]-ring[chip])*way, ring[chip]+(ring[j]-ring[chip])*(1-way)]
        n = len(foot)
        m.flat(cap or material, colour, head)
        for k in range(n):
            j = (k+1) % n
            m.flat(material, colour, [foot[k], foot[j], head[j], head[k]])


def crumb(m, rng, size, material, colour):
    """Grit: a three-sided splinter."""
    start, long = rng.uniform(0, math.tau), rng.uniform(1, 1.7)
    foot = [(size*.5*long*math.cos(start+k*2.1), size*.5*math.sin(start+k*2.1), -.1) for k in range(3)]
    tip = (rng.uniform(-.15, .15)*size, rng.uniform(-.15, .15)*size, size*rng.uniform(.35, .6))
    m.count += 1
    for k in range(3):
        m.flat(material, colour, [foot[k], foot[(k+1) % 3], tip])


def stick(m, rng, long, wide, high, material, colour, y=0.0, z=0.0, snapped=True):
    """A length of timber with the grain along it, snapped at its ends."""
    m.count += 1
    ends = [rng.uniform(0, .5)*wide*2 if snapped else 0 for _ in range(4)]
    foot = [(-long/2+ends[0], y-wide/2), (long/2-ends[1], y-wide/2), (long/2-ends[2], y+wide/2), (-long/2+ends[3], y+wide/2)]
    size, shift = REPEAT[material], rng.uniform(0, 1)
    low, up = [(*p, z) for p in foot], [(*p, z+high) for p in foot]
    m.emit(material, colour, up, [(0, 0, 1)]*4, [range(4)], [(shift+p[1]/size, p[0]/size) for p in foot])
    dim = tuple(c*.86 for c in colour)
    for k in range(4):
        j = (k+1) % 4
        quad = [low[k], low[j], up[j], up[k]]
        normal = unit(np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[3], quad[0])))
        uvs = [(shift+.3+(p[2]-z)/size, p[0]/size) for p in quad]
        m.emit(material, dim, quad, [normal]*4, [range(4)], uvs)


def boards(m, rng, long, wide, thick, material, colour):
    """A piece of boarded floor, wall or roof: broken boards on two battens."""
    count = max(3, round(wide/.95))
    lengths = [long*rng.uniform(.5, 1) for _ in range(count)]
    seeds = [rng.random() for _ in range(count+2)]
    if m.lod > 1:
        stick(m, random.Random(1), long*.85, wide, thick, material, colour, snapped=False)
        return
    if m.lod == 0:
        for k, x in enumerate((-long*.28, long*.25)):
            y = wide*.5
            m.flat(TIMBER, tuple(c*.7 for c in colour), [(x-.2, -y, thick+.18), (x+.2, -y, thick+.18), (x+.2, y, thick+.18), (x-.2, y, thick+.18)])
    for k, length in enumerate(lengths):
        own = random.Random(seeds[k])
        with m.at(x=(long-length)/2*own.choice((-1, 1, 0)), rz=own.uniform(-2, 2)):
            stick(m, own, length, wide/count*.93, thick, material, tone(colour, own, .3), y=(k+.5)*wide/count-wide/2)


def sheet(m, rng, long, wide, material, colour):
    """A sheet of corrugated roofing, buckled."""
    nx, ny = m.pick(6, 3, 1), m.pick(2, 1)
    curl, fold, twist = rng.uniform(-.05, .08), rng.uniform(.2, .75), rng.uniform(-.10, .10)
    dents = [rng.uniform(-.25, .25) for _ in range(40)]
    points = []
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = (i/nx-.5)*long, (j/ny-.5)*wide
            points.append((x, y, .35+curl*x*x*.5+fold*max(0, x-long*.12)+twist*x*y*.5+(dents[i*3+j] if nx > 3 else 0)))
    points = np.array(points)
    rings = [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
    normals = np.zeros_like(points)
    for ring in rings:
        n = np.cross(points[ring[1]]-points[ring[0]], points[ring[3]]-points[ring[0]])
        for at in ring:
            normals[at] += n
    normals = np.array([unit(n) for n in normals])
    uvs = [(p[1]/18, p[0]/18) for p in points]
    m.count += 1
    m.emit(material, colour, points, normals, rings, uvs)
    if m.lod < 2:
        m.emit(material, tuple(c*.6 for c in colour), points-normals*.05, -normals, [r[::-1] for r in rings], uvs)


def girder(m, rng, long, deep, colour, bend):
    """A rolled steel beam, bent where it tore."""
    wide, web = deep*.62, deep*.12
    turn = rng.uniform(-bend, bend)
    if m.lod > 1:
        m.box(STEEL, colour, -long/2, long/2, -wide/2, wide/2, 0, deep, 0, 'b')
        return
    for start, end, angle in ((-long/2, long*.12, 0), (0, long*.42, turn)):
        with m.at(x=long*.12 if angle else 0, rz=angle, ry=-abs(angle)*.4):
            for z0, z1, half in ((0, web, wide/2), (web, deep-web, web/2), (deep-web, deep, wide/2)):
                m.box(STEEL, colour, start, end, -half, half, z0, z1, 0, 'b' if half < wide/2 else '')


def plate(m, rng, long, wide, thick, colour):
    """An armour plate with its bolts, one corner bent up."""
    lift = rng.uniform(.3, 1.4)
    x, y = long/2, wide/2
    low = [(-x, -y), (x*.8, -y), (x, -y*.4), (x, y), (-x*.7, y), (-x, y*.3)]
    m.prism(DARK, colour, low, 0, thick, 'z', .10, 'a')
    if m.lod == 0:
        for k in range(4):  # Its bolts, and the seam between two of its courses.
            for s in (-1, 1):
                m.box(DARK, colour, (k-1.5)*long*.2-.14, (k-1.5)*long*.2+.14, s*y*.8-.14, s*y*.8+.14, thick, thick+.12, 0, 'b')
        m.box(DARK, tuple(.6*c for c in colour), -x*.92, x*.9, -.07, .07, thick, thick+.03, 0, 'b')
    with m.at(x, y*.3, thick*.4, ry=-25*lift):
        m.box(DARK, colour, -.3, 1.6, -y*.6, y*.6, 0, thick*.8, .05)


# -- Piles -----------------------------------------------------------------------------------------------------------

GREY, PALE, GUNMETAL = (.88, .87, .84), (.97, .955, .92), (.30, .33, .35)
WOOD, WEATHERED, TAR = (.92, .86, .78), (.86, .84, .80), (.38, .36, .35)
RED, OCHRE = (.80, .84, .84), (.90, .92, .88)
PLASTER = ((.95, .93, .86), (.72, .78, .74), (.80, .72, .62))


def draw_panel(face, colours, thick, bars=0, sides=(), **more):
    """A slab kind: a broken panel in one of `colours`, cast on `sides` (or, by its own dice, one long side)."""
    def draw(m, rng, size, wide):
        cast = sides or rng.choice(((0, 2), (3,), (0, 3), (1, 2)))
        slab(m, rng, size, wide, thick*min(1.15, .55+size/18), face, tone(rng.choice(colours), rng), cast=cast, bars=bars, **more)
    return draw


def draw_column(m, rng, size, wide):
    slab(m, rng, size, wide, wide, CONCRETE, tone(GREY, rng), cast=(0, 2), bars=2, bar=.09, gap=.8)


def draw_brickwork(m, rng, size, wide):
    slab(m, rng, size, wide, 1.0, BRICK, tone(rng.choice((RED, OCHRE)), rng), edge=BRICK, edge_colour=(.56, .54, .52),
         cast=rng.choice(((), (), (1,))), step=True)


def draw_brick(m, rng, size, wide):
    colour = tone(rng.choice(((.78, .50, .41), (.66, .40, .33), (.88, .66, .54))), rng, .2)
    m.box(RENDER, colour, -size/2, size/2, -wide/2, wide/2, -.1, wide*.8, 0, 'b')


def draw_lump(material, colours, cap=None):
    def draw(m, rng, size, wide):
        chunk(m, rng, size, material, tone(rng.choice(colours), rng, .25), cap if rng.random() < .45 else None)
    return draw


def draw_grit(material, colours):
    return lambda m, rng, size, wide: crumb(m, rng, size, material, tone(rng.choice(colours), rng, .3))


def draw_beam(m, rng, size, wide):
    stick(m, rng, size, wide, wide*rng.uniform(.6, 1), rng.choice((TIMBER, PLANKS)), tone(rng.choice((WOOD, WEATHERED, (.62, .50, .40))), rng, .3))


def draw_boards(m, rng, size, wide):
    boards(m, rng, size, wide, .28, rng.choice((TIMBER, PLANKS)), rng.choice((WOOD, WEATHERED, (.70, .58, .48))))


def draw_sheet(m, rng, size, wide):
    sheet(m, rng, size, wide, SHEET, tone(rng.choice(((.62, .60, .57), (.55, .40, .32), (.50, .55, .56))), rng, .2))


def draw_felt(m, rng, size, wide):
    slab(m, rng, size, wide, .35, COMMON+'roofing-felt', (.62, .60, .58), edge=TIMBER, edge_colour=(.7, .6, .5), cast=(3,))


def draw_girder(m, rng, size, wide):
    girder(m, rng, size, wide, tone((.78, .66, .60), rng, .25), 28)


def draw_duct(m, rng, size, wide):
    m.rod(DARK, (.52, .53, .52), (-size/2, 0, wide/2), (size/2, 0, wide/2), wide/2, m.pick(8, 5, 4), 'ab')


def draw_bar(m, rng, size, wide):
    points = [(-size/2, 0, 0), (-size*.1, rng.uniform(-.2, .2)*size, rng.uniform(.2, .5)*size), (size*.3, rng.uniform(-.3, .3)*size, rng.uniform(.1, .6)*size)]
    m.pipe(STEEL, (.55, .42, .36), points[::1 if m.lod == 0 else 2], m.pick(.09, .14), 3)


def draw_block(m, rng, size, wide):
    """A block of an armoured wall: metre-thick concrete, half of them still under their steel facing."""
    thick = 2.3+size*.16
    slab(m, rng, size, wide, thick, CONCRETE, tone((.70, .70, .69), rng), cast=rng.choice(((0, 1), (0, 3), (2, 3))), bars=2, bar=.12, gap=2.9)
    if rng.random() < .6:
        with m.at(size*.03, -wide*.05, thick+.01, rz=rng.uniform(-2, 2)):
            plate(m, rng, size*.86, wide*.9, .42, tone(GUNMETAL, rng, .2))


def draw_plate(m, rng, size, wide):
    plate(m, rng, size, wide, .5, tone(GUNMETAL, rng, .25))


def draw_stump(m, rng, size, wide):
    """What still stands of a wall: a low, ragged length of it, along x."""
    thick = 2.0
    heights = [wide*k for k in (rng.uniform(.35, .7), rng.uniform(.7, 1), rng.uniform(.5, 1), rng.uniform(.3, .6))]
    x = [-size/2, -size*.2, size*.15, size/2]
    tint = tone(PALE, rng)
    for a, b, h0, h1 in zip(x, x[1:], heights, heights[1:]):
        m.hexa(PANELS, tint, [(a, -thick/2, -1), (b, -thick/2, -1), (b, thick/2, -1), (a, thick/2, -1),
                              (a, -thick/2, h0), (b, -thick/2, h1), (b, thick/2, h1*.86), (a, thick/2, h0*.86)], 0, 'bt')
        m.flat(CRUSHED, (.80, .78, .75), [(a, -thick/2, h0), (b, -thick/2, h1), (b, thick/2, h1*.86), (a, thick/2, h0*.86)])
        for k in range(3):
            y, lean, rise = rng.uniform(-.6, .6), rng.gauss(0, .5), rng.uniform(.7, 1.8)
            if m.lod == 0 or m.lod == 1 and k == 1:
                at, h = a+(b-a)*(k+.5)/3, h0+(h1-h0)*(k+.5)/3
                m.pipe(STEEL, (.55, .42, .36), [(at, y, h-.4), (at, y, h+rise*.5), (at+lean, y+lean*.6, h+rise)][::1 if m.lod == 0 else 2], m.pick(.08, .14), 3)


def draw_leaning(draw, angle):
    """A long piece thrust up out of the debris."""
    def lean(m, rng, size, wide):
        up = math.radians(angle)
        with m.at(x=size*.4*math.cos(up), z=size*.5*math.sin(up)-1.2, ry=-angle):
            draw(m, rng, size, wide)
    return lean


# kind: (draw, wide as a share of size, thickness on the pile, wildest tilt)
FLOOR = draw_panel(CONCRETE, (GREY, PALE, (.80, .78, .74)), 1.25, 1)
CONCRETES, DARKS = ((.92, .90, .87), (.80, .78, .75), (.70, .68, .66)), ((.72, .71, .70), (.60, .60, .60), (.80, .79, .77))
KINDS = {
    'floor': (FLOOR, (.5, .85), 1.0, 13), 'thin': (draw_panel(CONCRETE, (PALE, GREY), .7), (.5, .9), .5, 16),
    'panel': (draw_panel(PANELS, (PALE, GREY), 1.9, 1, gap=1.8), (.6, .8), 1.6, 9),
    'column': (draw_column, (.16, .24), 1.2, 14), 'brickwork': (draw_brickwork, (.5, .85), .9, 14), 'brick': (draw_brick, (.45, .55), .3, 30),
    'plaster': (draw_panel(RENDER, PLASTER, .7, edge=MASONRY), (.5, .85), .6, 16),
    'concrete': (draw_lump(CRUSHED, CONCRETES, CONCRETE), (1, 1), .5, 20), 'dark': (draw_lump(CRUSHED, DARKS, CONCRETE), (1, 1), .5, 20),
    'rubble': (draw_lump(MASONRY, ((.80, .60, .52), (.92, .88, .82), (.72, .52, .44)), RENDER), (1, 1), .5, 20),
    'grit': (draw_grit(CRUSHED, ((.92, .90, .87), (.72, .70, .68))), (1, 1), .2, 0),
    'red grit': (draw_grit(RENDER, ((.74, .50, .42), (.90, .86, .78), (.62, .44, .37))), (1, 1), .2, 0),
    'splinter': (draw_grit(TIMBER, ((.95, .80, .62), (.70, .60, .52))), (1, 1), .2, 0),
    'beam': (draw_beam, (.07, .11), .7, 14), 'boards': (draw_boards, (.45, .7), .4, 14), 'sheet': (draw_sheet, (.5, .7), .4, 12),
    'felt': (draw_felt, (.6, .9), .4, 14), 'girder': (draw_girder, (.13, .18), 1.0, 12), 'duct': (draw_duct, (.16, .24), .8, 10), 'bar': (draw_bar, (.1, .1), .1, 10),
    'block': (draw_block, (.55, .85), 3.4, 12), 'plate': (draw_plate, (.55, .8), .5, 18),
    'stump': (draw_stump, (1, 1), 2.0, None),  # Placed ones, which still stand up.
    'high beam': (draw_leaning(draw_beam, 36), (1, 1), .7, None), 'high lintel': (draw_leaning(draw_column, 38), (1, 1), 1.2, None),
    'high girder': (draw_leaning(draw_girder, 40), (1, 1), 1.2, None),
}
CONCRETE_DUST, DARK_DUST = ((1, .99, .97), (.80, .78, .76)), ((.80, .80, .80), (.62, .62, .63))
MASONRY_DUST, TIMBER_DUST = ((1, .95, .91), (.86, .72, .66)), ((.80, .76, .72), (.58, .53, .49))
# seed; dust: the bed's two tints; height of the pile above the ground; base and crests (x, y, half widths,
# height) of its bed; ridge: half the width of a fallen wall's line; ways: half the width of the way cleared to each
# side of the hex, from +x round to the left, the broadest north and south; placed: (kind, size, width, x, y, turn); dropped: (kind, count,
# least and most size, how closely they keep to where the debris lies).
PILES = {
    'light': dict(seed=11, dust=TIMBER_DUST, height=6.2, base=.8, crests=[(-6, 5, 15, 12, 2.0), (12, -9, 12, 11, 1.4)], dropped=[
        ('boards', 9, 8, 13, 2.2), ('sheet', 7, 7, 12, 1.6), ('felt', 4, 7, 11, 2), ('brickwork', 5, 5, 8, 1.6), ('beam', 26, 8, 17, 1.5), ('duct', 2, 6, 9, 2),
        ('beam', 34, 3, 8, 1), ('rubble', 60, 1.0, 2.6, 1), ('brick', 100, .9, 1.4, .7), ('splinter', 200, .9, 2.4, .4), ('red grit', 200, .5, 1.1, .25)]),
    'medium': dict(seed=23, dust=MASONRY_DUST, height=9.8, base=1.0, crests=[(5, 4, 14, 12, 3.8), (-13, -8, 13, 11, 2.6), (14, -14, 11, 9, 1.8)], dropped=[
        ('floor', 6, 8, 13, 2.4), ('brickwork', 16, 5.5, 11, 1.8), ('plaster', 5, 5, 9, 1.8), ('column', 3, 8, 12, 2), ('girder', 2, 11, 15, 2.2),
        ('beam', 6, 7, 12, 1.6), ('rubble', 60, 1.8, 3.6, 1.3), ('concrete', 30, 1.6, 3.4, 1.2), ('brick', 170, .9, 1.45, .7), ('rubble', 70, .9, 1.8, .6),
        ('red grit', 220, .5, 1.1, .25)]),
    'heavy': dict(seed=37, dust=CONCRETE_DUST, height=15.5, base=1.2, crests=[(-4, 3, 16, 14, 8.0), (15, -9, 12, 11, 4.4), (-15, -13, 12, 9, 3.0)], dropped=[
        ('floor', 3, 17, 20, 3), ('floor', 13, 8, 15, 2), ('column', 7, 9, 15, 2), ('girder', 6, 12, 19, 2), ('thin', 7, 5, 8, 1.4), ('duct', 2, 7, 10, 2),
        ('concrete', 84, 2.0, 5.0, 1.4), ('bar', 14, 3, 6, 1.4), ('concrete', 90, .9, 2.0, .6), ('grit', 220, .5, 1.2, .25)]),
    'hardened': dict(seed=41, dust=DARK_DUST, height=17.1, base=1.3, crests=[(3, -2, 16, 13, 6.0), (-16, 8, 12, 11, 4.0), (14, 14, 12, 9, 2.6)], dropped=[
        ('block', 11, 9, 15, 2.4), ('floor', 4, 9, 14, 2), ('plate', 8, 6, 11, 1.6), ('girder', 6, 12, 19, 2),
        ('dark', 76, 2.2, 5.6, 1.4), ('bar', 12, 3, 6.5, 1.4), ('dark', 70, .9, 2.2, .6), ('grit', 180, .5, 1.2, .25)]),
    'wall': dict(seed=53, dust=CONCRETE_DUST, height=7.6, base=.7, crests=[(0, 0, 8, 90, 1.5)], ridge=25, placed=[
        ('stump', 13, 5.6, 0, -28, 90), ('stump', 9, 3.4, .4, -4, 90), ('stump', 12, 6.2, -.3, 27, 90),
        ('panel', 13, 9.5, 8.5, -20, 88), ('panel', 14, 9.5, -8, -12, 93), ('panel', 12, 9.5, 9, 6, 84), ('panel', 14, 9, 8, 21, 96), ('panel', 11, 9, -8.5, 13, 86)], dropped=[
        ('panel', 6, 5, 9, 1.5), ('girder', 2, 10, 13, 2), ('column', 3, 7, 10, 2), ('concrete', 80, 1.8, 4.2, 1.2), ('bar', 12, 3, 5, 1.4), ('concrete', 120, .9, 1.9, .5),
        ('grit', 260, .5, 1.2, .25)]),
    'light-path': dict(seed=67, dust=TIMBER_DUST, height=4.9, base=.45, crests=[], ways=(1, 9, 2.5, 1, 9, 2), placed=[('high beam', 8.5, .8, -29, 0, 70)], dropped=[
        ('boards', 6, 6, 9, 1.2), ('sheet', 5, 6, 9, 1), ('beam', 16, 6, 11, .9), ('beam', 26, 3, 6, .7), ('rubble', 40, 1, 2.4, .7), ('brick', 90, .9, 1.4, .45),
        ('splinter', 170, .9, 2.2, .3), ('red grit', 170, .5, 1.1, .2)]),
    'medium-path': dict(seed=71, dust=MASONRY_DUST, height=6.8, base=.5, crests=[], ways=(2, 9, 1, 2.5, 9, 1), placed=[('high lintel', 11, 1.9, 30, 2, 200)], dropped=[
        ('floor', 3, 6, 9, 1.2), ('brickwork', 10, 4, 7, 1), ('plaster', 4, 4, 6, 1), ('beam', 6, 5, 9, .9), ('rubble', 60, 1.3, 3.2, .8), ('concrete', 24, 1.4, 3, .8),
        ('brick', 140, .9, 1.45, .45), ('red grit', 220, .5, 1.1, .2)]),
    'heavy-path': dict(seed=73, dust=CONCRETE_DUST, height=10.5, base=.55, crests=[], ways=(1, 9, 2.5, 2, 9, 1), placed=[('high girder', 14, 2.2, -30, 1, -35)], dropped=[
        ('floor', 8, 6, 10, 1.1), ('column', 4, 6, 10, 1), ('girder', 3, 9, 12, 1), ('thin', 5, 4, 6, .9), ('concrete', 60, 1.6, 4, .8), ('bar', 12, 3, 5, .9),
        ('concrete', 100, .9, 1.8, .45), ('grit', 230, .5, 1.2, .2)]),
    'hardened-path': dict(seed=88, dust=DARK_DUST, height=12.5, base=.6, crests=[], ways=(2.5, 9, 1, 1, 9, 2.5), placed=[('high girder', 17, 2.6, 30, -3, 160)], dropped=[
        ('block', 5, 7, 11, 1.1), ('plate', 6, 5, 8, .9), ('girder', 3, 9, 12, 1), ('dark', 60, 1.7, 4.6, .8), ('bar', 12, 3, 5, .9), ('dark', 100, .9, 1.8, .45),
        ('grit', 230, .5, 1.2, .2)]),
    'wall-path': dict(seed=83, dust=CONCRETE_DUST, height=6.7, base=.5, crests=[], ways=(2, 9, 2, 1, 9, 2.5), placed=[('stump', 9, 5.6, 27, 8, 62)], dropped=[
        ('panel', 8, 5, 9, 1.1), ('column', 3, 6, 9, 1), ('concrete', 60, 1.5, 3.8, .8), ('bar', 10, 3, 5, .9), ('concrete', 100, .9, 1.8, .45), ('grit', 230, .5, 1.2, .2)]),
}


def spread(cover, close):
    """How likely a piece is to lie where the debris covers the ground so far: grit lies thickest round the pile's edge."""
    return cover**close if close > .5 else .05+cover**close*(1-.65*cover)


def pieces(spec):
    """The pile and its pieces, largest first: (kind, size, width, place, turns, seed)."""
    rng = random.Random(spec['seed'])
    pile, result = Pile(rng, spec['base'], spec['crests'], spec.get('ways', ()), spec.get('ridge')), []

    def drop(kind, size, wide, x, y, turn):
        _, _, thick, wild = KINDS[kind]
        z, rx, ry = pile.rest(x, y, size if wild else wide, wide, thick, turn, [rng.uniform(-wild, wild) if wild else 0 for _ in range(2)])
        if wild is None:
            rx, ry = rng.uniform(-4, 4), rng.uniform(-4, 4)
        result.append((kind, size, wide, (x, y, z), (rx, ry, math.degrees(turn)), rng.random()))
    for kind, size, wide, x, y, turn in spec.get('placed', ()):
        drop(kind, size, wide, x, y, math.radians(turn))
    for kind, count, least, most, close in spec['dropped']:
        for _ in range(count):
            size = least+(most-least)*rng.random()**1.6
            wide = size*rng.uniform(*KINDS[kind][1])
            while True:
                x, y = rng.uniform(-42, 42), rng.uniform(-36, 36)
                if hex_distance(x, y)+.42*size < 35.4 and rng.random() < spread(float(pile.cover(x, y)), close):
                    break
            drop(kind, size, wide, x, y, rng.uniform(0, math.tau))
    return pile, result


def build(name):
    spec = PILES[name]
    pile, dropped = pieces(spec)
    levels, triangles, near, outermost = {}, [], [], ()
    for lod in range(3):
        m = Rubble(lod, pile)
        m.crush(*spec['dust'], spec['seed'])
        reach = []
        for k, (kind, size, wide, place, (rx, ry, rz), own) in enumerate(dropped):
            if size < m.pick(0, 1.5, 4.2) and KINDS[kind][3] is not None and k not in outermost:
                continue
            m.corners = []
            with m.at(*place, rx, ry, rz):
                KINDS[kind][0](m, random.Random(own), size, wide)
            points = np.concatenate(m.corners)
            reach.append((*points.max(0)[:2], *-points.min(0)[:2]))
        if not lod:
            outermost = set(np.argmax(reach, 0))  # Every level draws these: they mark how far the pile reaches.
        m.settle(near, spec['height'])
        levels[lod] = m.level(name, lod, '../../')
        triangles.append(m.triangles())
    path = BOARD/'scenery/rubble'/(name+'.glb')
    write_glb(path, levels=levels)
    face_overlaps.check(path, fix=True)
    print(name, *triangles)


if __name__ == '__main__':
    for each in sys.argv[1:] or PILES:
        build(each)
