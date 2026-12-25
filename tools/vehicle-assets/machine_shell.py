"""Solid parts for the industrial machines, port cranes, site props and guns: closed bodies with rolled edges, turned
parts, tubes and frames, in the board's shared materials. A `Machine` is one level of one model, a photo_shell Shell with
these parts added: 3 units to the metre, z up, a part's picture laid on it at the material's own size.

The near level (0) rolls the edges it is asked to; the farther ones leave them sharp. `pick` gives a value per level.
"""
import math
from collections import defaultdict
from contextlib import contextmanager

import numpy as np

from photo_shell import TREAD, WHITE, Shell

COMMON = 'structures/common/'
PAINT, STEEL, DARK, RUST = COMMON+'weathered-paint', COMMON+'matte-steel', COMMON+'painted-steel', COMMON+'rusted-steel'
BRIGHT, PLATE, STRIPES = COMMON+'satin-steel', COMMON+'worn-diamond-plate', COMMON+'hazard-stripes'
GLASS, GRILLE, LOUVRE, SLOTS = COMMON+'reflective-glass', COMMON+'grille', COMMON+'louvre', COMMON+'vent-slots'
CONCRETE = COMMON+'cast-concrete'
COACH, PANES = 'structures/vehicles/car', 'structures/vehicles/car-glass#glass'  # A road vehicle's sound paint and clear panes.
RUBBER = (.075, .073, .072)
# Units one repeat of the picture covers; a patterned one starts at the part's own corner, the others anywhere.
REPEAT = defaultdict(lambda: 18.0, {STRIPES: 3.0, PLATE: 5.0, GRILLE: 5.0, LOUVRE: 1.1, SLOTS: 3.6})
PATTERNED = {STRIPES, PLATE, GRILLE, LOUVRE, SLOTS}
SOFT = 42  # Faces that meet at less than this many degrees are one rounded surface.
FACES = {'b': (3, 2, 1, 0), 't': (4, 5, 6, 7), 'f': (0, 1, 5, 4), 'r': (1, 2, 6, 5), 'k': (2, 3, 7, 6), 'l': (3, 0, 4, 7)}


def unit(v):
    v = np.asarray(v, float)
    length = np.linalg.norm(v)
    return v/length if length > 1e-12 else v


def triangles_of(points, normal):
    """A flat ring's triangles, anticlockwise about its normal; a hollow outline is cut ear by ear."""
    order = list(range(len(points)))
    result = []

    def turn(i, j, k):
        return float(np.cross(points[j]-points[i], points[k]-points[j]) @ normal)
    if all(turn(order[i-1], order[i], order[(i+1) % len(order)]) > -1e-9 for i in range(len(order))):
        return [(0, k, k+1) for k in range(1, len(order)-1)]
    while len(order) > 3:
        for at in range(len(order)):
            i, j, k = order[at-1], order[at], order[(at+1) % len(order)]
            if turn(i, j, k) <= 1e-12:
                continue
            if any(min(turn(i, j, p), turn(j, k, p), turn(k, i, p)) > -1e-12 for p in order if p not in (i, j, k)):
                continue
            result.append((i, j, k))
            order.pop(at)
            break
        else:
            break  # Only slivers are left.
    result.append(tuple(order[:3]))
    return result


def rounded(points, radius, steps=2):
    """An outline (2D points) with its corners rounded: one radius for all, or one per corner."""
    result = []
    for i, p in enumerate(points):
        r = radius[i] if hasattr(radius, '__len__') else radius
        p, a, b = np.array(p, float), np.array(points[i-1], float), np.array(points[(i+1) % len(points)], float)
        if r <= 0:
            result.append(tuple(p))
            continue
        u, v = unit(a-p), unit(b-p)
        angle = math.acos(max(-1, min(1, float(u @ v))))
        back = min(r/math.tan(angle/2), .49*np.linalg.norm(a-p), .49*np.linalg.norm(b-p))
        r = back*math.tan(angle/2)
        centre = p+unit(u+v)*(r/math.sin(angle/2))
        start, end = p+u*back-centre, p+v*back-centre
        a0, sweep = math.atan2(start[1], start[0]), math.atan2(start[0]*end[1]-start[1]*end[0], float(start @ end))
        result += [tuple(centre+r*np.array((math.cos(a0+sweep*k/steps), math.sin(a0+sweep*k/steps)))) for k in range(steps+1)]
    return result


