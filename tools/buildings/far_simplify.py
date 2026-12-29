"""Fewer triangles for a far level, with the look kept: pure geometry on triangle soups, no Blender.

A soup is the dictionary far_levels.near_pieces makes: pos, nrm (N,3,3), col (N,3,4), uv (N,3,2) and mat (N) of N triangles.
far_level() makes one level. A Reference holds the near level's pictures from all round at the size the level first shows
at, and everything is judged against it:
panes() lays fewer and larger lit panes over many small ones, infill() walls up their reveals and bushes() boxes foliage;
collapse() takes corners away that move no surface by more than a tolerance, and lighten() chooses that tolerance for each
connected piece so that the triangles go where the pictures need them; mend() puts back what left a hole; prune() removes
the flat patches whose going shows least; tint() gives the colour of all that went to what stayed.
"""
import numpy as np
from scipy.ndimage import maximum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import building_lod
import far_levels as fl

# Views the pictures are taken from, (elevation, azimuth): low, the board's isometric angle, high, and overhead.
VIEWS = [(e, a) for e in (12, 35.26, 60) for a in range(0, 360, 45)] + [(35.26, a) for a in range(22, 360, 90)] + [(90, 0)]
SUNS = np.array([(.52, -.45, .73), (-.6, .35, .72)])
SUNS /= np.linalg.norm(SUNS, axis=1)[:, None]
OPEN = np.array([.45, .43, .40])  # The ground, seen where nothing of the building stands.
OUTLINE = .6  # What a sample adds to its difference where the outline changes.


def take(soup, chosen):
    return {key: value[chosen] for key, value in soup.items()}


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    return v/np.where(length > 1e-12, length, 1)


def cross(pos):
    return np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])


def weld(pos):
    """The soup's corners as shared points: (points, triangles)."""
    points, index = np.unique(np.round(pos.reshape(-1, 3), 3), axis=0, return_inverse=True)
    return points, index.reshape(-1, 3)


def edge_groups(tri, joins):
    """Connected triangles across the shared edges that joins(first triangle, second) accepts: a group number each."""
    a = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    a.sort(axis=1)
    owner = np.tile(np.arange(len(tri)), 3)
    order = np.lexsort((a[:, 1], a[:, 0]))
    a, owner = a[order], owner[order]
    same = (a[1:] == a[:-1]).all(axis=1)
    t0, t1 = owner[:-1][same], owner[1:][same]
    good = joins(t0, t1)
    n = len(tri)
    return connected_components(coo_matrix((np.ones(good.sum()), (t0[good], t1[good])), shape=(n, n)), directed=False)[1]


def patches(soup, degrees=12):
    """Each triangle's flat patch: connected, of one material, no edge bent more than degrees."""
    points, tri = weld(soup['pos'])
    normal = unit(cross(soup['pos']))
    _, mat = np.unique(soup['mat'], return_inverse=True)
    limit = np.cos(np.radians(degrees))
    return edge_groups(tri, lambda a, b: (mat[a] == mat[b]) & ((normal[a]*normal[b]).sum(axis=1) > limit))


def uv_maps(soup):
    """Each triangle's texture projection as a (2, 4) matrix over (x, y, z, 1): it follows a corner that moves in plane."""
    p, uv = soup['pos'], soup['uv']
    e = np.stack([p[:, 1]-p[:, 0], p[:, 2]-p[:, 0], unit(cross(p))*1.0], axis=1)
    d = np.stack([uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0], np.zeros((len(p), 2))], axis=1)
    bad = np.abs(np.linalg.det(e)) < 1e-9
    e[bad] = np.eye(3)
    d[bad] = 0
    m = np.linalg.solve(e, d)  # (N,3,2)
    offset = uv[:, 0]-np.einsum('ni,nij->nj', p[:, 0], m)
    return m, offset


