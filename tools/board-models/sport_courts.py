"""The outdoor sports courts: a fenced tennis court and a basketball court, to regulation plans at the hex's own scale
(72 units to 30 m). Each is an asphalt slab under an acrylic colour coat, its lines, worn paint, stains and cracks cut
into the surface as geometry, so they stay sharp at any zoom, and its equipment: net, posts and fence; hoops.

The coat's zones are colour slots over the near-white `court-acrylic`. Its weather is vertex colour, which never repeats:
sun fading, paint worn to the asphalt where people play, dried puddles, dirt along the edges.

Run: blender -b --factory-startup --python tools/board-models/sport_courts.py [-- name ...]   (none: both)
Writes data/models/board/scenery/sport/<name>.glb, three levels of detail.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from glb_geometry import display, write_glb  # noqa: E402
from rematerial import BOARD, material  # noqa: E402

M = 72/30  # Units per metre on the ground.
UP = 2.7  # And upright: between the ground's scale and the board's 3 units a metre of height.
COMMON = 'structures/common/'
ACRYLIC, CONCRETE, STEEL = COMMON+'court-acrylic', COMMON+'cast-concrete', COMMON+'painted-steel'
CHAIN, NET = COMMON+'chain-link', COMMON+'sports-net'
SEE_THROUGH = (CHAIN, NET)
LENS = COMMON+'painted-render#night'  # The floodlights' lenses: lit after dusk only.
MAST, FLOOD = 6.2*UP, (.86, .93, 1.0)  # The floodlights' height, and their linear colour.
TOP, FOOT, KERB = .42, -1.4, .5  # The slab's surface, its foot in the ground, its concrete edging's width.
WHITE, GREEN_VINYL, GALVANISED = (.93, .93, .90), (.16, .25, .19), (.62, .64, .65)
LINE = .24  # 10 cm: a regulation 5 cm line vanishes at the board's zoom.


class Mesh:
    """Triangles by material, each corner its own position, normal, display colour, UV and colour slot."""

    def __init__(self):
        self.parts = {}

    def triangle(self, key, points, colours, uvs, slot=0, normal=None):
        if normal is None:
            a, b, c = (np.asarray(p, float) for p in points)
            normal = np.cross(b-a, c-a)
            length = np.linalg.norm(normal)
            if length < 1e-9:
                return
            normal = [normal/length]*3
        part = self.parts.setdefault(key, {'index': {}, 'vertices': [], 'slots': [], 'indices': []})
        for p, n, c, uv in zip(points, normal, colours, uvs):
            row = (*(round(float(v), 4) for v in (*p, *n, *c)), 1.0, *(round(float(v), 4) for v in uv))
            at = part['index'].get((row, slot))
            if at is None:
                at = part['index'][row, slot] = len(part['slots'])
                part['vertices'].extend(row)
                part['slots'].append(slot)
            part['indices'].append(at)

    def quad(self, key, points, colour, uvs=None, both=False):
        """A flat quad, seen from its counter-clockwise side, or from both; without `uvs` its material repeats every 6 units."""
        a, b, _, d = (np.asarray(p, float) for p in points)
        width, height = np.linalg.norm(b-a), np.linalg.norm(d-a)
        uvs = uvs or [(0, 0), (width/6, 0), (width/6, height/6), (0, height/6)]
        for order in ((0, 1, 2, 3), (3, 2, 1, 0)) if both else ((0, 1, 2, 3),):
            for tri in ((0, 1, 2), (0, 2, 3)):
                pick = [order[i] for i in tri]
                self.triangle(key, [points[i] for i in pick], [colour]*3, [uvs[i] for i in pick])

    def box(self, key, low, high, colour, omit='b'):
        (x0, y0, z0), (x1, y1, z1) = low, high
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for side, face in {'b': (3, 2, 1, 0), 't': (4, 5, 6, 7), 'f': (0, 1, 5, 4), 'r': (1, 2, 6, 5), 'k': (2, 3, 7, 6),
                           'l': (3, 0, 4, 7)}.items():
            if side not in omit:
                self.quad(key, [v[i] for i in face], colour)

    def tube(self, path, radius, colour, sides=8, cap=True):
        """A smooth round bar along a path of points; a closed path makes a ring."""
        points = [np.asarray(p, float) for p in path]
        closed = np.allclose(points[0], points[-1])
        rings, up = [], None
        for i, p in enumerate(points):
            before = points[i-1] if i else points[-2] if closed else p
            after = points[i+1] if i+1 < len(points) else points[1] if closed else p
            along = (after-before)/np.linalg.norm(after-before)
            if up is None:
                up = np.array((0., 0, 1)) if abs(along[2]) < .9 else np.array((1., 0, 0))
            side = np.cross(up, along)
            side /= np.linalg.norm(side)
            up = np.cross(along, side)  # Carried along, so a bend never twists the bar.
            rings.append([(math.cos(math.tau*k/sides)*side+math.sin(math.tau*k/sides)*up) for k in range(sides)])
        length = 0
        for i in range(len(points)-1):
            step = np.linalg.norm(points[i+1]-points[i])
            for k in range(sides):
                j = (k+1) % sides
                corners = [(i, k), (i, j), (i+1, j), (i+1, k)]
                spots = [points[a]+radius*rings[a][b] for a, b in corners]
                uvs = [(k/sides, length/4), ((k+1)/sides, length/4), ((k+1)/sides, (length+step)/4), (k/sides, (length+step)/4)]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    self.triangle(STEEL, [spots[t] for t in tri], [colour]*3, [uvs[t] for t in tri],
                                  normal=[rings[corners[t][0]][corners[t][1]] for t in tri])
            length += step
        if cap and not closed:
            for end, order in ((0, -1), (-1, 1)):
                ring = [points[end]+radius*r for r in rings[end]][::order]
                for k in range(1, sides-1):
                    self.triangle(STEEL, [ring[0], ring[k], ring[k+1]], [colour]*3, [(0, 0), (.1, 0), (.1, .1)])

    def model(self, name):
        meshes, nodes, materials = [], [], []
        for number, (key, part) in enumerate(self.parts.items()):
            own = {**material(key.split('#')[0], '../../'), 'id': key}
            if key == LENS:
                own.update(emissive=[display(c) for c in FLOOD], extras={'mmEmission': 'night'})
            if key in SEE_THROUGH:
                own['alphaMode'] = 'BLEND'
            materials.append(own)
            meshes.append({'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': part['vertices'],
                           'slots': part['slots'],
                           'parts': [{'id': f'{name}-{number}', 'type': 'TRIANGLES', 'indices': part['indices']}]})
            nodes.append({'id': f'{name}-{number}', 'parts': [{'meshpartid': f'{name}-{number}', 'materialid': key}]})
        return {'meshes': meshes, 'nodes': nodes, 'materials': materials}

    def triangles(self):
        return sum(len(part['indices'])//3 for part in self.parts.values())


# -- The coat ---------------------------------------------------------------------------------------

def noise(x, y, size, seed):
    """Smooth value noise, 0 to 1, with features of `size` units."""
    def corner(i, j):
        h = math.sin(i*127.1+j*311.7+seed*74.7)*43758.5453
        return h-math.floor(h)
    x, y = x/size, y/size
    i, j = math.floor(x), math.floor(y)
    u, v = (t*t*(3-2*t) for t in (x-i, y-j))
    return (corner(i, j)*(1-u)+corner(i+1, j)*u)*(1-v)+(corner(i, j+1)*(1-u)+corner(i+1, j+1)*u)*v


def cloud(x, y, size, seed):
    return .55*noise(x, y, size, seed)+.3*noise(x, y, size*.47, seed+1)+.15*noise(x, y, size*.21, seed+2)


def smooth(low, high, value):
    t = min(1, max(0, (value-low)/(high-low)))
    return t*t*(3-2*t)


def mix(a, b, t):
    return tuple(p+(q-p)*t for p, q in zip(a, b))


def dense(path, step):
    """The path with points no further than `step` apart, so weather can vary along it."""
    result = [path[0]]
    for a, b in zip(path, path[1:]):
        count = max(1, math.ceil(math.dist(a, b)/step-1e-6))
        result += [mix(a, b, i/count) for i in range(1, count+1)]
    return result


def stroke(path, width=LINE, taper=False):
    """The outline of a painted line or a crack, mitred at its bends: one ring, or the two of a closed path."""
    closed = math.dist(path[0], path[-1]) < 1e-6
    sides = ([], [])
    for i, p in enumerate(path):
        before = path[i-1] if i else path[-2] if closed else None
        after = path[i+1] if i+1 < len(path) else path[1] if closed else None
        turns = [((b[1]-a[1])/math.dist(a, b), (a[0]-b[0])/math.dist(a, b)) for a, b in ((before, p), (p, after)) if a and b]
        nx, ny = (sum(t[k] for t in turns)/len(turns) for k in (0, 1))
        half = width/2*(min(1, .15+2.4*min(i, len(path)-1-i)/len(path)) if taper else 1)/(nx*nx+ny*ny)
        for side, sign in zip(sides, (1, -1)):
            side.append((p[0]+sign*nx*half, p[1]+sign*ny*half))
    return [*sides] if closed else [[*sides[0], *reversed(sides[1]), sides[0][0]]]


def arc(x, y, radius, start, end, steps):
    return [(x+radius*math.cos(math.radians(start+(end-start)*i/steps)),
             y+radius*math.sin(math.radians(start+(end-start)*i/steps))) for i in range(steps+1)]


def rectangle(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y), (-x, -y)]


def mirrored(lines):
    """Lines of the court's +y end and their twins at the other."""
    return lines+[([(-x, -y) for x, y in path], width) for path, width in lines]


