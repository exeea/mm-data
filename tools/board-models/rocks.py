"""Run: python tools/board-models/rocks.py [--out BOARD] [names...]

The terrain rocks, data/models/board/rocks/: block-0..7 (jointed fragments for dry ground), boulder-0..7 (weathered ones
for soil and streams) and outcrop-0..7 (low bedrock in ledges). Each has four levels: the near one, the near one of a small
stone, which is only a few pixels wide (BoardRocks picks it by width), and two far ones. Needs Python and NumPy.

A rock is a stack of beds. Every bed is cut by the same joints, a little further in or out than its neighbour, which
leaves ledges, and small flakes are struck off its corners. The surface is read along rays from the middle, each reading
with the joint it lies on, and simplified by the planes of those joints (Garland and Heckbert's quadrics), so few
triangles keep the flat breaks and the straight edges. BoardShape smooths a rock over its shared corners, which would turn
the breaks into pillows: the near level gets a narrow worn bevel on each sharp edge, and in the far ones the breaks that
meet in a corner each have it for themselves, a hair apart.
"""
import heapq
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glb_geometry import read_glb, write_glb  # noqa: E402

BOARD = Path(__file__).resolve().parents[2] / 'data/models/board'
GRID, HAIR = 1e-5, 3e-6  # BoardRocksTest takes corners on one grid point for the same.