def collapse(soup, tolerance, hole=0.0, sources=False):
    """Half-edge collapses, cheapest first, none moving a surface or an open edge by more than tolerance (root mean square of
    the planes a corner stood on). An opening smaller than hole across may close."""
    points, tri = weld(soup['pos'])
    alive = np.flatnonzero((tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 2] != tri[:, 0])
                           & (np.linalg.norm(cross(soup['pos']), axis=1) > 1e-6))
    source = alive.copy()
    tri = tri[alive]
    n0 = unit(cross(points[tri]))
    maps = uv_maps(take(soup, alive))
    _, mat = np.unique(soup['mat'][alive], return_inverse=True)
    count = len(points)
    # Planes by corner angle: a small face counts as much as a wall.
    q = np.zeros((count, 4, 4))
    w = np.zeros(count)
    p = points[tri]
    plane = np.column_stack((n0, -(n0*p[:, 0]).sum(axis=1)))
    outer = plane[:, :, None]*plane[:, None, :]
    for k in range(3):
        a, b = unit(p[:, (k+1) % 3]-p[:, k]), unit(p[:, (k+2) % 3]-p[:, k])
        angle = np.arccos(np.clip((a*b).sum(axis=1), -1, 1))
        np.add.at(q, tri[:, k], outer*angle[:, None, None])
        np.add.at(w, tri[:, k], angle)
    # Open edges and seams between materials: a fence plane along each.
    edges = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    owner = np.tile(np.arange(len(tri)), 3)
    key = np.sort(edges, axis=1)
    _, first, inverse, uses = np.unique(key, axis=0, return_index=True, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    low = np.full(len(uses), 1 << 60)
    high = np.zeros(len(uses), dtype=np.int64)
    np.minimum.at(low, inverse, mat[owner])
    np.maximum.at(high, inverse, mat[owner])
    fence = (uses[inverse] == 1) | (low != high)[inverse]
    if hole:
        # Small loops of open edges within a larger patch do not count.
        border = uses[inverse] == 1
        be = edges[border]
        ring = connected_components(coo_matrix((np.ones(len(be)), (be[:, 0], be[:, 1])), shape=(count, count)), directed=False)[1]
        lo, hi = np.full((count, 3), np.inf), np.full((count, 3), -np.inf)
        np.minimum.at(lo, ring[be].ravel(), points[be.ravel()])
        np.maximum.at(hi, ring[be].ravel(), points[be.ravel()])
        size = np.linalg.norm(np.where(np.isfinite(hi), hi-lo, 0), axis=1)
        flat = edge_groups(tri, lambda a, b: (n0[a]*n0[b]).sum(axis=1) > .97)
        plo, phi = np.full((len(tri), 3), np.inf), np.full((len(tri), 3), -np.inf)
        np.minimum.at(plo, flat, p.min(axis=1))
        np.maximum.at(phi, flat, p.max(axis=1))
        big = np.linalg.norm(phi-plo, axis=1)[flat]
        loop = size[ring[edges[:, 0]]]
        fence &= ~(border & (loop < hole) & (loop < .6*big[owner]))
    fe, fo = edges[fence], owner[fence]
    direction = unit(points[fe[:, 1]]-points[fe[:, 0]])
    side = unit(np.cross(direction, n0[fo]))
    fp = np.column_stack((side, -(side*points[fe[:, 0]]).sum(axis=1)))
    fout = fp[:, :, None]*fp[:, None, :]*2
    for k in range(2):
        np.add.at(q, fe[:, k], fout)
        np.add.at(w, fe[:, k], 2.0)

    chance = np.random.default_rng(0)
    for _ in range(400):
        if not len(tri):
            break
        e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
        e = np.unique(np.concatenate([e, e[:, ::-1]]), axis=0)
        h = np.column_stack((points[e[:, 1]], np.ones(len(e))))
        cost = np.sqrt(np.maximum(0, np.einsum('ni,nij,nj->n', h, q[e[:, 0]], h))/w[e[:, 0]])
        good = cost <= tolerance
        # No triangle that stays may turn over: every (collapse, triangle at its corner) pair.
        e, cost = e[good], cost[good]
        if not len(e):
            break
        corner_v = tri.ravel()
        order = np.argsort(corner_v, kind='stable')
        start = np.searchsorted(corner_v[order], np.arange(count+1))
        degree = start[e[:, 0]+1]-start[e[:, 0]]
        pair = np.repeat(np.arange(len(e)), degree)
        at = order[np.repeat(start[e[:, 0]], degree)+(np.arange(degree.sum())-np.repeat(np.cumsum(degree)-degree, degree))]
        t, k = at//3, at % 3
        v = e[pair, 1]
        stays = (tri[t] != v[:, None]).all(axis=1)
        pair, t, k, v = pair[stays], t[stays], k[stays], v[stays]
        moved = points[tri[t]]
        moved[np.arange(len(t)), k] = points[v]
        n = cross(moved)
        size = np.linalg.norm(n, axis=1)
        longest = np.max([np.linalg.norm(moved[:, i]-moved[:, i-1], axis=1) for i in range(3)], axis=0)
        flips = ((n*n0[t]).sum(axis=1) < .5*size) | (size < 1e-3*longest**2)
        bad = np.bincount(pair[flips], minlength=len(e)) > 0
        e, cost = e[~bad], cost[~bad]
        if not len(e):
            break
        # Among equals the shortest, then any: an independent set, each the cheapest of its ring. In a grid of equals a
        # fixed order would let one collapse a round.
        length = np.linalg.norm(points[e[:, 0]]-points[e[:, 1]], axis=1)
        order = np.lexsort((chance.permutation(len(e)), np.round(length, 3), np.round(cost/tolerance, 2)))
        e = e[order]
        rank = np.full(count, len(e))
        np.minimum.at(rank, e[:, 0], np.arange(len(e)))
        ring = rank.copy()
        for i in range(3):
            np.minimum.at(ring, tri[:, i], np.minimum(rank[tri[:, i-1]], rank[tri[:, i-2]]))
        chosen = np.flatnonzero((rank[e[:, 0]] == np.arange(len(e))) & (ring[e[:, 0]] == rank[e[:, 0]]))
        u, v = e[chosen, 0], e[chosen, 1]
        np.add.at(q, v, q[u])
        np.add.at(w, v, w[u])
        to = np.arange(count)
        to[u] = v
        tri = to[tri]
        keep = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 2] != tri[:, 0])
        tri, source, n0, mat = tri[keep], source[keep], n0[keep], mat[keep]
        maps = maps[0][keep], maps[1][keep]
        # The same triangle twice, through folding: once is enough.
        turn = np.argmin(tri, axis=1)
        rows = np.arange(len(tri))
        same = np.column_stack((tri[rows, turn], tri[rows, (turn+1) % 3], tri[rows, (turn+2) % 3]))
        _, one = np.unique(same, axis=0, return_index=True)
        if len(one) < len(tri):
            one.sort()
            tri, source, n0, mat = tri[one], source[one], n0[one], mat[one]
            maps = maps[0][one], maps[1][one]
    pos = points[tri]
    result = take(soup, source)
    old = result['pos']
    result['uv'] = np.einsum('nki,nij->nkj', pos, maps[0])+maps[1][:, None]
    # A corner that stayed keeps its normal and colour; one that moved takes the triangle's nearest.
    distance = np.linalg.norm(pos[:, :, None]-old[:, None], axis=3)
    nearest = distance.argmin(axis=2)
    rows = np.arange(len(pos))[:, None]
    result['col'] = result['col'][rows, nearest]
    result['nrm'] = result['nrm'][rows, nearest]
    result['pos'] = pos
    face = unit(cross(pos))
    turned = (result['nrm']*face[:, None]).sum(axis=2) < .8
    result['nrm'] = np.where(turned[..., None], face[:, None], result['nrm'])
    return (result, source) if sources else result


def shaded(n, sun=.75):
    """How light a surface of normal n is under each sun, or in the shadow with sun=0."""
    return .30+.12*n[..., 2:3]+sun*np.maximum(0, n@SUNS.T)


def looks(soup, paint):
    """Each triangle's look, lit and in shadow: its colour under two suns and its light at night (2,N,9) in display range,
    and its albedo. paint: material -> (mean albedo, light), linear."""
    keys, index = np.unique(soup['mat'], return_inverse=True)
    albedo = np.array([paint[key][0] for key in keys])[index]*soup['col'][..., :3].mean(axis=1)
    n = unit(soup['nrm'].mean(axis=1))
    light = np.array([paint[key][1] for key in keys])[index]
    look = [np.concatenate([albedo*shade[:, :1], albedo*shade[:, 1:], light], axis=1) for shade in (shaded(n), shaded(n, 0))]
    return np.sqrt(np.clip(look, 0, 1)).astype(np.float32), albedo


def spread(counts):
    """For rows with counts entries each: (the row of every entry, its number within the row)."""
    row = np.repeat(np.arange(len(counts)), counts)
    return row, np.arange(len(row))-np.repeat(np.cumsum(counts)-counts, counts)


def raster(flat, width):
    """Every sample (centres at halves) the triangles (N,3,2) cover, row by row: (sample, triangle, barycentrics)."""
    a, b, c = flat[:, 0], flat[:, 1], flat[:, 2]
    area = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1])
    y0 = np.ceil(flat[..., 1].min(axis=1)-.5).astype(int)
    rows = np.maximum(0, np.floor(flat[..., 1].max(axis=1)-.5).astype(int)-y0+1)*(np.abs(area) > 1e-9)
    t, k = spread(rows)
    y = y0[t]+k+.5
    # A barycentric is linear along the row: its slope and its value at x = 0.
    slope, value = [], []
    for p, q in ((b, c), (c, a), (a, b)):
        slope.append((p[t, 1]-q[t, 1])/area[t])
        value.append(((q[t, 0]-p[t, 0])*(y-p[t, 1])+p[t, 0]*(q[t, 1]-p[t, 1]))/area[t])
    slope, value = np.stack(slope), np.stack(value)
    with np.errstate(divide='ignore', invalid='ignore'):
        edge = -value/slope
    low = np.where(slope > 0, edge, np.where((slope == 0) & (value < 0), np.inf, -np.inf)).max(axis=0)
    high = np.where(slope < 0, edge, np.inf).min(axis=0)
    good = high >= low
    x0, x1 = np.zeros(len(t), int), np.full(len(t), -1)
    x0[good], x1[good] = np.ceil(low[good]-.5-1e-9), np.floor(high[good]-.5+1e-9)
    r, k = spread(np.maximum(0, x1-x0+1))
    x = x0[r]+k
    return (y[r]-.5).astype(np.int64)*width+x, t[r], (slope[:, r]*(x+.5)+value[:, r]).T


