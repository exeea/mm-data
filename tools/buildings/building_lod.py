"""Far levels of authored buildings: pure geometry, no Blender.

A far level only draws while a building, or five hexes of a giant, is a few dozen pixels wide (TreeLod.PROPS), so nothing
smaller than a pixel needs to survive. Each connected piece merges with itself alone on a grid: its vertices sharing a cell become the
one with the most surface around it, so a piece stays on its own surface and never moves further than a cell. On upright
pieces plan and height merge apart, so walls stay upright and floors level. A piece too thin to cover a pixel goes and
leaves its colour on the surface around it, so that a far level keeps the overall look: dark seat rows darken the bowl.
"""
import heapq

import numpy as np

STRIDE = 12  # position 3, normal 3, colour 4, uv 2
# The building's larger side on screen, in pixels, for which each level is made. The game takes the first from 100
# (TreeLod.PROPS), where it passes as well.
LEVEL_PIXELS = {1: 80, 2: 24}
# The merge grid, in those pixels.
CELL_PIXELS = 1.5
# Its largest cell, in model units (a hex is 83): a giant's levels switch at five hexes of its side (TreeLod.PROPS_SIDE), and
# its surfaces are made of parts small against a hex, not against its whole side.
MAX_CELL = {1: 12, 2: 32}
# Windows and lamps merge on a finer grid and never go: at night they are all that reads of a far building.
LIT_CELL = .25
LEVEL = 18.0  # A kit's storey's height.
ENDS = .06  # How far past its ends a bay's faces may stand (face_overlaps.LIFT).
# A piece narrower than this many cells across its second largest side goes altogether.
THIN_CELLS = .5


def is_lit(material):
    """Whether a material id belongs to a window or a lamp."""
    return '#emission' in material or 'glass' in material or 'dome-window' in material


def connected_pieces(points, triangles):
    """The connected piece of each point; points at one position are one vertex."""
    _, welded = np.unique(np.round(points, 3), axis=0, return_inverse=True)
    welded = welded.ravel()
    parent = list(range(welded.max()+1))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in welded[triangles].tolist():
        parent[find(b)] = find(a)
        parent[find(c)] = find(a)
    return np.fromiter((find(i) for i in welded.tolist()), np.int64, len(welded))


def _heaviest(keys, values, weights):
    """Each row's value replaced by that of the heaviest row with the same key."""
    _, groups = np.unique(keys, axis=0, return_inverse=True)
    groups = groups.ravel()
    order = np.lexsort((weights, groups))
    sorted_groups = groups[order]
    last = np.r_[sorted_groups[1:] != sorted_groups[:-1], True]
    return values[order[last]][groups]


def _bounds(points, pieces):
    """The lowest and highest corner of each point's piece."""
    ids, inverse = np.unique(pieces, return_inverse=True)
    inverse = inverse.ravel()
    low, high = np.full((len(ids), 3), np.inf), np.full((len(ids), 3), -np.inf)
    np.minimum.at(low, inverse, points)
    np.maximum.at(high, inverse, points)
    return low[inverse], high[inverse]


def _cells(vertices, pieces, weights, size, sheets):
    """Each vertex's cell within its piece, and its merged position.

    With sheets, a piece thinner than a cell across the plan keeps both its faces: merged into one plane it could land behind
    the wall it lay on, which is how a dark channel on a tower's side once vanished.
    """
    points = vertices[:, :3]
    grid = np.column_stack((pieces, np.floor(points/size).astype(np.int64)))
    if sheets:
        low, high = _bounds(points, pieces)
        across = (high-low)[:, :2]
        faces = np.round((points[:, :2]-low[:, :2])/np.where(across > 0, across, 1)).astype(np.int64)
        grid[:, 1:3] = np.where(across < size, faces, grid[:, 1:3])
    _, cells = np.unique(grid, axis=0, return_inverse=True)
    # Heights merge to the top of their band: a thin overlay flattens onto its visible face, not under what it lay on.
    upright = np.column_stack((_heaviest(grid[:, :3], points[:, :2], weights), _heaviest(grid[:, [0, 3]], points[:, 2:], points[:, 2])))
    # A piece with much surface that is neither wall nor deck, like a dish, would leave its surface that way.
    _, inverse = np.unique(pieces, return_inverse=True)
    inverse = inverse.ravel()
    slant = (np.abs(vertices[:, 5]) > .1)&(np.abs(vertices[:, 5]) < .95)
    slanted = np.bincount(inverse, weights*slant)/np.bincount(inverse, weights) > .3
    return cells.ravel(), np.where(slanted[inverse, None], _heaviest(grid, points, weights), upright)


