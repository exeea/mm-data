"""The farm animals: cattle, horses, pigs and poultry. The four-legged ones are grown from low cages (farm_animals.json:
points, triangles by part of the body, eyes), whose outlines the board's layouts were made with: rounded off through the
cage's own points, with coats in natural patches cut into the surface, eyes, and hair where they have it. Hen and rooster
are built up here from body, wings and feathers. Coat colours are colour slots, as the editor recolours them; what shades
a coat (its hollows, dust on the legs, uneven growth) only darkens the slot's own colour.

Run: blender -b --factory-startup --python tools/board-models/farm_animals.py [-- name ...]   (none: all)
Writes data/models/board/scenery/farm/<name>.glb, four levels of detail. 3 units to the metre, heads to +y.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from glb_geometry import write_glb  # noqa: E402
from rematerial import BOARD  # noqa: E402
from sport_courts import ACRYLIC, Mesh, smooth  # noqa: E402

CAGES = json.loads((HERE/'farm_animals.json').read_text(encoding='utf-8'))
HAIR = ACRYLIC  # Near white and matt, with fine strokes: a coat's grain.
GRAIN = 2.2  # Units a repeat of it covers.
SHARES = 1, .34, .10, .032  # Each level's share of the first one's triangles.
EYE = (.05, .04, .035)
SHARP = 'eye', 'horn', 'hoof', 'beak', 'comb'  # Parts whose colour ends at their edge; others of one slot run into each other.
COW = {'horn': ((.70, .64, .52), 0), 'hoof': ((.17, .16, .15), 0), 'nose': ((.44, .36, .33), 0), 'udder': ((.66, .50, .44), 0), 'hide': ((.80, .77, .70), 0)}

BIRD = {'comb': ((.60, .10, .08), 0), 'beak': ((.70, .52, .26), 0), 'leg': ((.68, .50, .24), 0)}


def rgb(text):
    return tuple(int(text[i:i+2], 16)/255 for i in (1, 3, 5))


def slot(name, colour, *presets):
    return {'name': name, 'colour': colour, 'presets': [list(p) for p in presets]}


def horse(coat, mane, muzzle):
    """A horse's parts by its three colours; its colour slots are these where it has any."""
    return {'coat': (rgb(coat), 1), 'mane': (rgb(mane), 2), 'muzzle': (rgb(muzzle), 3), 'hoof': ((.15, .14, .13), 0)}