class Pictures:
    """The layers of a soup under every sample of every view, nearest first."""
    def __init__(self, soup, pixel, frame, samples, views=VIEWS):
        self.views, self.area = [], samples**2
        front = cross(soup['pos'])
        for elevation, azimuth in views:
            forward, right, up = fl.frame(elevation, azimuth)
            facing = np.flatnonzero(front@forward < 0)
            pos = soup['pos'][facing]
            every = np.stack([frame@right, frame@up], axis=-1)*(samples/pixel)
            corner = every.min(axis=0)-2
            width, height = np.ceil(every.max(axis=0)-corner).astype(int)+3
            at, tri, bary = raster(np.stack([pos@right, pos@up], axis=-1)*(samples/pixel)-corner, width)
            far = (bary*(pos@forward)[tri]).sum(axis=1).astype(np.float32)
            order = np.lexsort((far, at))
            self.views.append((at[order].astype(np.int32), facing[tri[order]].astype(np.int32), far[order],
                               bary[order].astype(np.float32), width*height))

    def layers(self, view, groups, clear):
        """One view's first fragment at each sample it covers, and the first behind it of another group (-1 for none), as
        indices into its fragments. What is clear hides nothing: a fragment behind it counts as first too."""
        at, tri = self.views[view][:2]
        first = np.flatnonzero(np.r_[True, at[1:] != at[:-1]]) if len(at) else np.zeros(0, int)
        while True:
            through = clear[tri[first]] if len(first) else np.zeros(0, bool)
            again = first[through]+1
            again = again[again < len(at)]
            again = again[at[again] == at[again-1]]
            again = np.setdiff1d(again, first)
            if not len(again):
                break
            first = np.sort(np.concatenate([first, again]))
        behind = first+1
        for _ in range(12):
            same = behind < len(at)
            same[same] = (at[behind[same]] == at[first[same]]) & (groups[tri[behind[same]]] == groups[tri[first[same]]])
            if not same.any():
                break
            behind[same] += 1
        there = behind < len(at)
        there[there] = at[behind[there]] == at[first[there]]
        return first, np.where(there, behind, -1)

    def drop(self, alive):
        for v, (at, tri, far, bary, count) in enumerate(self.views):
            kept = alive[tri]
            self.views[v] = at[kept], tri[kept], far[kept], bary[kept], count


GROUND = np.concatenate([np.sqrt(OPEN)*.8, np.sqrt(OPEN)*.8, np.zeros(3)]).astype(np.float32)


def difference(a, b):
    return np.abs(a-b).sum(axis=1)/3


class Reference:
    """The near level's pictures at one size: at each sample the triangle in front, its look, and what its going costs."""
    def __init__(self, soup, clear, paint, pixel, samples, frame=None):
        look, albedo = looks(soup, paint)
        piece = pieces_of(soup)
        self.frame, self.pixel = soup['pos'].reshape(-1, 3) if frame is None else frame, pixel
        self.samples = samples
        pictures = Pictures(soup, pixel, self.frame, samples)
        self.look, self.covered, self.albedo, self.far, self.front, self.loss = [], [], [], [], [], []
        self.seen, self.area = np.zeros(len(soup['pos']), dtype=bool), pictures.area
        for v, (at, tri, far, bary, count) in enumerate(pictures.views):
            first, behind = pictures.layers(v, piece, clear)
            self.seen[tri[first]] = True
            top = np.r_[True, at[first][1:] != at[first][:-1]]
            under, top = behind[top], first[top]
            s, t = at[top], tri[top]
            shown = np.tile(GROUND, (count, 1))
            shown[s] = look[0, t]
            depth = np.full(count, np.inf, dtype=np.float32)
            depth[s] = far[top]
            self.far.append(depth)
            # The colour at the sample itself: weathered walls change along a face.
            mean = soup['col'][t, :, :3].mean(axis=1)
            here = np.zeros((count, 3), dtype=np.float32)
            here[s] = albedo[t]*(soup['col'][t, :, :3]*bary[top][..., None]).sum(axis=1)/np.maximum(mean, 1e-4)
            front = np.full(count, -1)
            front[s] = t
            loss = np.zeros(count, dtype=np.float32)
            loss[s] = np.where(under >= 0, difference(self.shown(v, look, s, tri[under], far[under]), look[0, t]),
                               difference(GROUND, look[0, t])+OUTLINE)
            for name, value in dict(look=shown, covered=front >= 0, albedo=here, front=front, loss=loss).items():
                getattr(self, name).append(value)

    def shown(self, view, look, at, tri, far):
        """What fragments look like. The near level casts the shadows, so whatever lies beneath its skin is in the dark."""
        return look[(far > self.far[view][at]+.3*self.pixel).astype(int), tri]

    def absent(self, piece, count):
        """What the going of each piece costs, in pixels of the view that shows it most, the others in place."""
        worst = np.zeros(count)
        for front, loss in zip(self.front, self.loss):
            owner = np.where(front >= 0, piece[front], -1)
            mine = owner >= 0
            worst = np.maximum(worst, np.bincount(owner[mine], loss[mine], minlength=count))
        return worst/self.area

    def errors(self, soup, own, piece, count, paint):
        """By how many pixels the picture of each piece (own: its number, a triangle) differs from the near level's, in the
        view that shows it most. piece: the near triangles' pieces."""
        look, _ = looks(soup, paint)
        pictures = Pictures(soup, self.pixel, self.frame, self.samples)
        worst = np.zeros(count)
        for v, (at, tri, far, _, samples) in enumerate(pictures.views):
            owner = own[tri]
            order = np.lexsort((far, owner, at))
            at, tri, far, owner = at[order], tri[order], far[order], owner[order]
            one = np.r_[True, (at[1:] != at[:-1]) | (owner[1:] != owner[:-1])] if len(at) else np.zeros(0, bool)
            at, tri, far, owner = at[one], tri[one], far[one], owner[one]
            shown = np.where(self.covered[v], piece[self.front[v]], -1)
            mine = shown[at] == owner
            total = np.bincount(owner[mine], difference(self.shown(v, look, at[mine], tri[mine], far[mine]), self.look[v][at[mine]]), minlength=count)
            present = np.zeros(samples, dtype=bool)
            present[at[mine]] = True
            lost = np.flatnonzero((shown >= 0) & ~present)
            total += np.bincount(shown[lost], self.loss[v][lost], minlength=count)
            more = ~mine & (far < self.far[v][at]-.05*self.pixel)
            extra = difference(look[0, tri[more]], self.look[v][at[more]])+np.where(self.covered[v][at[more]], 0, OUTLINE)
            total += np.bincount(owner[more], extra, minlength=count)
            worst = np.maximum(worst, total/self.area)
        return worst

    def residual(self, soup, piece, count, paint):
        """By how many pixels the whole soup's pictures differ, charged to the near piece each sample showed."""
        look, _ = looks(soup, paint)
        pictures = Pictures(soup, self.pixel, self.frame, self.samples)
        worst = np.zeros(count)
        for v, (at, tri, far, _, samples) in enumerate(pictures.views):
            first = np.flatnonzero(np.r_[True, at[1:] != at[:-1]])
            shown = np.tile(GROUND, (samples, 1))
            shown[at[first]] = self.shown(v, look, at[first], tri[first], far[first])
            covered = np.zeros(samples, dtype=bool)
            covered[at[first]] = True
            mine = np.flatnonzero(self.covered[v])
            error = difference(shown[mine], self.look[v][mine])+np.where(covered[mine], 0, 2*OUTLINE)
            worst = np.maximum(worst, np.bincount(piece[self.front[v][mine]], error, minlength=count))
        return worst/self.area


