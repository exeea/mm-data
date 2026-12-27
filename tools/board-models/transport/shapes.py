"""The shapes the transport models (rail.py, maglev.py, road.py) are built of, one Mesh a level of detail:
chamfered boxes, drawn-out outlines, lofts, turned bodies, pipes and walls with real openings, in the board's own
materials. Standard library only. Axes as the board's: x across, y along the vehicle with its nose at +y, z up.
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS), str(TOOLS/'vehicle-assets')]
from glb_geometry import display, write_glb  # noqa: E402
from photo_shell import board_material  # noqa: E402

BOARD = TOOLS.parent/'data/models/board'
TAU = math.tau
WHITE = (1.0, 1.0, 1.0)
PAINT, WORN = 'structures/common/painted-steel', 'structures/common/weathered-paint'
COACH = 'structures/vehicles/car'  # Plain paint: on white, PAINT's cloudy wear looks like marble.
STEEL, SATIN, RUST = 'structures/common/steel', 'structures/common/satin-steel', 'structures/common/rusted-steel'
GLASS, CONCRETE = 'structures/common/reflective-glass', 'structures/common/cast-concrete'
LOUVRE, SLOTS, GRILLE = 'structures/common/louvre', 'structures/common/vent-slots', 'structures/common/grille'
TREADPLATE, HAZARD = 'structures/common/diamond-plate', 'structures/common/hazard-stripes'
FAN = 'structures/industrial/fan'
# Units one repeat of a material covers where a shape does not say otherwise.
REPEAT = {PAINT: 16.0, COACH: 16.0, WORN: 13.0, STEEL: 8.0, SATIN: 8.0, RUST: 9.0, GLASS: 12.0, CONCRETE: 18.0, LOUVRE: .8, SLOTS: 3.2,
          GRILLE: 3.0, TREADPLATE: 2.6, HAZARD: 3.0}
WARM, RED_LAMP, AMBER_LAMP = (1, .80, .50), (1, .035, .012), (1, .42, .02)  # Lamps, as linear light.


def lamp(colour, night=True, key=PAINT):
    """A lamp's material: `key` glowing in `colour`, after dusk alone unless `night` is off."""
    return key+'#emission-'+'-'.join(f'{c:g}' for c in colour)+('#night' if night else '')


def tone(colour, factor):
    return tuple(min(1.0, c*factor) for c in colour)


def paint(text):
    """A '#rrggbb' colour as shares of one."""
    return tuple(int(text[i:i+2], 16)/255 for i in (1, 3, 5))


def sub(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def unit(a):
    length = math.sqrt(dot(a, a)) or 1.0
    return a[0]/length, a[1]/length, a[2]/length


def newell(points):
    """A polygon's normal, as long as twice its area."""
    n = [0.0, 0.0, 0.0]
    for p, q in zip(points, points[1:]+points[:1]):
        n[0] += (p[1]-q[1])*(p[2]+q[2])
        n[1] += (p[2]-q[2])*(p[0]+q[0])
        n[2] += (p[0]-q[0])*(p[1]+q[1])
    return tuple(n)


def turning(outline):
    """Twice the area of an outline in its plane, positive when it runs anticlockwise."""
    return sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(outline, outline[1:]+outline[:1]))