def crack(start, heading, length, rng):
    """A crack's path: it wanders about its heading in short reaches, as asphalt tears between its stones."""
    path, turn = [start], 0
    while length > 0:
        reach = rng.uniform(.3, .75)
        turn = .55*turn+rng.gauss(0, 21)
        path.append((path[-1][0]+reach*math.cos(math.radians(heading+turn)), path[-1][1]+reach*math.sin(math.radians(heading+turn))))
        heading += rng.gauss(0, 4)
        length -= reach
    return path


def blob(x, y, reach, rng, points=13):
    """An uneven patch's outline."""
    swell = [rng.uniform(.62, 1.1) for _ in range(points)]
    ring = [(x+reach*r*math.cos(math.tau*k/points), y+reach*r*math.sin(math.tau*k/points)) for k, r in enumerate(swell)]
    return [*ring, ring[0]]


def inside(outlines, points):
    """Which points lie within the outlines, taken together even-odd."""
    x, y = points[:, 0], points[:, 1]
    result = np.zeros(len(points), bool)
    for outline in outlines:
        for (x0, y0), (x1, y1) in zip(outline, outline[1:]):
            if y0 != y1:
                result ^= ((y0 > y) != (y1 > y)) & (x < x0+(y-y0)*(x1-x0)/(y1-y0))
    return result


