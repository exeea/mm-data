"""What the HPG headquarters is drawn with: its finishes, the bodies the fittings' Prop lacks, and the step that takes off
what nobody can see (that one needs Blender). A finish is Prop's: (board material, units a repeat, colour, glow, at night)."""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'board-models/fittings')]
from shapes import COMMON, Prop, finish, inset, tint, unit  # noqa: E402
from rematerial import material  # noqa: E402
from weathering import noise  # noqa: E402

BUILDINGS = 'structures/buildings/'
HELPER = BUILDINGS+'debug-panels'  # Its own plain white picture: the volumes and the reactors' glow.
# Faces of a `#paint` finish take the building's colour in the game.
WALL = finish(COMMON+'cast-concrete#paint', 54, (1., 1., .98))
CONC = finish(COMMON+'cast-concrete', 54, (.78, .795, .78))
PALE = tint(CONC, .88, .895, .88)
DECK = tint(CONC, .62, .635, .635)
DIM = tint(CONC, .46, .47, .475)
BROWN = finish('structures/lunar/regolith-concrete', 46, (.71, .70, .645))
TAN = finish(BUILDINGS+'fortress-concrete', 62, (.96, .985, .935))
STEEL = finish(COMMON+'painted-steel', 30, (.42, .455, .50))
SOOT = tint(STEEL, .10, .105, .12)
BLACK = tint(STEEL, .185, .195, .21)
PIER = tint(STEEL, .27, .283, .30)  # The dark halls' piers: lighter than their windows, darker than their walls.
GREY = tint(STEEL, .46, .49, .52)
LIGHT = tint(STEEL, .74, .77, .80)
SAGE = tint(STEEL, .58, .60, .55)
BRONZE = tint(STEEL, .25, .225, .21)
GRILLE = finish(COMMON+'grille', 9, (.45, .47, .50))
TEAL = finish(COMMON+'painted-steel', 14, (.10, .40, .50), (.05, .20, .25), True)
WARM = finish(COMMON+'painted-steel', 14, (.62, .58, .48), (.62, .44, .20), True)
RED = finish(COMMON+'painted-steel', 14, (.62, .08, .05), (.60, .045, .02), True)
CORE = finish(HELPER, 14, (.128354, .423583, .565728), (.08, .50, .90))
# How strongly a finish is stained.
GRIME = {'cast-concrete': .7, 'fortress-concrete': 1.0, 'regolith-concrete': .8, 'painted-steel': .7}


# -- Outlines and frames ----------------------------------------------------------------------------------------

def mirrored(outline, side):
    """The outline on the other side of the x axis for side = -1, still counter-clockwise."""
    return list(outline) if side > 0 else [(x, -y) for x, y in reversed(outline)]


def cut(x0, x1, y0, y1, c):
    """A rectangle with its corners cut off by c."""
    return [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]


def triangles(outline):
    """An outline (counter-clockwise, corners inwards allowed) as triangles: its fattest ear goes first."""
    points, left, out = [np.array(p, float) for p in outline], list(range(len(outline))), []

    def side(a, b, c):
        a, b, c = points[a], points[b], points[c]
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(left) > 3:
        best = None
        for i in range(len(left)):
            a, b, c = left[i-1], left[i], left[(i+1) % len(left)]
            area = side(a, b, c)
            if area <= 1e-6 or any(min(side(a, b, q), side(b, c, q), side(c, a, q)) >= -1e-9 for q in left if q not in (a, b, c)):
                continue
            fat = area/max(math.dist(points[p], points[q]) for p, q in ((a, b), (b, c), (c, a)))**2
            if best is None or fat > best[0]:
                best = fat, i, (a, b, c)
        if best is None:
            raise ValueError('The outline crosses itself')
        out.append(best[2])
        left.pop(best[1])
    return out+[tuple(left)]


def frame(origin, x, y, z):
    matrix = np.eye(4)
    matrix[:3, 0], matrix[:3, 1], matrix[:3, 2], matrix[:3, 3] = x, y, z, origin
    return matrix