SIDES = np.array([(-1.0, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1)])


def reaches(soup, group, count, frame, share=.01):
    """Which sides of the model's outline box, but not its foot, each group reaches (count,5)."""
    far = np.full((count, len(SIDES)), -np.inf)
    np.maximum.at(far, group, (soup['pos']@SIDES.T).max(axis=1))
    return far > (frame@SIDES.T).max(axis=0)-share*np.ptp(frame, axis=0).max()


def holders(soup, group, frame):
    """Which groups hold the outline box, and at which sides (count,5): the largest of those that reach each."""
    area = np.bincount(group, np.linalg.norm(cross(soup['pos']), axis=1))
    there = reaches(soup, group, len(area), frame)
    first = np.where(there, area[:, None], -1).argmax(axis=0)
    return there & (np.arange(len(area))[:, None] == first)


def pieces_of(soup):
    points, tri = weld(soup['pos'])
    piece = building_lod.connected_pieces(points, tri)[tri[:, 0]]
    return np.unique(piece, return_inverse=True)[1]


LADDER = (.04, .08, .14, .22, .32, .45, .65)  # Tolerances, in pixels, each piece is tried at.
CLOSED = (.08, .22, .45)  # And with its small openings walled up.


def walled(soup, hole, depth):
    """The soup without the narrow sides (up to depth) of openings smaller than hole, whose rims collapse then closes."""
    points, tri = weld(soup['pos'])
    normal = unit(cross(soup['pos']))
    flat = edge_groups(tri, lambda a, b: (normal[a]*normal[b]).sum(axis=1) > .97)
    edges = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    owner = np.tile(np.arange(len(tri)), 3)
    index = np.unique(np.column_stack((edges, flat[owner])), axis=0, return_index=True, return_inverse=True, return_counts=True)
    rim = index[3][index[2].ravel()] == 1
    re, ro = edges[rim], owner[rim]
    # Each flat patch's rims, apart: a corner once a patch.
    corner = np.unique(np.column_stack((np.tile(flat[ro], 2), re.T.ravel())), axis=0, return_inverse=True)
    ids = corner[1].ravel().reshape(2, -1)
    nodes = len(corner[0])
    ring = connected_components(coo_matrix((np.ones(len(re)), (ids[0], ids[1])), shape=(nodes, nodes)), directed=False)[1]
    lo, hi = np.full((ring.max()+1, 3), np.inf), np.full((ring.max()+1, 3), -np.inf)
    place = points[corner[0][:, 1]]
    np.minimum.at(lo, ring, place)
    np.maximum.at(hi, ring, place)
    size = np.linalg.norm(hi-lo, axis=1)
    largest = np.zeros(flat.max()+1)
    np.maximum.at(largest, corner[0][:, 0], size[ring])
    loop = ring[ids[0]]
    small = (size[loop] < hole) & (size[loop] < .6*largest[flat[ro]])
    # The other triangles at a small rim: their patches, where no wider than the opening is deep.
    key = np.unique(re[small], axis=0)
    code = len(points)
    at_rim = np.isin(edges[:, 0]*code+edges[:, 1], key[:, 0]*code+key[:, 1])
    width = np.full(flat.max()+1, np.inf)
    low, high = np.full((flat.max()+1, 3), np.inf), np.full((flat.max()+1, 3), -np.inf)
    np.minimum.at(low, flat, soup['pos'].min(axis=1))
    np.maximum.at(high, flat, soup['pos'].max(axis=1))
    area = np.bincount(flat, np.linalg.norm(cross(soup['pos']), axis=1)/2)
    width = area/np.maximum(np.linalg.norm(high-low, axis=1), 1e-9)
    walls = np.unique(flat[ro[small]])
    sides = np.setdiff1d(np.unique(flat[owner[at_rim]]), walls)
    sides = sides[width[sides] < depth]
    return ~np.isin(flat, sides)