# Each animal: its parts' colours and colour slots, its patches (part, colour, slot, share of the coat, seed), its slots.
ANIMALS = {
    'cow': (COW, ('hide', rgb('#805224'), 1, .38, 3), [slot('Patches', '#805224', ('Brown', '#805224'), ('Black', '#1f1b16'))]),
    'cow-grazing': (COW, ('hide', rgb('#1f1b16'), 0, .42, 11), []),
    'cow-resting': (COW, ('hide', rgb('#1f1b16'), 0, .46, 23), []),
    'bison': ({'coat': (rgb('#5e3b1f'), 1), 'tail': (rgb('#503219'), 1), 'ruff': (rgb('#3d2614'), 1), 'beard': (rgb('#2e1c0f'), 1), 'horn': ((.42, .38, .32), 0),
               'hoof': ((.12, .11, .10), 0)}, None, [slot('Coat', '#5e3b1f', ('Dark', '#5e3b1f'), ('Light', '#875e33'))]),
    'horse': (horse('#7a381f', '#29130a', '#431f11'), None,
              [slot('Coat', '#7a381f', ('Chestnut', '#7a381f'), ('Dun', '#a38c54'), ('Sorrel', '#965229')),
               slot('Mane and tail', '#29130a', ('Chestnut', '#29130a'), ('Dun', '#2e2414'), ('Sorrel', '#472412')),
               slot('Muzzle', '#431f11', ('Chestnut', '#431f11'), ('Dun', '#5a4d2e'), ('Sorrel', '#532d16'))]),
    'horse-relaxed': (horse('#a36e3b', '#19130b', '#5a3c20'), None,
                      [slot('Coat', '#a36e3b', ('Bay', '#a36e3b'), ('Grey', '#c2c2b8')), slot('Mane and tail', '#19130b', ('Bay', '#19130b'), ('Grey', '#4a4742')),
                       slot('Muzzle', '#5a3c20', ('Bay', '#5a3c20'), ('Grey', '#6b6b65'))]),
    'horse-black-running': (horse('#33322f', '#191816', '#262523'), None, []),
    'horse-brown-running': (horse('#6d4020', '#1a120a', '#3a2412'), None, []),
    'pig': ({'skin': (rgb('#b38f75'), 1), 'snout': (rgb('#9a7460'), 1), 'hoof': ((.22, .19, .17), 0)}, ('skin', rgb('#3b2e24'), 2, .36, 5),
            [slot('Skin', '#b38f75', ('Pink, spotted', '#b38f75'), ('Brown, spotted', '#8f6b52')), slot('Spots', '#3b2e24', ('Pink, spotted', '#3b2e24'), ('Pink', '#b38f75'))]),
    'hen': ({**BIRD, 'body': (rgb('#dedbc9'), 1), 'wing': (rgb('#c4c1b0'), 1), 'tail': (rgb('#bdbaa8'), 1)}, None,
            [slot('Plumage', '#dedbc9', ('White', '#dedbc9'), ('Cream', '#d4ccb0'), ('Buff', '#c2b87d'), ('Ginger', '#a87338'), ('Red', '#964724'), ('Black', '#1f2119'))]),
    'rooster': ({**BIRD, 'body': (rgb('#9c4a1f'), 1), 'wing': (rgb('#793a18'), 2), 'hackle': ((.72, .36, .12), 0), 'tail': ((.09, .15, .15), 0)}, None,
                [slot('Plumage', '#9c4a1f', ('Red', '#9c4a1f'), ('Golden', '#b3a166'), ('Black', '#1c1f1c')),
                 slot('Wings', '#793a18', ('Red', '#793a18'), ('Golden', '#8b7d50'), ('Black', '#161816'))]),
    'pig-brown-resting': ({'skin': (rgb('#8f6b52'), 0), 'snout': (rgb('#73523e'), 0), 'hoof': ((.22, .19, .17), 0)}, None, []),
}


# The legs an animal at rest has folded under it, half (width, height) at each point of a leg: (part, path, sizes).
LYING = {
    'cow-resting': [
        ('hide', [(-1.0, 1.5, .8), (-1.2, 2.5, .62), (-1.2, 3.45, .5), (-1.12, 3.7, .36)], [(.5, .7), (.46, .5), (.36, .38), (.2, .24)]),  # Kneeling on its left,
        ('hide', [(-1.05, 3.6, .24), (-.95, 2.7, .22), (-.9, 2.0, .2)], [.24, .19, .2]),
        ('hoof', [(-.9, 2.05, .2), (-.88, 1.6, .17)], [.2, .16]),
        ('hide', [(1.0, 1.7, .8), (1.3, 2.9, .55), (1.4, 3.9, .38), (1.42, 5.0, .22)], [(.5, .7), (.42, .46), (.33, .34), .19]),  # the right one stretched out.
        ('hoof', [(1.42, 4.95, .21), (1.43, 5.5, .17)], [.21, .17]),
        ('hide', [(-1.2, -5.7, 1.2), (-1.75, -4.4, 1.15), (-2.05, -3.0, .85), (-2.05, -2.3, .5)], [(.3, .7), (.62, 1.15), (.5, .8), (.2, .4)]),  # Hind legs out to its left.
        ('hide', [(-2.05, -2.5, .42), (-2.35, -3.7, .4), (-2.45, -5.0, .34)], [(.28, .36), (.28, .34), (.24, .28)]),
        ('hide', [(-2.42, -5.0, .3), (-2.6, -3.9, .22), (-2.6, -3.0, .2)], [.24, .17, .19]),
        ('hoof', [(-2.6, -3.05, .2), (-2.55, -2.55, .17)], [.2, .16]),
        ('hide', [(1.5, -5.6, 1.3), (1.75, -4.2, 1.2), (1.7, -2.9, .8)], [(.3, .7), (.5, 1.05), (.2, .5)]),
        ('hide', [(.35, -6.7, 1.2), (.75, -6.95, .35), (1.5, -6.6, .14), (2.1, -6.0, .1)], [.12, .11, .16, 0])],  # Its tail.
    'pig-brown-resting': [
        ('skin', [(-.85, 1.0, .6), (-1.05, 1.9, .4), (-1.05, 2.8, .22)], [(.4, .5), (.3, .34), .17]),
        ('hoof', [(-1.05, 2.75, .2), (-1.05, 3.2, .14)], [.18, .13]),
        ('skin', [(.9, 1.0, .6), (1.15, 1.8, .4), (1.2, 2.6, .22)], [(.4, .5), (.3, .34), .17]),
        ('hoof', [(1.2, 2.55, .2), (1.2, 3.0, .14)], [.18, .13]),
        ('skin', [(-1.0, -3.7, .8), (-1.2, -2.8, .75), (-1.3, -1.9, .5), (-1.3, -1.5, .3)], [(.25, .5), (.5, .75), (.4, .5), (.15, .2)]),
        ('skin', [(-1.35, -3.0, .26), (-1.65, -2.2, .22), (-1.65, -1.5, .19)], [.26, .2, .17]),
        ('hoof', [(-1.65, -1.55, .19), (-1.63, -1.1, .14)], [.18, .13]),
        ('skin', [(1.1, -3.7, .8), (1.3, -2.8, .7), (1.35, -1.9, .4)], [(.25, .5), (.45, .7), (.2, .3)])]}