def tinted(colour, tint, share):
    """The colour under a stain: it only multiplies, so a recoloured zone keeps the stain's own look."""
    return tuple(c*(1+(t-1)*share) for c, t in zip(colour, tint))


# The coats a zone comes in, and the presets of its colour slot.
COATS = {'Green': '#527d5c', 'Forest': '#3b5945', 'Blue': '#315a8c', 'Navy': '#263a5c', 'Brick': '#8a5240', 'Red': '#944a38',
         'Ochre': '#a87f45', 'Purple': '#57467a', 'Slate': '#4c5a66'}


def coat_colour(coat):
    return tuple(int(COATS[coat][i:i+2], 16)/255 for i in (1, 3, 5))


class Court:
    """A slab `half` units to its sides. Its colour zones, each with its coat and the outlines it fills, are its colour
    slots in turn; the second lies under all the others. `lines` are the painted paths with their widths, `wear` how hard
    play is on a point, 0 to 1."""

    def __init__(self, half, zones, lines, wear, seed):
        self.half, self.zones, self.lines, self.wear, self.seed = half, zones, lines, wear, seed
        self.inner = x, y = half[0]-KERB, half[1]-KERB
        rng = random.Random(seed)
        spot = lambda share: (rng.uniform(-share, share)*x, rng.uniform(-share, share)*y)
        self.puddles = [(*spot(.85), rng.uniform(2.0, 4.6), rng.random()*99) for _ in range(7)]
        side = rng.choice((-1, 1))
        self.sealed = stroke(crack((side*x*.985, rng.uniform(-.5, .5)*y), 90+side*78, 16, rng), .22)
        self.cracks = [stroke(crack(spot(.9), rng.uniform(0, 360), rng.uniform(5, 12), rng), .1, True) for _ in range(5)]
        self.bare = []
        while len(self.bare) < 46:
            at = spot(1)
            if wear(*at) > rng.uniform(.3, 1.3):
                self.bare.append([blob(*at, rng.uniform(.08, .42)*rng.uniform(.6, 1), rng)])

    def weathered(self, x, y, colour):
        """The colour faded by the sun, scuffed by play, with the dust of dried puddles and dirt along the kerb."""
        s = self.seed
        colour = tuple(c*(.80+.30*cloud(x, y, 19, s)+.14*(cloud(x, y, 2.7, s+9)-.5)) for c in colour)
        colour = tinted(colour, (1.27, 1.24, 1.21), min(1, self.wear(x, y))*smooth(.25, .8, cloud(x, y, 2.4, s+30)))
        for px, py, reach, own in self.puddles:
            angle = math.atan2(y-py, x-px)
            d = math.hypot(x-px, y-py)/(reach*(1+.28*math.sin(2*angle+own)+.14*math.sin(5*angle+2*own)))
            colour = tinted(colour, (.70, .66, .56), .30*smooth(1.0, .7, d)+.55*smooth(.72, .95, d)*smooth(1.12, .97, d))
        rim = min(self.inner[0]-abs(x), self.inner[1]-abs(y))
        colour = tinted(colour, (.52, .47, .34), .85*smooth(3.0, 0, rim+3.2*(cloud(x, y, 2.4, s+40)-.45)))
        return tuple(min(1, max(.01, c)) for c in colour)

    def layers(self, step, flaws, lines):
        """What is painted, each over those before it: colour slot, colour by point, outlines."""
        painted = lambda coat: lambda x, y: self.weathered(x, y, coat_colour(coat))
        base = 2, painted(self.zones[1][1]), [dense(rectangle(*self.inner), step)]
        result = [base]+[(slot, painted(coat), [dense(o, step) for o in outlines])
                         for slot, (_, coat, outlines) in enumerate(self.zones, 1) if outlines]

        def line(x, y):
            """White paint, thin where it is walked on most and flaking everywhere."""
            thin = .16+.62*min(1, self.wear(x, y))+.45*(cloud(x, y, 1.5, self.seed+80)-.5)
            return self.weathered(x, y, mix(WHITE, (.50, .51, .49), min(1, max(0, thin))))
        if lines:
            result += [(0, line, stroke(dense(path, step), width)) for path, width in self.lines]
        if flaws:
            asphalt = lambda x, y: self.weathered(x, y, mix((.38, .38, .37), (.52, .52, .50), noise(x, y, .5, self.seed+90)))
            weeds = lambda x, y: mix((.13, .13, .125), (.20, .24, .12), smooth(.45, .7, noise(x, y, 1.6, self.seed+95)))
            result += [(0, asphalt, patch) for patch in self.bare]
            result += [(0, lambda x, y: (.17, .17, .17), self.sealed)]+[(0, weeds, path) for path in self.cracks]
        return result

    def surface(self, mesh, step, flaws, lines):
        """The coat, triangulated along everything painted on it over a grid of `step` units."""
        x, y = self.inner
        layers = self.layers(step, flaws, lines)
        points, links = [], []
        for _, _, outlines in layers:
            for outline in outlines:
                base = len(points)
                points.extend((min(x, max(-x, px)), min(y, max(-y, py))) for px, py in outline)
                links.extend((base+i, base+i+1) for i in range(len(outline)-1))
        # A grid point beside an edge would only make slivers.
        across, along = (max(2, round(2*side/step)) for side in self.inner)
        grid = np.array([(-x+2*x*i/across, -y+2*y*j/along) for i in range(across+1) for j in range(along+1)])
        clear = np.ones(len(grid), bool)
        for a, b in links:
            a, b = np.array(points[a]), np.array(points[b])
            t = np.clip((grid-a)@(b-a)/max(1e-9, (b-a)@(b-a)), 0, 1)
            clear &= np.linalg.norm(grid-a-t[:, None]*(b-a), axis=1) > step*.3
        points.extend(grid[clear])
        verts, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in points], links, [], 0, 1e-4)
        middles = np.array([[sum(verts[i][k] for i in face)/3 for k in (0, 1)] for face in faces])
        top = np.zeros(len(faces), int)
        for number, (_, _, outlines) in enumerate(layers):
            top[inside(outlines, middles)] = number
        colours = {}
        for number, face in zip(top, faces):
            slot, colour, _ = layers[number]
            for i in face:
                if (number, i) not in colours:
                    colours[number, i] = colour(*verts[i])
            mesh.triangle(ACRYLIC, [(*verts[i], TOP) for i in face], [colours[number, i] for i in face],
                          [tuple(verts[i]/5) for i in face], slot, [(0, 0, 1)]*3)

    def slab(self, mesh, step):
        """The slab's concrete edging, its arris rounded off, down into the ground."""
        (hx, hy), (ix, iy), arris = self.half, self.inner, .1
        ring = lambda dx, dy, z: [(-dx, -dy, z), (dx, -dy, z), (dx, dy, z), (-dx, dy, z)]
        rings = [ring(ix, iy, TOP), ring(hx-arris, hy-arris, TOP), ring(hx, hy, TOP-arris), ring(hx, hy, FOOT)]
        for row, (upper, lower) in enumerate(zip(rings, rings[1:])):
            for k in range(4):
                a, b, c, d = lower[k], lower[(k+1) % 4], upper[(k+1) % 4], upper[k]
                count = max(1, round(math.dist(a, b)/step))
                at = lambda p, q, t: tuple(m+(n-m)*t for m, n in zip(p, q))
                for i in range(count):
                    corners = [at(a, b, i/count), at(a, b, (i+1)/count), at(d, c, (i+1)/count), at(d, c, i/count)]
                    tints = []
                    for px, py, z in corners:
                        tone = .72+.34*cloud(px, py, 5, self.seed+60)-(.24 if z < 0 else 0)
                        tints.append(mix((tone, tone*.985, tone*.95), (.40, .37, .28), .35*cloud(px, py, 1.7, self.seed+70)))
                    run = lambda p: (p[0]+p[1])/9
                    uvs = [(run(p), (row+(p in corners[2:]))*.06) for p in corners]
                    for tri in ((0, 1, 2), (0, 2, 3)):
                        mesh.triangle(CONCRETE, [corners[t] for t in tri], [tints[t] for t in tri], [uvs[t] for t in tri])