def solve(size, error, budget):
    """For each piece the row of (step, piece) tables that keeps the sum of errors least within budget triangles: from the
    last row up, always the step that mends most a triangle."""
    count = size.shape[1]
    rows, at, spent = np.arange(count), np.full(count, len(size)-1), 0
    while True:
        gain, cost = error[at, rows]-error, size-size[at, rows]
        value = np.where(gain > 1e-3, np.where(cost > 0, gain/np.maximum(cost, 1), np.inf), 0)
        best = value.argmax(axis=0)
        ratio = value[best, rows]
        order = np.argsort(-ratio, kind='stable')
        order = order[ratio[order] > 0]
        fits = spent+np.cumsum(np.maximum(cost[best[order], order], 0)) <= budget
        now = order[np.flatnonzero(fits)[:max(1, len(order)//8)]]
        if not len(now):
            return at
        spent += int(cost[best[now], now].sum())
        at[now] = best[now]


def proud(quads, shell, pixel, reach=.5):
    """The quads, each that the shell closes over within reach pixels stood before it: a frame that lost its opening else
    puts its window out."""
    if not len(quads['pos']):
        return quads
    group = edge_groups(weld(quads['pos'])[1], lambda a, b: np.ones(len(a), dtype=bool))
    n = patch_frames(quads, group)[0][group]
    a, ab, ac = shell['pos'][:, 0], shell['pos'][:, 1]-shell['pos'][:, 0], shell['pos'][:, 2]-shell['pos'][:, 0]
    face = np.cross(ab, ac)
    over = np.zeros(len(n))
    for k, (start, way) in enumerate(zip(quads['pos'].mean(axis=1), n)):
        turn = face@way
        near = np.flatnonzero((turn > 1e-9) & (np.abs(((a-start)*face).sum(axis=1)) < reach*pixel*turn))
        off = start-a[near]
        side = np.cross(off, way)
        u, v = -(ac[near]*side).sum(axis=1)/turn[near], (ab[near]*side).sum(axis=1)/turn[near]
        inside = (u >= 0) & (v >= 0) & (u+v <= 1)
        over[k] = max(0, (-(off*face[near]).sum(axis=1)/turn[near])[inside].max(initial=0))
    least = np.full(group.max()+1, np.inf)
    np.minimum.at(least, group, over)
    lift = np.where(least > 0, least+.04*pixel, 0)[group]
    return {**quads, 'pos': quads['pos']+(n*lift[:, None])[:, None]}


def lighten(soup, piece, quads, wall, near, whole, reference, paint, budget, hole):
    """Each connected piece at the tolerance that keeps the pictures best for its triangles, budget triangles in all.
    piece: the soup's pieces; quads, wall: the panes and the walls that stand with it; near, whole: the near soup and its
    triangles' pieces."""
    count = piece.max()+1
    pixel = reference.pixel
    steps, owners = [soup], [piece]
    # Pieces never meet, so the whole soup collapses at once, each piece by itself.
    now, own = soup, piece
    for tolerance in LADDER:
        now, source = collapse(now, tolerance*pixel, sources=True)
        own = own[source]
        steps.append(now)
        owners.append(own)
    kept = walled(soup, hole, .8*pixel)
    now, own = take(soup, kept), piece[kept]
    for tolerance in CLOSED:
        now, source = collapse(now, tolerance*pixel, hole=hole, sources=True)
        own = own[source]
        steps.append(now)
        owners.append(own)
    size = np.array([np.bincount(own, minlength=count) for own in owners]+[np.zeros(count, int)])
    error = [np.zeros(count)]+[reference.errors(step, own, whole, count, paint) for step, own in zip(steps[1:], owners[1:])]
    error = np.array(error+[reference.absent(whole, count)])
    held = holders(soup, piece, reference.frame)
    for cost, step, own in zip(error, steps+[take(soup, slice(0))], owners+[piece[:0]]):
        cost[(held & ~reaches(step, own, count, reference.frame)).any(axis=1)] = 1e9
    best = None
    for _ in range(6):
        at = solve(size, error, budget)
        parts = [take(step, at[own] == k) for k, (step, own) in enumerate(zip(steps, owners))]
        made = {key: np.concatenate([part[key] for part in parts]) for key in soup}
        made = {key: np.concatenate([made[key], wall[key]]) for key in soup}
        stood = proud(quads, made, pixel)
        full = {key: np.concatenate([made[key], stood[key]]) for key in soup}
        left = reference.residual(full, whole, count, paint)
        if best is None or left.sum() < best[0]:
            best = left.sum(), full
        # A piece whose place shows wrong with all the others' changes costs that much at this step and the coarser.
        for k in range(len(size)):
            worse = (size[k] <= size[at, np.arange(count)]) & (left > error[k])
            error[k][worse] = left[worse]
        error[0] = 0
    return best[1]


def prune(soup, reference, clear, paint, budget):
    """Remove the flat patches no picture shows, then those whose going changes them least a triangle, to the budget."""
    group = patches(soup)
    look, _ = looks(soup, paint)
    pictures = Pictures(soup, reference.pixel, reference.frame, reference.samples)
    alive = np.ones(len(soup['pos']), dtype=bool)
    groups = len(np.bincount(group))
    fixed = holders(soup, group, reference.frame).any(axis=1)
    # The largest patch of every finish stays, so no lamp or sign goes out and no level shows one the level before lost.
    area = np.bincount(group, np.linalg.norm(cross(soup['pos']), axis=1))
    for key in np.unique(soup['mat']):
        own = np.unique(group[soup['mat'] == key])
        fixed[own[area[own].argmax()]] = True
    while True:
        error, shown = np.zeros(groups), np.zeros(groups, dtype=bool)
        for v, (at, tri, far, _, _) in enumerate(pictures.views):
            first, behind = pictures.layers(v, group, clear)
            s, g = at[first], group[tri[first]]
            shown[g] = True
            want, covered = reference.look[v][s], reference.covered[v][s]
            now, then = (reference.shown(v, look, s, tri[f], far[f]) for f in (first, behind))
            gain = difference(np.where((behind >= 0)[:, None], then, GROUND), want)-difference(now, want)
            gain += np.where(behind >= 0, 0, np.where(covered, OUTLINE, -OUTLINE))
            error = np.maximum(error, np.bincount(g, gain, minlength=groups)/pictures.area)
        left = np.bincount(group[alive], minlength=groups)
        excess = int(alive.sum()-budget)
        chosen = (left > 0) & ~shown & ~fixed
        if excess > 0 and not chosen.any():
            ratio = np.where((left > 0) & ~fixed, np.maximum(error, 0)/np.maximum(left, 1), np.inf)
            order = np.argsort(ratio, kind='stable')
            order = order[np.isfinite(ratio[order])]
            order = order[np.cumsum(left[order])-left[order] < min(excess, max(40, int(alive.sum()*.06)))]
            if not len(order):
                break
            chosen[order] = True
        if not chosen.any():
            break
        alive &= ~chosen[group]
        pictures.drop(alive)
    return take(soup, alive)


def panes(soup, cell, flush):
    """Fewer, larger quads for windows and lamps: those in one plane and one cell become one of their joint area, its
    material chosen so that each keeps its share. A pane larger than a cell stays."""
    area = np.linalg.norm(cross(soup['pos']), axis=1)/2
    keep = area > 1e-6
    soup, area = take(soup, keep), area[keep]
    normal = unit(cross(soup['pos']))
    points, tri = weld(soup['pos'])
    def planes(least):
        group = edge_groups(tri, lambda a, b: (normal[a]*normal[b]).sum(axis=1) > least)
        n = np.zeros((group.max()+1, 3))
        np.add.at(n, group, normal*area[:, None])
        return group, unit(n)
    group, n = planes(.98)
    # A band round a curve is no plane: it goes by its facets.
    bent = np.zeros(len(n), dtype=bool)
    bent[group[(normal*n[group]).sum(axis=1) < .98]] = True
    facet, _ = planes(.9999)
    group = np.unique(np.where(bent[group], len(n)+facet, group), return_inverse=True)[1]
    count = group.max()+1
    n = np.zeros((count, 3))
    np.add.at(n, group, normal*area[:, None])
    n = unit(n)
    n = np.round(n, 2)
    flat = np.abs(n[:, 2]) > .9
    right = np.where(flat[:, None], (1.0, 0, 0), unit(np.cross((0, 0, 1.0), np.where(flat[:, None], (1.0, 0, 0), n))))
    right = unit(right-(right*n).sum(axis=1)[:, None]*unit(n))
    n = unit(n)
    up = np.cross(n, right)

    def box(member, total):
        """(low, high) of each group's corners along right, up and the normal."""
        axes = np.stack([right, up, n], axis=1)[group]
        local = np.einsum('tka,tca->tck', axes, soup['pos'])
        low, high = np.full((total, 3), np.inf), np.full((total, 3), -np.inf)
        np.minimum.at(low, member, local.min(axis=1))
        np.maximum.at(high, member, local.max(axis=1))
        return low, high, local
    low, high, local = box(group, count)
    surface = np.bincount(group, area)
    extent = high-low
    _, mat = np.unique(soup['mat'], return_inverse=True)
    mixed = np.full(count, mat.max()+1), np.full(count, -1)
    np.minimum.at(mixed[0], group, mat)
    np.maximum.at(mixed[1], group, mat)
    mixed = mixed[0] != mixed[1]
    fill = surface/np.maximum(extent[:, 0]*extent[:, 1], 1e-9)
    large = (extent[:, :2].max(axis=1) > 3*cell) & (mixed | (fill < .85))
    # A large plain pane of few triangles stays as it is.
    size = np.bincount(group)
    stays = large & ~mixed & (size <= np.maximum(4, 3*surface/cell**2))
    # A large mosaic falls into cells of its own panes, everything else is one element. A pane's two halves have one middle.
    middle = ((local.min(axis=1)+local.max(axis=1))/2).round(2)
    split = np.where(large[group, None], np.floor(middle[:, :2]/cell), 0).astype(np.int64)
    rest = ~stays[group]
    _, element = np.unique(np.column_stack((group, split)), axis=0, return_inverse=True)
    element = element.ravel()
    # Elements of one plane and cell join, but those a cell or more in size.
    total = element.max()+1
    elow, ehigh, _ = box(element, total)
    owner = np.zeros(total, dtype=int)
    owner[element] = group
    earea = np.bincount(element, area, minlength=total)
    big = ((ehigh-elow)[:, :2].min(axis=1) > .6*cell) & (earea > .8*cell**2)
    centre = np.floor((elow+ehigh)/2/np.array([cell, cell, .5*cell])).astype(np.int64)
    facing = np.unique(np.round(n[owner]*4), axis=0, return_inverse=True)[1].ravel()
    key = np.column_stack((facing, centre, np.where(big, np.arange(total), -1)))
    cluster = np.unique(key, axis=0, return_inverse=True)[1].ravel()[element]
    clusters = cluster.max()+1
    use = rest
    clow, chigh, _ = box(cluster, clusters)
    result = {key: [] for key in soup}
    # The materials' areas, given out cluster by cluster so that each keeps its share.
    kinds = mat.max()+1
    names = np.unique(soup['mat'])
    share = np.zeros((clusters, kinds))
    np.add.at(share, (cluster[use], mat[use]), area[use])
    colour = np.zeros((clusters, 4))
    np.add.at(colour, cluster[use], soup['col'][use].mean(axis=1)*area[use, None])
    first = np.full(clusters, -1)
    first[cluster[use][::-1]] = np.flatnonzero(use)[::-1]
    # A pane of its own, neither joined nor a cell of a mosaic.
    single = np.array([len(np.unique(v)) == 1 for v in np.split(element[np.argsort(cluster, kind='stable')], np.cumsum(np.bincount(cluster))[:-1])])
    single &= ~large[group[np.unique(cluster, return_index=True)[1]]]
    owed = np.zeros(kinds)
    for c in range(clusters):
        if first[c] < 0:
            continue
        s = share[c].sum()
        owed += share[c]
        kind = int(np.argmax(np.where(share[c] > 0, owed, -np.inf)))
        owed[kind] -= s
        g = group[first[c]]
        w, h = np.maximum(chigh[c, :2]-clow[c, :2], 1e-6)
        # Flush on the wall it takes the area it had; in its opening, whose rim hides the rest, its whole box.
        shrink = 1 if single[c] and not flush else min(1, np.sqrt(s/(w*h)))
        x, y = (clow[c, :2]+chigh[c, :2])/2
        # The longer side keeps its length: a row of slits stays a band.
        w, h = w*shrink, h*shrink
        z = chigh[c, 2]
        corners = np.array([(x-w/2, y-h/2), (x+w/2, y-h/2), (x+w/2, y+h/2), (x-w/2, y+h/2)])
        at = corners[:, :1]*right[g]+corners[:, 1:]*up[g]+z*n[g]
        for order in ((0, 1, 2), (0, 2, 3)):
            result['pos'].append(at[list(order)])
            result['nrm'].append(np.tile(n[g], (3, 1)))
            result['col'].append(np.tile(colour[c]/s, (3, 1)))
            result['uv'].append(corners[list(order)]/np.array([18, -18]))
            result['mat'].append(names[kind])
    made = {key: np.array(value) for key, value in result.items()}
    whole = take(soup, stays[group])
    if not len(made['mat']):
        return whole
    return {key: np.concatenate([made[key], whole[key]]) for key in soup}


def patch_frames(soup, group):
    """Each group's plane: (normal, right, up), from its triangles' area."""
    n = np.zeros((group.max()+1, 3))
    np.add.at(n, group, cross(soup['pos']))
    n = unit(np.round(unit(n), 2))
    flat = np.abs(n[:, 2]) > .9
    right = np.cross((0, 0, 1.0), np.where(flat[:, None], (1.0, 0, 0), n))
    right = np.where(flat[:, None], (1.0, 0, 0), right)
    right = unit(right-(right*n).sum(axis=1)[:, None]*n)
    return n, right, np.cross(n, right)


def infill(quads, near, windows, pixel, front=.12, cell=.2, behind=.5):
    """Wall over the openings of the panes: (the wall's quads, the panes stood before them).

    Seen along a pane's own line, the wall round it is what most of the near surfaces round the pane lie on. Rectangles
    of it, grown from the panes over the wall, other panes and the frames round them, cover openings, reveals and the strips
    between: all that then hides goes. behind: how deep an opening may be, front: how far before the wall they stand, in
    pixels."""
    empty = {key: value[:0] for key, value in quads.items()}
    if not len(quads['pos']):
        return empty, quads
    group = edge_groups(weld(quads['pos'])[1], lambda a, b: np.ones(len(a), dtype=bool))
    count = group.max()+1
    n, right, up = patch_frames(quads, group)
    axes = np.stack([right, up, n], axis=1)
    local = np.einsum('tka,tca->tck', axes[group], quads['pos'])
    low, high = np.full((count, 3), np.inf), np.full((count, 3), -np.inf)
    np.minimum.at(low, group, local.min(axis=1))
    np.maximum.at(high, group, local.max(axis=1))
    size = cell*pixel
    facing = np.unique(np.round(n, 2), axis=0, return_inverse=True)[1].ravel()
    face = unit(cross(near['pos']))
    names, kind = np.unique(near['mat'], return_inverse=True)
    lit = np.isin(names, list(windows))
    move = np.zeros(count)
    out = {key: [] for key in quads}
    for f in range(facing.max()+1):
        mine = np.flatnonzero(facing == f)
        frame = axes[mine[0]]
        tri = np.flatnonzero(face@frame[2] > .985)
        if not len(tri):
            continue
        at = near['pos'][tri]@frame.T
        origin = at[..., :2].reshape(-1, 2).min(axis=0)-2*size
        width, height = np.ceil((at[..., :2].reshape(-1, 2).max(axis=0)-origin)/size).astype(int)+3
        sample, owner, bary = raster((at[..., :2]-origin)/size, width)
        depth = (bary*at[owner, :, 2]).sum(axis=1)
        plane = {}
        for q in mine:
            # The wall: the depth most of the ring round the pane has, at the pane's own depth or before it.
            x0, y0 = np.floor((low[q, :2]-origin)/size).astype(int)-2
            x1, y1 = np.ceil((high[q, :2]-origin)/size).astype(int)+2
            sx, sy = sample % width, sample//width
            ring = (sx >= x0) & (sx < x1) & (sy >= y0) & (sy < y1) & ~((sx >= x0+2) & (sx < x1-2) & (sy >= y0+2) & (sy < y1-2))
            ring &= (depth > high[q, 2]+.01*pixel) & (depth < high[q, 2]+behind*pixel) & ~lit[kind[tri[owner]]]
            if ring.sum() < 4:
                continue
            # Its finish, and the depth most of it has.
            finish = np.bincount(kind[tri[owner[ring]]]).argmax()
            bins = np.round(depth[ring][kind[tri[owner[ring]]] == finish]/(.05*pixel)).astype(int)
            value, number = np.unique(bins, return_counts=True)
            best = value[number.argmax()]
            key = next((k for k in plane if abs(k[0]-best) <= 3 and k[1] == finish), (best, finish))
            plane.setdefault(key, []).append(q)
        for (key, finish), members in plane.items():
            z = key*.05*pixel
            # What shows first in each cell, of what lies no further out than the wall.
            first = np.full(width*height, -1)
            use = np.flatnonzero((depth < z+.2*pixel) & (depth > z-behind*pixel))
            use = use[np.argsort(depth[use])]
            first[sample[use]] = kind[tri[owner[use]]]
            glass = maximum_filter(np.append(lit, False)[first].reshape(height, width), 5)
            there = (first.reshape(height, width) == finish) | (glass & (first.reshape(height, width) >= 0))
            total = np.pad(there.cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))

            def solid(x0, y0, x1, y1):
                return total[y1, x1]-total[y0, x1]-total[y1, x0]+total[y0, x0] >= .985*(x1-x0)*(y1-y0)
            rects = []
            for q in members:
                x0, y0 = np.maximum(0, np.floor((low[q, :2]-origin)/size+.5).astype(int))
                x1, y1 = np.minimum((width, height), np.ceil((high[q, :2]-origin)/size-.5).astype(int))
                x1, y1 = max(x1, x0+1), max(y1, y0+1)
                if any(r[0] <= x0 and r[1] <= y0 and r[2] >= x1 and r[3] >= y1 for r in rects):
                    continue
                if not solid(x0, y0, x1, y1):
                    continue
                grown = True
                while grown:
                    grown = False
                    for k, step in ((0, -1), (2, 1), (1, -1), (3, 1)):
                        r = [x0, y0, x1, y1]
                        r[k] += step
                        # Only the new line must stand, so that a long wall does not hide an open end.
                        line = [*r]
                        line[(k+2) % 4] = r[k]-step if step > 0 else r[k]+1
                        if min(r) < 0 or r[2] > width or r[3] > height:
                            continue
                        x, y, xx, yy = line
                        if xx > x and yy > y and total[yy, xx]-total[y, xx]-total[yy, x]+total[y, x] >= .97*(xx-x)*(yy-y):
                            x0, y0, x1, y1 = r
                            grown = True
                rects.append((x0, y0, x1, y1))
            rects = [r for i, r in enumerate(rects) if not any(
                (o[0] <= r[0] and o[1] <= r[1] and o[2] >= r[2] and o[3] >= r[3]) and (o != r or j < i)
                for j, o in enumerate(rects) if j != i)]
            for x0, y0, x1, y1 in rects:
                a, b = origin+np.array([x0, y0])*size, origin+np.array([x1, y1])*size
                # Every pane it would hide stands before it, also those that lay on the wall.
                under = mine[(low[mine, :2] < b).all(axis=1) & (high[mine, :2] > a).all(axis=1)
                             & (np.abs(high[mine, 2]-z) < behind*pixel)]
                move[under] = z+(front+.04)*pixel-high[under, 2]
                corners = np.array([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])])
                at3 = corners@frame[:2]+(z+front*pixel)*frame[2]
                # Its colour: the wall's there.
                sx, sy = sample % width, sample//width
                on = tri[owner[(np.abs(depth-z) < .1*pixel) & (sx >= x0) & (sx < x1) & (sy >= y0) & (sy < y1)]]
                on = on[kind[on] == finish]
                if not len(on):
                    continue
                one = take(near, on[:1])
                m, offset = uv_maps(one)
                uv = at3@m[0]+offset[0]
                for order in ((0, 1, 2), (0, 2, 3)):
                    out['pos'].append(at3[list(order)])
                    out['nrm'].append(np.tile(frame[2], (3, 1)))
                    out['col'].append(np.tile(near['col'][on].mean(axis=(0, 1)), (3, 1)))
                    out['uv'].append(uv[list(order)])
                    out['mat'].append(one['mat'][0])
    stood = {**quads, 'pos': quads['pos']+(n*move[:, None])[group][:, None]}
    if not out['mat']:
        return empty, stood
    return {key: np.array(value) for key, value in out.items()}, stood