# -- Bodies -----------------------------------------------------------------------------------------

class Body:
    """An animal's surface as it is built: a mesh whose faces carry the number of their part."""

    def __init__(self):
        self.bm, self.parts = bmesh.new(), []

    def part(self, name):
        if name not in self.parts:
            self.parts.append(name)
        return self.parts.index(name)

    def face(self, verts, name):
        try:
            face = self.bm.faces.new(verts)
        except ValueError:  # Already there.
            return
        face.material_index, face.smooth = self.part(name), True

    def tube(self, name, path, sizes, sides=6, across=None, ragged=None):
        """A round part along a path, `sizes` its half width and half height at each point (0: a tip); `across` is the
        direction its widths go; `ragged`, a source of chance, makes it a hank of hair: pleated, its end uneven."""
        points = [Vector(p) for p in path]
        last = None
        for i, (p, size) in enumerate(zip(points, sizes)):
            wide, tall = size if isinstance(size, tuple) else (size, size)
            along = (points[min(i+1, len(points)-1)]-points[max(i-1, 0)]).normalized()
            side = Vector(across or ((1, 0, 0) if abs(along.x) < .9 else (0, 1, 0)))
            side = (side-along*side.dot(along)).normalized()
            up = side.cross(along)
            ring = []
            for k in range(sides if wide else 1):
                deep = ragged.uniform(.72, 1.18) if ragged and i else 1
                end = along*ragged.uniform(-.45, .30) if ragged and i == len(points)-1 else Vector()
                ring.append(self.bm.verts.new(p+end+(side*wide*math.cos(math.tau*k/sides)+up*tall*math.sin(math.tau*k/sides))*deep))
            if last:
                for k in range(sides):
                    a, b = last[k % len(last)], last[(k+1) % len(last)]
                    c, d = ring[(k+1) % len(ring)], ring[k % len(ring)]
                    self.face([v for j, v in enumerate((a, d, c, b)) if v not in (a, d, c, b)[:j]], name)
            elif len(ring) > 1:
                self.face(ring, name)
            last = ring
        if len(last) > 1:
            self.face(last[::-1], name)

    def ball(self, name, centre, half, sides=8, rows=5):
        """An ellipsoid about a point."""
        x, y, z = centre
        steps = [math.pi*i/rows for i in range(rows+1)]
        self.tube(name, [(x, y, z-half[2]*math.cos(a)) for a in steps], [(half[0]*math.sin(a), half[1]*math.sin(a)) if 0 < i < rows else 0 for i, a in enumerate(steps)], sides, (1, 0, 0))

    def feather(self, name, path, wide, side):
        """A flat feather along a path, `wide` at its broadest, seen from both sides."""
        points, side = [Vector(p) for p in path], Vector(side).normalized()
        rows = []
        for i, p in enumerate(points):
            t = i/(len(points)-1)
            half = side*wide/2*(.45+.55*math.sin(math.pi*min(1, t*1.25)) if t < 1 else .25)
            rows.append([self.bm.verts.new(p+half*s) for s in (-1, 1)])
        for (a, b), (c, d) in zip(rows, rows[1:]):
            self.face((a, b, d, c), name)
        back = [[self.bm.verts.new(v.co-side.cross(points[-1]-points[0]).normalized()*.03) for v in row] for row in rows]
        for (a, b), (c, d) in zip(back, back[1:]):
            self.face((c, d, b, a), name)