def triangles(outline):
    """An anticlockwise outline, convex or not, cut into triangles of its corners' numbers."""
    left, result = list(range(len(outline))), []

    def side(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(left) > 3:
        for k in range(len(left)):
            i, j, l = left[k-1], left[k], left[(k+1) % len(left)]
            a, b, c = outline[i], outline[j], outline[l]
            if side(a, b, c) <= 1e-9:
                continue
            if any(side(a, b, outline[m]) >= -1e-9 and side(b, c, outline[m]) >= -1e-9 and side(c, a, outline[m]) >= -1e-9
                   for m in left if m not in (i, j, l)):
                continue
            result.append((i, j, l))
            del left[k]
            break
        else:
            break  # What is left has no area.
    result.append(tuple(left[:3]))
    return result


def inset(outline, by):
    """An anticlockwise outline drawn in by `by` along every edge."""
    result = []
    for p, q, r in zip(outline[-1:]+outline[:-1], outline, outline[1:]+outline[:1]):
        a, b = (q[0]-p[0], q[1]-p[1]), (r[0]-q[0], r[1]-q[1])
        la, lb = math.hypot(*a) or 1, math.hypot(*b) or 1
        na, nb = (-a[1]/la, a[0]/la), (-b[1]/lb, b[0]/lb)
        share = by/max(1+na[0]*nb[0]+na[1]*nb[1], .3)
        result.append((q[0]+(na[0]+nb[0])*share, q[1]+(na[1]+nb[1])*share))
    return result


def rounded(x0, x1, y0, y1, radius, steps=3):
    """A rectangle's outline with round corners."""
    result = []
    for cx, cy, start in ((x1-radius, y1-radius, 0), (x0+radius, y1-radius, 90), (x0+radius, y0+radius, 180), (x1-radius, y0+radius, 270)):
        for k in range(steps+1):
            a = math.radians(start+90*k/steps)
            result.append((cx+radius*math.cos(a), cy+radius*math.sin(a)))
    return result


class Mesh:
    """One level of a model: triangles gathered per material. `level` is 0 near, 1 under 100 pixels, 2 under 24."""

    def __init__(self, level):
        self.level, self.near, self.middle = level, level == 0, level < 2
        self.groups = []  # [material, corners (position, normal, colour, uv, slot), triangles]
        self.finishes = {}  # Materials of the model's own by name; every other name is a board material's.
        self.grime = None  # (height of the full film, height where it ends, tint): road dirt up the sides.

    def pick(self, *values):
        """This level's of the values given for the levels in turn (the last one stands for the rest)."""
        return values[min(self.level, len(values)-1)]

    # -- Faces ---------------------------------------------------------------------------------------

    def add(self, material, points, faces, colour=WHITE, slot=0, crease=40, uvs=None, repeat=None, both=False):
        """Polygons over shared points, anticlockwise seen from outside: smooth over edges that turn less than `crease`
        degrees, flat over sharper ones. `uvs` gives each face's picture points; without it the picture is laid on
        along the axis the face looks down, `repeat` units a picture."""
        repeat = repeat or REPEAT.get(material.split('#')[0], 16.0)
        limit = math.cos(math.radians(crease))
        raw = [newell([points[i] for i in face]) for face in faces]
        units = [unit(n) for n in raw]
        places, meets = {}, {}
        for i, p in enumerate(points):
            places[i] = tuple(round(c, 4) for c in p)
        for f, face in enumerate(faces):
            for i in face:
                meets.setdefault(places[i], []).append(f)
        corners, tris = [], []
        for f, face in enumerate(faces):
            if math.sqrt(dot(raw[f], raw[f])) < 1e-7:
                continue
            start, n = len(corners), units[f]
            axis = max(range(3), key=lambda i: abs(n[i]))
            for k, i in enumerate(face):
                total = [0.0, 0.0, 0.0]
                for g in set(meets[places[i]]):
                    if dot(units[g], n) >= limit:
                        for c in range(3):
                            total[c] += raw[g][c]
                p = points[i]
                uv = uvs[f][k] if uvs else [(p[1]/repeat, p[2]/repeat), (p[0]/repeat, p[2]/repeat), (p[0]/repeat, p[1]/repeat)][axis]
                corners.append([tuple(p), unit(total), colour, uv, slot])
            if len(face) == 3:
                cut = [(0, 1, 2)]
            elif len(face) == 4:
                cut = [(0, 1, 2), (0, 2, 3)]
            else:
                u, v = ((1, 2), (2, 0), (0, 1))[axis] if n[axis] > 0 else ((2, 1), (0, 2), (1, 0))[axis]
                cut = triangles([(points[i][u], points[i][v]) for i in face])
            tris.extend(tuple(start+c for c in t) for t in cut)
            if both:
                back = len(corners)
                corners.extend([p, tuple(-c for c in m), col, uv, s] for p, m, col, uv, s in corners[start:start+len(face)])
                tris.extend(tuple(back+c for c in t[::-1]) for t in cut)
        self.groups.append([material, corners, tris])

    def quad(self, material, corners, colour=WHITE, slot=0, fit=None, both=False, **options):
        """One flat face; `fit` lays the picture over it that many times across (first edge) and up."""
        uvs = [[(0, 0), (fit[0], 0), (fit[0], fit[1]), (0, fit[1])]] if fit else None
        self.add(material, corners, [tuple(range(len(corners)))], colour, slot, uvs=uvs, both=both, **options)

    def solid(self, material, points, faces, colour, slot, drop=(), **options):
        """A closed body's faces, turned outward whichever way they were named; those numbered in `drop` left out."""
        volume = 0.0
        for face in faces:
            n = newell([points[i] for i in face])
            centre = [sum(points[i][c] for i in face)/len(face) for c in range(3)]
            volume += dot(n, centre)
        if volume < 0:
            faces = [face[::-1] for face in faces]
        self.add(material, points, [face for k, face in enumerate(faces) if k not in drop], colour, slot, **options)

    # -- Bodies --------------------------------------------------------------------------------------

    def box(self, material, x0, x1, y0, y1, z0, z1, colour=WHITE, slot=0, bevel=0.0, omit='b', **options):
        """A box with chamfered edges (near level alone); `omit` names faces left out: l r (x), k f (y, back and
        front), b t (z). An edge beside a face left out stays sharp."""
        low, high = (x0, y0, z0), (x1, y1, z1)
        names = {(0, 0): 'l', (0, 1): 'r', (1, 0): 'k', (1, 1): 'f', (2, 0): 'b', (2, 1): 't'}
        if not self.near or min(h-l for l, h in zip(low, high)) < 2.2*bevel:
            bevel = 0.0
        if not bevel:
            v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            faces = {'b': (3, 2, 1, 0), 't': (4, 5, 6, 7), 'k': (0, 1, 5, 4), 'r': (1, 2, 6, 5), 'f': (2, 3, 7, 6), 'l': (3, 0, 4, 7)}
            self.add(material, v, [face for k, face in faces.items() if k not in omit], colour, slot, **options)
            return
        kept = {key for key, name in names.items() if name not in omit}
        points, index = [], {}
        for corner in ((a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)):
            for axis in range(3):
                p = []
                for i in range(3):
                    edge = high[i] if corner[i] else low[i]
                    step = bevel if i != axis and (i, corner[i]) in kept else 0.0
                    p.append(edge-step if corner[i] else edge+step)
                index[corner, axis] = len(points)
                points.append(tuple(p))
        faces = []
        for axis, side in kept:
            u, v = (axis+1) % 3, (axis+2) % 3
            ring = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                corner = [0, 0, 0]
                corner[axis], corner[u], corner[v] = side, a, b
                ring.append(index[tuple(corner), axis])
            faces.append(tuple(ring if side else ring[::-1]))
        for axis in range(3):  # The edges that run along `axis`.
            u, v = (axis+1) % 3, (axis+2) % 3
            for a in (0, 1):
                for b in (0, 1):
                    if (u, a) not in kept or (v, b) not in kept:
                        continue
                    one, two = [0, 0, 0], [0, 0, 0]
                    one[u], one[v], two[u], two[v], two[axis] = a, b, a, b, 1
                    ring = [index[tuple(one), u], index[tuple(two), u], index[tuple(two), v], index[tuple(one), v]]
                    n = newell([points[i] for i in ring])
                    outward = [0.0, 0.0, 0.0]
                    outward[u], outward[v] = 2*a-1, 2*b-1
                    faces.append(tuple(ring if dot(n, outward) > 0 else ring[::-1]))
        for corner in ((a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)):
            if all((i, corner[i]) in kept for i in range(3)):
                ring = [index[corner, i] for i in range(3)]
                n = newell([points[i] for i in ring])
                faces.append(tuple(ring if dot(n, [2*c-1 for c in corner]) > 0 else ring[::-1]))
        self.add(material, points, faces, colour, slot, crease=50, **options)

    def prism(self, material, outline, axis, a, b, colour=WHITE, slot=0, bevel=0.0, caps='ab', skip=(), crease=40, **options):
        """An outline drawn out along `axis` from a to b. It is given in the other two axes, in x, y, z order. `caps`
        names the ends closed, `skip` the numbers of the outline's edges left open; `bevel` chamfers the ends' edges
        on the near level."""
        outline = [tuple(p) for p in outline]
        if turning(outline) < 0:
            outline = outline[::-1]
            skip = [(len(outline)-2-k) % len(outline) for k in skip]
        if axis == 'y':
            def place(p, at): return p[0], at, p[1]
        elif axis == 'x':
            def place(p, at): return at, p[0], p[1]
        else:
            def place(p, at): return p[0], p[1], at
        if a > b:
            a, b, caps = b, a, caps.translate({97: 98, 98: 97})
        rings = [(outline, a), (outline, b)]
        if bevel and self.near:
            small = inset(outline, bevel)
            rings = ([(small, a), (outline, a+bevel)] if 'a' in caps else [(outline, a)])+([(outline, b-bevel), (small, b)] if 'b' in caps else [(outline, b)])
        count = len(outline)
        points = [place(p, at) for ring, at in rings for p in ring]
        faces, drop = [tuple(range(count))[::-1], tuple(range((len(rings)-1)*count, len(rings)*count))], []
        drop += [0] if 'a' not in caps else []
        drop += [1] if 'b' not in caps else []
        for r in range(len(rings)-1):
            for k in range(count):
                if k in skip:
                    drop.append(len(faces))
                faces.append((r*count+k, r*count+(k+1) % count, (r+1)*count+(k+1) % count, (r+1)*count+k))
        self.solid(material, points, faces, colour, slot, drop, crease=crease, **options)

    def loft(self, material, rings, colour=WHITE, slot=0, caps='ab', skip=(), crease=40, repeat=None, colours=None):
        """A skin over rings of as many points each, closed round them; `skip` leaves out the strips between those of a
        ring's points, `colours` gives each strip its (colour, slot, material) where it is not the skin's own (None), as
        a list or as a function of the ring and the strip.
        The picture runs along the rings' spine and round them by length."""
        count, material_repeat = len(rings[0]), repeat
        middles = [[sum(p[c] for p in ring)/count for c in range(3)] for ring in rings]
        travel = [0.0]
        for p, q in zip(middles, middles[1:]):
            travel.append(travel[-1]+math.dist(p, q))
        widest = max(rings, key=lambda ring: sum(math.dist(p, q) for p, q in zip(ring, ring[1:])))
        around = [0.0]
        for p, q in zip(widest, widest[1:]+widest[:1]):
            around.append(around[-1]+math.dist(p, q))
        points = [p for ring in rings for p in ring]
        faces, places = [tuple(range(count))[::-1], tuple(range((len(rings)-1)*count, len(rings)*count))], [None, None]
        for r in range(len(rings)-1):
            for k in range(count):
                faces.append((r*count+k, r*count+(k+1) % count, (r+1)*count+(k+1) % count, (r+1)*count+k))
                places.append((r, k))
        volume = sum(dot(newell([points[i] for i in face]), points[face[0]]) for face in faces)
        repeat = material_repeat or REPEAT.get(material.split('#')[0], 16.0)
        looks = {}
        # One smoothing over every strip, whatever its paint: build once, then sort by look.
        uvs = []
        for face, place in zip(faces, places):
            if place is None:
                n = newell([points[i] for i in face])
                axis = max(range(3), key=lambda i: abs(n[i]))
                uvs.append([[(p[1]/repeat, p[2]/repeat), (p[0]/repeat, p[2]/repeat), (p[0]/repeat, p[1]/repeat)][axis] for p in (points[i] for i in face)])
            else:
                r, k = place
                uvs.append([(travel[r]/repeat, around[k]/repeat), (travel[r]/repeat, around[k+1]/repeat),
                            (travel[r+1]/repeat, around[k+1]/repeat), (travel[r+1]/repeat, around[k]/repeat)])
        if volume < 0:
            faces, uvs = [face[::-1] for face in faces], [uv[::-1] for uv in uvs]
        start = len(self.groups)
        self.add(material, points, faces, colour, slot, crease=crease, uvs=uvs)
        _, corners, tris = self.groups.pop(start)
        # The corners of face f stand together, in the faces' order (faces without area are left out by add).
        at = 0
        owner = []
        for face, place in zip(faces, places):
            if math.sqrt(dot(n := newell([points[i] for i in face]), n)) < 1e-7:
                continue
            owner.append((at, at+len(face), place, face))
            at += len(face)
        keep = {}
        for low, high, place, face in owner:
            if place is None:
                first = face in (faces[0],)
                if ('a' if first else 'b') not in caps:
                    continue
                look = (material, colour, slot)
            else:
                if place[1] in skip:
                    continue
                own = colours(*place) if callable(colours) else colours[place[1]] if colours else None
                look = (material, colour, slot) if own is None else ((own[2] if len(own) > 2 and own[2] else material), own[0], own[1])
            for i in range(low, high):
                keep[i] = look
        for t in tris:
            if t[0] in keep:
                looks.setdefault(keep[t[0]], []).append(t)
        for (key, tint, number), chosen in looks.items():
            used = sorted({i for t in chosen for i in t})
            renumber = {i: j for j, i in enumerate(used)}
            self.groups.append([key, [[corners[i][0], corners[i][1], tint, corners[i][3], number] for i in used],
                                [tuple(renumber[i] for i in t) for t in chosen]])

    def turned(self, material, centre, axis, profile, sides, colour=WHITE, slot=0, crease=40, start=0.0, arc=360.0, repeat=None):
        """A body turned about `axis` through `centre`: `profile` lists its (radius, distance along the axis) points, from
        either end; it faces outward. `arc` degrees of it from `start`."""
        x, y, z = centre
        full = arc >= 360
        steps = sides if full else sides+1
        frames = {'x': lambda r, h, c, s: (x+h, y+r*c, z+r*s), 'y': lambda r, h, c, s: (x+r*c, y+h, z+r*s), 'z': lambda r, h, c, s: (x+r*c, y+r*s, z+h)}
        place = frames[axis]
        points = []
        for r, h in profile:
            for k in range(steps):
                a = math.radians(start+arc*k/sides)
                points.append(place(r, h, math.cos(a), math.sin(a)))
        repeat = repeat or REPEAT.get(material.split('#')[0], 16.0)
        top = max(r for r, _ in profile)
        faces, uvs, run = [], [], 0.0
        for i, ((r0, h0), (r1, h1)) in enumerate(zip(profile, profile[1:])):
            step = math.hypot(r1-r0, h1-h0)
            for k in range(sides):
                j = (k+1) % steps
                a, b, c, d = i*steps+k, i*steps+j, (i+1)*steps+j, (i+1)*steps+k
                u0, u1 = TAU*top*k/sides*arc/360/repeat, TAU*top*(k+1)/sides*arc/360/repeat
                ring, uv = [a, b, c, d], [(u0, run/repeat), (u1, run/repeat), (u1, (run+step)/repeat), (u0, (run+step)/repeat)]
                if r0 < 1e-6:
                    ring, uv = [a, c, d], [uv[0], uv[2], uv[3]]
                elif r1 < 1e-6:
                    ring, uv = [a, b, c], uv[:3]
                faces.append(tuple(ring))
                uvs.append(uv)
            run += step
        # Which way is out: the volume it closes together with the discs at its two ends.
        volume = 0.0
        for ring in [[points[i] for i in face] for face in faces]+[
                [place(0, h, 1, 0), points[i*steps+(k+1) % steps], points[i*steps+k]][::way]
                for (i, h, way) in ((0, profile[0][1], 1), (len(profile)-1, profile[-1][1], -1)) for k in range(sides)]:
            volume += dot(newell(ring), sub(ring[0], centre))
        if volume < 0:
            faces, uvs = [face[::-1] for face in faces], [uv[::-1] for uv in uvs]
        self.add(material, points, faces, colour, slot, crease=crease, uvs=uvs)

    def rod(self, material, p, q, radius, sides, colour=WHITE, slot=0, end=None, caps='ab', bevel=0.0, **options):
        """A round bar from p to q (radius `end` at q when given)."""
        axis = unit(sub(q, p))
        side = unit(cross(axis, (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0)))
        other = cross(axis, side)
        end = radius if end is None else end
        length = math.dist(p, q)
        stations = [(0.0, radius), (length, end)]
        if bevel and self.near:
            stations = ([(0, radius-bevel), (bevel, radius)] if 'a' in caps else [(0, radius)])+([(length-bevel, end), (length, end-bevel)] if 'b' in caps else [(length, end)])
        rings = []
        for at, r in stations:
            centre = [p[c]+axis[c]*at for c in range(3)]
            rings.append([tuple(centre[c]+r*(math.cos(TAU*k/sides+TAU/sides/2)*side[c]+math.sin(TAU*k/sides+TAU/sides/2)*other[c]) for c in range(3)) for k in range(sides)])
        self.loft(material, rings, colour, slot, caps, crease=62 if sides > 4 else 40, **options)

    def pipe(self, material, path, radius, sides=5, colour=WHITE, slot=0, caps=''):
        """A bent bar along a path, its bends mitred; `radius` may be a list, one a point."""
        radii = radius if isinstance(radius, (list, tuple)) else [radius]*len(path)
        rings, last = [], None
        for i, p in enumerate(path):
            ahead = unit(sub(path[min(i+1, len(path)-1)], p)) if i+1 < len(path) else None
            behind = unit(sub(p, path[i-1])) if i else None
            axis = unit([a+b for a, b in zip(ahead, behind)]) if ahead and behind else (ahead or behind)
            if last is None:
                last = unit(cross(axis, (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0)))
            side = unit([last[c]-axis[c]*dot(last, axis) for c in range(3)])
            other, last = cross(axis, side), side
            wide = 1/max(dot(axis, ahead), .5) if ahead and behind else 1
            rings.append([tuple(p[c]+radii[i]*wide*(math.cos(TAU*(k+.5)/sides)*side[c]+math.sin(TAU*(k+.5)/sides)*other[c]) for c in range(3)) for k in range(sides)])
        self.loft(material, rings, colour, slot, caps, crease=95 if sides < 5 and not caps else 75)

    def wall(self, material, lower, upper, y0, y1, openings, colour=WHITE, slot=0, depth=.16, frame=(PAINT, (.10, .10, .11)), pane=GLASS,
             tint=WHITE, right=True):
        """A vehicle's side between its lower and upper edges (x, z), from y0 to y1, on the +x side: a plane with real
        openings, each (y0, y1, share up from, share up to[, pane, tint, slot]) with reveals `depth` deep in the frame's
        material and a pane at their back. Openings in one wall share their heights. Without the near level's depth
        the panes lie in the wall."""
        (lx, lz), (ux, uz) = lower, upper
        out = unit((uz-lz, 0, lx-ux)) if uz >= lz else unit((lz-uz, 0, ux-lx))

        def at(y, share, deep=0.0):
            return lx+(ux-lx)*share-out[0]*deep, y, lz+(uz-lz)*share-out[2]*deep
        cuts = sorted({y0, y1, *(o[0] for o in openings), *(o[1] for o in openings)})
        shares = sorted({0.0, 1.0, *(o[2] for o in openings), *(o[3] for o in openings)})
        points = [at(y, share) for share in shares for y in cuts]
        faces = []
        for j in range(len(shares)-1):
            for i in range(len(cuts)-1):
                y, share = (cuts[i]+cuts[i+1])/2, (shares[j]+shares[j+1])/2
                if any(o[0] < y < o[1] and o[2] < share < o[3] for o in openings):
                    continue
                a = j*len(cuts)+i
                faces.append((a, a+1, a+1+len(cuts), a+len(cuts)))
        self.add(material, points, faces, colour, slot)
        deep = depth if self.near else 0.0
        for o in openings:
            ya, yb, sa, sb = o[:4]
            look = (o[4] if len(o) > 4 else pane, o[5] if len(o) > 5 else tint, o[6] if len(o) > 6 else 0)
            edge = [at(ya, sa), at(yb, sa), at(yb, sb), at(ya, sb)]
            step = min(.10, (yb-ya)*.2) if deep else 0.0
            rise = step/math.hypot(ux-lx, uz-lz)
            back = [at(ya+step, sa+rise, deep), at(yb-step, sa+rise, deep), at(yb-step, sb-rise, deep), at(ya+step, sb-rise, deep)]
            if deep:
                self.add(frame[0], edge+back, [(k, (k+1) % 4, 4+(k+1) % 4, 4+k) for k in range(4)], frame[1])
            self.quad(look[0], back, look[1], look[2])

    # -- Copies --------------------------------------------------------------------------------------

    @contextmanager
    def mirrored(self, axis=0):
        """What is built within, and again mirrored across x = 0 (or along `axis` 1, y = 0)."""
        start = len(self.groups)
        yield
        for material, corners, tris in self.groups[start:]:
            def flip(p): return tuple(-c if i == axis else c for i, c in enumerate(p))
            self.groups.append([material, [[flip(p), flip(n), colour, uv, slot] for p, n, colour, uv, slot in corners], [t[::-1] for t in tris]])

    @contextmanager
    def placed(self, *places):
        """What is built within, at each place (x, y, z[, half turns about the upright axis[, scale]])."""
        start = len(self.groups)
        yield
        built = self.groups[start:]
        del self.groups[start:]
        for place in places:
            x, y, z = place[:3]
            s, size = -1 if len(place) > 3 and place[3] else 1, place[4] if len(place) > 4 else 1
            for material, corners, tris in built:
                self.groups.append([material, [[(x+s*size*p[0], y+s*size*p[1], z+size*p[2]), (s*n[0], s*n[1], n[2]), colour, uv, slot]
                                               for p, n, colour, uv, slot in corners], tris])

    # -- Export --------------------------------------------------------------------------------------

    def triangles(self):
        return sum(len(tris) for _, _, tris in self.groups)

    def widen(self, width):
        """Handles, ladders and gutters stand proud of a vehicle's sides and are left out far off: a level a little
        narrower than the near one's `width` is drawn out to it, so the outline stays. Returns the width."""
        points = [corner[0] for _, corners, _ in self.groups for corner in corners]
        own = 2*max(abs(p[0]) for p in points)
        if not .92*width < own < width:
            return max(own, width)
        for _, corners, _ in self.groups:
            for corner in corners:
                x, y, z = corner[0]
                corner[0] = x*width/own, y, z
        return width

    def soiled(self, p, n, colour):
        """A corner's colour under the film of road dirt, thinning upwards, thicker on what looks up near the ground."""
        if not self.grime:
            return colour
        low, high, tint = self.grime
        share = min(1.0, max(0.0, (high-p[2])/(high-low)))
        share *= share
        return tuple(c*(1-share*(1-t)) for c, t in zip(colour, tint))

    def model(self, name, depth):
        """This level as the GLB writer takes it."""
        merged = {}
        for material, corners, tris in self.groups:
            vertices, index, indices, slots = merged.setdefault(material, ([], {}, [], []))
            clean = '#emission' in material or material.startswith(GLASS)
            numbers = []
            for p, n, colour, uv, slot in corners:
                tint = colour if clean else self.soiled(p, n, colour)
                key = tuple(round(c, 4) for c in (*p, *n, *tint, *uv))+(slot,)
                if key not in index:
                    index[key] = len(slots)
                    vertices.extend((*key[:9], 1.0, *key[9:11]))
                    slots.append(slot)
                numbers.append(index[key])
            indices.extend(numbers[i] for t in tris for i in t)
        meshes, parts, materials = [], [], []
        for material, (vertices, _, indices, slots) in merged.items():
            part = name+'/'+material
            meshes.append({'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': vertices, 'slots': slots,
                           'parts': [{'id': part, 'type': 'TRIANGLES', 'indices': indices}]})
            parts.append({'meshpartid': part, 'materialid': material})
            materials.append(self.finishes.get(material) or finish(material, depth))
        return {'id': name, 'meshes': meshes, 'nodes': [{'id': name, 'parts': parts, 'children': []}], 'materials': materials}


def finish(key, depth):
    """A board material by its key, with the light its tag names (lamp)."""
    name, *tags = key.split('#')
    result = {**board_material(name, depth), 'id': key}
    for tag in tags:
        if tag.startswith('emission-'):
            result['emissive'] = [display(float(c)) for c in tag.split('-')[1:]]
        elif tag == 'night':
            result['extras'] = {'mmEmission': 'night'}
        else:
            raise ValueError('Unknown material tag: '+key)
    return result


def slots(*entries, presets):
    """The colour slots a model declares: (name, default colour[, presets of its own]) each, with the family's presets."""
    return {'mmColourSlots': [{'name': name, 'colour': colour, 'presets': own[0] if own else presets} for name, colour, *own in entries]}


def write(path, build, levels=3, extras=None, budget=9000):
    """Builds the model `path` (under the board's folder) level by level with build(mesh) and writes its GLB."""
    name, depth = path.split('/')[-1], '../'*(len(path.split('/'))-1)
    result, counts, width = {}, [], 0
    for level in range(levels):
        mesh = Mesh(level)
        build(mesh)
        width = mesh.widen(width)
        counts.append(mesh.triangles())
        result[level] = mesh.model(name, depth)
    assert counts[0] <= budget and all(b < .62*a for a, b in zip(counts, counts[1:])), (path, counts)
    write_glb(BOARD/(path+'.glb'), levels=result, extras=extras)
    boxes = []
    for model in result.values():
        rows = [v for mesh in model['meshes'] for v in zip(*(mesh['vertices'][c::12] for c in range(3)))]
        boxes.append([f'{min(r[c] for r in rows):.2f}..{max(r[c] for r in rows):.2f}' for c in range(3)])
    print(path, *counts, ' '.join(boxes[0]), '' if all(b == boxes[0] for b in boxes) else ' | '.join(' '.join(b) for b in boxes[1:]))