def _thin(points, pieces, size):
    """Whether each point's piece is too thin to keep."""
    low, high = _bounds(points, pieces)
    return np.sort(high-low, axis=1)[:, 1] < size


def _going(data, triangles):
    """Triangles that go, as (centre, area, colour, normal)."""
    a, b, c = (data[triangles[:, i]] for i in range(3))
    cross = np.cross(b[:, :3]-a[:, :3], c[:, :3]-a[:, :3])
    double = np.linalg.norm(cross, axis=1)
    return zip((a[:, :3]+b[:, :3]+c[:, :3])/3, (double/2).tolist(), (a[:, 6:9]+b[:, 6:9]+c[:, 6:9])/3,
               cross/np.where(double > 0, double, 1)[:, None])


def _leave_colour(kept, gone, size):
    """Mixes each gone triangle's colour into the nearest vertex within a cell that stays, by surface.

    kept: (vertices whose colours change in place, surface weights, whether each vertex stays). gone: _going's triangles.
    Only a surface facing the same way, with the triangle in front of it, was covered by it: a hidden soffit leaves nothing
    on the roof above. Windows and lamps take none of it.
    """
    grid = {}
    for k, (data, _, stays) in enumerate(kept):
        for i in np.flatnonzero(stays).tolist():
            grid.setdefault(tuple(np.floor(data[i, :3]/size).astype(np.int64).tolist()), []).append((k, i))
    extra = [np.zeros((len(data), 3)) for data, _, _ in kept]
    surface = [np.zeros(len(data)) for data, _, _ in kept]
    around = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    for centre, area, colour, normal in gone:
        x, y, z = np.floor(centre/size).astype(np.int64).tolist()
        best, nearest = None, size*size
        for dx, dy, dz in around:
            for k, i in grid.get((x+dx, y+dy, z+dz), ()):
                vertex = kept[k][0][i]
                offset = centre-vertex[:3]
                if vertex[3:6]@normal > .5 and offset@vertex[3:6] > -.25*size:
                    distance = float(offset@offset)
                    if distance < nearest:
                        best, nearest = (k, i), distance
        if best:
            extra[best[0]][best[1]] += area*colour
            surface[best[0]][best[1]] += area
    for (data, weights, _), added, more in zip(kept, extra, surface):
        # What went sat on this surface and covered it, by the share of its area: half of a closed thin part faces out.
        # A vertex's weight holds the whole doubled area of each triangle around it: a sixth of that is its own surface.
        cover = np.minimum(1, more/2/(weights/6))[:, None]
        left = np.flatnonzero(more)
        data[left, 6:9] = data[left, 6:9]*(1-cover[left])+added[left]/more[left, None]*cover[left]


def _outer_faces(triangles, corners, positions, centre):
    """Which triangles to keep where a window collapsed into a sheet: only the side looking away from the building."""
    a, b, c = (positions[triangles[:, i]] for i in range(3))
    normals = np.cross(b-a, c-a)
    middle = (a+b+c)/3-centre
    scores = normals[:, 0]*middle[:, 0]+normals[:, 1]*middle[:, 1]+normals[:, 2]*abs(middle).max()
    best = {}
    for i, key in enumerate(map(tuple, np.sort(corners, axis=1).tolist())):
        if key not in best or scores[i] > scores[best[key]]:
            best[key] = i
    return sorted(best.values())