def belt(circles, sides):
    """The outline of a band drawn tight round circles (a, b, radius): a crawler track, a drive belt."""
    points = [(a+r*math.cos(math.tau*k/sides), b+r*math.sin(math.tau*k/sides)) for a, b, r in circles for k in range(sides)]
    points = sorted(set((round(a, 6), round(b, 6)) for a, b in points))
    hull = []
    for run in (points, points[::-1]):
        part = []
        for p in run:
            while len(part) > 1 and (part[-1][0]-part[-2][0])*(p[1]-part[-2][1])-(part[-1][1]-part[-2][1])*(p[0]-part[-2][0]) <= 1e-9:
                part.pop()
            part.append(p)
        hull += part[:-1]
    return hull


def along(outline, count):
    """`count` even stations round a closed outline: (point, direction) each."""
    ring = np.array(outline, float)
    steps = np.roll(ring, -1, axis=0)-ring
    lengths = np.linalg.norm(steps, axis=1)
    ends = np.concatenate(([0], np.cumsum(lengths)))
    result = []
    for k in range(count):
        d = ends[-1]*k/count
        i = min(int(np.searchsorted(ends, d, side='right'))-1, len(ring)-1)
        # The direction turns evenly through the corners.
        half = ends[-1]/count/2
        before, after = (ring[j % len(ring)]+steps[j % len(ring)]*(x-ends[j % len(ring)])/lengths[j % len(ring)]
                         for x in ((d-half) % ends[-1], (d+half) % ends[-1])
                         for j in [min(int(np.searchsorted(ends, x, side='right'))-1, len(ring)-1)])
        result.append((ring[i]+steps[i]*(d-ends[i])/lengths[i], unit(after-before)))
    return result