def tint(soup, reference, clear, paint, plain, strength=1.0):
    """Give each corner the colour the reference shows round it, so that what went leaves its colour. Lights and the finishes in plain
    keep theirs."""
    look, albedo = looks(soup, paint)
    lit = look[0, :, 6:].any(axis=1)
    pictures = Pictures(soup, reference.pixel, reference.frame, reference.samples)
    _, corner = np.unique(np.concatenate([np.round(soup['pos'].reshape(-1, 3), 2), np.round(soup['nrm'].reshape(-1, 3)*4),
                                          np.repeat(np.unique(soup['mat'], return_inverse=True)[1], 3)[:, None]], axis=1),
                          axis=0, return_inverse=True)
    corner = corner.ravel().reshape(-1, 3)
    want, have = np.zeros((corner.max()+1, 3)), np.zeros((corner.max()+1, 3))
    bare = albedo/np.maximum(soup['col'][..., :3].mean(axis=1), 1e-4)
    every = np.zeros(len(soup['pos']), dtype=int)
    for v, (at, tri, far, bary, count) in enumerate(pictures.views):
        f, _ = pictures.layers(v, every, clear)
        f = f[reference.covered[v][at[f]] & ~lit[tri[f]]]
        t = tri[f]
        here = bare[t]*(soup['col'][t, :, :3]*bary[f][..., None]).sum(axis=1)
        for k in range(3):
            np.add.at(want, corner[t, k], reference.albedo[v][at[f]]*bary[f][:, k:k+1])
            np.add.at(have, corner[t, k], here*bary[f][:, k:k+1])
    calm = .02*pictures.area
    factor = np.clip((want+calm)/(have+calm), .3, 2)
    colour = soup['col'].copy()
    takes = ~lit & ~np.isin(soup['mat'], plain)
    colour[takes, :, :3] = np.clip(colour[takes, :, :3]*(1+strength*(factor[corner[takes]]-1)), 0, 1)
    return {**soup, 'col': colour}


