"""Finds and separates faces of one model that lie in the same plane, overlap and look different.

Two such faces compete for the same depth, and the board shows them flickering as the camera moves.

    python tools/face_overlaps.py [--fix] [part of a path ...]

Without a path it reads every board and building model. --fix lifts the smaller face of each pair out of the larger one,
in the files themselves. Run it after a build script has written its models. Only faces that a camera can reach count:
a joint buried in a wall is left alone.
"""
import json
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

MODELS = Path(__file__).resolve().parents[1] / 'data/models'
# Model units, of which 83.125 make a hex. Faces closer than GAP flicker. LIFT is about 2 cm. An overlap below SMALLEST
# covers a pixel or two at the closest zoom, and lifting it would only crease a curved panel.
GAP, LIFT = .02, .05
SMALLEST = .003
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
# The pieces of a kit, and the storeys of a wall or turret, share an origin and are not drawn over one another.
SEPARATE = re.compile(r'-pieces|walls/|turrets/|/standard/|fuel_tanks|rocks/loose|/debug/')
# From overhead, and eight ways round at three heights (glTF, Y up).
VIEWS = np.array([[0, 1, 0]] + [[np.cos(a)*np.cos(e), np.sin(e), np.sin(a)*np.cos(e)]
                                for e in (.18, .62, 1.05) for a in np.arange(8)*np.pi/4 + .13])


def view(doc, blob, index):
    """An accessor's stored values, as a writable view of the file's own bytes."""
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    kind = np.dtype(TYPES[a['componentType']])
    width = WIDTHS[a['type']]
    return np.ndarray((a['count'], width), kind, blob, v.get('byteOffset', 0) + a.get('byteOffset', 0),
                      (v.get('byteStride') or kind.itemsize*width, kind.itemsize))


def values(doc, blob, index):
    x = view(doc, blob, index)
    return x/np.iinfo(x.dtype).max if doc['accessors'][index].get('normalized') else x.astype(float)