class Machine(Shell):
    """One level of a model built from solid parts."""

    def __init__(self, lod):
        super().__init__(None)
        self.lod, self.frame, self.count, self.shared = lod, np.eye(4), 0, {}
        self.dust = None  # (height, strength, colour): what the ground throws on the lowest parts.

    def pick(self, *values):
        """This level's value; the last one stands for the levels after it."""
        return values[min(self.lod, len(values)-1)]

    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, mirror=False):
        """Parts placed inside stand in a frame moved to (x, y, z), turned about its own x, then y, then z (degrees);
        `mirror` swaps its left and right first."""
        a, b, c = (math.radians(v) for v in (rx, ry, rz))
        m = np.eye(4)
        m[:3, :3] = (np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)))
                     @ np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))))
                     @ np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))))
        if mirror:
            m[:3, 0] *= -1
        m[:3, 3] = x, y, z
        before, self.frame = self.frame, self.frame @ m
        try:
            yield self
        finally:
            self.frame = before

    # -- Faces ---------------------------------------------------------------------------------------

    def emit(self, material, colour, points, normals, rings, uvs=None, facing=None):
        """Flat polygons over `points` (their corners' numbers in `rings`, anticlockwise from outside) with a normal per
        point, in one colour or one per point. Without `uvs` the picture is laid on along the axis each ring (or
        `facing`) faces most."""
        points, normals = np.asarray(points, float), np.asarray(normals, float)
        colours = np.broadcast_to(np.asarray(colour, float), points.shape)
        assert colours.max() <= 1, 'The game packs a vertex colour into bytes.'
        vertices, indices = self.parts.setdefault(material, ([], []))
        shared = self.shared.setdefault(material, {})
        size = REPEAT[material]
        shift = (0, 0) if material in PATTERNED else (self.count*.618034 % 1, self.count*.754878 % 1)
        turn, move = self.frame[:3, :3], self.frame[:3, 3]
        flip = np.linalg.det(turn) < 0
        world, lit = points @ turn.T+move, normals @ turn.T
        for ring in rings:
            corners = points[list(ring)]
            normal = np.zeros(3)
            for i in range(len(ring)):
                normal += np.cross(corners[i-1], corners[i])
            if np.linalg.norm(normal) < 1e-9:
                continue
            normal = unit(normal)
            look = np.abs(normal if facing is None else facing)
            axis = int(np.argmax(look+np.array((2e-3, 1e-3, 0))))
            u, v = ((1, 2), (0, 2), (0, 1))[axis]
            numbers = []
            for at in ring:
                uv = uvs[at] if uvs is not None else (points[at][u]/size+shift[0], -points[at][v]/size+shift[1])
                tint = colours[at]
                if self.dust:
                    height, strength, soil = self.dust
                    w = strength*max(0.0, 1-max(0.0, world[at][2])/height)**1.5
                    tint = tint*(1-w)+np.asarray(soil)*w
                vertex = (*world[at], *lit[at], *tint, 1.0, *uv)
                key = tuple(round(c, 5) for c in vertex)
                if key not in shared:
                    shared[key] = len(vertices)//12
                    vertices.extend(float(c) for c in vertex)
                numbers.append(shared[key])
            for i, j, k in triangles_of(corners, normal):
                three = (numbers[i], numbers[k], numbers[j]) if flip else (numbers[i], numbers[j], numbers[k])
                if len(set(three)) == 3:
                    indices.extend(three)

    def solid(self, material, colour, points, faces, cut=0.0, omit=(), uvs=None):
        """A closed body of flat faces, each a ring of point numbers, anticlockwise from outside. On the near level its
        edges are rolled by `cut`: shaded from one face round to the next. Faces that meet at less than SOFT degrees are
        one rounded surface. The faces numbered in `omit` are never seen and left out."""
        self.count += 1
        cut = cut if self.lod == 0 else 0
        points = np.asarray(points, float)
        kept = [i for i in range(len(faces)) if i not in omit]
        normals, areas, edges = {}, {}, {}
        for f in kept:
            total = np.zeros(3)
            for i in range(len(faces[f])):
                total += np.cross(points[faces[f][i-1]], points[faces[f][i]])
                edges[faces[f][i-1], faces[f][i]] = f
            areas[f], normals[f] = np.linalg.norm(total)/2, unit(total)
        limit = math.cos(math.radians(SOFT))

        def across(a, b):
            """The face over the edge a-b and whether the two are one surface."""
            other = edges.get((b, a))
            return other, other is not None and float(normals[edges[a, b]] @ normals[other]) > limit

        def round_corner(v, f, forward):
            """The faces after f about the point v, one way round."""
            result = []
            while True:
                ring = faces[f]
                i = ring.index(v)
                a, b = (v, ring[(i+1) % len(ring)]) if forward else (ring[i-1], v)
                g = edges.get((b, a))
                if g is None or g in result:
                    return result, g is not None
                result.append(g)
                f = g
        placed, lit = {}, {}
        for f in kept:
            ring = faces[f]
            for i, v in enumerate(ring):
                before, after = ring[i-1], ring[(i+1) % len(ring)]
                spin = [f]
                for forward in (True, False):  # The faces this one is rounded into, either way round the corner.
                    g = f
                    while True:
                        r = faces[g]
                        k = r.index(v)
                        other, soft = across(v, r[(k+1) % len(r)]) if forward else across(r[k-1], v)
                        if not soft or other in spin:
                            break
                        spin.append(other)
                        g = other
                lit[f, v] = unit(sum(normals[g]*areas[g] for g in spin))
                hard = [cut if (lambda o, s: o is not None and not s)(*across(*edge)) else 0 for edge in ((before, v), (v, after))]
                if any(hard):
                    into = [np.cross(normals[f], unit(points[v]-points[before])), np.cross(normals[f], unit(points[after]-points[v]))]
                    if abs(float(into[0] @ into[1])) > .999:
                        move = into[0]*max(hard)
                    else:
                        move = np.linalg.solve(np.array([*into, normals[f]]), np.array([*hard, 0]))
                        move *= min(1, 3*cut/max(np.linalg.norm(move), 1e-9))
                    placed[f, v] = points[v]+move
                else:
                    placed[f, v] = points[v]
        for f in kept:
            ring = faces[f]
            self.emit(material, colour, [placed[f, v] for v in ring], [lit[f, v] for v in ring], [range(len(ring))],
                      None if uvs is None else [uvs[v] for v in ring])
        if not cut:
            return
        for (a, b), f in edges.items():
            g = edges.get((b, a))
            if g is not None and f < g and not across(a, b)[1]:
                self.emit(material, colour, [placed[f, b], placed[f, a], placed[g, a], placed[g, b]],
                          [lit[f, b], lit[f, a], lit[g, a], lit[g, b]], [range(4)], facing=normals[f])
        for v in {v for f in kept for v in faces[f]}:
            first = next(f for f in kept if v in faces[f])
            chain, closed = round_corner(v, first, True)
            if not closed or len(chain) < 3:
                continue
            chain = [f for f in chain[::-1]]
            corner = [f for i, f in enumerate(chain) if np.linalg.norm(placed[f, v]-placed[chain[i-1], v]) > 1e-6]
            if len(corner) > 2:
                self.emit(material, colour, [placed[f, v] for f in corner], [lit[f, v] for f in corner], [range(len(corner))],
                          facing=normals[corner[0]])

    def fit(self, low, high):
        """Stretch the finished level a little to its exact box: a seeded heap differs from level to level. What lies
        under the ground goes down to the box's floor and no further."""
        meshes = {key: (np.array(vertices).reshape(-1, 12), indices) for key, (vertices, indices) in self.parts.items()}
        points = np.concatenate([vertices[:, :3] for vertices, _ in meshes.values()])
        least, most = points.min(0), points.max(0)
        least[2] = 0
        base = np.array((*low[:2], 0))
        for key, (vertices, indices) in meshes.items():
            vertices[:, :3] = base+(vertices[:, :3]-least)*(np.subtract(high, base)/(most-least))
            vertices[:, 2] = np.where(vertices[:, 2] < -.2, low[2], vertices[:, 2])
            self.parts[key] = (vertices.ravel().tolist(), indices)

    # -- Bodies --------------------------------------------------------------------------------------

    def hexa(self, material, colour, corners, cut=.1, omit='', uvs=None):
        """A six-sided body from its eight corners: the low four anticlockwise from above, then the high four. `omit`
        names faces left out: b(ottom) t(op) f(ront, -y) r(ight, +x) k (back, +y) l(eft, -x)."""
        self.solid(material, colour, corners, list(FACES.values()), cut, [i for i, k in enumerate(FACES) if k in omit], uvs)

    def box(self, material, colour, x0, x1, y0, y1, z0, z1, cut=.1, omit='', top=None):
        """A box; `top` (x0, x1, y0, y1) gives it another size up there."""
        a0, a1, b0, b1 = top or (x0, x1, y0, y1)
        self.hexa(material, colour, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                     (a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)], cut, omit)

    def prism(self, material, colour, outline, low, high, axis='x', cut=.1, omit='', high_outline=None):
        """An outline drawn out along an axis: (y, z) points for x, (x, z) for y, (x, y) for z. `omit` may leave out the
        end at `low` ('a'), the one at `high` ('b') or the sides ('s'); `high_outline` is the shape at the far end."""
        place = {'x': lambda t, p: (t, p[0], p[1]), 'y': lambda t, p: (p[0], t, p[1]), 'z': lambda t, p: (p[0], p[1], t)}[axis]
        ring, last = [tuple(p) for p in outline], [tuple(p) for p in high_outline or outline]
        if low > high:
            low, high, ring, last = high, low, last, ring
        area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1]))
        if (area > 0) == (axis == 'y'):
            ring, last = ring[::-1], last[::-1]
        n = len(ring)
        points = [place(low, p) for p in ring]+[place(high, p) for p in last]
        faces = [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
        left = [n] if 'a' in omit else []
        self.solid(material, colour, points, faces, cut, left+([n+1] if 'b' in omit else [])+(list(range(n)) if 's' in omit else []))

    def beam(self, material, colour, p, q, wide, high, up=(0, 0, 1), cut=0.0, omit='fk', end=None):
        """A straight bar from p to q, `wide` across and `high` along `up`; `end` (wide, high) tapers it to q. Its ends
        ('f' at p, 'k' at q) are open unless `omit` says otherwise."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        way = unit(q-p)
        side = unit(np.cross(way, up)) if abs(float(way @ unit(up))) < .999 else unit(np.cross(way, (1, 0, 0)))
        up = np.cross(side, way)
        corners = []
        for level in (-1, 1):
            for centre, (w, h) in ((p, (wide, high)), (q, end or (wide, high))):
                corners += [centre+side*s*w/2+up*level*h/2 for s in ((-1, 1) if centre is p else (1, -1))]
        self.hexa(material, colour, corners, cut, omit)

    def turned(self, material, colour, profile, sides, p=(0, 0, 0), axis=(0, 0, 1), start=0.0, uvs=None):
        """A shape turned about an axis through p: (distance along the axis, radius) points, first to last; radius 0
        closes it. The surface is on the left of the profile's way: for a solid part the distance rises along its outside."""
        self.count += 1
        axis = unit(axis)
        e1 = unit(np.cross((0, 0, 1) if abs(axis[2]) < .9 else (0, -1, 0), axis))
        e2 = np.cross(axis, e1)
        angles = [start+math.tau*k/sides for k in range(sides+1)]
        profile = [(float(t), float(r)) for t, r in profile]
        slopes = [unit((b[1]-a[1], -(b[0]-a[0]))) for a, b in zip(profile, profile[1:])]  # Outwards: (along, out).
        slopes = [(-s[0], -s[1]) for s in slopes]
        lengths = [math.dist(a, b) for a, b in zip(profile, profile[1:])]
        limit = math.cos(math.radians(SOFT))
        for i, (a, b) in enumerate(zip(profile, profile[1:])):
            if lengths[i] < 1e-9:
                continue
            ends = []
            for j in (i-1, i+1):
                n = np.array(slopes[i])*lengths[i]
                if 0 <= j < len(slopes) and lengths[j] > 1e-9 and np.dot(slopes[i], slopes[j]) > limit:
                    n = n+np.array(slopes[j])*lengths[j]
                ends.append(unit(n))
            points, normals, coords = [], [], []
            for (t, r), n in ((a, ends[0]), (b, ends[1])):
                for k, w in enumerate(angles):
                    out = math.cos(w)*e1+math.sin(w)*e2
                    points.append(np.asarray(p)+axis*t+out*r)
                    normals.append(axis*n[0]+out*n[1])
                    coords.append((k/sides, t) if uvs is None else uvs(k/sides, t, r))
            row = sides+1
            rings = [(k, k+1, row+k+1, row+k) for k in range(sides)]
            if a[1] <= 1e-9:
                rings = [(k, row+k+1, row+k) for k in range(sides)]
            elif b[1] <= 1e-9:
                rings = [(k, k+1, row+k) for k in range(sides)]
            self.emit(material, colour, points, normals, rings, None if uvs is None else coords)

    def rod(self, material, colour, p, q, radius, sides=8, caps='', roll=0.0):
        """A round bar from p to q; `caps` closes its ends (a at p, b at q), `roll` rounds their rims on the near level."""
        length = math.dist(p, q)
        roll = roll if self.lod == 0 else 0
        profile = ([(0, 0)] if 'a' in caps else [])+([(0, radius-roll), (roll, radius)] if roll and 'a' in caps else [(0, radius)])
        profile += ([(length-roll, radius), (length, radius-roll)] if roll and 'b' in caps else [(length, radius)])+([(length, 0)] if 'b' in caps else [])
        self.turned(material, colour, profile, sides, p, np.subtract(q, p), math.pi/sides)

    def pipe(self, material, colour, path, radius, sides=6, closed=False):
        """A round tube along a path of points, mitred at its bends: a handrail, a hose, a rope."""
        self.count += 1
        path = [np.asarray(p, float) for p in path]
        n = len(path)
        ways = [unit(path[(i+1) % n]-path[i]) for i in range(n if closed else n-1)]
        side = unit(np.cross(ways[0], (0, 0, 1) if abs(ways[0][2]) < .9 else (1, 0, 0)))
        rows = []
        for i, p in enumerate(path):
            before = ways[i-1] if i or closed else ways[0]
            after = ways[i] if i < len(ways) else ways[-1]
            across = unit(before+after)
            side = unit(side-before*float(side @ before))
            other = np.cross(before, side)
            row = []
            for k in range(sides):
                w = math.tau*(k+.5)/sides
                out = math.cos(w)*side+math.sin(w)*other
                shift = before*(-float(out @ across)/max(float(before @ across), .3))
                row.append((p+(out+shift)*radius, out))
            rows.append(row)
        for a, b in zip(rows, rows[1:]+(rows[:1] if closed else [])):
            points, normals = zip(*(a+b))
            self.emit(material, colour, points, normals, [(k, (k+1) % sides, sides+(k+1) % sides, sides+k) for k in range(sides)])

    def panel(self, material, colour, corners, uvs=None):
        """A flat panel seen from one side, anticlockwise; `uvs` lays a picture on by hand."""
        self.count += 1
        normal = unit(sum(np.cross(np.subtract(corners[i-1], corners[0]), np.subtract(corners[i], corners[0])) for i in range(len(corners))))
        self.emit(material, colour, corners, [normal]*len(corners), [range(len(corners))], uvs)

    # -- Fittings ------------------------------------------------------------------------------------

    def railing(self, colour, path, height=2.4, radius=.07, spacing=3.0, rails=2, closed=False):
        """A handrail over a path of deck points: posts, a top rail and knee rails."""
        sides = self.pick(5, 3)
        path = [np.asarray(p, float) for p in path]
        up = np.array((0, 0, 1.0))
        for k in range(rails if self.lod == 0 else 1):
            self.pipe(DARK, colour, [p+up*height*(1-k/rails) for p in path], radius, sides, closed)
        for a, b in zip(path, path[1:]+(path[:1] if closed else [])):
            count = max(1, round(np.linalg.norm(b-a)/(spacing*self.pick(1, 2))))
            for k in range(count+(0 if closed or b is not path[-1] else 1)):
                p = a+(b-a)*k/count
                self.pipe(DARK, colour, [p, p+up*height], radius, self.pick(4, 3))

    def ladder(self, colour, foot, head, out, wide=1.1, rung=.75, radius=.06):
        """A ladder from foot to head, standing off along `out` (it faces that way)."""
        foot, head, out = np.asarray(foot, float), np.asarray(head, float), unit(out)
        side = unit(np.cross(head-foot, out))*wide/2
        for s in (-1, 1):
            self.pipe(DARK, colour, [foot+side*s, head+side*s], radius*1.3, self.pick(4, 3))
        if self.lod == 0:
            count = int(np.linalg.norm(head-foot)/rung)
            for k in range(1, count+1):
                p = foot+(head-foot)*k/(count+1)
                self.pipe(DARK, colour, [p-side, p+side], radius, 3)

    def ram(self, p, q, radius, reach=.55, body=(.16, .16, .17), sides=10):
        """A hydraulic cylinder from p to q: its dark barrel covers `reach` of the way, a bright rod the rest."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        middle = p+(q-p)*reach
        n = self.pick(sides, 5, 3)
        self.rod(DARK, body, p, middle, radius, n, 'b', radius*.25)
        self.rod(BRIGHT, (.92, .93, .95), middle, q, radius*.55, self.pick(8, 4, 3))
        if self.lod == 0:
            self.rod(DARK, body, middle-unit(q-p)*radius*.7, middle, radius*1.2, sides, 'ab', radius*.2)

    def tyre(self, x, y, radius, wide, out, rim, sides=18, z=None):
        """A wheel on an axle along x, standing on the ground (or centred at `z`): a rubber tyre with round shoulders and
        its tread, a dished painted rim with its hub, facing `out` (1 or -1)."""
        z = radius if z is None else z
        n = self.pick(sides, 8, 6)
        half, side, start = wide/2, (out, 0, 0), math.pi/n if self.lod == 2 else 0
        seat = (x-out*half, y, z)
        inner = radius*.6
        if self.lod == 2:
            self.turned(DARK, RUBBER, [(0, 0), (0, radius), (wide, radius), (wide, 0)], n, seat, side, start)
            return
        turns = max(2, round(math.tau*radius/(wide*1.6)))
        roll = min(radius*.14, wide*.22)
        self.turned(DARK, RUBBER, ([(0, inner), (0, radius-roll), (roll, radius)] if self.lod == 0 else [(0, 0), (roll, radius)]), n, seat, side)
        self.turned(TREAD, WHITE, [(roll, radius), (wide-roll, radius)], n, seat, side, uvs=lambda a, t, r: (t/wide, a*turns))
        self.turned(DARK, RUBBER, [(wide-roll, radius), (wide, radius-roll*1.2), (wide-.02, inner)] if self.lod == 0 else [(wide-roll, radius), (wide, inner)], n, seat, side)
        if self.lod == 0:
            self.turned(DARK, rim, [(wide-.02, inner), (wide-.06*radius, inner*.9), (wide-.26*radius, inner*.78), (wide-.22*radius, inner*.42),
                                    (wide-.05*radius, inner*.38), (wide-.02*radius, inner*.24), (wide-.02*radius, 0)], n, seat, side)
        else:
            self.turned(DARK, rim, [(wide, inner), (wide-.1*radius, 0)], n, seat, side)

    def lattice(self, material, colour, stations, bays, up=(0, 0, 1), chord=.16, lace=.085, square=False):
        """A lattice girder of four chords along `stations` (point, half width, half height), first to last, `bays` panels
        long: zigzag lacing on its four sides (crossed by struts when `square`)."""
        points = [np.asarray(s[0], float) for s in stations]
        way = unit(points[-1]-points[0])
        side = unit(np.cross(way, up))
        up = np.cross(side, way)
        lengths = [float((p-points[0]) @ way) for p in points]

        def corner(d, a, b):
            w, h = (np.interp(d, lengths, [s[k] for s in stations]) for k in (1, 2))
            return points[0]+way*d+side*a*w+up*b*h
        around = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for a, b in around:
            self.pipe(material, colour, [corner(d, a, b) for d in lengths], chord, self.pick(6, 3))
        count = self.pick(bays, bays, max(2, bays//2))
        ends = [lengths[-1]*k/count for k in range(count+1)]
        thin = self.pick(4, 3)
        for i in range(4):
            (a0, b0), (a1, b1) = around[i], around[(i+1) % 4]
            if self.lod == 2 and i % 2 == 0:
                continue
            for k, (d0, d1) in enumerate(zip(ends, ends[1:])):
                first, last = ((a0, b0), (a1, b1)) if k % 2 == 0 else ((a1, b1), (a0, b0))
                self.pipe(material, colour, [corner(d0, *first), corner(d1, *last)], lace, thin)
            for d in (ends if square and self.lod < 2 else (ends[0], ends[-1])):
                self.pipe(material, colour, [corner(d, a0, b0), corner(d, a1, b1)], lace*1.15, thin)

    def cabin(self, colour, x0, x1, y0, y1, z0, z1, pane, sill, roof, rake=0.0, front=-1, post=.17):
        """A driver's cab: a painted sill, glass all round between corner posts, a roof with its eaves. Its front (-y, or
        +y for `front` 1) leans back by `rake` towards the roof."""
        low, high = z0+sill, z1-roof
        t0, t1 = (y0+rake, y1) if front < 0 else (y0, y1-rake)
        self.box(PAINT, colour, x0, x1, y0, y1, z0, low, .1, '')
        self.box(GLASS, pane, x0+.09, x1-.09, y0+.09, y1-.09, low, high, 0, 'tb', (x0+.09, x1-.09, t0+.09, t1-.09))
        self.box(PAINT, colour, x0-.12, x1+.12, t0-(.25 if front < 0 else .12), t1+(.25 if front > 0 else .12), high, z1, .1, '')
        if self.lod < 2:
            for x in (x0+post/2, x1-post/2):
                for y, t in ((y0+post/2, t0+post/2), (y1-post/2, t1-post/2), ((y0+y1)/2, (t0+t1)/2))[:3 if self.lod == 0 else 2]:
                    self.beam(PAINT, colour, (x, y, low-.05), (x, t, high+.05), post, post, (0, 1, 0))
        if self.lod == 0:
            tip = t0-.2 if front < 0 else t1+.2
            for x in (x0+.45, x1-.45):  # Work lamps under the eaves.
                self.box(DARK, (.2, .2, .2), x-.2, x+.2, tip-.12, tip+.12, high-.12, high+.16, .04)

    def track(self, circles, x0, x1, shoes, thick=.34, colour=(.40, .365, .335), grouser=.16):
        """A crawler track in the x0-x1 lane, tight round `circles` (y, z, radius to its inner face): on the near level
        each shoe a plate with its grouser, farther out a ridged, then a plain band."""
        x0, x1 = min(x0, x1), max(x0, x1)
        grown = [(y, z, r+thick) for y, z, r in circles]
        if self.lod:
            outline = belt([(y, z, r+(grouser*.6 if self.lod == 1 else grouser)) for y, z, r in grown], self.pick(0, 16, 8))
            self.prism(STEEL, colour, outline, x0, x1, 'x', 0)
            return
        inner = belt(circles, 28)
        self.prism(STEEL, tuple(c*.5 for c in colour), inner, x0+.55, x1-.75, 'x', 0)
        self.prism(STEEL, tuple(c*.7 for c in colour), inner, x0+.2, x1-.2, 'x', 0, 'ab')
        outline = belt(grown, 40)
        pitch = sum(math.dist(a, b) for a, b in zip(outline, outline[1:]+outline[:1]))/shoes
        for (y, z), way in along(outline, shoes):
            with self.at((x0+x1)/2, y, z, rx=math.degrees(math.atan2(way[1], way[0]))+180):
                half = (x1-x0)/2
                self.count = 7+int(100*y) % 5  # A few different shoes.
                self.box(STEEL, colour, -half, half, -pitch*.47, pitch*.47, -thick*.6, 0, 0, 'b')
                self.box(BRIGHT, (.46, .43, .40), -half, half, pitch*.18, pitch*.36, 0, grouser, 0, 'b')