# Per kind: the beds, how far a bed steps in or out, the steepest dip of the beds, the corner cuts, the flakes and how
# deep they go, the faces before the bevel, and the triangles of a small stone and of the far levels.
KINDS = {'block': dict(beds=(2, 3), step=.13, dip=.30, cuts=5, flakes=36, depth=(.01, .06), faces=210, far=(110, 36, 24)),
         'boulder': dict(beds=(1, 2), step=.08, dip=.35, cuts=9, flakes=60, depth=(.02, .08), faces=210, far=(110, 28, 20)),
         'outcrop': dict(beds=(3, 4), step=.20, dip=.40, cuts=6, flakes=40, depth=(.01, .06), faces=210, far=(110, 44, 22))}


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def sphere(detail):
    """Unit rays and the triangles between them: an icosahedron, each edge halved `detail` times."""
    g = (1 + 5 ** .5) / 2
    points = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g),
              (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
             (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7),
             (9, 8, 1)]
    points, faces = unit(np.array(points, float)), np.array(faces)
    for _ in range(detail):
        edges = np.sort(np.stack((faces, np.roll(faces, -1, axis=1)), axis=-1).reshape(-1, 2))
        pairs, at = np.unique(edges, axis=0, return_inverse=True)
        a, b, c = faces.T
        ab, bc, ca = at.reshape(-1, 3).T + len(points)
        points = np.vstack((points, unit(points[pairs].sum(axis=1))))
        faces = np.vstack([np.column_stack(t) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return points, faces


def beds(kind, seed, size):
    """The rock's beds, each as the planes (normal, distance) around it."""
    form, random = KINDS[kind], np.random.default_rng(seed)
    count = random.integers(form['beds'][0], form['beds'][1] + 1)
    half = np.array(size) / 2
    # The beds dip one way. The joints cross them nearly upright and lean in toward the top: a rock is widest in the ground.
    bearing = random.uniform(0, 2 * np.pi)
    lying = unit(np.array([np.cos(bearing) * form['dip'], np.sin(bearing) * form['dip'], 1]) * random.uniform(.45, 1, 3) ** (1, 1, 0))
    turn = random.uniform(-.35, .35)
    joints = []
    for k in range(4 + form['cuts']):
        angle = turn + k * np.pi / 2 + random.normal() * .13 if k < 4 else random.uniform(0, 2 * np.pi)
        lean = random.uniform(.02, .32) if k < 4 else random.uniform(.15, 1.3)
        normal = unit(np.array([np.cos(angle), np.sin(angle), lean]))
        reach = np.sqrt((normal[:2] ** 2 * half[:2] ** 2).sum()) if k >= 4 else abs(normal[:2]) @ half[:2]
        joints.append((normal, (reach + normal[2] * half[2] * .5) * (random.uniform(.86, 1.02) if k < 4 else random.uniform(.80, 1.02))))
    # Uneven beds, the thickest low. A bed's joints stand a step in from the bed below, some of them flush with it.
    levels = np.concatenate(([-2.], np.sort(random.uniform(-.15, .75, count - 1)), [random.uniform(.90, 1.0)])) * half[2]
    out, inset = [], np.zeros(len(joints))
    for k in range(count):
        planes = [(n, d - i) for (n, d), i in zip(joints, inset)]
        crest = unit(lying + random.normal(size=3) * .07)
        planes += [(crest, levels[k + 1]), (-lying, -levels[k] + .02), (np.array([0, 0, -1.]), half[2])]
        corners = vertices(*map(np.array, zip(*planes)))
        if not len(corners):
            break
        # Flakes struck off by planes that only just reach into the bed: the sharper a corner, the more of them it loses.
        for _ in range(form['flakes'] // count):
            normal = unit(random.normal(size=3) * (1, 1, .8))
            planes.append((normal, (corners @ normal).max() - random.uniform(*form['depth']) * size[0]))
        out.append(tuple(map(np.array, zip(*planes))))
        inset = inset + form['step'] * size[0] * random.uniform(-.25, 1, len(joints)) * (random.random(len(joints)) < .7)
    return out


def vertices(normals, distances):
    """The corners of a convex solid, from every three of its planes."""
    n = len(normals)
    i, j, k = np.array([(i, j, k) for i in range(n) for j in range(i) for k in range(j)]).T
    system = np.stack((normals[i], normals[j], normals[k]), axis=1)
    good = abs(np.linalg.det(system)) > 1e-3
    points = np.linalg.solve(system[good], np.stack((distances[i], distances[j], distances[k]), axis=1)[good][..., None])[..., 0]
    return points[(points @ normals.T <= distances + 1e-6).all(axis=1)]


def surface(solids, rays):
    """How far each ray reaches and the plane it leaves by."""
    best, normal = np.zeros(len(rays)), np.zeros_like(rays)
    for normals, distances in solids:
        along = rays @ normals.T
        t = distances / np.where(abs(along) < 1e-9, 1e-9, along)
        leave = np.where(along > 1e-9, t, np.inf)
        enter = np.where(along < -1e-9, t, 0).max(axis=1)
        plane = leave.argmin(axis=1)
        far = leave[np.arange(len(rays)), plane]
        better = (far > enter) & (far > best)
        best[better], normal[better] = far[better], normals[plane[better]]
    return rays * best[:, None], normal


def simplify(points, normals, faces, budgets):
    """Collapse the edge that leaves its planes the least, down to each budget of triangles in turn."""
    a, b, c = points[faces].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 6
    weight = np.zeros(len(points))
    np.add.at(weight, faces.ravel(), np.repeat(area, 3))
    plane = np.column_stack((normals, -(points * normals).sum(axis=1)))
    quadric = plane[:, :, None] * plane[:, None, :] * weight[:, None, None]
    # A weak pull to where each reading lay settles the corners on flat ground.
    own = np.zeros((len(points), 4, 4))
    own[:, :3, :3] = np.eye(3)
    own[:, :3, 3] = own[:, 3, :3] = -points
    own[:, 3, 3] = (points ** 2).sum(axis=1)
    quadric += own * weight[:, None, None] * 2e-3
    points = points.copy()
    faces = [list(map(int, f)) for f in faces]
    around = [set() for _ in points]
    for k, face in enumerate(faces):
        for v in face:
            around[v].add(k)
    version, heap = [0] * len(points), []

    def offer(u, v):
        q = quadric[u] + quadric[v]
        p = np.linalg.solve(q[:3, :3], -q[:3, 3])
        cost = p @ q[:3, :3] @ p + 2 * p @ q[:3, 3] + q[3, 3]
        heapq.heappush(heap, (cost, u, v, version[u], version[v], tuple(p)))

    def neighbours(v):
        return {w for k in around[v] for w in faces[k]} - {v}

    for u in range(len(points)):
        for v in neighbours(u):
            if u < v:
                offer(u, v)
    left = len(faces)
    for budget in budgets:
        while left > budget:
            cost, u, v, at, bt, p = heapq.heappop(heap)
            if version[u] != at or version[v] != bt or not around[u] or not around[v]:
                continue
            shared = around[u] & around[v]
            # Only an edge between exactly two triangles, whose ends share nothing else, leaves the skin closed.
            if len(shared) != 2 or len(neighbours(u) & neighbours(v)) != 2:
                continue
            p, folded = np.array(p), False
            for k in (around[u] | around[v]) - shared:
                old = points[faces[k]]
                new = np.array([p if w in (u, v) else points[w] for w in faces[k]])
                n0, n1 = np.cross(old[1] - old[0], old[2] - old[0]), np.cross(new[1] - new[0], new[2] - new[0])
                if n0 @ n1 < .25 * np.linalg.norm(n0) * np.linalg.norm(n1) or np.linalg.norm(n1) < 1e-7:
                    folded = True
                    break
            if folded:
                continue
            for k in shared:
                for w in faces[k]:
                    around[w].discard(k)
                left -= 1
            for k in list(around[v]):
                faces[k] = [u if w == v else w for w in faces[k]]
                around[u].add(k)
            around[v] = set()
            points[u], quadric[u] = p, quadric[u] + quadric[v]
            version[u] += 1
            version[v] += 1
            for w in neighbours(u):
                offer(*sorted((u, w)))
        kept = np.array(sorted({tuple(faces[k]) for v in range(len(points)) for k in around[v]}))
        yield points[kept]


def edged(triangles, random=None, width=0, sharp=.93):
    """Part the breaks at each sharp edge: a corner moves in along each break that meets in it, and a narrow strip fills
    the edge. Without a width the corners part by a hair, too little to see or to open the skin, and need no strip."""
    points, faces = np.unique(triangles.reshape(-1, 3).round(9), axis=0, return_inverse=True)
    faces = faces.reshape(-1, 3)
    normals = unit(np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]]))
    owner = {(int(f[i]), int(f[(i + 1) % 3])): k for k, f in enumerate(faces) for i in range(3)}
    hard = {edge: normals[k] @ normals[owner[edge[::-1]]] < sharp for edge, k in owner.items()}
    widths = width * random.uniform(.45, 1.7, len(points)) if width else np.full(len(points), HAIR)
    out, corner, caps = [], {}, []
    for v in range(len(points)):
        # The triangles around the corner in order: each entry is the edge out to its first neighbour.
        start = next(edge for edge in owner if edge[0] == v)
        ring, edge = [], start
        while True:
            ring.append(edge)
            face = faces[owner[edge]]
            edge = (v, int(face[(list(face).index(v) + 2) % 3]))
            if edge == start:
                break
        cuts = [k for k, edge in enumerate(ring) if hard[edge]]
        if len(cuts) < 2:
            out.append(points[v])
            corner.update({(v, owner[edge]): len(out) - 1 for edge in ring})
            continue
        group = []
        for a, b in zip(cuts, cuts[1:] + [cuts[0] + len(ring)]):
            span = [ring[k % len(ring)] for k in range(a, b)]
            first, last = (points[ring[k % len(ring)][1]] - points[v] for k in (a, b))
            normal = unit(sum(normals[owner[edge]] for edge in span))
            inward = unit(unit(np.cross(normal, first)) - unit(np.cross(normal, last)))
            opening = max(.35, float(inward @ unit(np.cross(normal, first)))) if width else 1
            room = min(np.linalg.norm(points[edge[1]] - points[v]) for edge in span + [ring[b % len(ring)]])
            out.append(points[v] + inward * min(widths[v] / opening, .3 * room))
            group.append(len(out) - 1)
            corner.update({(v, owner[edge]): len(out) - 1 for edge in span})
        caps.extend((group[0], group[k], group[k + 1]) for k in range(1, len(group) - 1))
    result = [[corner[int(v), k] for v in f] for k, f in enumerate(faces)]
    if not width:
        return np.array(out)[result]
    result += caps
    for (u, v), k in owner.items():
        if u < v and hard[u, v]:
            other = owner[v, u]
            a, b, c, d = corner[u, k], corner[v, k], corner[v, other], corner[u, other]
            if b != c:
                result.append((b, a, c))
            if a != d:
                result.append((a, d, c))
    out = np.array(out)
    return out[[f for f in result if len(set(f)) == 3]]



