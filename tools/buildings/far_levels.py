"""The bay kits' two far levels, made from a kit's near pieces without any image of their own.

Run after building a near kit, e.g. python far_levels.py building-hard civic/civic
The far levels use the near one's materials, UVs, paint, light and shadow response. The middle level (a hex under 80
pixels) is the near mesh without what no view shows and what is thinner than half a pixel, its corners joined while
no surface moves half a pixel (reduced). At the farthest (under 24 pixels) a storey is a pixel or five high: a wall
bay becomes one face on the storeys' common plane with its windows, bands and doors as flat areas on it (flat), and
everything else joins its corners further.
"""
import heapq
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent/'blender/mm_materials'))

import face_overlaps  # noqa: E402
import kit_json  # noqa: E402
from glb_geometry import read_glb, write_glb  # noqa: E402
import building_lod  # noqa: E402
from tres import read_material  # noqa: E402

ROOT = HERE.parents[1]
DATA = ROOT/'data'
TEXTURES = DATA/'models/board/textures'
LEVEL = 18.0  # A storey's height.
# Board units a pixel where each far level starts to draw: a hex, 83.125 wide, is 80 and 24 pixels (TreeLod.PROPS).
PIXEL = {1: 83.125/80, 2: 83.125/24}
# How far, in pixels, a reduced piece's surfaces may move at each level: up to the first, or a later one while it has
# more than SHARE of the triangles of the level before.
TOLERANCES = {1: (.5, .7, .9), 2: (.3, .45, .6)}
SHARE = .45
FEW = {1: 16, 2: 8}  # A piece of no more triangles than this stays as it is.
THIN = .4  # A connected part thinner than this many pixels goes, but a lamp.
LATTICE = .04  # Together showing this share of a piece, such parts (braces, slats) keep their widest faces at the middle level.
CARDS = {1: .5, 2: .2}  # The share of a plant's leaf cards each far level keeps, grown to fill in for the others.
CELL = .5  # A flat bay's areas are found on cells this large (units),
AREAS = 7  # at most this many on its face,
AREA = 7.0  # each showing at least this much more of the piece (square units; about half a pixel),
STEP = .12  # and each this far in front of the one before.
ENDS = .06  # How far past its ends a bay's faces may stand (face_overlaps.LIFT).
ISO = math.radians(90-54.73561)  # The iso camera's elevation over the horizon (BoardCamera.ISOMETRIC_TILT).
TAPERED = ('mobile-structure',)  # Kits whose storeys lean in to the roof: no common plane, every bay keeps its shape.
TURRET = (4.8, .2)  # A bay standing this far out of the storeys' plane over this share of its face keeps its shape.


def near_pieces(glb):
    """The near level's pieces: name -> triangles (N,3,3), their normals (N,3,3), colours (N,3,4), UVs (N,3,2), materials."""
    model = read_glb(glb, 0, linear_colors=True)
    # Level groups named after another stem (hangar_light_a-pieces-lod0): the game takes any name ending in its level.
    roots = [node for node in model['nodes'] if not node['parts'] and node['children'] and node['id'].rsplit('-lod', 1)[-1].isdigit()]
    if roots:
        model['nodes'] = next(node for node in roots if node['id'].endswith('-lod0'))['children']
    # The file's materials of this level alone: a far level written before has its own.
    used = {ref['materialid'] for node in model['nodes'] for ref in node['parts']}
    model['materials'] = [m for m in model['materials'] if m['id'] in used]
    return model, piece_triangles(model)


def piece_triangles(model):
    mesh = model['meshes'][0]
    vertices = np.asarray(mesh['vertices'], dtype=np.float64).reshape(-1, 12)
    parts = {p['id']: np.asarray(p['indices'], dtype=np.int64).reshape(-1, 3) for p in mesh['parts']}
    result = {}
    for node in model['nodes']:
        indices, materials = [], []
        for ref in node['parts']:
            indices.append(parts[ref['meshpartid']])
            materials += [ref['materialid']]*len(parts[ref['meshpartid']])
        if indices:
            tri = vertices[np.concatenate(indices)]
            result[node['id'].rsplit('-lod', 1)[0]] = {'pos': tri[..., 0:3], 'nrm': tri[..., 3:6], 'col': tri[..., 6:10],
                                                       'uv': tri[..., 10:12], 'mat': np.array(materials)}
    return result


def frame(elevation, azimuth):
    """A view from (elevation, azimuth) in degrees: its forward, right and up axes."""
    e, a = math.radians(elevation), math.radians(azimuth)
    forward = np.array([-math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)])
    right = np.cross(forward, (0, 0, 1.0)) if elevation < 90 else np.array([1.0, 0, 0])
    right /= np.linalg.norm(right)
    return forward, right, np.cross(right, forward)