def simplify(modules, level, lit):
    """One model's modules [(name, flat vertices, {key: flat indices})] at a far level, and its grid cell.

    lit(key) tells windows and lamps. A module left empty is dropped.
    """
    arrays = [np.asarray(vertices, dtype=np.float64).reshape(-1, STRIDE) for _, vertices, _ in modules]
    every = np.concatenate([a[:, :3] for a in arrays])
    extent = every.max(axis=0)-every.min(axis=0)
    cell = min(max(extent[0], extent[1])/LEVEL_PIXELS[level]*CELL_PIXELS, MAX_CELL[level])
    centre = (every.max(axis=0)+every.min(axis=0))/2
    offsets = np.cumsum([0]+[len(a) for a in arrays])
    connected = connected_pieces(every, np.concatenate([np.asarray(indices, dtype=np.int64).reshape(-1, 3)+offsets[m]
                                               for m, (_, _, parts) in enumerate(modules) for indices in parts.values()]))
    thin = _thin(every, connected, cell*THIN_CELLS)

    # Each part's own copy of its vertices, weighted by the surface around them, on the grid of its kind.
    pieces, gone = [], []
    for m, (_, _, parts) in enumerate(modules):
        for key, indices in parts.items():
            used, inverse = np.unique(np.asarray(indices, dtype=np.int64), return_inverse=True)
            triangles = inverse.reshape(-1, 3)
            kind = bool(lit(key))
            data = arrays[m][used].copy()
            if not kind:
                dropped = thin[used+offsets[m]][triangles[:, 0]]
                gone.extend(_going(data, triangles[dropped]))
                triangles = triangles[~dropped]
            if not len(triangles):
                continue
            a, b, c = (data[triangles[:, i], :3] for i in range(3))
            original = np.cross(b-a, c-a)
            area = np.linalg.norm(original, axis=1)
            weights = np.full(len(used), 1e-6)
            for i in range(3):
                np.add.at(weights, triangles[:, i], area)
            pieces.append((m, key, data, triangles, original, weights, kind, connected[used+offsets[m]]))
    grids = {}
    for kind, size in ((False, cell), (True, cell*LIT_CELL)):
        chosen = [p for p in pieces if p[6] == kind]
        if chosen:
            # A window's sheet keeps its outer side alone (_outer_faces).
            grids[kind] = [*_cells(np.concatenate([p[2] for p in chosen]), np.concatenate([p[7] for p in chosen]),
                                   np.concatenate([p[5] for p in chosen]), size, not kind), 0]

    # What survives the merge is known before any colour mixes, so that what goes can leave its colour on what stays.
    merging, kept = [], []
    for m, key, data, triangles, original, weights, kind, _ in pieces:
        grid = grids[kind]
        cells, positions = grid[0][grid[2]:grid[2]+len(data)], grid[1][grid[2]:grid[2]+len(data)]
        grid[2] += len(data)
        corners = cells[triangles]
        a, b, c = (positions[triangles[:, i]] for i in range(3))
        # A triangle that turned over on the way would show its inside.
        whole = ((corners[:, 0] != corners[:, 1])&(corners[:, 1] != corners[:, 2])&(corners[:, 2] != corners[:, 0])
                 &(np.sum(np.cross(b-a, c-a)*original, axis=1) > 0))
        if not kind:
            gone.extend(_going(data, triangles[~whole]))
            stays = np.zeros(len(data), dtype=bool)
            stays[triangles[whole].ravel()] = True
            kept.append((data, weights, stays))
        if whole.any():
            merging.append((m, key, data, triangles[whole], corners[whole], cells, positions, weights, kind))
    _leave_colour(kept, gone, cell)

    result = [(name, [], {}) for name, _, _ in modules]
    for m, key, data, triangles, corners, cells, positions, weights, kind in merging:
        # Vertices of a cell stay apart only across a hard edge.
        _, groups = np.unique(np.column_stack((cells, np.round(data[:, 3:6]*2).astype(np.int64))), axis=0, return_inverse=True)
        groups = groups.ravel()
        merged = np.zeros((groups.max()+1, STRIDE))
        total = np.zeros(len(merged))
        np.add.at(merged, groups, data*weights[:, None])
        np.add.at(total, groups, weights)
        merged /= total[:, None]
        merged[groups, :3] = positions
        length = np.linalg.norm(merged[:, 3:6], axis=1, keepdims=True)
        merged[:, 3:6] /= np.where(length > 0, length, 1)

        new = groups[triangles]
        # The same triangle twice, through merging: once is enough. Rotated so that the smallest index comes first.
        turn = np.argmin(new, axis=1)
        rows = np.arange(len(new))
        new = np.column_stack((new[rows, turn], new[rows, (turn+1) % 3], new[rows, (turn+2) % 3]))
        new, first = np.unique(new, axis=0, return_index=True)
        if kind:
            new = new[_outer_faces(new, corners[first], merged[:, :3], centre)]
        used, inverse = np.unique(new, return_inverse=True)
        _, vertices, parts = result[m]
        offset = len(vertices)//STRIDE
        vertices.extend(merged[used].ravel().tolist())
        parts[key] = (inverse.ravel()+offset).tolist()
    return [module for module in result if module[2]], cell