def floodlight(mesh, x, y, level):
    """A mast at the court's side, its pair of lamps turned down on the court's middle."""
    if level == 2:
        return
    inward = -math.copysign(1, x)
    sides = 10 if level == 0 else 5
    mesh.tube([(x, y, TOP), (x, y, TOP+MAST)], .15, GALVANISED, sides)
    if level == 0:
        mesh.box(STEEL, (x-.32, y-.32, TOP), (x+.32, y+.32, TOP+.08), GALVANISED)
        mesh.box(STEEL, (x-.17, y-.24, TOP+2.2), (x+.17, y+.24, TOP+3.4), (.48, .50, .51), omit='')  # The switch box.
    mesh.tube([(x, y-1.25, TOP+MAST), (x, y+1.25, TOP+MAST)], .09, GALVANISED, sides)
    lean, reach = math.radians(28), 1.05
    for middle in (-.75, .75):
        # The head: a flat tray, leaning in from its bracket, its lens underneath.
        at = lambda along, across, down: (x+inward*(along*math.cos(lean)-down*math.sin(lean)), y+middle+across,
                                          TOP+MAST+.12-along*math.sin(lean)-down*math.cos(lean))
        spots = [at(a, b, d) for d in (.2, 0) for a, b in ((0, -.5), (reach, -.5), (reach, .5), (0, .5))]
        for face in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            mesh.quad(STEEL, [spots[i] for i in (face if inward > 0 else face[::-1])], (.30, .32, .33))
        under = [at(a, b, .2) for a, b in ((0, -.5), (0, .5), (reach, .5), (reach, -.5))]
        mesh.quad(LENS, under if inward > 0 else under[::-1], (.80, .82, .84))