def rock(kind, seed, size, faces=None, far=None, width=.012, detail=4):
    """A rock's levels as triangles, the near one bevelled."""
    form = KINDS[kind]
    rays, skin = sphere(detail)
    points, normals = surface(beds(kind, seed, size), rays)
    near, *rest = simplify(points, normals, skin, (faces or form['faces'], *(far or form['far'])))
    return [edged(near, np.random.default_rng(seed + 7), width), *rest]


def cleft(kind, seed, size):
    """One rock broken along a steep joint: the smaller half has settled and leans away."""
    long, deep, high = size
    halves = []
    for part, (share, at, sink, lean, faces, far) in enumerate(((.60, -.20, 1, 0, 120, (60, 22, 14)), (.40, .29, .80, .16, 90, (50, 20, 14)))):
        levels = rock(kind, seed + 31 * part, (long * share, deep, high * sink), faces, far)
        for triangles in levels:
            triangles[..., 2] -= triangles[..., 2].min()
            triangles[..., 0] += at * long + lean * triangles[..., 2]
        halves.append(levels)
    return [np.vstack(pair) for pair in zip(*halves)]


def outline(triangles):
    """The rock's area as seen from all round."""
    azimuth, tilt = np.meshgrid(np.arange(16) * np.pi / 8, (.1, .6, 1.1, np.pi / 2))
    views = np.stack((np.cos(azimuth) * np.cos(tilt), np.sin(azimuth) * np.cos(tilt), np.sin(tilt)), axis=-1).reshape(-1, 3)
    a, b, c = triangles.transpose(1, 0, 2)
    return np.maximum(0, np.cross(b - a, c - a) @ views.T).sum(axis=0) / 2