def rounded(cage):
    """A cage's body: its triangles joined to quads, subdivided once, the surface drawn back out to the cage's points."""
    bm = bmesh.new()
    verts = [bm.verts.new(p) for p in cage['points']]
    for a, b, c, part in cage['faces']:
        if len({a, b, c}) == 3:
            try:
                bm.faces.new((verts[a], verts[b], verts[c])).material_index = part
            except ValueError:
                pass
    bmesh.ops.join_triangles(bm, faces=bm.faces[:], cmp_materials=True, angle_face_threshold=math.radians(42), angle_shape_threshold=math.radians(60))
    mesh = bpy.data.meshes.new('cage')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('cage', mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.modifiers.new('round', 'SUBSURF').levels = 1
    target = np.array([v.co for v in mesh.vertices])
    drawn = target.copy()
    count = len(target)
    for _ in range(6):
        shown = evaluated(obj)
        got = np.array([v.co for v in shown.vertices])[:count]
        drawn += .55*(target-got)
        mesh.vertices.foreach_set('co', (.8*drawn+.2*target).ravel())
        mesh.update()
    body = Body()
    body.parts = list(cage['parts'])
    body.bm.from_mesh(evaluated(obj))
    for face in body.bm.faces:
        face.smooth = True
    bpy.data.objects.remove(obj)
    return body


def evaluated(obj):
    bpy.context.view_layer.update()
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()


def patched(body, part, share, seed, long, high):
    """Cuts the patches of a coat into its surface: big ones with a few small, their edges frayed like hair."""
    bm, old, new = body.bm, body.part(part), body.part('patch')
    offset = Vector((seed*7.3, seed*3.1, seed*1.7))
    scale = high/2.7

    def field(co):
        value = noise.noise(co/scale+offset)+.22*noise.noise(co/(scale*.3)+offset)+.13*noise.noise(co/(scale*.11)+offset)
        return value-.55*smooth(.42, .12, co.z/high)  # Pale legs and belly.
    levels = sorted(field(f.calc_center_median()) for f in bm.faces if f.material_index == old)
    limit = levels[int(len(levels)*(1-share))]
    for shortest in (.075*long, .05*long):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        crossed = [e for e in bm.edges if e.calc_length() > shortest and any(f.material_index == old for f in e.link_faces)
                   and (field(e.verts[0].co) > limit) != (field(e.verts[1].co) > limit)]
        bmesh.ops.subdivide_edges(bm, edges=crossed, cuts=1)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    value = {v: field(v.co)-limit for v in bm.verts}
    for edge in list(bm.edges):
        a, b = edge.verts
        if value[a]*value[b] < 0 and any(f.material_index == old for f in edge.link_faces):
            t = value[a]/(value[a]-value[b])
            if .12 < t < .88:
                _, middle = bmesh.utils.edge_split(edge, a, t)
                value[middle] = 0
            else:  # A corner this near to the edge is on it.
                value[a if t < .5 else b] = 0
    for face in list(bm.faces):
        cut = [v for v in face.verts if value[v] == 0]
        if len(cut) == 2 and not any(set(e.verts) == set(cut) for e in face.edges):
            bmesh.utils.face_split(face, *cut)
    for face in bm.faces:
        if face.material_index == old and sum(value[v] for v in face.verts) > 0:
            face.material_index = new


def eyes(body, places, size):
    for x, y, z in places:
        body.ball('eye', (x, y, z), (size*.8, size, size*.85), 7, 4)


def ruffle(body, names, by, size):
    """Shaggy hair: the parts' surface pushed in and out along itself in strands that hang down."""
    numbers = {body.part(name) for name in names}
    body.bm.normal_update()
    for v in body.bm.verts:
        if any(f.material_index in numbers for f in v.link_faces):
            v.co += v.normal*by*noise.noise(Vector((v.co.x, v.co.y, v.co.z*.35))/size)


def mane(body, rng, blown):
    """A horse's mane: a sheet of hair from the crest of its neck down its right side, `blown` back by its pace."""
    number = body.part('mane')
    crest = {}
    for face in body.bm.faces:
        if face.material_index == number:
            c = face.calc_center_median()
            if c.y > 0:
                k = round((c.y+c.z)/.42)
                if k not in crest or c.z-abs(c.x) > crest[k].z-abs(crest[k].x):
                    crest[k] = c.copy()
    line = curve([crest[k] for k in sorted(crest)], 2)
    tree = BVHTree.FromBMesh(body.bm)
    rows = []
    for i, c in enumerate(line):
        long, row = (1.0 if i % 2 else 1.45)*rng.uniform(.85, 1.15), []
        for t, off in ((-.18, .02), (0, .20), (.35, .17), (.7, .13), (1, .01)):
            hit, normal, _, _ = tree.find_nearest(Vector(c)+Vector((.62, -blown*max(t, 0), -.72 if t > 0 else 0))*long*t)
            row.append(body.bm.verts.new(hit+normal*off))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            body.face((a[k], a[k+1], b[k+1], b[k]), 'mane')


def shag(body, rng):
    """A bison's long hair: its beard, the mop between its horns, and the hair of its shoulders over the forelegs."""
    ruffle(body, ('ruff', 'beard'), .30, .42)
    body.tube('beard', [(0, 4.35, 4.2), (0, 4.45, 3.2), (0, 4.35, 2.3), (0, 4.2, 1.5)], [(.70, .95), (.66, .80), (.44, .55), (.14, .16)], 9, ragged=rng)
    body.tube('beard', [(0, 4.45, 5.35), (0, 4.85, 5.0), (0, 5.12, 4.45)], [(.62, .42), (.52, .30), (.26, .12)], 9, ragged=rng)
    for x in (-1, 1):
        body.tube('ruff', [(x*1.15, 1.35, 4.4), (x*1.12, 1.4, 3.2), (x*1.08, 1.4, 2.2), (x*1.05, 1.4, 1.5)], [(.80, 1.25), (.74, 1.05), (.58, .80), (.36, .48)], 11, ragged=rng)
    body.tube('ruff', [(0, 2.9, 4.6), (0, 2.8, 3.5), (0, 2.6, 2.7), (0, 2.5, 2.2)], [(1.1, 1.0), (.95, .85), (.6, .55), (.25, .25)], 10, ragged=rng)


def grown(name, rng):
    """A four-legged animal's near level."""
    cage = CAGES[name]
    body = rounded(cage)
    legs, box = LYING.get(name, ()), np.array(cage['points'])
    for part, path, sizes in legs:
        body.tube(part, path, sizes, 7)
        box = np.vstack([box, path])
    if name == 'bison':
        shag(body, rng)
    if name.startswith('horse'):
        ruffle(body, ('mane',), .16, .35)
        mane(body, rng, 1.1 if 'running' in name else .3)
    eyes(body, cage['eyes'], .12 if name.startswith('pig') else .17)
    fit(body.bm, box)
    if ANIMALS[name][1]:
        part, _, _, share, seed = ANIMALS[name][1]
        patched(body, part, share, seed, *np.ptp(box, 0)[1:])
    return body


def curve(points, steps):
    """A smooth line through points of any dimension."""
    p = np.array([points[0], *points, points[-1]], float)
    line = [.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3)
            for i in range(1, len(p)-2) for t in np.linspace(0, 1, steps, endpoint=False)]
    return [*line, p[-1]]