def night_lights(masts):
    """The masts' light on the ground, as the game reads it: Y-up, one lamp a mast, a little in from its head."""
    return [{'position': [round(x-math.copysign(1.5, x), 3), round(TOP+MAST-1, 3), -y], 'color': list(FLOOD), 'power': .85, 'size': 26}
            for x, y in masts]


# -- Tennis -----------------------------------------------------------------------------------------

DOUBLES, SINGLES, BASELINE, SERVICE = 5.485*M, 4.115*M, 11.885*M, 6.40*M


def tennis():
    lines = [(rectangle(DOUBLES-LINE/2, BASELINE-LINE/2), LINE), ([(0, -SERVICE), (0, SERVICE)], LINE)]
    lines += [([(side*SINGLES, -BASELINE), (side*SINGLES, BASELINE)], LINE) for side in (-1, 1)]
    lines += mirrored([([(-SINGLES, SERVICE), (SINGLES, SERVICE)], LINE), ([(0, BASELINE), (0, BASELINE-.6)], LINE)])
    zones = [('Court', 'Green', [rectangle(DOUBLES, BASELINE)]), ('Surround', 'Brick', [])]

    def wear(x, y):
        """Behind each baseline, about its middle, and where the server lands; a little up at the net."""
        behind = math.exp(-((abs(y)-BASELINE-.6)/2.0)**2-(x/7.0)**2)
        return behind+.4*math.exp(-((abs(y)-SERVICE+1.5)/4.0)**2-(x/6.0)**2)

    return Court((16.5, 31.5), zones, lines, wear, 11)