def covering(px, width, height):
    """The samples of a width x height grid (centres at half units) that triangles projected to (N,3,2) cover, in chunks:
    (the chunk's triangles, each one's samples by index into the grid, whether it covers each, its barycentrics there)."""
    low = np.floor(px.min(axis=1)).astype(int)
    span = np.ceil(np.log2(np.maximum(1, np.ceil(px.max(axis=1)).astype(int)-low+1))).astype(int)
    area = (px[:, 1, 0]-px[:, 0, 0])*(px[:, 2, 1]-px[:, 0, 1])-(px[:, 2, 0]-px[:, 0, 0])*(px[:, 1, 1]-px[:, 0, 1])
    for size in np.unique(span, axis=0):
        gx, gy = (g.ravel() for g in np.meshgrid(*(np.arange(1 << side) for side in size)))
        members = np.flatnonzero((span == size).all(axis=1) & (np.abs(area) > 1e-12))
        step = max(1, 2_000_000//len(gx))
        for start in range(0, len(members), step):
            t = members[start:start+step]
            x, y = low[t, :1]+gx, low[t, 1:]+gy
            (ax, ay), (bx, by), (cx, cy) = (px[t, k].T[..., None] for k in range(3))
            w0 = ((bx-x-.5)*(cy-y-.5)-(cx-x-.5)*(by-y-.5))/area[t, None]
            w1 = ((cx-x-.5)*(ay-y-.5)-(ax-x-.5)*(cy-y-.5))/area[t, None]
            w2 = 1-w0-w1
            inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & (x >= 0) & (x < width) & (y >= 0) & (y < height)
            yield t, np.clip(y*width+x, 0, width*height-1), inside, (w0, w1, w2)


def visible_samples(pos, facing, forward, right, up, scale):
    """Count the nearest samples owned by each triangle in a single view."""
    p = pos[facing]
    xy = np.stack([p@right, p@up], axis=-1)*scale
    xy -= xy.reshape(-1, 2).min(axis=0)-1
    width, height = np.ceil(xy.reshape(-1, 2).max(axis=0)).astype(int)+2
    depth = p@forward
    nearest = np.full(width*height, np.inf)
    winner = np.full(width*height, -1)
    for t, point, inside, weights in covering(xy, width, height):
        samples = point[inside]
        distance = sum(weights[k]*depth[t, k, None] for k in range(3))[inside]
        np.minimum.at(nearest, samples, distance)
        front = distance <= nearest[samples]
        winner[samples[front]] = facing[t[np.nonzero(inside)[0][front]]]
    return np.bincount(winner+1, minlength=len(pos)+1)[1:]


def unit(v):
    length = np.linalg.norm(v)
    return v/length if length > 1e-12 else v*0


def collapsed(pos, keys, tolerance, run, box=False):
    """Joins corners along edges, each into its neighbour, while none leaves a surface it lay on (nor the line between two
    keys' surfaces) by more than tolerance and none of its surfaces turns over: the triangles left and their corners.

    run: a piece laid along a wall keeps its ends' and its storey's corners on them, so that it meets the next one;
    box: a module of its own keeps those on its box's sides there.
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
        # Also where a sheet's front and back meet: a fence's border.
        if len(ts) == 1 or len({keys[t] for t in ts}) > 1 or (normal[ts]@normal[ts[0]] < -.99).any():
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

    for u in range(len(points)):
        offer(u)
    while heap:
        _, u, v, before, after = heapq.heappop(heap)
        if age[u] != before or age[v] != after or not faces[u] or any(v not in tri[t] and turns(t, u, v) for t in faces[u]):
            continue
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
    return left, points[tri[left]]


def carried(piece, which, new):
    """The triangles `which` of a piece with their corners moved to `new`: their UVs and colours run on over their planes,
    a flat face takes its own normal and a round one the nearest of its corners' normals."""
    pos, uv, col, nrm = (piece[key][which] for key in ('pos', 'uv', 'col', 'nrm'))
    result = {'pos': new, 'nrm': np.empty_like(nrm), 'col': np.empty_like(col), 'uv': np.empty_like(uv), 'mat': piece['mat'][which]}
    for i in range(len(which)):
        sides = pos[i, 1:]-pos[i, 0]
        along = (new[i]-pos[i, 0])@np.linalg.pinv(sides)
        result['uv'][i] = uv[i, 0]+along@(uv[i, 1:]-uv[i, 0])
        result['col'][i] = np.clip(col[i, 0]+along@(col[i, 1:]-col[i, 0]), col[i].min(axis=0), col[i].max(axis=0))
        if (nrm[i]@unit(np.cross(*sides))).min() > .99:
            result['nrm'][i] = unit(np.cross(new[i, 1]-new[i, 0], new[i, 2]-new[i, 0]))
        else:
            nearest = np.linalg.norm(new[i][:, None]-pos[i][None], axis=2).argmin(axis=1)
            result['nrm'][i] = nrm[i][nearest]
    return result


def joined(*pieces):
    return {key: np.concatenate([p[key] for p in pieces]) for key in pieces[0]}


def leaves(piece, cards, share):
    """The leaf cards that show most, `share` of them, grown about their middles to cover what all did, within the piece's
    height."""
    pos = piece['pos']
    which = np.flatnonzero(cards)
    points = pos[which].reshape(-1, 3)
    _, groups = np.unique(building_lod.connected_pieces(points, np.arange(len(points)).reshape(-1, 3))[::3], return_inverse=True)
    count = sum(visible_samples(pos, which, *frame(e, a), 2)[which] for e, a in ((35, 0), (35, 90), (35, 180), (35, 270), (89.9, 0)))
    shown = np.bincount(groups.ravel(), count)
    keep = np.argsort(-shown, kind='stable')[:max(1, math.ceil(len(shown)*share))]
    grow = min(1.6, math.sqrt(shown.sum()/max(shown[keep].sum(), 1))) if shown.sum() else 1
    result = []
    for group in sorted(keep.tolist()):
        own = which[groups.ravel() == group]
        middle = pos[own].reshape(-1, 3).mean(axis=0)
        grown = middle+(pos[own]-middle)*grow
        grown[..., 2] = np.clip(grown[..., 2], pos[..., 2].min(), pos[..., 2].max())
        result.append({**{key: piece[key][own] for key in piece}, 'pos': grown})
    return joined(*result)


def finishes(piece, materials):
    """Which triangles are leaf cards, and which blended glass."""
    return (np.isin(piece['mat'], [m['id'] for m in materials if 'alphaTest' in m]),
            np.isin(piece['mat'], [m['id'] for m in materials if m.get('alphaMode') == 'BLEND']))


def raised(before, after, parts, views, reach):
    """`after`, its parts that lay on a surface which now covers them (a pane in its reveal, a fan on its casing) moved out
    along their own normal, up to `reach`, until about as much of them shows as did."""
    def shown(pos, groups):
        total = np.zeros(int(parts[0].max())+1)
        for view in views:
            total += np.bincount(groups, visible_samples(pos, np.arange(len(pos)), *view, 3), len(total))
        return total

    was, result = shown(before, parts[0]), after.copy()
    outward = np.cross(before[:, 1]-before[:, 0], before[:, 2]-before[:, 0])
    for step in np.arange(1, 9)/8*reach:
        buried = np.flatnonzero((was > 2*len(views)) & (shown(result, parts[1]) < .55*was))
        for part in buried.tolist():
            if (parts[1] == part).any():
                facing = outward[parts[0] == part]
                result[parts[1] == part] = after[parts[1] == part]+step*unit(facing.sum(axis=0))
        if not len(buried):
            break
    return result


def lamp(piece, which, run):
    """A lamp, which collapsing would put out: as it is, but a round one on a wall as the square its front fills."""
    own = {key: value[which] for key, value in piece.items()}
    if len(which) <= 4 or not run:
        return own
    low, high = own['pos'].min(axis=(0, 1)), own['pos'].max(axis=(0, 1))
    corners = np.array([[low[0], low[1], low[2]], [high[0], low[1], low[2]], [high[0], low[1], high[2]], [low[0], low[1], high[2]]])
    return {'pos': corners[[[0, 1, 2], [0, 2, 3]]], 'nrm': np.tile([0., -1, 0], (2, 3, 1)), **{key: own[key][:2] for key in ('col', 'uv', 'mat')}}


def reduced(piece, materials, level, run=False, wall=False, box=False, pixel=None):
    """A piece's own shape at a far level: without what no view meets, its thinnest parts and most of its leaves, its
    corners joined (collapsed). run: laid along a wall; wall: seen from its front alone, not also from behind; box: keeps
    its box (collapsed); pixel: its units, a kit's by default."""
    pos, names, pixel = piece['pos'], piece['mat'], pixel or PIXEL[level]
    if len(pos) <= FEW[level]:
        return piece
    cards, glass = finishes(piece, materials)
    solid = ~(cards | glass)
    cross = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    count = np.zeros(len(pos), dtype=int)
    for elevation, bearing in [(e, a) for e in (12, 35, 60) for a in (range(-75, 76, 25) if wall else range(0, 360, 30))]+[(89.9, 0)]:
        view = frame(elevation, bearing)
        facing = cross@view[0]  # The game draws both sides of a face: a module can be open.
        faces = np.flatnonzero(((-np.abs(facing) if box else facing) < -1e-9) & solid)
        if len(faces):
            count = np.maximum(count, visible_samples(pos, faces, *view, 3))
    kept = (count > 1) | glass
    # A pane lit at night is a window, not a lamp.
    lamps = np.array(['#emission-' in k and 'emission-off' not in k and ('#night' not in k or 'glass' not in k) for k in names])
    points = pos.reshape(-1, 3)
    parts = building_lod.connected_pieces(points, np.arange(len(points)).reshape(-1, 3))[::3]
    lattice = np.zeros(len(pos), dtype=bool)
    for part in np.unique(parts):
        own = parts == part
        spread = pos[own].reshape(-1, 3)-pos[own].reshape(-1, 3).mean(axis=0)
        size = np.sort(np.ptp(spread@np.linalg.eigh(spread.T@spread)[1], axis=0))  # Along its own axes: a brace leans.
        if size[1] < THIN*pixel and not lamps[own].any():
            lattice |= own & (count > .5*count[own].max()) & kept
            kept[own] = False
    slight = lattice & (level == 1 and count[lattice].sum() > LATTICE*count.sum())
    shining = lamps & kept & (level == 1 and (run or box or lamps.sum() <= 12))
    which = np.flatnonzero(kept & ~cards & ~shining)
    keys = [(names[i], *np.round(piece['col'][i, :, :3].mean(axis=0)*5).tolist()) for i in which]
    lit = [(lamp(piece, np.flatnonzero(shining & (parts == part)), run), part) for part in np.unique(parts[shining])]
    left = which
    for tolerance in TOLERANCES[level] if len(which) else ():
        left, new = collapsed(pos[which], keys, tolerance*pixel, run, box)
        if len(left) <= SHARE*solid.sum():
            break
    result = [carried(piece, which[left], new)] if len(left) else []
    result += [own for own, _ in lit]
    if result:
        views = [frame(e, a) for e, a in (((12, 0), (35, -40), (35, 40), (60, 0)) if wall else ((35, 45), (35, 135), (35, 225), (35, 315), (89.9, 0)))]
        solids = kept & ~cards
        after = np.concatenate([parts[which][left], *(np.full(len(own['mat']), part) for own, part in lit)])
        result = [joined(*result)]
        result[0]['pos'] = raised(pos[solids], result[0]['pos'], (parts[solids], after), views, 1.5*pixel)
    if box:  # A module's thin parts stay where they alone reach its box: a scaffold's posts, a mast.
        rest = np.concatenate([r['pos'] for r in result]).reshape(-1, 3) if result else points[:1]
        low, high = rest.min(axis=0)-.5*pixel, rest.max(axis=0)+.5*pixel
        for part in np.unique(parts[lattice]):
            own = lattice & (parts == part)
            slight |= own & ((pos[own] < low) | (pos[own] > high)).any()
    if slight.any():
        result.append({key: value[slight] for key, value in piece.items()})
    if cards.any():
        result.append(leaves(piece, cards, CARDS[level]))
    if not result:  # A thread thinner than a pixel throughout: its place in the kit stays.
        most = np.linalg.norm(cross, axis=1).argmax()
        result.append({key: value[most:most+1] for key, value in piece.items()})
    return joined(*result)


def albedo(material, known={}):
    """A board material's mean colour, linear."""
    key = material.split('#')[0]
    if key not in known:
        source = read_material(TEXTURES/(key+'.tres'), TEXTURES)
        image = Image.open(source['albedo']).convert('RGB')
        known[key] = ((np.asarray(image.resize((64, 64), Image.BOX))/255)**2.2).mean(axis=(0, 1))*source['tint'][:3]
    return known[key]


def seen(piece, length, plane, materials, ground=False):
    """What the iso camera sees of a storey's bay through the face `plane` in front of it: a triangle for each cell of the
    face (-1: none), and how far behind the face it lies. The same storeys stand over it and under it, but at the ground."""
    pos = piece['pos']
    cards, _ = finishes(piece, materials)
    across = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])@np.array([0, math.cos(ISO), -math.sin(ISO)])
    faces = np.flatnonzero((across < -1e-9) & ~cards)
    columns, lines = round(length/CELL), round(LEVEL/CELL)
    nearest, owner = np.full(columns*lines, np.inf), np.full(columns*lines, -1)
    for shift in (0,) if ground else (-LEVEL, 0, LEVEL):
        face = np.stack([pos[faces][..., 0], pos[faces][..., 2]+shift+(pos[faces][..., 1]-plane)*math.tan(ISO)], axis=-1)/CELL
        for t, cell, inside, weights in covering(face, columns, lines):
            cells, own = cell[inside], faces[t[np.nonzero(inside)[0]]]
            depth = sum(weights[k]*pos[faces][t, k, 1][:, None] for k in range(3))[inside]
            order = np.lexsort((depth, cells))
            cells, own, depth = cells[order], own[order], depth[order]
            first = np.r_[True, cells[1:] != cells[:-1]][:len(cells)]
            cells, own, depth = cells[first], own[first], depth[first]
            closer = depth < nearest[cells]
            nearest[cells[closer]], owner[cells[closer]] = depth[closer], own[closer]
    nearest, owner = nearest.reshape(lines, columns), owner.reshape(lines, columns)
    for line in range(lines-2, -1, -1) if ground else ():  # Under its foot the ground storey goes on down.
        open_ = owner[line] < 0
        nearest[line, open_], owner[line, open_] = nearest[line+1, open_], owner[line+1, open_]
    return owner, np.where(owner < 0, 0, nearest-plane)