# A bird's body from its tail's root over the back and breast up the neck to its head: y, z, half width, half height.
TRUNK = [(-1.62, 2.95, .16, .22), (-1.25, 2.68, .52, .52), (-.65, 2.34, .84, .86), (.05, 2.10, .96, 1.02), (.70, 2.12, .88, 1.00), (1.16, 2.50, .66, .78),
         (1.34, 3.02, .46, .54), (1.44, 3.48, .38, .42), (1.62, 3.86, .40, .40), (1.90, 3.94, .32, .32), (2.10, 3.92, .14, .16)]


def bird(rooster):
    """A hen or a rooster: a plump trunk, folded wings under rows of feathers, a fan or a plume of a tail."""
    body = Body()
    trunk = curve(TRUNK, 3)
    body.tube('body', [(0, y, z) for y, z, _, _ in trunk], [(w, h) for _, _, w, h in trunk], 16, (1, 0, 0))
    if rooster:
        neck = body.part('hackle')
        for face in body.bm.faces:
            c = face.calc_center_median()
            if c.y > .95 and c.z > 2.75+.12*math.sin(9*c.x):
                face.material_index = neck
        for i in range(18):  # Its hackles hang over the breast and back.
            a = math.tau*i/18
            x, y = .52*math.sin(a), 1.26+.50*math.cos(a)
            body.feather('hackle', [(x*.8, y*.98, 3.3), (x*1.12, y+.10*math.cos(a), 2.95), (x*1.5, y+.24*math.cos(a), 2.52)], .26, (math.cos(a), -math.sin(a), 0))
    for side in (-1, 1):
        body.ball('wing', (side*.90, .05, 2.24), (.24, 1.0, .62), 10, 6)
        for row, (y, z, long, count) in enumerate(((-.05, 2.62, 1.15, 3), (.1, 2.34, 1.45, 4), (.15, 2.02, 1.55, 4))):
            for k in range(count):
                start = (side*(1.02+.03*row-.02*k), y-.30*k, z-.05*k)
                body.feather('wing', [start, (side*(1.12-.03*k), y-.30*k-long*.4, z-.06*k-.10), (side*(1.0-.09*k), y-.30*k-long*.8, z-.05*k-.10+.12*row)], .40, (side*.25, .12, 1))
    if rooster:
        for k in range(12):
            spread, lift = (k % 4-1.5)*.16, (1.35, .95, .5)[k//4]
            body.feather('tail', [(spread*.5, -1.35, 2.75), (spread*1.3, -1.85, 3.0+lift*.62), (spread*2.0, -2.30, 2.86+lift*.62), (spread*2.6, -2.55, 2.30+lift*.45)], .36, (1, 0, spread))
    for k in range(7 if rooster else 9):
        t = (k/(6 if rooster else 8)-.5)*2
        body.feather('tail', [(t*.22, -1.30, 2.72), (t*.55, -2.0, 3.0+.12*(1-t*t)), (t*.92, -2.55, 3.05+.16*(1-t*t))], .46, (1, 0, -t*.6))
    tall = 1.0 if rooster else .82  # The comb: five points along the crown.
    for k, high in enumerate((.26, .44, .50, .42, .28)):
        y = 1.46+k*.16
        body.tube('comb', [(0, y, 4.10+.03*k), (0, y-.02, 4.22+high*tall*.4), (0, y-.08, 4.20+high*tall)], [(.07, .12), (.055, .085), 0], 6, (1, 0, 0))
    for side in (-1, 1):
        body.ball('comb', (side*.10, 2.10, 3.52-.06*tall), (.07, .12, .24*tall), 6, 4)
        body.ball('comb', (side*.315, 1.86, 3.88), (.05, .20, .19), 8, 4)
        body.ball('eye', (side*.36, 1.88, 3.96), (.045, .075, .075), 7, 4)
        x = side*.44
        body.tube('body', [(side*.38, .15, 1.75), (x, .16, 1.25), (x, .14, .92)], [(.36, .44), (.26, .30), (.12, .13)], 8, (1, 0, 0))
        body.tube('leg', [(x, .14, 1.0), (x, .10, .55), (x, .12, .10)], [.10, .085, .10], 6)
        for tx, ty in ((-.42, .82), (0, 1.0), (.42, .82), (.04, -.52)):
            body.tube('leg', [(x, .12, .10), (x+tx*.55, .12+ty*.55, .12), (x+tx, .12+ty, .03)], [.075, .065, .025], 5)
    body.tube('beak', [(0, 2.0, 3.86), (0, 2.34, 3.86), (0, 2.68, 3.72)], [(.15, .15), (.10, .11), 0], 7, (1, 0, 0))
    return body


def fit(bm, points):
    """Scales a body to the box of the given points, on the ground."""
    low, high = points.min(axis=0), points.max(axis=0)
    now = np.array([v.co for v in bm.verts])
    a, b = now.min(axis=0), now.max(axis=0)
    for v in bm.verts:
        v.co = Vector((np.array(v.co)-a)/(b-a)*(high-low)+low)


# -- Levels -----------------------------------------------------------------------------------------

def lighter(bm, share):
    """A body with a share of its triangles, in the same box."""
    mesh = bpy.data.meshes.new('level')
    bm.to_mesh(mesh)
    obj = bpy.data.objects.new('level', mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.modifiers.new('fewer', 'DECIMATE').ratio = share
    small = bmesh.new()
    small.from_mesh(evaluated(obj))
    bpy.data.objects.remove(obj)
    fit(small, np.array([v.co for v in bm.verts]))
    return small


DIRECTIONS = [Vector((math.sqrt(1-z*z)*math.cos(i*2.39996), math.sqrt(1-z*z)*math.sin(i*2.39996), z)) for i in range(26) for z in ((i+.5)/26,)]


def shade(tree, co, normal, high):
    """How light a coat is at a point: darker in its hollows and underneath, dusty at the feet, growing unevenly."""
    turn = Vector((0, 0, 1)).rotation_difference(normal)
    open_ = sum(tree.ray_cast(co+normal*.03, turn @ d, high*.45)[0] is None for d in DIRECTIONS)/len(DIRECTIONS)
    growth = .5+.6*noise.noise(co/1.1)+.6*noise.noise(Vector((co.x, co.y, co.z*.4))/.30)
    return (.52+.48*open_)*(.78+.22*growth)*(.93+.07*normal.z)*(.82+.18*smooth(0, .22, co.z/high))


def level(body, bm, looks, tree, near, high):
    """A level's triangles: each face of its nearest part's colour and slot, its corners shaded by the near level."""
    mesh = Mesh()
    bm.normal_update()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tones = {v: shade(tree, v.co, v.normal, high) for v in bm.verts}
    kinds = {face: body.parts[face.material_index if bm is body.bm else near[tree.find_nearest(face.calc_center_median())[2]]] for face in bm.faces}

    def coat(v, kind):
        """The part's colour at a corner, half the neighbour's where two run into each other, in its shade."""
        colour, number = looks[kind]
        if kind not in SHARP:
            meeting = [looks[k][0] for k in (kinds[f] for f in v.link_faces) if k not in SHARP and looks[k][1] == number]
            colour = [sum(c)/len(c) for c in zip(*meeting)]
        return tuple(min(1, c*(1 if kind == 'eye' else tones[v])) for c in colour)
    # Hair breaks up the light that a smooth hide would throw back.
    lies = {v: (v.normal+.22*noise.noise_vector(v.co/.33)).normalized() for v in bm.verts}
    for face in bm.faces:
        n = [abs(v) for v in face.normal]
        lay = [lambda p: (p.y/GRAIN, p.z/GRAIN), lambda p: (p.z/GRAIN, p.x/GRAIN), lambda p: (p.y/GRAIN, p.x/GRAIN)][n.index(max(n))]
        mesh.triangle(HAIR, [tuple(v.co) for v in face.verts], [coat(v, kinds[face]) for v in face.verts], [lay(v.co) for v in face.verts],
                      looks[kinds[face]][1], [tuple(lies[v]) for v in face.verts])
    return mesh


def build(name):
    if name in CAGES:
        body = grown(name, random.Random(name))
    else:
        maker, box = POULTRY[name]
        body = maker()
        fit(body.bm, np.array(box))
    looks, patches, slots = ANIMALS[name]
    looks = {**looks, 'eye': (EYE, 0), **({'patch': patches[1:3]} if patches else {})}
    if not slots:
        looks = {part: (colour, 0) for part, (colour, _) in looks.items()}
    bmesh.ops.triangulate(body.bm, faces=body.bm.faces[:])
    body.bm.normal_update()
    tree, near, high = BVHTree.FromBMesh(body.bm), [f.material_index for f in body.bm.faces], max(v.co.z for v in body.bm.verts)
    levels, counts = {}, []
    for number, share in enumerate(SHARES):
        bm = body.bm if not number else lighter(body.bm, share)
        mesh = level(body, bm, looks, tree, near, high)
        levels[number] = mesh.model(f'{name}-{number}')
        counts.append(mesh.triangles())
    folder = Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else BOARD/'scenery/farm'
    write_glb(folder/f'{name}.glb', levels=levels, **({'extras': {'mmColourSlots': slots}} if slots else {}))
    print('RESULT', name, 'triangles', *counts)


# The birds, and the box each stands in.
POULTRY = {'hen': (lambda: bird(False), [(-1.21, -2.57, 0), (1.21, 2.68, 4.64)]), 'rooster': (lambda: bird(True), [(-1.21, -2.60, 0), (1.21, 2.68, 4.73)])}

if __name__ == '__main__':
    wanted = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in ANIMALS:
        if not wanted or name in wanted:
            build(name)