def unit(v):
    length = np.linalg.norm(v)
    return v/length if length > 1e-12 else v*0


def collapsed(pos, keys, tolerance, run, box=False, colours=None, shift=0.0):
    """Joins corners along edges, each into its neighbour, while none leaves a surface it lay on (nor the line between two
    keys' surfaces) by more than tolerance and none of its surfaces turns over: the triangles left and their corners.

    run: a piece laid along a wall keeps its ends' and its storey's corners on them, so that it meets the next one;
    box: a module of its own keeps those on its box's sides there. colours (N,3,C): its corners' colours, of which no point
    of it that had one loses more than `shift`; the triangles' corners then come with their colours, as a third result.
    """
    points = pos.reshape(-1, 3)
    _, first, ids = np.unique(np.round(points, 3), axis=0, return_index=True, return_inverse=True)
    points, tri = points[first], ids.reshape(-1, 3).copy()
    normal = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    area = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(area, 1e-12)[:, None]
    alive = (area > 1e-9) & (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    planes, faces, edges = [{} for _ in points], [set() for _ in points], {}

    def plane(row):
        """A plane's own name, whichever way it faces."""
        return tuple(np.round(row*(1 if row[np.argmax(np.abs(row[:3]))] > 0 else -1), 2).tolist())

    def painted(a, b, ts):
        if colours is None:
            return False
        ends = np.array([[colours[t][tri[t].tolist().index(v)] for v in (a, b)] for t in ts])
        return np.abs(ends-ends[0]).max() > shift

    def on(v, n, at):
        row = np.append(n, -n@at)
        planes[v][plane(row)] = row

    for t in np.flatnonzero(alive).tolist():
        for k in range(3):
            a, b = int(tri[t, k]), int(tri[t, (k+1) % 3])
            on(a, normal[t], points[a])
            faces[a].add(t)
            edges.setdefault((min(a, b), max(a, b)), []).append(t)
    for (a, b), ts in edges.items():
        # Also where a sheet's front and back meet (a fence's border) or a surface's paint changes across the edge.
        if len(ts) == 1 or len({keys[t] for t in ts}) > 1 or (normal[ts]@normal[ts[0]] < -.99).any() or painted(a, b, ts):
            for t in ts:
                side = unit(np.cross(points[b]-points[a], normal[t]))
                on(a, side, points[a])
                on(b, side, points[a])
    rows = [np.array(list(p.values())).reshape(-1, 4) for p in planes]
    fixed = np.isclose(points, points.min(axis=0), atol=.002) | np.isclose(points, points.max(axis=0), atol=.002) if box \
        else np.zeros((len(points), 3), dtype=bool)
    if run:
        fixed[:, 0] = np.isclose(points[:, 0], 0, atol=ENDS) | np.isclose(points[:, 0], np.round(points[:, 0].max()), atol=ENDS)
        fixed[:, 2] = np.isclose(points[:, 2], 0, atol=.002) | np.isclose(points[:, 2], LEVEL, atol=.002)
    age, heap = [0]*len(points), []

    def offer(u):
        for v in {w for t in faces[u] for w in tri[t].tolist()}-{u}:
            for a, b in ((u, v), (v, u)):
                p, q = points[a], points[b]
                if (fixed[a] & (np.abs(p-q) > .002)).any():
                    continue
                moved = float(np.abs(rows[a][:, :3]@q+rows[a][:, 3]).max())
                if moved <= tolerance:
                    # Of equals the shorter edge, and on a wall the corner further out stays.
                    heapq.heappush(heap, (round(moved, 3)+1e-4*float(np.linalg.norm(p-q))+(1e-3*(q[1]-p[1]) if run else 0),
                                          a, b, age[a], age[b]))

    def turns(t, u, v):
        c = [points[v if w == u else w] for w in tri[t].tolist()]
        across = np.cross(c[1]-c[0], c[2]-c[0])
        size = np.linalg.norm(across)
        return size < 1e-6 or across@normal[t] < .35*size

    if colours is not None:
        shades = np.asarray(colours, dtype=float).tolist()
        planar = [tuple(row) for row in np.round(normal, 2).tolist()]
        known = [[] for _ in tri]  # The colours lost so far, each in the triangle it lies in: (point, colour).

    def recoloured(u, v):
        """What joining u into v does to the colours round it: each surface's triangles with their new colours at v and the
        lost colours each takes in, or None where a colour would shift too far."""
        surfaces, result = {}, []
        for t in faces[u]:
            colour = shades[t][tri[t].tolist().index(u)]
            surfaces.setdefault((keys[t], planar[t], *(round(c, 3) for c in colour)), []).append(t)
        for own in surfaces.values():
            gone = [t for t in own if v in tri[t]]
            stay = [t for t in own if v not in tri[t]]
            if not stay:
                continue
            at = shades[own[0]][tri[own[0]].tolist().index(u)]
            to = shades[gone[0]][tri[gone[0]].tolist().index(v)] if gone else at
            shapes = []
            for t in stay:
                corners = [v if w == u else w for w in tri[t].tolist()]
                a, b, c = points[corners]
                p, q = b-a, c-a
                pp, pq, qq = float(p@p), float(p@q), float(q@q)
                shapes.append((t, a, p, q, pp, pq, qq, pp*qq-pq*pq,
                               [to if w == v else colour for w, colour in zip(corners, shades[t])], []))
            for point, colour in [(points[u], at), *(seen for t in own for seen in known[t])]:
                best = None
                for shape in shapes:
                    _, a, p, q, pp, pq, qq, size, corners, _ = shape
                    if size < 1e-12:
                        continue
                    r = point-a
                    rp, rq = float(r@p), float(r@q)
                    s, k = (qq*rp-pq*rq)/size, (pp*rq-pq*rp)/size
                    inside = min(s, k, 1-s-k)
                    if best is None or inside > best[0]:
                        best = inside, s, k, shape
                _, s, k, shape = best
                s, k = max(0, s), max(0, k)
                s, k = s/max(1, s+k), k/max(1, s+k)
                if any(abs(x+(y-x)*s+(z-x)*k-c) > shift for x, y, z, c in zip(*shape[8], colour)):
                    return None
                shape[9].append((point, colour))
            result += [(shape[0], shape[8], shape[9]) for shape in shapes]
        return result

    for u in range(len(points)):
        offer(u)
    while heap:
        _, u, v, before, after = heapq.heappop(heap)
        if age[u] != before or age[v] != after or not faces[u] or any(v not in tri[t] and turns(t, u, v) for t in faces[u]):
            continue
        if colours is not None:
            changed = recoloured(u, v)
            if changed is None:
                continue
            for t, corners, lost in changed:
                shades[t], known[t] = corners, lost
        around = {u, v}
        for t in list(faces[u]):
            corners = tri[t].tolist()
            around.update(corners)
            if v in corners:
                alive[t] = False
                for w in corners:
                    faces[w].discard(t)
            else:
                tri[t][tri[t] == u] = v
                faces[v].add(t)
        faces[u] = set()
        rows[v] = np.array(list({plane(row): row for row in np.vstack((rows[u], rows[v]))}.values()))
        for w in around:
            age[w] += 1
        for w in around:
            if faces[w]:
                offer(w)
    # A part gone flat lies there twice, once a side: each side once.
    once = {}
    for t in np.flatnonzero(alive).tolist():
        c = points[tri[t]]
        once.setdefault((frozenset(tri[t].tolist()), *np.round(unit(np.cross(c[1]-c[0], c[2]-c[0]))).tolist()), t)
    left = np.array(sorted(once.values()), dtype=int)
    return (left, points[tri[left]]) if colours is None else (left, points[tri[left]], np.array(shades)[left])