def storey_plane(pieces):
    """The y the storeys' faces mostly stand at, over the whole kit: one plane, so no storey leaves a ledge."""
    result = []
    for piece, length in pieces:
        view = frame(0, 0)
        owner = visible_samples(piece['pos'], np.arange(len(piece['pos'])), *view, 2)
        depth = piece['pos'][..., 1].mean(axis=1)
        order = np.argsort(depth)
        share = np.cumsum(owner[order])/max(owner.sum(), 1)
        outer = order[(share > .05) & (share <= .6)]
        if len(outer) and owner[outer].sum():
            result.append(np.average(depth[outer], weights=owner[outer]))
    return float(np.median(result))


def flat(piece, length, plane, foot, materials, ground):
    """A storey's bay as one face on the storeys' plane (its foot at y `foot`), its windows, bands and doors as areas on
    it, each in its own material and the mean colour of what the iso camera sees there. None where it stands far out."""
    owner, behind = seen(piece, length, plane, materials, ground)
    if (behind < -TURRET[0]).mean() > TURRET[1]:
        return None
    # A surface: a material in one paint.
    surface = [(mat, *paint) for mat, paint in zip(piece['mat'].tolist(), np.round(piece['col'][..., :3].mean(axis=1)*4).tolist())]
    surfaces = sorted({surface[t] for t in np.unique(owner[owner >= 0])})
    names = [mat for mat, *_ in surfaces]
    cards, _ = finishes(piece, materials)
    pos, normal = piece['pos'], piece['nrm'].mean(axis=1)
    # Tops of ledges catch more light than the face and recesses less: their colour carries that.
    light = np.where(normal[:, 2] > .7, 1.25, np.where(normal[:, 2] < -.2, .7, 1.0))
    shown = np.where(owner[..., None] >= 0, piece['col'][owner][..., :, :3].mean(axis=2)*light[owner][..., None], 1)
    shown = shown*np.clip(1.06-.06*behind, .55, 1)[..., None]
    label = np.array([[surfaces.index(surface[t]) if t >= 0 else -1 for t in row] for row in owner])
    pigment = np.array([albedo(name) for name in names])
    look = pigment[label]*shown
    lit = np.array(['#emission-' in name and 'emission-off' not in name for name in names])
    paint = np.array(['#paint' in name for name in names])
    sizes = np.bincount(label[label >= 0], minlength=len(names))
    # Surfaces that hardly differ are one: the larger takes the other in.
    for a in np.argsort(sizes, kind='stable'):
        for b in np.argsort(-sizes, kind='stable'):
            if sizes[b] > sizes[a] and not lit[a] and not lit[b] and paint[a] == paint[b] and \
                    np.abs((pigment[a]*shown[label == a].mean(axis=0) if sizes[a] else pigment[a])**.45
                           -(pigment[b]*shown[label == b].mean(axis=0))**.45).max() < .07:
                label[label == a] = b
                sizes = np.bincount(label[label >= 0], minlength=len(names))
                break
    base = int(np.argmax(np.where(lit, 0, sizes)))
    label[label < 0] = base
    # Each area is the rectangle of one surface that brings the face's look nearest to the piece's.
    tone = np.clip(look, 0, 1)**.45
    mean = {k: tone[label == k].mean(axis=0) for k in np.unique(label).tolist()}
    drawn, painted, areas = np.broadcast_to(mean[base], tone.shape).copy(), np.full(label.shape, base), []
    while len(areas) < AREAS:
        best = None
        for k in mean:
            gain = np.clip((np.abs(tone-drawn).max(axis=2)-np.abs(tone-mean[k]).max(axis=2))/.25, -1.5, 1)
            gain += np.where(lit[label], np.where(label == k, painted != k, -1.0*(painted == label)), 0)
            if lit[k]:  # A light is no larger than it is.
                gain[label != k] = -1
            sums = np.vstack((np.zeros(label.shape[1]), np.cumsum(gain, axis=0)))
            for low in range(label.shape[0]):
                rows = sums[low+1:]-sums[low]
                run = np.cumsum(rows, axis=1)
                least = np.minimum.accumulate(np.hstack((np.zeros((len(run), 1)), run[:, :-1])), axis=1)
                r, c = np.unravel_index(np.argmax(run-least), run.shape)
                value = (run-least)[r, c]
                if best is None or value > best[0]+1e-9:
                    start = int(np.argmin(np.hstack(([0], run[r, :c])) if c else [0]))
                    best = (value, int(k), low, low+1+int(r), start, int(c)+1)
        if best is None or best[0]*CELL**2 < AREA:
            break
        areas.append(best[1:])
        painted[best[2]:best[3], best[4]:best[5]] = best[1]
        drawn[best[2]:best[3], best[4]:best[5]] = mean[best[1]]
    result = []
    covered = np.zeros(label.shape, dtype=int)
    for depth, (_, z0, z1, x0, x1) in enumerate(areas):
        covered[z0:z1, x0:x1] = depth+1
    for depth, (k, z0, z1, x0, x1) in enumerate([(base, 0, *label.shape[:1], 0, label.shape[1]), *areas]):
        own = covered == depth
        if not own.any():
            continue
        colour = np.clip(look[own].mean(axis=0)/np.maximum(pigment[k], 1e-3), 0, 1)
        z0, z1, x0, x1 = z0*CELL, z1*CELL, x0*CELL, x1*CELL
        if depth == 0:
            x1 = length
        y0, y1 = (foot+(plane-foot)*z/LEVEL-STEP*depth for z in (z0, z1))
        corners = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z1], [x0, y1, z1]])
        # The material's own texture runs on over the area, from the largest triangle in it that has one.
        like = [t for t in np.unique(owner[own]) if t >= 0 and piece['mat'][t] == names[k]] or np.flatnonzero(piece['mat'] == names[k]).tolist()
        t = max(like, key=lambda i: np.linalg.norm(np.cross(pos[i, 1]-pos[i, 0], pos[i, 2]-pos[i, 0])))
        uv = piece['uv'][t, 0]+(corners-pos[t, 0])@np.linalg.pinv(pos[t, 1:]-pos[t, 0])@(piece['uv'][t, 1:]-piece['uv'][t, 0])
        order = [[0, 1, 2], [0, 2, 3]]
        result.append({'pos': corners[order], 'uv': uv[order], 'nrm': np.tile(unit(np.cross(corners[1]-corners[0], corners[3]-corners[0])), (2, 3, 1)),
                       'col': np.tile(np.append(colour, 1), (2, 3, 1)), 'mat': np.array([names[k]]*2)})
    if cards.any():
        result.append(leaves(piece, cards, CARDS[2]))
    return joined(*result)