def matrix(node):
    if 'matrix' in node:
        return np.array(node['matrix'], float).reshape(4, 4).T
    x, y, z, w = node.get('rotation', [0, 0, 0, 1])
    m = np.eye(4)
    m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                          [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*node.get('scale', [1, 1, 1])
    m[:3, 3] = node.get('translation', [0, 0, 0])
    return m


class Faces:
    """The triangles that the board draws together: one level of a model, or one piece of a kit's level."""

    def __init__(self, doc, blob, parts):
        points, colours, uvs, materials, owners, vertices, turns = [], [], [], [], [], [], []
        for primitive, m in parts:
            at = primitive['attributes']
            p = values(doc, blob, at['POSITION'])@m[:3, :3].T + m[:3, 3]
            i = (view(doc, blob, primitive['indices']).ravel().astype(int) if 'indices' in primitive
                 else np.arange(len(p))).reshape(-1, 3)
            c = values(doc, blob, at['COLOR_0'])[:, :3] if 'COLOR_0' in at else np.ones((len(p), 3))
            u = values(doc, blob, at['TEXCOORD_0']) if 'TEXCOORD_0' in at else np.zeros((len(p), 2))
            points.append(p[i]), colours.append(c[i]), uvs.append(u[i]), vertices.append(i)
            materials.append(np.full(len(i), primitive.get('material', -1)))
            owners.append(np.full(len(i), at['POSITION']))
            turns.append(np.broadcast_to(np.linalg.inv(m[:3, :3]), (len(i), 3, 3)))
        self.p, self.colour, self.uv, self.vertex, self.material, self.owner, self.turn = map(
            np.concatenate, (points, colours, uvs, vertices, materials, owners, turns))
        n = np.cross(self.p[:, 1]-self.p[:, 0], self.p[:, 2]-self.p[:, 0])
        area = np.linalg.norm(n, axis=1)
        keep = np.flatnonzero(area > 2e-4)
        keep = keep[np.argsort(self.p[keep, :, 0].min(1))]
        for name in ('p', 'colour', 'uv', 'vertex', 'material', 'owner', 'turn'):
            setattr(self, name, getattr(self, name)[keep])
        self.area, self.order = area[keep]/2, keep
        self.n = n[keep]/area[keep, None]
        looks = doc.get('materials', [])
        self.both = np.array([k >= 0 and looks[k].get('doubleSided', False) for k in self.material], bool)
        self.glass = np.array([k >= 0 and looks[k].get('alphaMode') == 'BLEND' for k in self.material], bool)

    def candidates(self):
        """Pairs facing one way within a few gaps of one plane, whose outlines overlap in it."""
        low, high = self.p.min(1)-GAP, self.p.max(1)+GAP
        end = np.searchsorted(low[:, 0], high[:, 0], 'right')
        first, second = [], []
        for i in range(len(self.p)):
            j = np.arange(i+1, end[i])
            dot = self.n[i+1:end[i]]@self.n[i]
            j = j[(dot > .9994) | ((dot < -.9994) & (self.both[i+1:end[i]] | self.both[i]))]
            j = j[((low[j, 1:] < high[i, 1:]) & (high[j, 1:] > low[i, 1:])).all(1)]
            if len(j):
                j = j[np.abs((self.p[j]-self.p[i, 0])@self.n[i]).min(1) < 4*GAP]
                first.append(np.full(len(j), i)), second.append(j)
        if not first:
            return []
        i, j = np.concatenate(first), np.concatenate(second)
        axis = np.eye(3)[np.argmin(np.abs(self.n[i]), 1)]
        x = np.cross(self.n[i], axis)
        x /= np.linalg.norm(x, axis=1)[:, None]
        plane = np.stack([x, np.cross(self.n[i], x)], 2)
        a, b = (self.p[i]-self.p[i, :1])@plane, (self.p[j]-self.p[i, :1])@plane
        keep = np.ones(len(i), bool)
        for t in (a, b):
            for k in range(3):
                e = t[:, (k+1) % 3]-t[:, k]
                n = np.c_[-e[:, 1], e[:, 0]]/np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
                pa, pb = (a*n[:, None]).sum(2), (b*n[:, None]).sum(2)
                keep &= np.minimum(pa.max(1), pb.max(1))-np.maximum(pa.min(1), pb.min(1)) > .012
        return zip(i[keep], j[keep], a[keep], b[keep])

    def overlaps(self):
        """(area, gap, place, first, second) of every visible overlap that looks different, largest first."""
        found = []
        for i, j, a, b in self.candidates():
            area, centre = shared(a, b)
            if area < SMALLEST:
                continue
            wa, wb = weights(a, centre), weights(b, centre)
            gap = abs((wb@self.p[j]-self.p[i, 0])@self.n[i])
            if gap > GAP:
                continue
            if self.material[i] == self.material[j] and np.abs(wa@self.colour[i]-wb@self.colour[j]).max() < .012:
                shift = wa@self.uv[i]-wb@self.uv[j]
                if np.abs(shift-np.round(shift)).max() < .004:
                    continue
            found.append((area, gap, wa@self.p[i], i, j))
        found.sort(key=lambda r: -r[0])
        return [r for r, seen in zip(found, self.visible(found)) if seen] if found else found

    def visible(self, found):
        points = np.array([r[2] for r in found])
        i, j = np.array([r[3] for r in found]), np.array([r[4] for r in found])
        normals, both = self.n[i], self.both[i] | self.both[j]
        t = self.p[~self.glass]
        e1, e2 = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
        seen = np.zeros(len(points), bool)
        for d in VIEWS:
            facing = normals@d
            todo = np.flatnonzero(~seen & ((facing > .08) | (both & (np.abs(facing) > .08))))
            if not len(todo):
                continue
            h = np.cross(d, e2)
            det = (e1*h).sum(1)
            ok = np.abs(det) > 1e-9
            o, h, det, f1, f2 = t[ok, 0], h[ok]/det[ok, None], det[ok], e1[ok], e2[ok]
            for part in np.array_split(todo, len(todo)*len(o)//2_000_000+1):
                # u, v and the distance along the ray are linear in the point.
                q = points[part]+d*2.5*GAP
                u = q@h.T-(o*h).sum(1)
                g = np.cross(f1, d)/det[:, None]
                v = q@g.T-(o*g).sum(1)
                k = np.cross(f1, f2)/det[:, None]
                far = q@k.T-(o*k).sum(1)
                seen[part] = ~((u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6) & (far > 0)).any(1)
        return seen

    def panels(self, found=()):
        """Number the flat panels: triangles of one plane that meet along an edge from either side."""
        _, corner = np.unique(np.round(self.p.reshape(-1, 3), 3), axis=0, return_inverse=True)
        corner = corner.reshape(-1, 3)
        edges = {}
        for k, c in enumerate(corner):
            for e in range(3):
                edges.setdefault((c[e], c[(e+1) % 3]), []).append(k)
        panel = self.joined(edges, np.zeros(len(corner), bool))
        # Panels that overlap can still share corners: a cap on a pipe's end, or two copies of one plate. Then only
        # triangles of one look meet, each with the nearest in the order they were built.
        folded = {panel[r[3]] for r in found if panel[r[3]] == panel[r[4]]}
        return corner, self.joined(edges, np.isin(panel, list(folded))) if folded else panel

    def joined(self, edges, strict):
        parent = list(range(len(strict)))

        def root(k):
            while parent[k] != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k

        for (a, b), here in edges.items():
            for i in here if a < b else ():
                there = [j for j in edges.get((b, a), ()) if self.n[i]@self.n[j] > .9994]
                if strict[i]:
                    there = [j for j in there if self.material[i] == self.material[j]
                             and np.abs(self.colour[i, 0]-self.colour[j, 0]).max() < .012]
                    there = sorted(there, key=lambda j: abs(int(self.order[i])-int(self.order[j])))[:1]
                for j in there:
                    parent[root(i)] = root(j)
        return np.array([root(k) for k in range(len(parent))])

    def lift(self, found):
        """{(accessor, vertex): shift in its own coordinates} that raises each smaller panel over the larger ones."""
        corner, panel = self.panels(found)
        size = np.bincount(panel, self.area, len(panel))
        rivals = {}
        for _, _, _, i, j in found:
            a, b = panel[i], panel[j]
            if a != b:
                rivals.setdefault(a, set()).add(b), rivals.setdefault(b, set()).add(a)
        step = {}
        for a in sorted(rivals, key=lambda k: (-size[k], k)):
            step[a] = 1+max((step[b] for b in rivals[a] if b in step), default=-1)
        members = {}
        for k, a in enumerate(panel):
            if step.get(a):
                members.setdefault(a, []).append(k)
        around = {}
        for k, c in enumerate(corner):
            for e in c:
                around.setdefault(e, []).append(k)
        shifts = {}
        for a, triangles in members.items():
            n = self.n[triangles[0]]
            for c in {c for k in triangles for c in corner[k]}:
                for k in around[c]:
                    # The panel takes its sides along. Whatever else lies in its plane stays.
                    if panel[k] == a or abs(self.n[k]@n) < .98:
                        for e in np.flatnonzero(corner[k] == c):
                            shifts.setdefault((self.owner[k], self.vertex[k, e]), {})[a] = self.turn[k]@(n*LIFT*step[a])
        return {key: sum(each.values()) for key, each in shifts.items()}


def shared(a, b):
    """The overlap of two triangles in the plane: its area and its centre."""
    shape = [tuple(q) for q in a]
    turn = np.sign((b[1, 0]-b[0, 0])*(b[2, 1]-b[0, 1])-(b[1, 1]-b[0, 1])*(b[2, 0]-b[0, 0]))
    for i in range(3):
        o, e = b[i], b[(i+1) % 3]
        cut = []
        for k, q in enumerate(shape):
            r = shape[k-1]
            d, f = (turn*((e[0]-o[0])*(s[1]-o[1])-(e[1]-o[1])*(s[0]-o[0])) for s in (r, q))
            if (d < 0) != (f < 0):
                t = d/(d-f)
                cut.append((r[0]+t*(q[0]-r[0]), r[1]+t*(q[1]-r[1])))
            if f >= 0:
                cut.append(q)
        shape = cut
        if len(shape) < 3:
            return 0, None
    x, y = np.array(shape).T
    return abs(x@np.roll(y, -1)-y@np.roll(x, -1))/2, np.array([x.mean(), y.mean()])


def weights(t, p):
    u, v = np.linalg.lstsq(np.c_[t[1]-t[0], t[2]-t[0]], p-t[0], rcond=None)[0]
    return np.array([1-u-v, u, v])


def load(path):
    data = path.read_bytes()
    size = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20+size]), bytearray(data[28+size:])