# -- Bodies -----------------------------------------------------------------------------------------------------

class Part(Prop):
    """The building's near level. Its concrete and paint take broad stains and streaks from where they stand."""

    whole = False  # While set, faces that look straight down stay: a turned body would lose them in some directions only.

    @contextmanager
    def within(self, matrix):
        before = self.frame
        self.frame = before@np.asarray(matrix, float)
        yield
        self.frame = before

    def add(self, look, verts, faces, uvs=None, smooth=True, shade=None, slot=0, closed=False, lean=None):
        verts = np.asarray(verts, float)
        world = verts@self.frame[:3, :3].T+self.frame[:3, 3]
        amount = 0 if look[3] else GRIME.get(look[0].split('/')[-1].split('#')[0], 0)
        if amount:
            stain = np.array([1-amount*(.26*noise(x/47+3.1+z/90, y/47+z/61)**1.3+.13*noise(x/9+z/7, y/9+z/11)) for x, y, z in world])
            shade = stain if shade is None else np.asarray(shade)*stain
        if len(world) and np.ptp(world[:, 2]) > 8:
            # Prop darkens a point at the ground; on a tall face that would reach its top.
            shade = (1. if shade is None else np.asarray(shade))/(1-.34*(1-np.clip(world[:, 2]/2.4, 0, 1))**2)
        super().add(look, verts, faces, uvs, smooth, shade, slot, closed or self.whole, lean)

    def slab(self, look, outline, z0, z1, bevel=.8, **how):
        self.prism(look, outline, z0, z1, bevel, smooth=False, **how)

    def batter(self, look, outline, z0, z1, lean, top=None):
        """A block whose walls lean in by `lean` up to its outline at z1; `top` its roof's finish."""
        foot, n = inset(outline, -lean), len(outline)
        verts = [(*q, z0) for q in foot]+[(*q, z1) for q in outline]
        run = np.cumsum([0]+[math.dist(foot[i], foot[(i+1) % n]) for i in range(n)])
        self.add(look, verts, [[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)],
                 [[(run[i], -z0), (run[i+1], -z0), (run[i+1], -z1), (run[i], -z1)] for i in range(n)], False)
        if top:
            self.add(top, [(*q, z1) for q in outline], triangles(outline), smooth=False)

    def loft(self, look, sections, ends='ab', shade=None, under=True):
        """Sections of as many points each joined to a body. `under=False` leaves out the side between their first two
        points. `ends` closes the first (a) and the last (b)."""
        m = len(sections[0])
        verts = [p for section in sections for p in section]
        run = np.cumsum([0]+[np.linalg.norm(np.mean(q, 0)-np.mean(p, 0)) for p, q in zip(sections, sections[1:])])
        first = np.array(sections[0], float)
        along = unit(np.mean(sections[1], 0)-first.mean(0))
        flip = sum(np.cross(first[k]-first[0], first[(k+1) % m]-first[0]) for k in range(1, m-1))@along < 0
        faces, uvs = [], []
        for i, (p, q) in enumerate(zip(sections, sections[1:])):
            here, there = (np.cumsum([0]+[math.dist(s[k], s[(k+1) % m]) for k in range(m)]) for s in (p, q))
            for k in range(0 if under else 1, m):
                j = (k+1) % m
                face = [i*m+k, i*m+j, i*m+m+j, i*m+m+k]
                uv = [(run[i], here[k]), (run[i], here[k+1]), (run[i+1], there[k+1]), (run[i+1], there[k])]
                faces.append(face[::-1] if flip else face)
                uvs.append(uv[::-1] if flip else uv)
        for name, i in (('a', 0), ('b', len(sections)-1)):
            if name not in ends:
                continue
            face = [i*m+k for k in range(m)]
            if (i == 0) != flip:
                face = face[::-1]
            p = np.array([verts[k] for k in face], float)-verts[face[0]]
            x = unit(p[1])
            y = np.cross(unit(sum(np.cross(p[k], p[k+1]) for k in range(1, m-1))), x)
            faces.append(face)
            uvs.append([(float(q@x), -float(q@y)) for q in p])
        if shade is not None:
            shade = np.concatenate([np.broadcast_to(s, m) for s in shade])
        self.add(look, verts, faces, uvs, False, shade, closed=True)

    def beam(self, look, a, b, wide, deep, up=(0, 0, 1), chamfer=0, ends='ab', taper=1.0):
        """A box girder from a to b: `wide` across, `deep` along `up`, `taper` its size at b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        along = unit(b-a)
        side = unit(np.cross(along, np.asarray(up, float)))
        up = np.cross(side, along)
        w, h, c = wide/2, deep/2, chamfer
        section = ([(-w+c, -h), (w-c, -h), (w, -h+c), (w, h-c), (w-c, h), (-w+c, h), (-w, h-c), (-w, -h+c)] if c
                   else [(-w, -h), (w, -h), (w, h), (-w, h)])
        self.loft(look, [[p+(side*x+up*y)*k for x, y in section] for p, k in ((a, 1), (b, taper))], ends=ends)


# -- The file's models ------------------------------------------------------------------------------------------

def level_model(part, stem):
    """The level as the GLB writer takes it."""
    vertices, parts, used, materials = [], [], [], {}
    for (key, glow, night, _), (rows, _, indices) in part.parts.items():
        if not indices:
            continue
        base, _, mark = key.partition('#')
        name = key+('#emission-'+'-'.join(f'{c:g}' for c in glow) if glow else '')+('#night' if night else '')
        at, piece = len(vertices), f'{stem}-lod{part.level}-{len(parts)}'
        parts.append({'id': piece, 'type': 'TRIANGLES', 'indices': [i+at for i in indices]})
        used.append({'meshpartid': piece, 'materialid': name})
        vertices += rows
        entry = plain(name) if base == HELPER else {**material(base, '../../board/'), 'id': name}
        if glow:
            entry['emissive'] = list(glow)
        if night:
            entry['extras'] = {'mmEmission': 'night'}
        if mark == 'paint':
            entry['extras'] = {'mmBuildingPaint': True}
        materials[name] = entry
    assert len(vertices) <= 65535, f'Too many vertices for one level: {len(vertices)}'
    mesh = {'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': [v for row in vertices for v in row], 'parts': parts}
    return {'meshes': [mesh], 'nodes': [{'id': stem+'-shell', 'parts': used}], 'materials': list(materials.values())}


def plain(name):
    return {'id': name, 'diffuse': [1, 1, 1], 'roughness': .7, 'metallic': .1,
            'textures': [{'type': 'DIFFUSE', 'filename': '../../board/textures/'+BUILDINGS+'debug-white.png'}]}


def helper_model(solids):
    """The meshes the game reads and never draws: {node name: (points, triangles[, the place its node stands at])}."""
    meshes, nodes = [], []
    for name, (points, faces, *origin) in solids.items():
        rows, points = [], np.asarray(points, float)-(origin[0] if origin else 0)
        for face in faces:
            a, b, c = (np.asarray(points[i], float) for i in face)
            normal = unit(np.cross(b-a, c-a))
            for q in (a, b, c):
                rows += [*map(float, q), *map(float, normal), .3, .8, .65, 1., q[0]/18, q[1]/18]
        part = f'{name}-0'
        meshes.append({'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': rows,
                       'parts': [{'id': part, 'type': 'TRIANGLES', 'indices': list(range(len(rows)//12))}]})
        nodes.append({'id': name, 'parts': [{'meshpartid': part, 'materialid': HELPER}],
                      **({'translation': [*map(float, origin[0])]} if origin else {})})
    return {'meshes': meshes, 'nodes': nodes, 'materials': [plain(HELPER)]}


# -- What nobody sees -------------------------------------------------------------------------------------------

def directions(tilts, step):
    """Unit vectors to the camera: `tilts` from upright, every `step` degrees round, in degrees."""
    return [(math.sin(t)*math.cos(a+t), math.sin(t)*math.sin(a+t), math.cos(t))
            for t in map(math.radians, tilts) for a in map(math.radians, range(0, 360, step) if t else (0,))]


def drop_hidden(part, below, axis):
    """Takes off the triangles from which no ray leaves the model over the horizon, and gives their number. The first
    `below[finish]` indices of each finish belong to the dish, which is also seen from under it. It repeats every quarter
    turn round `axis`, so a triangle of it goes only with its three twins."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    keys = [key for key, (_, _, indices) in part.parts.items() if indices]
    faces = [np.array(part.parts[key][2]).reshape(-1, 3) for key in keys]
    corners = np.concatenate([np.array(part.parts[key][0])[:, :3][f] for key, f in zip(keys, faces)])
    under = np.concatenate([np.arange(len(f)) < below.get(key, 0)//3 for key, f in zip(keys, faces)])
    normal = np.cross(corners[:, 1]-corners[:, 0], corners[:, 2]-corners[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    longest = np.linalg.norm(corners-np.roll(corners, 1, 1), axis=2).max(1)
    cast = BVHTree.FromPolygons([Vector(p) for p in corners.reshape(-1, 3)], [(3*i, 3*i+1, 3*i+2) for i in range(len(corners))]).ray_cast

    def free(i, samples, ways):
        """Whether a ray leaves from one of triangle i's points: (share of its first edge, of its second, ways to try)."""
        a, b, c = corners[i]
        ways = [Vector(way) for way in ways if normal[i]@np.array(way) > .01]
        return any(cast(Vector(a*(1-u-v)+b*u+c*v+normal[i]*.02), way)[0] is None
                   for u, v, some in samples for way in (ways if some is None else ways[some::5]))
    up, down = directions((54.7, 0, 80, 30, 66, 42, 15, 86, 74, 89), 15), directions((95, 120, 150, 105, 135, 179), 20)
    points = [(u, v, None) for u, v in ((1/3, 1/3), (.04, .04), (.92, .04), (.04, .92), (.48, .48), (.48, .04), (.04, .48),
                                        (.2, .2), (.6, .2), (.2, .6))]
    grid = [(x, y, None) for x in np.arange(.5, 6)/6 for y in np.arange(.5, 6)/6 if x+y < 1]
    seen = np.array([free(i, points+grid if longest[i] > 40 else points, up+(down if under[i] else [])) for i in range(len(corners))])
    # What shows only through a joint a unit wide: the rest once more, a point on every unit, each in a fifth of the ways.
    near, low = directions((54.7, 0), 15)+directions((30, 75), 45), directions((110, 150), 45)
    for i in np.flatnonzero(~seen):
        n = min(70, int(longest[i]/1.1)+2)
        seen[i] = free(i, [((x+.5)/n, (y+.5)/n, (x+2*y) % 5) for x in range(n) for y in range(n-x)], near+(low if under[i] else []))
    dish = np.flatnonzero(under)
    middle, facing = (corners[dish].mean(1)-axis[:3, 3])@axis[:3, :3], normal[dish]@axis[:3, :3]
    tree = KDTree(len(dish))
    for k, p in enumerate(middle):
        tree.insert(p, k)
    tree.balance()
    turn = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])
    twin = np.array([next((k for _, k, _ in tree.find_range(p, .02) if np.linalg.norm(facing[k]-n) < .001), own)
                     for own, (p, n) in enumerate(zip(middle@turn.T, facing@turn.T))])
    mine = seen[dish]
    for _ in range(4):
        mine |= mine[twin]
    seen[dish] = mine
    at = 0
    for key, f in zip(keys, faces):
        kept = f[seen[at:at+len(f)]]
        at += len(f)
        used, new = np.unique(kept, return_inverse=True)
        rows = part.parts[key][0]
        part.parts[key] = [rows[i] for i in used], {}, new.reshape(-1).tolist()
    return int((~seen).sum())