def tennis_net(mesh, level):
    """The net: 1.07 m at its posts, 0.91 m at the strap, a white band along its cord."""
    post, high, low = 6.4*M, 1.07*UP, .914*UP
    sag = lambda x: TOP+low+(high-low)*(abs(x)/post)**1.6
    steps = 16 if level == 0 else 6 if level == 1 else 2
    for i in range(steps):
        x0, x1 = (-post+2*post*k/steps for k in (i, i+1))
        z0, z1 = sag(x0), sag(x1)
        mesh.quad(NET, [(x0, 0, TOP+.05), (x1, 0, TOP+.05), (x1, 0, z1), (x0, 0, z0)], (.10, .11, .11),
                  [(x0/4, 0), (x1/4, 0), (x1/4, (z1-TOP)/4), (x0/4, (z0-TOP)/4)], both=True)
        for side in (-1, 1):  # The band, folded over the cord.
            y = side*.05
            band = [(x0, y, z0-.24), (x1, y, z1-.24), (x1, y, z1), (x0, y, z0)]
            mesh.quad(COMMON+'painted-render', band if side < 0 else band[::-1], WHITE)
        mesh.quad(COMMON+'painted-render', [(x0, -.05, z0), (x1, -.05, z1), (x1, .05, z1), (x0, .05, z0)], WHITE)
    if level == 2:
        return
    sides = 10 if level == 0 else 5
    for side in (-1, 1):
        mesh.tube([(side*post, 0, TOP), (side*post, 0, TOP+high+.12)], .13, GREEN_VINYL, sides)
        if level == 0:
            mesh.tube([(side*post, 0, TOP), (side*post, 0, TOP+.1)], .26, GALVANISED, sides)
            mesh.tube([(side*post, 0, TOP+high+.12), (side*post, 0, TOP+high+.2)], .16, (.10, .10, .10), sides)
    if level == 0:
        mesh.box(STEEL, (post+.10, -.14, TOP+1.5), (post+.34, .14, TOP+2.0), GALVANISED, omit='')  # The winder.
        mesh.tube([(post+.34, 0, TOP+1.75), (post+.5, 0, TOP+1.75), (post+.5, 0, TOP+1.35)], .035, GALVANISED, 6)
        mesh.box(COMMON+'painted-render', (-.07, -.06, TOP), (.07, .06, TOP+low), WHITE)  # The centre strap.


def fence(mesh, half, level, gate):
    """Chain-link on green posts round the slab, a gate in its +x side `gate` units from the middle."""
    x, y, high = half[0]-.28, half[1]-.28, 3.0*UP
    corners = [(-x, -y), (x, -y), (x, y), (-x, y)]
    sides = 8 if level == 0 else 4
    for k, (p, q) in enumerate(zip(corners, corners[1:]+corners[:1])):
        length = math.dist(p, q)
        bays = round(length/6.2)
        at = lambda t, z: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, z)
        gated = min(range(bays), key=lambda i: abs((i+.5)/bays*length-length/2-gate)) if k == 1 else -1
        for i in range(bays):
            t0, t1 = i/bays, (i+1)/bays
            if level < 2:
                mesh.tube([at(t0, TOP), at(t0, TOP+high+.08)], .13 if i == 0 else .10, GREEN_VINYL, sides)
            foot = TOP+.12
            if i == gated:  # The leaf stands open, into the court; over it the fence goes on.
                head = TOP+2.15*UP
                hinge, reach = at(t0, 0), length/bays*.92
                swing = (hinge[0]-reach*math.cos(.35), hinge[1]+reach*math.sin(.35))
                leaf = [(hinge[0], hinge[1], foot), (*swing, foot), (*swing, head-.15), (hinge[0], hinge[1], head-.15)]
                wire(mesh, leaf)
                if level < 2:
                    mesh.tube([*leaf, leaf[0]], .07, GREEN_VINYL, sides)
                    mesh.tube([at(t0, head), at(t1, head)], .08, GREEN_VINYL, sides, cap=False)
                foot = head
            wire(mesh, [at(t0, foot), at(t1, foot), at(t1, TOP+high), at(t0, TOP+high)])
        if level < 2:
            rails = [(0, 1, TOP+high)]
            if level == 0:
                rails += [(0, 1, TOP+.12)] if gated < 0 else [(0, gated/bays, TOP+.12), ((gated+1)/bays, 1, TOP+.12)]
            for t0, t1, z in rails:
                mesh.tube([at(t0, z), at(t1, z)], .08, GREEN_VINYL, sides, cap=False)


def wire(mesh, panel):
    """One bay of green-coated wire: the texture's mesh without the frame drawn round it."""
    share = (panel[3][2]-panel[0][2])/(3.0*UP)
    mesh.quad(CHAIN, panel, (.24, .36, .28), [(.03, .125+.7*share), (.97, .125+.7*share), (.97, .125), (.03, .125)], both=True)