def lid(piece, plane):
    """A roof edge whose foot stands further in than the storeys' plane closes their top with a strip under it;
    what only lies along the edge closes nothing."""
    points = piece['pos'].reshape(-1, 3)
    if points[:, 2].max() < 1.5:
        return piece
    foot = points[(points[:, 2] < 1.5) & (points[:, 2] > -3)]
    if len(foot) and foot[:, 1].min() <= plane+.05:
        return piece
    length = round(points[:, 0].max())
    corners = np.array([[0, plane-.05, .01], [length, plane-.05, .01], [length, 1, .01], [0, 1, .01]])
    t = int(np.linalg.norm(np.cross(piece['pos'][:, 1]-piece['pos'][:, 0], piece['pos'][:, 2]-piece['pos'][:, 0]), axis=1).argmax())
    order = [[0, 1, 2], [0, 2, 3]]
    return joined(piece, {'pos': corners[order], 'nrm': np.tile([0., 0, 1], (2, 3, 1)), 'col': np.tile(piece['col'][t].mean(axis=0), (2, 3, 1)),
                          'uv': corners[order][..., :2]/12, 'mat': piece['mat'][[t, t]]})


def laid(spec):
    """What a kit's JSON lays along its walls: its storeys' pieces and its roofs' edges, each with its length."""
    shared, storeys, edges = spec.get('shared', {}), {}, {}

    def runs(entries, common, into):
        for run in ({**common, **entry} for entry in entries):
            for name in run.get('bays', [])+[run[k] for k in ('entrance', 'solid') if run.get(k)]:
                into[name] = run.get('bay', shared.get('bay'))
            for key in ('ends', 'under', 'round', 'shallow'):
                if run.get(key):
                    into[run[key]['piece']] = run[key]['length']
            for end in ('start', 'end'):
                if run.get('joints'):
                    into[run['joints'][end]] = run['joints']['length']

    for solid in (source['solid'] for source in (shared, *spec['variants']) if source.get('solid')):
        storeys[solid] = shared['bay']
    for variant in spec['variants']:
        for role in ('base', 'floor', 'top', 'single'):
            runs(variant.get(role, []), shared.get(role, {}), storeys)
    ground = set()
    for variant in spec['variants']:
        first = {}
        runs(variant.get('base', []), shared.get('base', {}), first)
        ground |= set(first)
    for roof in spec['roofs'].values():
        runs(roof.get('runs', []), {}, edges)
    return storeys, ground, edges