def save(path, doc, blob):
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' '*(-len(text) % 4)
    path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28+len(text)+len(blob), len(text), 0x4E4F534A) + text
                     + struct.pack('<II', len(blob), 0x004E4942) + blob)


def groups(path, doc):
    """{name: [(primitive, matrix)]} of what the board draws together."""
    result = {}

    def collect(index, m, into):
        node = doc['nodes'][index]
        m = m@matrix(node)
        if 'mesh' in node:
            into.extend((p, m) for p in doc['meshes'][node['mesh']]['primitives'] if p.get('mode', 4) == 4)
        for child in node.get('children', []):
            collect(child, m, into)

    separate = SEPARATE.search(path.as_posix())
    for index in doc['scenes'][doc.get('scene', 0)]['nodes']:
        node = doc['nodes'][index]
        name = node.get('name', '')
        if name == 'building_volumes':
            continue
        if separate and node.get('children'):
            for child in node['children']:
                collect(child, matrix(node), result.setdefault(doc['nodes'][child].get('name', ''), []))
        else:
            level = re.search(r'-lod\d$', name)
            collect(index, np.eye(4), result.setdefault(level[0][1:] if level else name, []))
    return {name: parts for name, parts in result.items() if parts}


def check(path, fix=False):
    """[(group, overlap area, count, place of the largest, materials)] still in the file, after an optional repair."""
    doc, blob = load(path)
    looks = [m.get('name', '?').split('/')[-1] for m in doc.get('materials', [])] + ['-']
    left, changed = [], False
    for name, parts in groups(path, doc).items():
        for attempt in range(5 if fix else 1):
            faces = Faces(doc, blob, parts)
            found = faces.overlaps()
            if not found or not fix or attempt == 4:
                break
            shifts = faces.lift(found)
            if not shifts:
                break
            changed = True
            for (accessor, vertex), shift in shifts.items():
                view(doc, blob, accessor)[vertex] += shift.astype(np.float32)
        if found:
            pair = ' + '.join(sorted(looks[faces.material[k]] for k in found[0][3:]))
            left.append((name, sum(r[0] for r in found), len(found), found[0][2].round(2).tolist(), pair))
    if changed:
        for accessor in {p['attributes']['POSITION'] for mesh in doc['meshes'] for p in mesh['primitives']}:
            p = view(doc, blob, accessor)
            doc['accessors'][accessor].update(min=p.min(0).tolist(), max=p.max(0).tolist())
        save(path, doc, blob)
    return left


def models(wanted=()):
    found = [p for kind in ('board', 'buildings') for p in (MODELS/kind).rglob('*.glb')
             if not wanted or any(w in p.as_posix() for w in wanted)]
    return sorted(found, key=lambda p: -p.stat().st_size)


def main(arguments):
    fix = '--fix' in arguments
    paths = models([a for a in arguments if a != '--fix'])
    with ProcessPoolExecutor(12) as pool:
        results = list(zip(paths, pool.map(check, paths, [fix]*len(paths))))
    for path, left in sorted(results):
        for name, area, count, place, pair in left:
            print(f'{path.relative_to(MODELS).as_posix()} {name}: {count} overlaps, {area:.2f} square units, at {place}: {pair}')
    print(f'{len(paths)} models, {sum(bool(left) for _, left in results)} with faces that flicker')
    return any(left for _, left in results)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