def bench(mesh, x, y, turn):
    """A slatted aluminium bench along the court, its back to `turn` (1: +x)."""
    for end in (-2.0, 2.0):
        for dx in (-.42, .42):
            mesh.box(STEEL, (x+dx-.05, y+end-.05, TOP), (x+dx+.05, y+end+.05, TOP+1.15), GALVANISED)
        mesh.box(STEEL, (x+turn*.5-.05, y+end-.05, TOP+1.15), (x+turn*.5+.05, y+end+.05, TOP+2.2), GALVANISED)
    for dx in (-.36, 0, .36):
        mesh.box(STEEL, (x+dx-.15, y-2.5, TOP+1.15), (x+dx+.15, y+2.5, TOP+1.25), (.72, .74, .75), omit='')
    for z in (1.65, 2.0):
        mesh.box(STEEL, (x+turn*.44-.04, y-2.5, TOP+z), (x+turn*.44+.04, y+2.5, TOP+z+.26), (.72, .74, .75), omit='')


def tennis_equipment(mesh, level):
    tennis_net(mesh, level)
    fence(mesh, (16.5, 31.5), level, 9)
    if level == 0:
        for y in (-5.2, 5.2):
            bench(mesh, -15.0, y, -1)


# -- Basketball -------------------------------------------------------------------------------------

SIDE, END, HOOP, KEY, THROW, THREE = 7.5*M, 14*M, 1.575*M, 2.45*M, 5.8*M, 6.75*M


def basketball():
    basket = END-HOOP
    corner = 6.6*M
    turn = math.degrees(math.asin(corner/THREE))
    lines = [(rectangle(SIDE-LINE/2, END-LINE/2), LINE), ([(-SIDE, 0), (SIDE, 0)], LINE), (arc(0, 0, 1.8*M, 0, 360, 48), LINE)]
    lines += mirrored([
        ([(-KEY, END), (-KEY, END-THROW), (KEY, END-THROW), (KEY, END)], LINE),
        (arc(0, END-THROW, 1.8*M, 180, 360, 26), LINE),
        ([(corner, END), *arc(0, basket, THREE, -90+turn, -90-turn, 60), (-corner, END)], LINE),
        (arc(0, basket, 1.25*M, 180, 360, 20), LINE),
        *(([(side*KEY, END-d*M), (side*(KEY+.5), END-d*M)], width) for side in (-1, 1)
          for d, width in ((1.95, .5), (2.95, LINE), (3.8, LINE), (4.65, LINE)))])
    keys = [[(-KEY, s*END), (-KEY, s*(END-THROW)), (KEY, s*(END-THROW)), (KEY, s*END), (-KEY, s*END)] for s in (1, -1)]
    zones = [('Court', 'Green', [rectangle(SIDE, END)]), ('Surround', 'Forest', []),
             ('Key', 'Red', keys+[arc(0, 0, 1.8*M, 0, 360, 48)])]

    def wear(x, y):
        """Under each basket, round the free throw line, and in the middle."""
        under = math.exp(-((abs(y)-basket+1.5)/3.6)**2-(x/4.2)**2)
        throw = math.exp(-((abs(y)-END+THROW)/1.9)**2-(x/3.2)**2)
        return under+.7*throw+.4*math.exp(-(x*x+y*y)/14)

    return Court((19.5, 35.5), zones, lines, wear, 23)