def fortress_hull(name, piece):
    """Fit the near kit's openings to the light fortress's closed distant hull.

    One hex can repeat a bay on six sides of every storey. Keep the panes and the
    entrance on the wall section, so the interior cut still has one continuous edge.
    """
    prefix = 'structures/buildings/fortress-'
    points = piece['pos']
    width, _, height = points.max(axis=(0, 1))
    faces, materials = [], []

    def face(material, a, b, c, d):
        faces.extend(((a, b, c), (a, c, d)))
        materials.extend((prefix+material, prefix+material))

    # Keep the front at the top coping's projection. The end pieces and the
    # adjoining bays have to be on the same line, even above a ground plinth.
    def panel(x0, x1, z0, z1, material='wall', y=-1.55):
        face(material, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

    if name == 'battlements-merlon':
        # Continuous parapet and raised concrete block with an uninterrupted roof edge.
        z, front, back = 1.75, -1.74, 2.62
        crest = points[points[..., 2] == height, 0]
        left, right = crest.min(), crest.max()
        panel(0, width, 0, z, 'concrete', front)
        panel(width, 0, .6, z, 'concrete', back)
        face('concrete', (0, front, z), (width, front, z), (width, back, z), (0, back, z))
        face('roof', (0, front, 0), (width, front, 0), (width, back, 0), (0, back, 0))
        panel(left, right, z, height, 'concrete', front)
        panel(right, left, z, height, 'concrete', back)
        face('concrete', (left, back, z), (left, front, z), (left, front, height), (left, back, height))
        face('concrete', (right, front, z), (right, back, z), (right, back, height), (right, front, height))
        rim = np.array([(left, front), (right, front), (right, back), (left, back)])
        inner = rim + np.array([[.8, .8], [-.8, .8], [-.8, -.8], [.8, -.8]])
        for i in range(4):
            face('concrete', (*rim[i-1], height), (*rim[i], height), (*inner[i], height), (*inner[i-1], height))
        face('dark', *((*pt, height) for pt in inner))
    else:
        panel(0, width, 0, height)
        if not name.endswith('-plain'):
            # Separate the narrow frame from the cross-section used to measure rooms.
            door = name.endswith('-door')
            surface = 'steel' if door else 'glass'
            opening = points[(piece['mat'] == prefix+surface) & (piece['nrm'][:, 0, 1] < -.99)]
            left, _, bottom = opening.min(axis=(0, 1))
            right, _, top = opening.max(axis=(0, 1))
            inset = .12 if door else .24
            middle = (left+right)*.5
            panel(left, right, bottom, top, 'dark', -1.59)
            panel(left+inset, middle-inset/2, bottom+inset, top-inset, surface, -1.63)
            panel(middle+inset/2, right-inset, bottom+inset, top-inset, surface, -1.63)

    pos = np.asarray(faces)
    normal = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    uv = pos[:, :, [0, 2]]
    for i, axis in enumerate((0, 2)):
        side = np.abs(normal[:, axis]) > .5
        uv[side, :, i] = pos[side, :, 1]
    materials = np.array(materials)
    colours = np.ones((*pos.shape[:2], 4))
    if name == 'battlements-merlon':
        for key in set(materials):
            colours[materials == key] = piece['col'][piece['mat'] == key].mean(axis=(0, 1))
    return dict(pos=pos, nrm=np.repeat(normal[:, None], 3, axis=1), col=colours,
                uv=uv/[12, -12], mat=materials)


def far_kit(kit, folder):
    """A kit's near level and its two far ones: name -> triangles, by level."""
    path = DATA/'models/buildings'/folder/f'{kit}-pieces.glb'
    spec = json.loads((DATA/'models/buildings'/folder/f'{kit}.json').read_text(encoding='utf-8'))
    model, near = near_pieces(path)
    if kit == 'building-light':  # Its walls are hand-made, what stands on its roofs is standard_buildings.py's.
        roof, fittings = near_pieces(HERE/'art/building_light_roof.glb')
        kit_json.rebased(roof['materials'], HERE/'art', path.parent)
        near = {name: piece for name, piece in near.items() if any(name in laid(spec)[i] for i in (0, 2))} | fittings
        merged = model['materials']+[m for m in roof['materials'] if m['id'] not in {m['id'] for m in model['materials']}]
        model |= level_model(near, merged, '-lod0', {node['id']: node for node in model['nodes']})
    materials = model['materials']
    storeys, ground, edges = laid(spec)
    for name, piece in near.items():  # A bay no variant lays now is a bay all the same.
        points = piece['pos'].reshape(-1, 3)
        if name not in storeys and name not in edges and points[:, 2].min() == 0 and points[:, 2].max() == LEVEL and points[:, 0].min() > -2 \
                and round(points[:, 0].max()) in storeys.values():
            storeys[name] = round(points[:, 0].max())
    middle = {}
    if kit == 'building-light':
        # The default light building's far walls are its author's: they stay.
        author = read_glb(path, 1, linear_colors=True)
        middle = {k: p for k, p in piece_triangles(author).items() if k not in fittings} | {k: fortress_hull(k, p) for k, p in near.items() if k.startswith('battlements-')}
        materials = [m for m in author['materials'] if m['id'] not in {m['id'] for m in materials}]+materials
        model['materials'] = materials
    walls = [(near[name], length) for name, length in storeys.items()]
    plane = storey_plane(walls)
    # A battered ground storey's foot stands further out than its top.
    feet = [np.quantile(depth[owner >= 0], .5)+plane for owner, depth in
            ((o[2:6], d[2:6]) for o, d in (seen(near[name], storeys[name], plane, materials, True) for name in ground)) if (owner >= 0).any()]
    foot = float(np.median(feet)) if feet and np.median(feet) < plane-1.5 else plane
    far = {1: {}, 2: {}}
    for name, piece in near.items():
        run, wall = name in storeys or name in edges, name in storeys
        far[1][name] = middle.get(name) or reduced(piece, materials, 1, run, wall)
        own = None
        if wall and kit not in TAPERED and (kit != 'building-light' or name.startswith('battlements-')):
            own = flat(piece, storeys[name], plane, foot if name in ground else plane, materials, name in ground)
        if own is None:
            own = reduced(far[1][name], materials, 2, run, wall)
        far[2][name] = lid(own, plane) if name in edges and kit not in TAPERED else own
    return model, far


def lifted(path):
    face_overlaps.check(path, fix=True)


def repaired(path, storey, mend=lifted):
    """Set faces of two looks in one plane apart, in the file (face_overlaps.py). The game takes a storey exactly LEVEL high: what
    mend lifted out of its top or foot is pressed back into the last half unit there, in its order. storey: a node's name to that
    of what keeps its height with it, or None."""
    def storeys(doc, blob):
        used = {}
        for node in doc['nodes']:
            if 'mesh' in node and storey(node['name']):
                for primitive in doc['meshes'][node['mesh']]['primitives']:
                    used.setdefault(storey(node['name']), {}).setdefault(primitive['attributes']['POSITION'], []).append(
                        face_overlaps.view(doc, blob, primitive['indices']).ravel())
        return {name: [(face_overlaps.view(doc, blob, index), np.unique(np.concatenate(own))) for index, own in parts.items()]
                for name, parts in used.items()}

    def box(parts):
        return min(p[own, 1].min() for p, own in parts), max(p[own, 1].max() for p, own in parts)

    before = {name: box(parts) for name, parts in storeys(*face_overlaps.load(path)).items()}
    for _ in range(3):  # What is pressed back can meet another face.
        mend(path)
        doc, blob = face_overlaps.load(path)
        for name, parts in storeys(doc, blob).items():
            (low, high), (foot, top) = before[name], box(parts)
            # A far level's topmost faces can have been a hand under the storey's top.
            low, high = (end if abs(at-end) < .25 else at for at, end in ((low, 0), (high, LEVEL)))
            for points, own in parts:
                points[own, 1] = np.interp(points[own, 1], (foot, low+.5, high-.5, top), (low, low+.5, high-.5, high))
        for index in {p['attributes']['POSITION'] for mesh in doc['meshes'] for p in mesh['primitives']}:
            points = face_overlaps.view(doc, blob, index)
            doc['accessors'][index].update(min=points.min(axis=0).tolist(), max=points.max(axis=0).tolist())
        face_overlaps.save(path, doc, blob)
        if not face_overlaps.check(path):
            break


def level_model(pieces, materials, suffix, places={}):
    """A level's pieces as the GLB writer takes them; places: nodes by name, whose place in the file theirs take."""
    known, parts, nodes, kept = {}, [], [], set()
    for name, item in pieces.items():
        by_material = {}
        corners = np.concatenate([item[key] for key in ('pos', 'nrm', 'col', 'uv')], axis=2).round(5)
        for key, triangle in zip(item['mat'].tolist(), corners.tolist()):
            by_material.setdefault(key, []).extend(known.setdefault(tuple(corner), len(known)) for corner in triangle)
        kept.update(by_material)
        refs = []
        for k, (key, indices) in enumerate(by_material.items()):
            parts.append({'id': f'{name}{suffix}-{k}', 'type': 'TRIANGLES', 'indices': indices})
            refs.append({'meshpartid': f'{name}{suffix}-{k}', 'materialid': key})
        node = {key: value for key, value in places.get(name+suffix, {}).items() if key in ('translation', 'rotation', 'scale')}
        nodes.append({**node, 'id': name+suffix, 'parts': refs, 'children': []})
    return {'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': [v for corner in known for v in corner], 'parts': parts}],
            'nodes': nodes, 'materials': [m for m in materials if m['id'] in kept]}