def mend(soup, near, reference, group, least=.12, rounds=3):
    """The near patches put back where the ground shows through the soup."""
    for _ in range(rounds):
        pictures = Pictures(soup, reference.pixel, reference.frame, reference.samples)
        leak = np.zeros(group.max()+1)
        for v, (at, _, _, _, samples) in enumerate(pictures.views):
            open_ = reference.covered[v].copy()
            open_[at] = False
            leak = np.maximum(leak, np.bincount(group[reference.front[v][open_]], minlength=len(leak)))
        leaky = leak > least*reference.area
        if not leaky.any():
            break
        back = collapse(take(near, leaky[group]), .2*reference.pixel)
        soup = {key: np.concatenate([soup[key], back[key]]) for key in soup}
    return soup


def leafy(soup):
    """The triangles of tufts and clipped hedges: foliage by its material, or a green body that is no lawn."""
    piece = pieces_of(soup)
    low, high = np.full((piece.max()+1, 3), np.inf), np.full((piece.max()+1, 3), -np.inf)
    np.minimum.at(low, piece, soup['pos'].min(axis=1))
    np.maximum.at(high, piece, soup['pos'].max(axis=1))
    size = (high-low)[piece]
    colour = soup['col'].mean(axis=1)
    green = (colour[:, 1] > 1.4*np.maximum(colour[:, 0], colour[:, 2])) & (size[:, 2] > .3*size[:, :2].max(axis=1))
    return green | (np.char.find(soup['mat'].astype(str), 'foliage') >= 0)