def hoop(mesh, end, level):
    """One basket at the `end` (1 or -1): a gooseneck post behind the baseline, its board, rim and net."""
    at = lambda x, y, z: (x*end, y*end, TOP+z)
    post, face, basket = END+.75, END-1.2*M, END-HOOP
    rim, low, high = 3.05*UP, 2.9*UP, 3.95*UP
    sides = 12 if level == 0 else 6
    steel, orange = (.20, .22, .23), (.80, .27, .07)
    neck = [(0, post, 0), (0, post, 6.6)]+[(0, post-1.5*(1-math.cos(a)), 6.6+1.5*math.sin(a)) for a in (.4, .8, 1.2, math.pi/2)]
    middle = (low+high)/2-.55
    neck += [(0, face+.35, middle if level else 8.1)]
    mesh.tube([at(*p) for p in neck], .2, steel, sides)
    if level == 0:
        mesh.box(STEEL, *corners(at(-.55, post-.55, 0), at(.55, post+.55, .1)), GALVANISED)
        for x in (-.4, .4):
            for y in (-.4, .4):
                mesh.tube([at(x, post+y, .1), at(x, post+y, .24)], .07, (.35, .30, .27), 6)
        for x in (-1.25, 1.25):  # The board's braces.
            mesh.tube([at(0, post-1.7, 8.0), at(x, face+.12, high-.5)], .07, steel, 6)
            mesh.tube([at(0, post-1.7, 8.0), at(x, face+.12, low+.5)], .07, steel, 6)
        mesh.box(STEEL, *corners(at(-.34, post-.38, .5), at(.34, post+.3, 5.2)), (.13, .17, .27), omit='')  # Its padding.
    if level < 2:
        backboard(mesh, at, end, face, low, high, level)
    else:
        mesh.box(STEEL, *corners(at(-.9*M, face, low), at(.9*M, face+.14, high)), (.80, .81, .80), omit='')
        return
    ring = [at(.225*M*1.1*math.cos(a), basket+.225*M*1.1*math.sin(a), rim) for a in np.linspace(0, math.tau, 17 if level == 0 else 9)]
    ring[-1] = ring[0]
    mesh.tube(ring, .055, orange, 6 if level == 0 else 4)
    mesh.box(STEEL, *corners(at(-.2, basket+.225*M*1.1, rim-.12), at(.2, face, rim+.04)), orange, omit='')
    # The net hangs in from the rim, both its faces seen through each other.
    steps = 12 if level == 0 else 6
    rows = [(1.1, 0), (.86, .5), (.68, .95), (.72, 1.25)] if level == 0 else [(1.1, 0), (.7, 1.25)]
    for (r0, d0), (r1, d1) in zip(rows, rows[1:]):
        for k in range(steps):
            a, b = math.tau*k/steps, math.tau*(k+1)/steps
            spot = lambda r, t, d: at(.225*M*r*math.cos(t), basket+.225*M*r*math.sin(t), rim-d)
            u0, u1 = k/steps*.75, (k+1)/steps*.75
            mesh.quad(NET, [spot(r1, a, d1), spot(r1, b, d1), spot(r0, b, d0), spot(r0, a, d0)], (.95, .95, .92),
                      [(u0, d1/4), (u1, d1/4), (u1, d0/4), (u0, d0/4)], both=True)


def corners(p, q):
    """Two opposite corners as a box's low and high."""
    return tuple(map(min, p, q)), tuple(map(max, p, q))


def backboard(mesh, at, end, face, low, high, level):
    """A white board in a steel frame, its border and the shooter's square painted on its face."""
    wide, thick = .9*M, .14
    mesh.box(STEEL, *corners(at(-wide, face, low), at(wide, face+thick, high)), (.88, .88, .85), omit='')
    paint = (.62, .16, .12)
    front = face-.012
    square = (.295*M, 3.05*UP+.05, 3.05*UP+.05+.45*UP)
    bars = [(-wide, wide, low, low+.13), (-wide, wide, high-.13, high), (-wide, -wide+.13, low, high), (wide-.13, wide, low, high)]
    if level == 0:
        x, z0, z1 = square
        bars += [(-x, x, z0, z0+.1), (-x, x, z1-.1, z1), (-x, -x+.1, z0, z1), (x-.1, x, z0, z1)]
    for x0, x1, z0, z1 in bars:
        mesh.quad(STEEL, [at(x0, front, z0), at(x1, front, z0), at(x1, front, z1), at(x0, front, z1)], paint)


def basketball_equipment(mesh, level):
    for end in (-1, 1):
        hoop(mesh, end, level)


# -- Files ------------------------------------------------------------------------------------------

# Each court's surface, its equipment and its floodlights' places.
COURTS = {'tennis-court': (tennis, tennis_equipment, [(x, y) for x in (-15.7, 15.7) for y in (-15.5, 15.5)]),
          'basketball-court': (basketball, basketball_equipment, [(x, y) for x in (-18.75, 18.75) for y in (-17.5, 17.5)])}


def build(name):
    make, equip, masts = COURTS[name]
    court, levels, counts = make(), {}, []
    for level, step in enumerate((1.0, 4.5, 16.0)):
        mesh = Mesh()
        court.surface(mesh, step, flaws=level == 0, lines=level < 2)
        court.slab(mesh, (3.0, 12.0, 99.0)[level])
        equip(mesh, level)
        for mast in masts:
            floodlight(mesh, *mast, level)
        levels[level] = mesh.model(f'{name}-{level}')
        counts.append(mesh.triangles())
    slots = [{'name': label, 'colour': COATS[coat], 'presets': [[k, v] for k, v in COATS.items()]} for label, coat, _ in court.zones]
    write_glb(BOARD/'scenery/sport'/f'{name}.glb', levels=levels, extras={'mmColourSlots': slots, 'mmNightLights': night_lights(masts)})
    print('RESULT', name, 'triangles', *counts)


if __name__ == '__main__':
    wanted = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in COURTS:
        if not wanted or name in wanted:
            build(name)
