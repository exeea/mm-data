"""The shapes of the roof, colony and frontier fittings, and their levels of detail. Plain Python with numpy.

A prop is drawn once per level by the same function. Its Prop knows how large a pixel is where the game draws the level
at its largest, and draws a shape only as finely as shows there: a part under half a pixel wide goes, a round one takes
the sides its outline needs, a bevel under a pixel becomes an edge. `upto` names a part's last level where that rule is
not enough (paint on paint, a plate on a plate of its colour); `keep` holds a part that must not go (a mast's legs).

3 units to the metre, z up. A finish is (board material, units a repeat, colour). Faces that look straight down are
left out: the camera never sees them.
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS), str(TOOLS/'board-models')]
from glb_geometry import write_glb  # noqa: E402
from rematerial import BOARD, material  # noqa: E402

TAU = math.tau
# The longest side in pixels at which the game first draws each level (TreeLod.SMALL_PROPS with its hysteresis), and
# the box's diagonal under which an object has the fourth (TreeLod.SMALL_OBJECT).
SWITCHES, SMALL = (None, 88, 26.4, 8.8), 83.125/4
# Edges flatter than this are smoothed, each face weighing by its area: a bevel takes its light from the faces it joins.
SMOOTH = math.cos(math.radians(62))


def finish(key, repeat=16.0, colour=(1, 1, 1), glow=None, night=False):
    """A board material laid at `repeat` units, tinted; `glow` its lamp colour, by night only with `night`."""
    return key, repeat, tuple(colour), glow, night


def tint(base, *colour):
    """The finish in another colour: a grey for one number."""
    return (*base[:2], tuple(colour) if len(colour) == 3 else colour*3, *base[3:])


def unit(v):
    return v/max(np.linalg.norm(v), 1e-12)


def ring(radius, sides, start=0.0, x=0.0, y=0.0):
    """A regular outline, counter-clockwise."""
    return [(x+radius*math.cos(start+TAU*k/sides), y+radius*math.sin(start+TAU*k/sides)) for k in range(sides)]


def bent(path, radius, steps=3):
    """A path with its inner corners rounded: a pipe's bends."""
    path = [np.asarray(p, float) for p in path]
    out = [path[0]]
    for a, b, c in zip(path, path[1:], path[2:]):
        u, v = unit(a-b), unit(c-b)
        half = math.acos(max(-1, min(1, float(u@v))))/2
        reach = min(radius/math.tan(half), .49*np.linalg.norm(a-b), .49*np.linalg.norm(c-b))
        p, q = b+u*reach, b+v*reach
        for i in range(steps+1):
            t = i/steps
            out.append(p*(1-t)**2+b*2*t*(1-t)+q*t*t)
    return out+[path[-1]]