def fitted(levels, low, high):
    """The near level in the box the board places the rock by; each other one drawn in until it nowhere outgrows the
    one it takes over from."""
    corners = levels[0].reshape(-1, 3)
    scale, origin = (high - low) / np.ptp(corners, axis=0), corners.min(axis=0)
    levels = [((triangles - origin) * scale + low).clip(low, high) for triangles in levels]
    middle = (low + high) / 2 * (1, 1, 0)
    for near, far in zip(levels[:1] + levels[:1] + levels[2:], levels[1:]):
        far[:] = (far - middle) * min(1, (1.005 / (outline(far) / outline(near)).max()) ** .5) + middle
        assert (outline(far) / outline(near)).min() > .82
    return levels[:1] + [edged((far / GRID).round() * GRID) for far in levels[1:]]


# The seed of each variant, picked by eye for eight rocks that differ.
SEEDS = {'block': (1, 2, 6, 8, 11, 14, 21, 23), 'boulder': (13, 8, 1, 6, 9, 11, 4, 7), 'outcrop': (1, 4, 8, 9, 13, 11, 3, 16)}


def build(kind, variant, board):
    """Rewrite the levels in the file, which keeps its box."""
    model = read_glb(BOARD / f'rocks/{kind}-{variant}.glb', linear_colors=True)
    mesh = model['meshes'][0]
    near = np.array(mesh['vertices']).reshape(-1, 12)[mesh['parts'][0]['indices'], :3]
    low, high = near.min(axis=0), near.max(axis=0)
    size = high - low
    if kind == 'outcrop':
        size = size * (1, 1, 2)  # Its beds are laid out in a thicker rock and flattened with it.
    # The centre of a rough hex gets an odd variant: the rock in two halves is an even one.
    levels = (cleft if variant == 0 and kind != 'outcrop' else rock)(kind, SEEDS[kind][variant], size)
    levels = fitted(levels, low, high)
    names = [f'{kind}-{variant}-lod{level}' for level in range(len(levels))]
    mesh['parts'] = [{'id': name, 'type': 'TRIANGLES'} for name in names]
    model['nodes'] = [{'id': name, 'parts': [{'meshpartid': name, 'materialid': 'geometry'}]} for name in names]
    rows = []
    for part, triangles in zip(mesh['parts'], levels):
        normals = unit(np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]))
        part['indices'] = list(range(len(rows), len(rows) + 3 * len(triangles)))
        rows.extend([*p, *n, 1, 1, 1, 1, 0, 0] for triangle, n in zip(triangles, normals) for p in triangle)
    mesh['vertices'] = [x for row in rows for x in row]
    write_glb(board / f'rocks/{kind}-{variant}.glb', model, linear_colors=True)
    print(f'{kind}-{variant}', [len(part['indices']) // 3 for part in mesh['parts']])


if __name__ == '__main__':
    arguments, target = sys.argv[1:], BOARD
    if arguments[:1] == ['--out']:
        target, arguments = Path(arguments[1]), arguments[2:]
    for name in arguments or [f'{kind}-{variant}' for kind in KINDS for variant in range(8)]:
        kind, variant = name.split('-')
        build(kind, int(variant), target)