def bushes(soup, pixel):
    """A box for each row of leafy tufts: alone each is a speck, together they are the green of a planter."""
    piece = pieces_of(soup)
    count = piece.max()+1
    low, high = np.full((count, 3), np.inf), np.full((count, 3), -np.inf)
    np.minimum.at(low, piece, soup['pos'].min(axis=1))
    np.maximum.at(high, piece, soup['pos'].max(axis=1))
    reach = max(1, .3*pixel)  # The tufts of a planter stand up to a unit apart.
    near = ((low[:, None] < high[None]+reach) & (high[:, None] > low[None]-reach)).all(axis=2)
    row = connected_components(coo_matrix(near), directed=False)[1]
    plan = np.prod((high-low)[:, :2], axis=1)
    out = {key: [] for key in soup}
    for r in range(row.max()+1):
        a, b = low[row == r].min(axis=0), high[row == r].max(axis=0)
        size = (b-a)[:2]*np.sqrt(min(1, plan[row == r].sum()/max(np.prod((b-a)[:2]), 1e-9)))/2
        middle = (a+b)/2
        x0, y0, x1, y1, z0, z1 = *(middle[:2]-size), *(middle[:2]+size), a[2], a[2]+.85*(b[2]-a[2])
        ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        mine = np.isin(piece, np.flatnonzero(row == r))
        # As dark as its tufts' many sides are together, seen from above.
        n = cross(soup['pos'][mine])
        colour = soup['col'][mine].mean(axis=(0, 1))
        colour[:3] *= np.average(shaded(unit(n)).mean(axis=1), weights=np.maximum(n[:, 2], 0))/shaded(np.array([0, 0, 1.0])).mean()
        for quad in [[(*p, z1) for p in ring]]+[[(*p, z0), (*q, z0), (*q, z1), (*p, z1)] for p, q in zip(ring, ring[1:]+ring[:1])]:
            quad = np.array(quad)
            n = unit(np.cross(quad[1]-quad[0], quad[2]-quad[0]))
            axes = np.delete(np.arange(3), np.abs(n).argmax())
            for order in ((0, 1, 2), (0, 2, 3)):
                corners = quad[list(order)]
                for key, value in dict(pos=corners, nrm=np.tile(n, (3, 1)), uv=corners[:, axes]/18, mat=soup['mat'][mine][0],
                                       col=np.tile(colour, (3, 1))).items():
                    out[key].append(value)
    return {key: np.array(value) for key, value in out.items()}


def far_level(near, paint, windows, cards, pixel, samples, budget, cell, flush, plain=()):
    """The near soup in budget triangles, for a largest pixel of this many units, looked at with samples a pixel along each
    side. windows, cards: which materials are panes or lamps, and cut-out leaves. None may be see-through. plain: see
    tint."""
    def of(soup, kind):
        return np.isin(soup['mat'], list(kind))
    reference = Reference(near, of(near, cards), paint, pixel, samples)
    leaves = of(near, cards)
    glazed = of(near, windows) & ~leaves
    tufts = leafy(near) & ~glazed
    group = patches(near)
    shown = (np.bincount(group, reference.seen) > 0)[group]
    solid = shown & ~glazed & ~leaves & ~tufts
    shell, others = take(near, solid), take(near, shown & leaves)
    if tufts.any():
        green = bushes(take(near, tufts), pixel)
        others = {key: np.concatenate([others[key], green[key]]) for key in near}
    quads = panes(take(near, shown & glazed), cell*pixel, flush) if glazed.any() else take(near, glazed)
    wall = take(near, slice(0))
    if flush:
        wall, quads = infill(quads, take(near, shown & ~leaves), windows, pixel)
    # What the walled-up openings hide goes at once.
    both = {key: np.concatenate([shell[key], quads[key], wall[key]]) for key in near}
    flat = patches(shell)
    seen = Reference(both, np.zeros(len(both['pos']), dtype=bool), paint, pixel, samples, reference.frame).seen[:len(shell['pos'])]
    stays = (np.bincount(flat, seen) > 0)[flat]
    solid[np.flatnonzero(solid)[~stays]] = False
    shell = take(shell, stays)
    # What a pane or a leaf showed is charged to the piece of the shell nearest to it.
    piece = pieces_of(shell)
    whole = np.zeros(len(near['pos']), dtype=int)
    whole[solid] = piece
    rest = np.flatnonzero(~solid)
    whole[rest] = piece[cKDTree(shell['pos'].reshape(-1, 3)).query(near['pos'][rest].mean(axis=1))[1]//3]
    room = max(int(budget*.5), budget-len(quads['pos'])-len(wall['pos'])-len(others['pos']))
    soup = lighten(shell, piece, quads, wall, near, whole, reference, paint, int(room*1.12), 1.5*cell*pixel)
    soup = {key: np.concatenate([soup[key], others[key]]) for key in near}
    soup = mend(soup, near, reference, group)
    soup = prune(soup, reference, of(soup, cards), paint, budget)
    soup = tint(soup, reference, of(soup, cards), paint, list(plain))
    return soup