class Prop:
    """One level of a prop: its triangles per finish."""

    def __init__(self, level=0, side=1.0):
        self.level = level
        self.pixel = 0.0 if level == 0 else side/SWITCHES[level]  # A pixel's width in units, 0 for any zoom.
        self.slack = (0, .34, .5, .5)[level]  # How far, in pixels, an outline may be off.
        self.frame = np.eye(4)
        self.parts = {}  # (material, glow, night, slot) -> (vertices, index of each, indices)

    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, turn=0.0, tilt=0.0, roll=0.0, scale=1.0):
        """Draws what follows in a frame of its own: scaled, rolled about its y, tilted about its x, turned about z,
        moved."""
        before, pixel = self.frame, self.pixel
        frame = np.eye(4)
        for angle, (i, j) in ((roll, (2, 0)), (tilt, (1, 2)), (turn, (0, 1))):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            step = np.eye(4)
            step[i, i], step[j, j], step[i, j], step[j, i] = c, c, -s, s
            frame = step@frame
        frame[:3, :3] *= scale
        frame[:3, 3] = x, y, z
        self.frame, self.pixel = before@frame, pixel/scale
        yield
        self.frame, self.pixel = before, pixel

    def shows(self, size, upto=3, keep=False):
        """Whether a part this wide (its narrower side as seen) is drawn at this level."""
        return self.level <= upto and (keep or size >= .5*self.pixel)

    def sides(self, count, radius):
        """How many sides a round part needs: `count` near by, else as many as keep its outline within half a pixel and
        no more than two thirds of those near by, in fours so that it keeps its width and depth."""
        if not self.level:
            return count
        sag = min(.95, .5*self.pixel/radius)
        return min(count, 4*max(1, min(round(count/6), math.ceil(math.pi/math.acos(1-sag)/4))))

    def bevel(self, width):
        return width if width >= .8*self.pixel else 0.0

    def add(self, look, verts, faces, uvs=None, smooth=True, shade=None, slot=0, closed=False, lean=None):
        """Polygons, counter-clockwise from outside. `uvs`, in units, per face corner; without them each face takes the
        two axes it faces most. `shade` darkens each vertex; `lean` tips a pane's normals, so that every pane of a
        glazed roof mirrors its own bit of sky. A face looking straight down goes, unless `closed`."""
        key, repeat, colour, glow, night = look
        verts = np.asarray(verts, float)
        world = verts@self.frame[:3, :3].T+self.frame[:3, 3]
        flat = []
        for face in faces:
            p = verts[list(face)]
            flat.append(sum((np.cross(p[i]-p[0], p[i+1]-p[0]) for i in range(1, len(p)-1)), np.zeros(3)))
        users = {}
        for f, face in enumerate(faces):
            for i in face:
                users.setdefault(i, []).append(f)
        vertices, index, indices = self.parts.setdefault((key, glow, night, slot), ([], {}, []))
        for f, face in enumerate(faces):
            normal = unit(flat[f])
            if not flat[f].any() or not closed and unit(self.frame[:3, :3]@normal)[2] < -.98:
                continue
            axis = int(np.argmax(np.abs(normal)-np.array((0, 0, 1e-6))))
            across, up = ((1, 2), (0, 2), (0, 1))[axis]
            corners = []
            for c, i in enumerate(face):
                n = normal
                if smooth:
                    n = unit(sum(flat[g] for g in users[i] if unit(flat[g])@normal > SMOOTH))
                if lean is not None:
                    n = unit(n+np.asarray(lean))
                u, v = uvs[f][c] if uvs else (verts[i][across], -verts[i][up])
                p, n = world[i], unit(self.frame[:3, :3]@n)
                dark = (shade[i] if shade is not None else 1.0)*(1-.34*(1-min(1.0, max(0.0, p[2])/2.4))**2)
                row = (*p, *n, *(ch*dark for ch in colour), 1.0, u/repeat, v/repeat)
                at = tuple(round(float(value), 4) for value in row)
                if at not in index:
                    index[at] = len(index)
                    vertices.append([float(value) for value in row])
                corners.append(index[at])
            p = verts[list(face)]
            for i in range(1, len(corners)-1):
                if np.linalg.norm(np.cross(p[i]-p[0], p[i+1]-p[0])) > 1e-4:  # Not a sliver of a straight edge.
                    indices.extend((corners[0], corners[i], corners[i+1]))

    # -- Solids ----------------------------------------------------------------------------------------

    def box(self, look, x0, x1, y0, y1, z0, z1, bevel=0.0, omit='b', upto=3, keep=False, foot=False, slot=0, closed=False):
        """A box, its edges cut at 45 degrees by `bevel`; `omit` leaves out faces hidden in other parts (l r at x0 x1,
        f k at y0 y1, b t at z0 z1: what it stands on). With `foot` its walls take the ground's shade in a band there."""
        if not self.shows(sorted((x1-x0, y1-y0, z1-z0))[1], upto, keep):
            return
        if foot and not self.level and z1-z0 > 4:
            self.box(look, x0, x1, y0, y1, z0, z0+2.2, bevel, omit+'bt', slot=slot)
            z0, omit = z0+2.2, omit+'b'
        low, high = (x0, y0, z0), (x1, y1, z1)
        b = min(self.bevel(bevel), .45*min(h-l for l, h in zip(low, high)))
        named = {(0, 0): 'l', (0, 1): 'r', (1, 0): 'f', (1, 1): 'k', (2, 0): 'b', (2, 1): 't'}
        square = {side for side, name in named.items() if name in omit}  # An omitted face's edges stay square.
        verts, faces, index = [], [], {}

        def vertex(corner, axis):
            """The corner of the face across `axis`: moved in by the bevel from the edges it shares with faces drawn."""
            at = tuple((low, high)[corner[i]][i] + (0 if i == axis or (i, corner[i]) in square or (axis, corner[axis]) in square
                       else b*(1-2*corner[i])) for i in range(3))
            if at not in index:
                index[at] = len(verts)
                verts.append(at)
            return index[at]
        for axis in range(3):
            u, v = (axis+1) % 3, (axis+2) % 3
            for side in (0, 1):
                def corner(a, c):
                    return tuple(side if i == axis else a if i == u else c for i in range(3))
                loop = [corner(*pair) for pair in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if (axis, side) not in square:
                    face = [vertex(p, axis) for p in loop]
                    faces.append(face if side else face[::-1])
        if b:
            for axis in range(3):  # The cut edges along `axis`, and the corners' triangles.
                u, v = (axis+1) % 3, (axis+2) % 3
                for a in (0, 1):
                    for c in (0, 1):
                        if (u, a) in square or (v, c) in square:
                            continue
                        ends = [tuple(e if i == axis else a if i == u else c for i in range(3)) for e in (0, 1)]
                        face = [vertex(ends[0], u), vertex(ends[1], u), vertex(ends[1], v), vertex(ends[0], v)]
                        faces.append(face if a != c else face[::-1])
            for x in (0, 1):
                for y in (0, 1):
                    for z in (0, 1):
                        if not {(0, x), (1, y), (2, z)} & square:
                            face = [vertex((x, y, z), i) for i in range(3)]
                            faces.append(face if (x+y+z) % 2 else face[::-1])
        self.add(look, verts, [f for f in faces if len(set(f)) == len(f)], slot=slot, closed=closed)

    def prism(self, look, outline, z0, z1, bevel=0.0, top=True, walls=True, upto=3, keep=False, smooth=True, slot=0, inward=False,
              closed=False):
        """An outline (counter-clockwise from above) raised from z0 to z1, its top edge cut by `bevel`; `inward`, a
        well's walls and its floor instead: both seen from within."""
        spans = [max(p[i] for p in outline)-min(p[i] for p in outline) for i in (0, 1)]
        if not self.shows(sorted((*spans, z1-z0))[1], upto, keep):
            return
        b, n = self.bevel(bevel), len(outline)
        rings = [(outline, z0), (outline, z1-b)]+([(inset(outline, b), z1)] if b else [])
        verts = [(*p, z) for loop, z in rings for p in loop]
        faces = [[r*n+i, r*n+(i+1) % n, (r+1)*n+(i+1) % n, (r+1)*n+i] for r in range(len(rings)-1) for i in range(n)] if walls else []
        run = np.cumsum([0]+[math.dist(outline[i], outline[(i+1) % n]) for i in range(n)])
        uvs = [[(run[i], -rings[r][1]), (run[i+1], -rings[r][1]), (run[i+1], -rings[r+1][1]), (run[i], -rings[r+1][1])]
               for r in range(len(rings)-1) for i in range(n)] if walls else []
        if inward:
            faces = [f[::-1] for f in faces]
            uvs = [f[::-1] for f in uvs]
        if top:
            faces.append([(len(rings)-1)*n+i for i in range(n)] if not inward else list(range(n)))
            uvs.append([(verts[i][0], -verts[i][1]) for i in faces[-1]])
        if closed:
            faces.append(list(range(n))[::-1])
            uvs.append([(verts[i][0], -verts[i][1]) for i in faces[-1]])
        self.add(look, verts, faces, uvs, smooth, slot=slot, closed=closed)

    def kerb(self, look, outline, z0, z1, width, bevel=0.0, depth=0.0, upto=3, keep=False, slot=0):
        """A wall of `width` round an outline (counter-clockwise), its outer top edge cut by `bevel`: its outside, its
        top and, down to `depth` below it, its inside."""
        if not self.shows(max(width, z1-z0), upto, keep):
            return
        b, n = self.bevel(bevel), len(outline)
        loops = [(outline, z0)]+([(outline, z1-b)] if b else [])+[(inset(outline, b) if b else outline, z1), (inset(outline, width), z1)]
        if depth and self.shows(depth, 1):
            loops.append((inset(outline, width), z1-depth))
        verts = [(*q, z) for loop, z in loops for q in loop]
        down = np.cumsum([0]+[math.dist((*a[0][0], a[1]), (*c[0][0], c[1])) for a, c in zip(loops, loops[1:])])
        run = np.cumsum([0]+[math.dist(outline[i], outline[(i+1) % n]) for i in range(n)])
        faces, uvs = [], []
        for r in range(len(loops)-1):
            for i in range(n):
                j = (i+1) % n
                faces.append([r*n+i, r*n+j, r*n+n+j, r*n+n+i])
                uvs.append([(run[i], -down[r]), (run[i+1], -down[r]), (run[i+1], -down[r+1]), (run[i], -down[r+1])])
        self.add(look, verts, faces, uvs, slot=slot)

    def strip(self, look, a, b, normal, width, height, upto=3, keep=False, ends=False, slot=0):
        """A bar lying on a surface from a to b, `normal` away from it: near by its top and flanks, far off its top."""
        if not self.shows(width, upto, keep):
            return
        a, b, normal = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(normal, float))
        side = unit(np.cross(normal, b-a))*width/2
        verts = [a-side, b-side, b+side, a+side]
        verts += [v+normal*height for v in verts]
        faces = [[4, 5, 6, 7]]
        if not self.level or 2*height > width and height > self.pixel:
            faces += [[0, 1, 5, 4], [2, 3, 7, 6]]
            if ends:
                faces += [[1, 2, 6, 5], [3, 0, 4, 7]]
        long = float(np.linalg.norm(b-a))
        spans = {4: (0, 0), 5: (long, 0), 6: (long, width), 7: (0, width), 0: (0, -height), 1: (long, -height), 2: (long, width+height), 3: (0, width+height)}
        self.add(look, verts, faces, [[spans[i] for i in f] for f in faces], False, slot=slot)

    def lathe(self, look, profile, sides=16, x=0.0, y=0.0, start=0.0, caps='t', upto=3, keep=False, turns=TAU, slot=0, smooth=True):
        """A shape turned about the upright axis through (x, y): the (radius, height) points of `profile`, from below;
        `caps` closes its bottom (b) and top (t). A profile that runs down its inside is a bowl or a bore."""
        reach = max(r for r, _ in profile)
        if not self.shows(2*reach, upto, keep):
            return
        n = self.sides(sides, reach)
        profile = self.eased(profile)
        spans = n if turns == TAU else n-1
        verts = [(x+r*math.cos(start+turns*k/spans), y+r*math.sin(start+turns*k/spans), z) for r, z in profile for k in range(n)]
        along = np.cumsum([0]+[math.dist(p, q) for p, q in zip(profile, profile[1:])])
        faces, uvs = [], []
        for r in range(len(profile)-1):
            for k in range(spans):
                j = (k+1) % n
                u0, u1 = turns*k/spans*reach, turns*(k+1)/spans*reach
                face = [(r*n+k, u0, -along[r]), (r*n+j, u1, -along[r]), (r*n+n+j, u1, -along[r+1]), (r*n+n+k, u0, -along[r+1])]
                face = [c for c in face if profile[c[0]//n][0] > 1e-6 or c[0] % n == k]  # A point closes to triangles.
                faces.append([c[0] for c in face])
                uvs.append([c[1:] for c in face])
        for end, name in ((len(profile)-1, 't'), (0, 'b')):
            if name in caps and profile[end][0] > 1e-6:
                face = [end*n+k for k in range(n)]
                faces.append(face if name == 't' else face[::-1])
                uvs.append([(verts[i][0], -verts[i][1]) for i in faces[-1]])
        points = {i for i, v in enumerate(verts) if profile[i//n][0] <= 1e-6}
        if points:  # The apex is one vertex for smoothing.
            first = {}
            faces = [[first.setdefault(i//n, i) if i in points else i for i in f] for f in faces]
        self.add(look, verts, faces, uvs, smooth, slot=slot)

    def eased(self, profile):
        """A profile without the points that hardly move its outline at this level, its widest kept."""
        kept, reach = [profile[0]], max(r for r, _ in profile)
        for i in range(1, len(profile)-1):
            a, p, b = np.array(kept[-1]), np.array(profile[i]), np.array(profile[i+1])
            edge = b-a
            off = abs(edge[0]*(p-a)[1]-edge[1]*(p-a)[0])/max(np.linalg.norm(edge), 1e-9) if np.linalg.norm(edge) > 1e-9 else 1e9
            if off > self.slack*self.pixel or profile[i][0] == reach and kept[-1][0] < reach:
                kept.append(profile[i])
        return kept+[profile[-1]]

    def tube(self, look, path, radius, sides=8, caps=True, upto=3, keep=False, closed=False, slot=0):
        """A round bar or pipe along a path of points; four sides make a square bar that wide across its corners."""
        if not self.shows(2*radius, upto, keep):
            return
        path = [np.asarray(p, float) for p in path]
        if self.level:  # Bends in as many steps as show.
            path = self.straightened(path)
        n = 4 if sides == 4 else 3 if keep and 2*radius < .7*self.pixel else self.sides(sides, radius)
        count = len(path)
        verts, faces, uvs, along = [], [], [], 0.0
        first = unit(path[1]-path[0])
        side = unit(np.cross(first, (0, 0, 1.0))) if abs(first[2]) < .99 else np.array((1.0, 0, 0))
        runs = [0.0]
        for i, p in enumerate(path):
            before = unit(p-path[i-1]) if i or closed else None
            after = unit(path[(i+1) % count]-p) if i < count-1 or closed else None
            t = unit(sum(v for v in (before, after) if v is not None))
            side = unit(side-t*(side@t))
            up = np.cross(side, t)
            widen = 1/max(.4, math.sqrt((1+(before@after))/2)) if before is not None and after is not None else 1.0
            turn = unit(after-before) if widen > 1.001 else None
            turned = .5 if n % 4 == 0 and n == 4 else 0.0  # A square bar lies flat.
            for k in range(n):
                a = TAU*(k+turned)/n
                offset = radius*(math.cos(a)*side+math.sin(a)*up)
                if turn is not None:
                    offset = offset+turn*(offset@turn)*(widen-1)
                verts.append(p+offset)
            if i:
                runs.append(runs[-1]+float(np.linalg.norm(p-path[i-1])))
        for i in range(count if closed else count-1):
            j = (i+1) % count
            for k in range(n):
                m = (k+1) % n
                faces.append([i*n+k, i*n+m, j*n+m, j*n+k][::-1])
                u0, u1 = TAU*radius*k/n, TAU*radius*(k+1)/n
                uvs.append([(runs[i], u0), (runs[i], u1), (runs[min(j or count-1, count-1)], u1), (runs[min(j or count-1, count-1)], u0)][::-1])
        if caps and not closed and radius*2 >= self.pixel:
            faces += [list(range(n)), [(count-1)*n+k for k in range(n-1, -1, -1)]]
            uvs += [[(float(verts[i]@side), float(verts[i]@up)) for i in f] for f in faces[-2:]]
        self.add(look, verts, faces, uvs, n > 4, slot=slot)

    def straightened(self, path):
        """A path without the points that hardly move it at this level."""
        kept = [path[0]]
        for i in range(1, len(path)-1):
            edge = path[i+1]-kept[-1]
            length = np.linalg.norm(edge)
            off = np.linalg.norm(np.cross(edge, path[i]-kept[-1]))/length if length > 1e-9 else 1e9
            if off > self.slack*self.pixel:
                kept.append(path[i])
        return kept+[path[-1]]

    # -- Sheets ------------------------------------------------------------------------------------------

    def quad(self, look, corners, uvs=None, upto=3, lean=None, slot=0, both=False):
        """A flat face; `uvs` its picture's points, in repeats, laid by hand (a fan in its frame, a row of slats)."""
        if self.level > upto:
            return
        mapped = [[(u*look[1], v*look[1]) for u, v in uvs]] if uvs else None
        order = list(range(len(corners)))
        self.add(look, corners, [order], mapped, False, lean=lean, slot=slot)
        if both:
            self.add(look, corners, [order[::-1]], [mapped[0][::-1]] if mapped else None, False, slot=slot)

    def disc(self, look, radius, sides=16, z=0.0, uvs=True, upto=3, slot=0):
        """A flat disc facing up the frame's z; with `uvs` its picture spans it once (a fan, a lens)."""
        if self.shows(2*radius, upto):
            n = self.sides(sides, radius)
            points = ring(radius, n)
            self.quad(look, [(x, y, z) for x, y in points], [(.5+.5*x/radius, .5-.5*y/radius) for x, y in points] if uvs else None, slot=slot)

    def bolts(self, look, points, radius=.13, height=.12, upto=0):
        """Bolt heads standing up the frame's z at `points`."""
        if self.level <= upto:
            for x, y, z in points:
                self.lathe(look, [(radius, z), (radius*.8, z+height)], 5, x, y, start=x+y)


# -- Finishes: the board's own materials as these props wear them ---------------------------------------------

COMMON, LUNAR = 'structures/common/', 'structures/lunar/'
PAINT = finish(COMMON+'painted-steel', 14)
DARK = tint(PAINT, .24, .25, .27)  # Anthracite frames, brackets, housings.
GREY = tint(PAINT, .50, .52, .54)
PALE = tint(PAINT, .84, .84, .82)
GALVANISED = finish(COMMON+'matte-steel', 14, (.74, .75, .77))
SATIN = finish(COMMON+'satin-steel', 14)
CHEQUER = finish(COMMON+'worn-diamond-plate', 9)
CONCRETE = finish(COMMON+'cast-concrete', 18, (.90, .90, .88))
HAZARD = finish(COMMON+'hazard-stripes', 6)
FAN = finish('structures/industrial/fan', 1)
SLATS = finish(COMMON+'louvre', 1, (.62, .63, .65))
GLASS = finish('structures/buildings/tower-glass', 12, (.62, .68, .72))
SOLAR = finish('structures/lunar/solar-cells', 1, (.58, .78, 1.0))
LIT_PANE = finish(GLASS[0], 12, (.46, .46, .42), (.42, .29, .12), True)  # Windows and lamps that light up at night.
LAMP = finish(PAINT[0], 14, (.97, .96, .90), (.62, .50, .29), True)
RED_LAMP = finish(PAINT[0], 14, (.70, .08, .055), (.34, .026, .016))
AMBER_LAMP = finish(PAINT[0], 14, (.80, .50, .20), (.40, .21, .06))


def inset(outline, by):
    """An outline moved inwards."""
    out, n = [], len(outline)
    for i in range(n):
        a, p, b = (np.array(outline[k % n], float) for k in (i-1, i, i+1))
        u, v = unit(p-a), unit(b-p)
        n0, n1 = np.array((-u[1], u[0])), np.array((-v[1], v[0]))
        out.append(tuple(p+(n0+n1)*by/max(.2, 1+n0@n1)))
    return out


# -- Parts that several props share ---------------------------------------------------------------------------

def louvre(p, corners, slats, look=SLATS):
    """A row of slats filling a wall panel, given from its lower left corner seen from outside."""
    p.quad(look, corners, [(0, slats/2), (1, slats/2), (1, 0), (0, 0)])


def fan(p, x, y, z, radius, look=GALVANISED, tall=1.0):
    """A fan in its round cowl, a guard over it."""
    with p.at(x, y, z):
        p.lathe(look, [(radius+.3, 0), (radius+.3, tall-.25), (radius+.1, tall), (radius-.1, tall-.1), (radius-.15, tall*.35)], 20, caps='', keep=p.level < 2)
        p.disc(FAN, radius-.1, 20, tall*.4)
        for a in (0, 60, 120):
            c, s = math.cos(math.radians(a+15)), math.sin(math.radians(a+15))
            p.strip(tint(DARK, .30), (-c*radius, -s*radius, tall-.12), (c*radius, s*radius, tall-.12), (0, 0, 1), .14, .1, upto=0)


def flange(p, look, x, y, z, radius, axis='y', wide=.45, sides=12, upto=0):
    """A pipe's bolted joint."""
    d = {'x': (wide/2, 0, 0), 'y': (0, wide/2, 0), 'z': (0, 0, wide/2)}[axis]
    p.tube(look, [(x-d[0], y-d[1], z-d[2]), (x+d[0], y+d[1], z+d[2])], radius, sides, upto=upto)


def vessel(p, look, a, b, radius, sides=20, dome=.55, slot=0, upto=3):
    """A pressure vessel from a to b, ends domed."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = b-a
    long = float(np.linalg.norm(axis))
    turn = math.degrees(math.atan2(axis[1], axis[0]))
    rise = radius*dome
    ends = [(radius*math.cos(t), rise*(1-math.sin(t))) for t in (math.pi/2, 1.05, .52, 0)]
    profile = [(r, h) for r, h in ends]+[(r, long-h) for r, h in ends[::-1]]
    upright = abs(axis[2]) > .9*long
    with p.at(*a, turn=0 if upright else turn-90, tilt=0 if upright else -90):
        p.lathe(look, profile, sides, caps='', slot=slot, upto=upto)


def beacon(p, z, r, glass=RED_LAMP):
    """An obstruction light: a finned base, a ribbed drum lens in a cage of four guards, a capped top. 3.47 r high."""
    dark = tint(DARK, .20, .21, .23)
    if p.level == 3:  # A spot of its colour under its cap: any finer, and it falls between two pixels.
        p.lathe(glass, [(1.25*r, z+.3*r), (1.25*r, z+2.6*r)], 4, start=TAU/8, caps='')
        p.lathe(dark, [(1.25*r, z+2.6*r), (.10*r, z+3.47*r)], 4, start=TAU/8, caps='')
        return
    p.lathe(dark, [(1.25*r, z), (1.25*r, z+.22*r), (.95*r, z+.38*r), (.95*r, z+.75*r), (1.1*r, z+.85*r), (1.1*r, z+1.0*r), (.86*r, z+1.0*r)], 16, caps='')
    ribs = [(.86*r, z+1.0*r)]
    for k in range(4):  # The lens' prisms.
        h = z+(1.0+.42*k)*r
        ribs += [(.97*r, h+.12*r), (.97*r, h+.30*r), (.86*r, h+.42*r)]
    p.lathe(glass, ribs if p.level < 1 else [ribs[0], (.95*r, z+1.1*r), (.95*r, z+2.6*r), ribs[-1]], 16, caps='')
    p.lathe(dark, [(1.0*r, z+2.68*r), (1.05*r, z+2.72*r), (1.05*r, z+2.88*r), (.55*r, z+3.2*r), (.16*r, z+3.24*r), (.10*r, z+3.47*r)], 16, caps='t')
    for k in range(4):
        with p.at(turn=45+90*k):
            p.tube(dark, [(1.1*r, 0, z+.95*r), (1.12*r, 0, z+2.8*r)], .06*r, 4, caps=False, upto=0)


def lattice(p, look, feet, heads, stages, leg=.17, brace=.075):
    """A lattice mast: a leg from each of `feet` to its place in `heads`, rings and diagonals between them. Its bracing
    thins out as it goes, and thicker legs stand for the last of it: else a mast would change its tone at a switch."""
    feet, heads = np.asarray(feet, float), np.asarray(heads, float)
    for a, b in zip(feet, heads):
        p.tube(look, [a, b], leg*(1.6 if p.level > 1 else 1), 6, caps=False, keep=True)
    for i in range(stages if p.level < 2 else 0):
        low, high = feet+(heads-feet)*i/stages, feet+(heads-feet)*(i+1)/stages
        for k in range(len(feet)):
            j = (k+1) % len(feet)
            p.tube(look, [low[k], high[j]] if i % 2 else [low[j], high[k]], brace, 4 if not p.level else 3, caps=False, keep=True)
            p.tube(look, [high[k], high[j]], brace, 4, caps=False, upto=0)


def solar_panel(p, wide, deep, columns, rows):
    """A framed panel of solar modules lying in the frame, centred on it: a repeat of the cells a module."""
    frame, trim = tint(SATIN, .80, .82, .85), .15
    p.box(frame, -wide/2, wide/2, -deep/2, deep/2, -.22, .05, omit='', keep=True)
    x, y = wide/2-trim, deep/2-trim
    count = columns if p.level < 2 else 1
    for c in range(count):
        gap = .09 if count > 1 else 0
        x0, x1 = -x+2*x*c/count+gap, -x+2*x*(c+1)/count-gap
        p.quad(SOLAR, [(x0, -y, .07), (x1, -y, .07), (x1, y, .07), (x0, y, .07)], [(0, rows), (columns/count, rows), (columns/count, 0), (0, 0)])
    for k in range(1, rows):
        p.strip(frame, (-x, -y+2*y*k/rows, .07), (x, -y+2*y*k/rows, .07), (0, 0, 1), .18, .06, upto=0)


def drum(p, x, y, look, radius=1.2, tall=3.4):
    """A steel drum: rolling hoops, a rimmed lid with its bung."""
    r, hoop = radius, radius*1.05
    profile = [(r*.95, 0), (r, tall*.03)]
    for h in (.33, .66):
        profile += [(r, tall*(h-.03)), (hoop, tall*h), (r, tall*(h+.03))]
    p.lathe(look, profile+[(r, tall*.98), (r*1.03, tall), (r*.93, tall), (r*.93, tall*.965)], 16, x, y, caps='')
    p.lathe(tint(look, *(.86*c for c in look[2])), [(r*.94, tall*.95), (r*.94, tall*.965)], 16, x, y)
    p.lathe(GALVANISED, [(r*.14, tall*.965), (r*.14, tall)], 6, x+r*.55, y, upto=0)


# -- Export -------------------------------------------------------------------------------------------------

def level_model(prop, stem, folder):
    """The level as the GLB writer takes it."""
    depth = '../'*len(folder.split('/'))
    vertices, slots, parts, used, materials = [], [], [], [], {}
    for (key, glow, night, slot), (rows, _, indices) in prop.parts.items():
        if not indices:
            continue
        name = key+('#emission-'+'-'.join(f'{c:g}' for c in glow) if glow else '')+('#night' if night else '')
        base = len(vertices)
        part = f'{stem}-lod{prop.level}-{len(parts)}'
        parts.append({'id': part, 'type': 'TRIANGLES', 'indices': [i+base for i in indices]})
        used.append({'meshpartid': part, 'materialid': name})
        vertices += rows
        slots += [slot]*len(rows)
        # `core` is no board material: a lit core, plain, its glow a colour slot's.
        entry = {**({'diffuse': [1, 1, 1], 'roughness': .5, 'metallic': 0} if key == 'core' else material(key, depth)), 'id': name}
        if glow:
            entry['emissive'] = list(glow)
        if night:
            entry['extras'] = {'mmEmission': 'night'}
        materials[name] = entry
    mesh = {'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': [v for row in vertices for v in row], 'parts': parts}
    if any(slots):
        mesh['slots'] = slots
    return {'meshes': [mesh], 'nodes': [{'id': stem, 'parts': used}], 'materials': list(materials.values())}


def build(path, draw, colour_slots=None, out=BOARD):
    """Writes models/board/<path>.glb in the three levels the game draws, four for a small object; returns each level's
    triangles and box."""
    folder, stem = path.rsplit('/', 1)
    props, side, count = [], 1.0, 3
    while len(props) < count:
        prop = Prop(len(props), side)
        draw(prop)
        points = np.array([row[:3] for rows, _, _ in prop.parts.values() for row in rows])
        prop.box_size = points.max(axis=0)-points.min(axis=0)
        prop.low = points.min(axis=0)
        if not props:
            side, count = float(prop.box_size.max()), 4 if np.linalg.norm(prop.box_size) < SMALL else 3
        props.append(prop)
    write_glb(out/(path+'.glb'), levels={prop.level: level_model(prop, stem, folder) for prop in props},
              extras={'mmColourSlots': colour_slots} if colour_slots else None)
    return [(sum(len(indices)//3 for _, _, indices in prop.parts.values()), prop.low, prop.box_size) for prop in props]