def write(kit, model, far, folder='standard', out=None):
    """Write the pieces with their far levels, and say in the kit's JSON that these hide the roof slab's body."""
    source = DATA/'models/buildings'/folder
    directory = out/folder if out else source
    directory.mkdir(parents=True, exist_ok=True)
    levels = {0: model, **{k: level_model(pieces, model['materials'], f'-lod{k}') for k, pieces in far.items()}}
    write_glb(directory/f'{kit}-pieces.glb', levels=levels, linear_colors=True, extras=model.get('extras') or None)
    spec = json.loads((source/f'{kit}.json').read_text(encoding='utf-8'))
    if not spec['shared'].get('hull'):
        spec['shared']['hull'] = True
        (directory/f'{kit}.json').write_text(kit_json.dumps(spec)+'\n', encoding='utf-8', newline='\n')
    elif out:
        (directory/f'{kit}.json').write_bytes((source/f'{kit}.json').read_bytes())


if __name__ == '__main__' and len(sys.argv) > 1:
    arguments = sys.argv[1:]
    out = None
    if arguments[0] == '--out':
        out, arguments = Path(arguments[1]), arguments[2:]
    for name in arguments:
        # A kit of another folder as <folder>/<kit>: civic/civic.
        folder, _, kit = name.rpartition('/')
        folder = folder or 'standard'
        path, spec = (DATA/'models/buildings'/folder/(kit+end) for end in ('-pieces.glb', '.json'))
        storeys = laid(json.loads(spec.read_text(encoding='utf-8')))[0]
        storey = lambda node: node if node.rsplit('-lod', 1)[0] in storeys else None
        repaired(path, storey)
        near, far = far_kit(kit, folder)
        write(kit, near, far, folder, out)
        repaired((out/folder if out else path.parent)/path.name, storey)
        print('FAR', kit, *('/'.join(str(sum(len(piece['mat']) for piece in level.values())) for level in far.values()).split()))
