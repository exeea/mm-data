"""The Frontier colony's authored buildings, built from the modular kit's own pieces (theme_kits): each module a box with
every edge bevelled, its walls laid with the kit's bays and corner facets under a jointed steel rim; its plant, pipes and
hatches, and the parts the kit lacks (lanterns, masts, radiators, glass tunnels, gables, decks) modelled here in the same
finishes.

Run: blender -b --factory-startup --python frontier_buildings.py -- <name> [sheet folder]
Writes data/models/buildings/authored/frontier-<name>.glb, its hexes those of the approved plan (hex centres 62.35 apart
across, 72 along a column, odd columns 36 up), front (the entrance) to -y. Then `python authored_far.py
frontier-<name>` makes its two far levels.
"""
import math
import random
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import authored_examples as shared
import civic_blocks as c
import civic_habitat as h
import theme_kits as k
import utopia_buildings as u
from civic_habitat import LOUVRE, PAINT, SLATS, add, cuboid, deck
from glb_geometry import write_glb
from theme_kits import BORDER, CHAMFER, DARK, DUSTY_GLASS, FRAME, LEVEL, ORANGE, PLATING, ROUND, SOLAR, TEAL, W, facing

EXTEND = 10.0  # How far a wall's pieces go on past its ends, for the mitre to trim.
RADIUS = 5.0  # Convex corners chamfered as the kit's: one facet, 5 back along each wall at a right angle.
HEX_X, HEX_Y = 62.35, 72.0
TRIM = 'structures/common/painted-steel'  # Steel lying flat under the sky: matte-steel's metal flares white there.
RIM, JOINT, CASE = (.50, .52, .54), (.34, .36, .38), (.42, .44, .46)  # A roof's rim, its joint plates, plant casings.
SEAM = (.80, .80, .80)  # The plating's own tone, darker: raised seams and hatches on a roof.
PIPE = (.30, .31, .32)
SECTIONAL = k.SECTIONAL
PAD = 'structures/lunar/dome-deck'  # The landing deck's jointed plates.
GROW_LIGHT = (.46, .52, .38)  # Grow lights always on, faint (user, 2026-11-08: "faint light in the serra").


def hexc(i, j):
    """A hex centre: column i, row j up the column (odd columns half a hex up)."""
    return HEX_X*i, HEX_Y*j+(36 if i % 2 else 0)


# -- Laying the kit's pieces ----------------------------------------------------------------------

def clip(poly, keep):
    """Sutherland-Hodgman: the part of polygon [(point, weight)] where keep(x, y) >= 0."""
    out = []
    for i, (p, w) in enumerate(poly):
        q, v = poly[(i+1) % len(poly)]
        a, b = keep(p[0], p[1]), keep(q[0], q[1])
        if a >= 0:
            out.append((p, w))
        if (a < 0) != (b < 0) and a != b:
            t = a/(a-b)
            out.append((tuple(p[n]+(q[n]-p[n])*t for n in range(3)), w+(v-w)*t))
    return out if len(out) >= 3 else []


def lay(builder, origin, along, z=0.0, scale=1.0, keeps=(), lift=1.0):
    """What builder adds, laid as a kit piece: its x along unit along from origin (stretched by scale), its -y out of the
    wall (along's right), z up from z (stretched by lift); its faces clipped to keeps (half planes, keep(x, y) >= 0); the
    fixtures and objects it adds moved with it."""
    marks = {key: (len(b['v']), len(b['f'])) for key, b in h.bins.items()}
    objects, fixtures = len(shared.objects), len(h.fixtures)
    builder()
    ux, uy = along
    nx, ny = uy, -ux

    def world(x, y, zz):
        x *= scale
        return origin[0]+ux*x-nx*y, origin[1]+uy*x-ny*y, z+zz*lift
    for key, b in h.bins.items():
        v0, f0 = marks.get(key, (0, 0))
        verts, weights, faces = b['v'][v0:], b['w'][v0:], b['f'][f0:]
        del b['v'][v0:], b['w'][v0:], b['f'][f0:]
        for face in faces:
            poly = [(world(*verts[i-v0]), weights[i-v0]) for i in face]
            for keep in keeps:
                poly = clip(poly, keep)
                if not poly:
                    break
            if poly:
                base = len(b['v'])
                b['v'].extend(p for p, _ in poly)
                b['w'].extend(w for _, w in poly)
                b['f'].append(tuple(range(base, base+len(poly))))
    for i in range(fixtures, len(h.fixtures)):
        h.fixtures[i] = world(*h.fixtures[i])
    frame = Matrix(((ux*scale, -nx, 0, origin[0]), (uy*scale, -ny, 0, origin[1]), (0, 0, lift, z), (0, 0, 0, 1)))
    for obj in shared.objects[objects:]:
        obj.matrix_world = frame @ obj.matrix_world


def unit(a, b):
    d = math.dist(a, b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def cross(a, b):
    return a[0]*b[1]-a[1]*b[0]


def mitre(point, n1, n2, inside):
    """The half plane through point along the walls' mean outward normal, on inside's side."""
    b = (n1[0]+n2[0], n1[1]+n2[1])
    if math.hypot(*b) < 1e-9:
        b = (-n1[1], n1[0])
    sign = 1 if cross(b, (inside[0]-point[0], inside[1]-point[1])) >= 0 else -1
    return lambda x, y: sign*cross(b, (x-point[0], y-point[1]))


def outward(p, q):
    ux, uy = unit(p, q)
    return uy, -ux


def faceted(ring, radius=RADIUS):
    """A counter-clockwise outline with each convex corner cut by one facet, radius*tan(turn/2) back along both walls,
    as segments (p, q, edge): edge the outline's edge it lies on, None for a facet."""
    n = len(ring)
    cut = []
    for i in range(n):
        a, b, d = ring[i-1], ring[i], ring[(i+1) % n]
        u1, u2 = unit(a, b), unit(b, d)
        turn = math.atan2(cross(u1, u2), u1[0]*u2[0]+u1[1]*u2[1])
        reach = radius*math.tan(turn/2) if turn > 1e-6 and radius > 0 else 0.0
        cut.append(((b[0]-u1[0]*reach, b[1]-u1[1]*reach), (b[0]+u2[0]*reach, b[1]+u2[1]*reach), reach > 0))
    segments = []
    for i in range(n):
        start, end = cut[i][1], cut[(i+1) % n][0]
        segments.append((start, end, i))
        if cut[(i+1) % n][2]:
            segments.append((cut[(i+1) % n][0], cut[(i+1) % n][1], None))
    return segments


def inset(ring, by):
    """A convex counter-clockwise outline moved in by `by`."""
    n = len(ring)
    lines = []
    for i in range(n):
        p, q = ring[i], ring[(i+1) % n]
        nx, ny = outward(p, q)
        lines.append(((p[0]-nx*by, p[1]-ny*by), unit(p, q)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i-1], lines[i]
        den = cross(d1, d2)
        t = cross((p2[0]-p1[0], p2[1]-p1[1]), d2)/den
        out.append((p1[0]+d1[0]*t, p1[1]+d1[1]*t))
    return out


# -- Pieces -----------------------------------------------------------------------------------------

DOORS = {'airlock': 'plain', 'airlock-med': 'med', 'rollup': 'rollup'}


def shoes(xs):
    """The battered steel shoes a module stands on (theme_kits' feet in the authored buildings), a marker light on each."""
    for x in xs:
        low = [(x-2.6, -1.0), (x+2.6, -1.0), (x+2.6, CHAMFER), (x-2.6, CHAMFER)]
        cuboid('skid base', x-2.9, x+2.9, -1.2, CHAMFER, 0, .35, k.MATTE, JOINT, omit='bk')
        frustum('skid foot', low, .35, [(x-1.6, -.45), (x+1.6, -.45), (x+1.6, CHAMFER), (x-1.6, CHAMFER)], 2.4, PAINT, DARK)
        k.marker(x, 1.3, -.86)


def openings(kind):
    """A bay kind's windows, as (x0, x1, z0, z1)."""
    if kind == 'slit':
        return [(4, 20, 12.2, 13.8)]
    return [window if len(window) == 4 else (*window, *k.WINDOWS) for window in k.BAY_WINDOWS.get(kind, ())]


def window_trim(kind):
    """What the authored buildings' windows have over the kit's: rounded corners, a steel sill that catches the light, and
    the room's strip light behind the glass."""
    for x0, x1, z0, z1 in openings(kind):
        cuboid('window sill', x0-.8, x1+.8, -.6, 0, z0-1.0, z0-.45, k.MATTE, FRAME, omit='bk')
        for sx, x in ((1, x0), (-1, x1)):
            for sz, z in ((1, z0), (-1, z1)):
                corner = [(x, .05, z), (x+sx*.9, .05, z), (x, .05, z+sz*.9)]
                add('window frame', PAINT, DARK, corner, [facing(corner, (0, -1, 0))])
        lamp(x0, x1, z1, .7)


def lamp(x0, x1, z1, y):
    """The strip light under a room's ceiling, seen through its window."""
    a = (x1-x0)*.24
    add('window lamp', PAINT, (.50, .42, .26), [(x0+a, y, z1-1.55), (x1-a, y, z1-1.55), (x1-a, y, z1-1.2), (x0+a, y, z1-1.2)], [(0, 1, 2, 3)],
        light=(.62, .40, .16))


def service_panel(x, z, width=3.4, height=4.2):
    """An access panel bolted on a module's plating."""
    cuboid('service panel', x-width/2, x+width/2, -.22, 0, z, z+height, PLATING, SEAM, omit='bk')
    cuboid('service latch', x+width/2-.8, x+width/2-.4, -.38, -.22, z+height/2-.5, z+height/2+.5, PAINT, DARK, omit='bk', detail=True)


def piece(kind, base, rng):
    """The kit's bay of kind, as a builder: a window bay, a glass bay, an airlock (its amber light a night fixture), or
    a blank stretch of face."""
    if kind in DOORS:
        def door():
            k.airlock(rng, DOORS[kind])
            h.fixtures.append((W/2, -4, CHAMFER+12))
        return door
    if kind.startswith('glass'):
        return lambda: k.frontier_greenhouse(rng, 'vent' if 'vent' in kind else 'plain', base)
    if kind in ('blank', 'panel'):
        return lambda: (k.module_face(W, foot=k.FOOT if base else 0.0), shoes((W/2,)) if base else None,
                        service_panel(7.5, 5.2) if kind == 'panel' else None)
    return lambda: (k.frontier_bay(rng, kind, base), window_trim(kind))


def flat(name, x0, x1, z0, z1, key, colour, y=-.2, **flags):
    """A rectangle lying on a wall."""
    add(name, key, colour, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], **flags)


class Module:
    """One box of a building: its outline (counter-clockwise), its storeys from z0, its faces' bays per storey
    (faces[edge] a list of kinds, or a function (storey, count) -> kinds; missing edges plain), edges hidden inside
    another module, and its roof (a rim along every exposed wall, its slab textured along `axis`, raised seams across it
    every `seams`); continuous, one tall box whose storeys run on without the groove stacked modules part in; groove, one
    another module stands on."""

    def __init__(self, name, ring, storeys=1, z0=0.0, faces=None, hidden=(), radius=RADIUS, roof=True, axis=None,
                 lift=1.0, default='pair', continuous=False, roof_key=PLATING, roof_colour=(1, 1, 1), seams=0.0, groove=False):
        self.name, self.ring, self.storeys, self.z0 = name, ring, storeys, z0
        self.faces, self.hidden, self.radius, self.roof, self.lift = faces or {}, set(hidden), radius, roof, lift
        self.axis = axis or unit(ring[0], ring[1])
        self.default = default
        self.continuous = continuous  # One tall box: its storeys run on without a groove between them.
        self.roof_key, self.roof_colour, self.seams, self.groove = roof_key, roof_colour, seams, groove

    @property
    def top(self):
        return self.z0+self.storeys*LEVEL*self.lift


def bays_for(module, edge, storey, length):
    """An edge's bays as (kind, width): its spec a kind or a list of kinds, repeated to whole bays of W along it; or
    (kind, width) pairs, laid as given; or a function of the storey giving either; scaled to fit by the caller."""
    spec = module.faces.get(edge, module.default)
    if callable(spec):
        spec = spec(storey)
    if isinstance(spec, str):
        spec = [spec]
    if any(isinstance(item, tuple) for item in spec):
        return [item if isinstance(item, tuple) else (item, W) for item in spec]
    count = max(1, round(length/W))
    return [(spec[i % len(spec)], W) for i in range(count)]


def build_module(module, seed=0):
    """Lays a module's storeys from the kit's pieces, and its roof."""
    segments = faceted(module.ring, module.radius)
    shown = [not (s[2] in module.hidden or s[2] is None and {segments[i-1][2], segments[(i+1) % len(segments)][2]} & module.hidden)
             for i, s in enumerate(segments)]
    for i, (p, q, edge) in enumerate(segments):
        if not shown[i]:
            continue
        before, after = segments[i-1], segments[(i+1) % len(segments)]
        n = outward(p, q)
        keeps = [mitre(p, outward(before[0], before[1]), n, q), mitre(q, n, outward(after[0], after[1]), p)]
        along, length = unit(p, q), math.dist(p, q)
        rng = random.Random(seed*101+i)
        for storey in range(module.storeys):
            z = module.z0+storey*LEVEL*module.lift
            base = storey == 0 and module.z0 == 0
            last = storey == module.storeys-1
            k.EDGES.update(bottom=not module.continuous or storey == 0, top=not module.continuous or last)
            # A dark groove only where another storey stands on this one: under a roof the bevel runs up to the rim.
            k.CREASE = CREASE if module.groove or not last else 1.0
            if edge is None:
                lay(lambda: k.frontier_corner(rng, 'base' if base else 'plain', ROUND), (p[0]-along[0]*EXTEND, p[1]-along[1]*EXTEND),
                    along, z, (length+2*EXTEND)/ROUND, keeps, module.lift)
                lay(lambda: gussets(length, not module.continuous or storey == 0, not module.continuous or last), p, along, z, 1.0, (), module.lift)
                continue
            bays = bays_for(module, edge, storey, length)
            scale = length/sum(width for _, width in bays)
            # A plain stretch more past each end, for the mitre to trim.
            starts = [-W]+[sum(width for _, width in bays[:j]) for j in range(len(bays))]+[length/scale]
            for at, (kind, width) in zip(starts, [('blank', W)]+bays+[('blank', W)]):
                start = (p[0]+along[0]*at*scale, p[1]+along[1]*at*scale)
                lay(piece(kind, base, rng), start, along, z, scale*width/W, keeps, module.lift)
        k.EDGES.update(top=True, bottom=True)
        k.CREASE = CREASE
    if module.roof:
        outline = [s[0] for s in segments]
        rim(outline, module.top, shown)
        roof_slab(module.name, outline, module.top, module.axis, module.roof_key, module.roof_colour, module.seams)


CREASE = k.CREASE


def gussets(length, foot, head):
    """The plates bolted over a corner facet's ends, where the frames meet."""
    a, b = max(.5, length*.12), length-max(.5, length*.12)
    for z0, z1 in ((k.INNER+(k.FOOT if foot else 0), k.INNER+3.6),)*bool(foot)+((LEVEL-k.INNER-2.6, LEVEL-k.INNER),)*bool(head):
        cuboid('corner gusset', a, b, -.32, 0, z0, z1, k.MATTE, JOINT, omit='bk')


ROOF_LIFT, RIM_HEIGHT = .28, .6  # The roof slab's top above the walls' bevel, as the kit's; its rim's.


def rim(outline, z, shown):
    """The steel rim round a roof, inside its walls' bevel: jointed under plates every few metres."""
    low, high, top = inset(outline, CHAMFER), inset(outline, CHAMFER+BORDER), z+RIM_HEIGHT
    for i in range(len(outline)):
        if not shown[i]:
            continue
        j = (i+1) % len(outline)
        for a, b, za, zb in ((low, low, z, top), (low, high, top, top), (high, high, top, z)):
            add('roof rim', TRIM, RIM, [(*a[i], za), (*a[j], za), (*b[j], zb), (*b[i], zb)], [(0, 1, 2, 3)])
        length = math.dist(low[i], low[j])
        count = max(1, round(length/16))
        for s in range(count+1) if length > 12 else ():
            at = min(max(length*s/count, 1.0), length-1.0)
            lay(lambda: cuboid('rim joint', -.9, .9, -.2, BORDER+.25, 0, .85, k.MATTE, JOINT, omit='b'),
                tuple(low[i][m]+unit(low[i], low[j])[m]*at for m in range(2)), unit(low[i], low[j]), z)


def roof_slab(name, ring, z, axis, key=PLATING, colour=(1, 1, 1), seams=0.0):
    """A module's roof: plating kept CHAMFER off its walls (their top bevels reach it), its edge a short lip; raised
    seams across it, `seams` apart along its axis."""
    top = inset(ring, CHAMFER)
    n = len(top)
    obj_name = 'roof plating ' + name
    add(obj_name, key, colour, [(x, y, z+ROOF_LIFT) for x, y in top], [tuple(range(n))])
    roof_axes[obj_name] = axis
    for i in range(n):
        (ax, ay), (bx, by) = top[i], top[(i+1) % n]
        add('roof lip', key, colour, [(ax, ay, z-1), (bx, by, z-1), (bx, by, z+ROOF_LIFT), (ax, ay, z+ROOF_LIFT)], [(0, 1, 2, 3)])
    if seams:
        across = (-axis[1], axis[0])
        along = [x*axis[0]+y*axis[1] for x, y in top]
        lo, hi = min(along), max(along)
        for s in range(1, round((hi-lo)/seams)):
            t = lo+(hi-lo)*s/round((hi-lo)/seams)
            cut = [tuple(p[m]+(q[m]-p[m])*(t-a)/(b-a) for m in range(2)) for (p, a), (q, b) in zip(zip(top, along), list(zip(top, along))[1:]+[(top[0], along[0])])
                   if (a < t) != (b < t)]
            cut.sort(key=lambda p: p[0]*across[0]+p[1]*across[1])
            strap('roof seam', cut[0], cut[1], z+ROOF_LIFT, .8, .3, PLATING, SEAM, trim=BORDER)


roof_axes = {}


def strap(name, a, b, z, width, height, key, colour, trim=0.0, **flags):
    """A flat bar lying on a level roof from a to b, `trim` short of both."""
    length = math.dist(a, b)
    lay(lambda: cuboid(name, trim, length-trim, -width/2, width/2, 0, height, key, colour, omit='b', **flags), a, unit(a, b), z)


def fitting(builder, x, y, z, turn=0.0):
    """A roof fitting standing at (x, y) on a roof at z, turned (degrees) about its origin."""
    a = math.radians(turn)
    lay(lambda: builder(random.Random(round(x*7+y*13))), (x, y), (math.cos(a), math.sin(a)), z+ROOF_LIFT)


def plating_uvs(obj):
    """Plating textured along each face's own wall or eave, a level roof along its module, 16 a repeat: panels of a metre
    and a half."""
    uv = obj.data.uv_layers.new(name='UVMap')
    axis = roof_axes.get(re.sub(r'\.\d+$', '', obj.name), (1, 0))
    verts, world = obj.data.vertices, obj.matrix_world
    for face in obj.data.polygons:
        n = (world.to_3x3() @ face.normal).normalized()
        level = math.hypot(n.x, n.y) < .05
        along = Vector((*axis, 0) if level else (-n.y, n.x, 0)).normalized()
        up = n.cross(along)
        for li in face.loop_indices:
            co = world @ verts[obj.data.loops[li].vertex_index].co
            uv.data[li].uv = co.dot(along)/16, co.dot(up)/16


# -- Fittings: each stands on a roof about its origin --------------------------------------------------

def hvac(length=10.0, width=7.0, height=4.2, fans=1):
    """A roof plant unit: a casing on two rails, its top edge bevelled, louvres down its sides, a grille and fans in dark
    rings on top."""
    def build(rng):
        x, y = length/2, width/2
        for a in (-y+.9, y-.9):
            cuboid('hvac rail', -x-.5, x+.5, a-.45, a+.45, 0, .7, PAINT, DARK, omit='b')
        body, crown = rect(-x, x, -y, y), rect(-x+.6, x-.6, -y+.6, y-.6)
        wall_ring('hvac', body, .7, height-.6, TRIM, CASE)
        frustum('hvac', body, height-.6, crown, height, TRIM, CASE)
        cap('hvac', crown, height, TRIM, CASE)
        for sign in (-1, 1):
            count = max(1, round(length/7))
            for i in range(count):
                a, b = -x+length*i/count+.7, -x+length*(i+1)/count-.7
                side = [(a, sign*(y+.04), 1.3), (b, sign*(y+.04), 1.3), (b, sign*(y+.04), height-1), (a, sign*(y+.04), height-1)]
                add('hvac louvre', SLATS, LOUVRE, side, [facing(side, (0, sign, 0))])
            end = [(sign*(x+.04), -y+.9, 1.3), (sign*(x+.04), y-.9, 1.3), (sign*(x+.04), y-.9, height-1), (sign*(x+.04), -y+.9, height-1)]
            add('hvac panel', PAINT, JOINT, end, [facing(end, (sign, 0, 0))])
        share = length/(fans+1)
        cuboid('hvac grille frame', -x+.9, -x+share-.1, -y+1.0, y-1.0, height, height+.3, PAINT, DARK, omit='b')
        deck('hvac grille', -x+1.2, -x+share-.4, -y+1.3, y-1.3, height+.32, h.GRILLE, (.62, .64, .66))
        for i in range(fans):
            fan(-x+share*(i+1.5), 0, height, min(share, width)/2-.7)
    return build


def fan(x, y, z, radius):
    """An axial fan in a dark ring: blades turned to the sky under a hub."""
    h.round_prism('fan ring', x, y, z, z+.6, radius, PAINT, JOINT, 16)
    h.round_prism('fan well', x, y, z+.6, z+.62, radius*.86, PAINT, (.07, .07, .08), 16)
    for i in range(6):
        a, b = math.tau*i/6, math.tau*(i+.55)/6
        blade = [(x+r*math.cos(t), y+r*math.sin(t), z+up) for r, t, up in
                 ((radius*.2, a, .7), (radius*.8, a, .66), (radius*.8, b, .9), (radius*.2, b, .8))]
        add('fan blade', TRIM, CASE, blade, [facing(blade, (0, 0, 1))])
    h.round_prism('fan hub', x, y, z+.62, z+1.05, radius*.24, PAINT, DARK, 8)


def radome(rng):
    """A whip mast on a plate and a radome on its drum beside it."""
    top, r, base = 12.0, 2.2, 1.6
    cuboid('mast foot', -1.4, 1.4, -1.4, 1.4, 0, .8, PAINT, DARK, omit='b')
    u.tube('mast', [(0, 0, .8), (0, 0, top)], .3, k.STEEL, FRAME, sides=6)
    for x, z in ((1.1, 9.5), (-1.1, 7.5)):
        cuboid('mast antenna', x-.14, x+.14, -.14, .14, 3.2, z, k.STEEL, FRAME, omit='b', detail=True)
        cuboid('mast antenna', min(x, 0), max(x, 0), -.12, .12, 5.0, 5.25, k.STEEL, FRAME, detail=True)
    sides = 16
    angles = (0, 18, 36, 54, 72)
    rows = [(r*math.cos(math.radians(t)), base+r*math.sin(math.radians(t))) for t in angles]
    v = [(3.8+rr*math.cos(a), rr*math.sin(a), z) for rr, z in rows for a in (math.tau*i/sides for i in range(sides))]
    f = [(i*sides+j, i*sides+(j+1) % sides, (i+1)*sides+(j+1) % sides, (i+1)*sides+j) for i in range(len(rows)-1) for j in range(sides)]
    f.append(tuple((len(rows)-1)*sides+j for j in range(sides)))
    u.add_mesh('radome', PAINT, (.86, .86, .84), v, f, smooth=60, stone_uv=False, uvs=[(p[0]/18, p[1]/18) for p in v])
    h.round_prism('radome drum', 3.8, 0, 0, base, r*1.02, PAINT, JOINT, sides)


def hatch(rng):
    """A framed intake: a grille on a dark kerb in a steel frame."""
    body, crown = rect(-3.2, 3.2, -3.2, 3.2), rect(-2.7, 2.7, -2.7, 2.7)
    wall_ring('hatch kerb', body, 0, 1.0, PAINT, DARK)
    frustum('hatch frame', body, 1.0, crown, 1.5, TRIM, CASE)
    cap('hatch grille', crown, 1.5, h.GRILLE, (.62, .64, .66))
    for x, y in ((-2.95, -2.95), (2.95, -2.95), (2.95, 2.95), (-2.95, 2.95)):
        cuboid('hatch bolt', x-.3, x+.3, y-.3, y+.3, 1.1, 1.6, PAINT, JOINT, omit='b', detail=True)


def lid(rng):
    """A crew hatch: a plated lid on a low coaming, its hinges and handle."""
    cuboid('lid coaming', -2.4, 2.4, -2.4, 2.4, 0, .5, PAINT, JOINT, omit='b')
    cuboid('lid', -2.0, 2.0, -2.0, 2.0, .5, .95, TRIM, CASE, omit='b')
    for x in (-1.2, 1.2):
        cuboid('lid hinge', x-.35, x+.35, 1.8, 2.6, .5, 1.1, PAINT, DARK, omit='b', detail=True)
    cuboid('lid handle', -.7, .7, -1.5, -1.2, .95, 1.3, PAINT, ORANGE, omit='b', detail=True)


def solar(rng):
    """Two solar panels on tilted frames."""
    for y in (-3.4, 3.4):
        v = [(-7, y-2.8, .5), (7, y-2.8, .5), (7, y+2.8, 1.3), (-7, y+2.8, 1.3), (-7, y-2.8, .9), (7, y-2.8, .9), (7, y+2.8, 1.7), (-7, y+2.8, 1.7)]
        add('solar frame', TRIM, RIM, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        for x in (-5.5, 0, 5.5):
            cuboid('solar leg', x-.3, x+.3, y+1.6, y+2.2, 0, 1.2, PAINT, DARK, omit='bt')
            cuboid('solar leg', x-.3, x+.3, y-2.3, y-1.7, 0, .6, PAINT, DARK, omit='bt')
        cells = [(-6.6, y-2.4, .98), (6.6, y-2.4, .98), (6.6, y+2.4, 1.68), (-6.6, y+2.4, 1.68)]
        add('solar cells', SOLAR, (1, 1, 1), cells, [(0, 1, 2, 3)])


def pipe(points, radius=.5, clamps=9.0, feet=None):
    """A pipe through points (x, y, z), orange collars along its straight runs, its ends into something; `feet`, the
    height of the roof it runs over on saddles."""
    u.tube('pipe', c.bend(points, radius*2.2), radius, PAINT, PIPE, sides=8 if radius < 1 else 12)
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        way = [(b[i]-a[i])/length for i in range(3)]
        count = int((length-2*radius)//clamps)
        for s in range(count):
            t = length*(s+.5)/count
            half = .3+.25*radius
            ends = [tuple(a[i]+way[i]*(t+side*half) for i in range(3)) for side in (-1, 1)]
            u.tube('pipe collar', ends, radius*1.3, PAINT, ORANGE, sides=8 if radius < 1 else 12)
            if feet is not None and abs(way[2]) < .1:
                x, y = (a[i]+way[i]*(t+2.2) for i in range(2))
                cuboid('pipe saddle', x-.7, x+.7, y-.7, y+.7, feet, a[2]-radius*.5, PAINT, DARK, omit='bt')


# -- Shared custom parts -----------------------------------------------------------------------

MAST = (.27, .28, .29)


def mast(x, y, z, height, rng, dish=True, beacon=True):
    """A lattice mast on a plinth: four legs, bars and cross braces between them, an amber beacon in its cage on top, a dish
    on one side."""
    s, cap_z = 2.6, z+height
    corners = [(x+dx, y+dy) for dx, dy in ((-s, -s), (s, -s), (s, s), (-s, s))]
    levels = int(height//6)
    for cx, cy in corners:
        cuboid('mast leg', cx-.4, cx+.4, cy-.4, cy+.4, z, cap_z, k.MATTE, MAST, omit='bt')
    for level in range(1, levels+1):
        zz = z+level*height/levels
        for i in range(4):
            a, b = corners[i], corners[(i+1) % 4]
            u.tube('mast bar', [(*a, zz-.3), (*b, zz-.3)], .26, k.MATTE, MAST, sides=4)
            way = (a, b) if level % 2 else (b, a)
            u.tube('mast brace', [(*way[0], zz-height/levels), (*way[1], zz-.3)], .2, k.MATTE, MAST, sides=4)
    cuboid('mast plinth', x-s-1.4, x+s+1.4, y-s-1.4, y+s+1.4, z, z+.9, PAINT, JOINT, omit='b')
    for cx, cy in corners:
        cuboid('mast shoe', cx-.9, cx+.9, cy-.9, cy+.9, z+.9, z+1.6, PAINT, DARK, omit='b')
    cuboid('mast cabinet', x+s+1.8, x+s+4.6, y-1.8, y+1.8, z, z+4.2, TRIM, CASE, omit='b')
    cuboid('mast cap', x-s-.7, x+s+.7, y-s-.7, y+s+.7, cap_z, cap_z+.8, PAINT, DARK, omit='b')
    if beacon:
        h.round_prism('mast beacon', x, y, cap_z+.8, cap_z+3, 1.0, PAINT, ORANGE, 12, light=c.AMBER_LIGHT)
    if dish:
        dish_at(x+s+4.5, y-1.5, z+height*.72, 7.0, (1, -.6))


def dish_at(x, y, z, radius, facing_xy):
    """A white parabolic dish facing facing_xy (tilted up a little), on a short arm, a feed horn on struts at its focus."""
    fx, fy = facing_xy
    length = math.hypot(fx, fy)
    fx, fy = fx/length, fy/length
    rings, sides = (5, 24)
    v, f = [], []

    def on(rr, a, off=0.0):
        # Dish frame: forward (fx, fy, .25), across (-fy, fx, 0), up.
        depth = rr*rr/(4*radius*.9)+off
        px, pz = rr*math.cos(a), rr*math.sin(a)
        return x+fx*depth-fy*px, y+fy*depth+fx*px, z+pz+depth*.25
    for r in range(rings+1):
        v += [on(radius*r/rings, math.tau*s_/sides) for s_ in range(sides)]
    for r in range(rings):
        for s_ in range(sides):
            a, b = r*sides+s_, r*sides+(s_+1) % sides
            f.append((a, b, b+sides, a+sides) if r else (a, b+sides, a+sides))
    uvs = [(p[0]/18, p[2]/18) for p in v]
    # Its dished face toward facing_xy, its back a little behind it.
    u.add_mesh('dish', PAINT, (.84, .84, .82), v, [face[::-1] for face in f], smooth=60, stone_uv=False, uvs=uvs)
    back = [(px-fx*.3, py-fy*.3, pz) for px, py, pz in v]
    u.add_mesh('dish back', PAINT, (.62, .62, .61), back, f, smooth=60, stone_uv=False, uvs=uvs)
    # The rim joining its face to its back.
    outer = len(v)-sides
    add('dish rim', PAINT, (.72, .72, .70), v[outer:]+back[outer:],
        [(i, (i+1) % sides, sides+(i+1) % sides, sides+i) for i in range(sides)]
        + [(sides+i, sides+(i+1) % sides, (i+1) % sides, i) for i in range(sides)])
    focus = (x+fx*radius*.9, y+fy*radius*.9, z+radius*.22)
    for i in range(3):
        u.tube('dish strut', [on(radius*.86, math.tau*(i/3+.25), .1), focus], .16, k.STEEL, MAST, sides=4)
    u.tube('dish feed', [focus, tuple(focus[i]-(fx*1.6, fy*1.6, .4)[i] for i in range(3))], .6, PAINT, DARK, sides=8)
    u.tube('dish arm', [(x-fx*.4, y-fy*.4, z), (x-fx*3.4, y-fy*3.4, z-1.5)], .7, k.STEEL, MAST, sides=8)
    u.tube('dish yoke', [(x-fx*3.4, y-fy*3.4, z-3.2), (x-fx*3.4, y-fy*3.4, z+1.2)], .55, k.STEEL, MAST, sides=8)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def regular(cx, cy, radius, sides, start=0.0):
    return [(cx+radius*math.cos(math.radians(start)+math.tau*i/sides), cy+radius*math.sin(math.radians(start)+math.tau*i/sides))
            for i in range(sides)]


def turned(ring, angle, about=(0, 0)):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    return [(about[0]+(x-about[0])*ca-(y-about[1])*sa, about[1]+(x-about[0])*sa+(y-about[1])*ca) for x, y in ring]


def volume(name, ring, z0, z1, radius=RADIUS, behind=CHAMFER):
    """A building volume inside a module's walls: its corners faceted as the module's (`radius`) and its outline kept
    `behind` the wall line, clear of the bevels where stacked storeys meet. The runtime lays a floor at every level
    within it, which must not show past the walls; 0 for both keeps a ring that is not a module's (glass, panels)."""
    if radius > 0:
        ring = [segment[0] for segment in faceted(ring, radius)]
    if behind > 0:
        ring = inset(ring, behind)
    c.volume(name, ring, z0, z1)


def wall_ring(name, ring, z0, z1, key=PLATING, colour=(1, 1, 1), **flags):
    """Upright faces round a counter-clockwise ring, facing out."""
    for i in range(len(ring)):
        (ax, ay), (bx, by) = ring[i], ring[(i+1) % len(ring)]
        add(name, key, colour, [(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], [(0, 1, 2, 3)], **flags)


def frustum(name, low, z0, high, z1, key=PLATING, colour=(1, 1, 1), **flags):
    """Faces between two counter-clockwise rings of one count, facing out and up."""
    for i in range(len(low)):
        j = (i+1) % len(low)
        add(name, key, colour, [(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], [(0, 1, 2, 3)], **flags)


def cap(name, ring, z, key=PLATING, colour=(1, 1, 1), **flags):
    """A flat counter-clockwise polygon facing up."""
    add(name, key, colour, [(x, y, z) for x, y in ring], [tuple(range(len(ring)))], **flags)


def scaled(ring, factor, about=(0, 0)):
    return [(about[0]+(x-about[0])*factor, about[1]+(y-about[1])*factor) for x, y in ring]


def hipped(name, outline, tiers, axis=(1, 0)):
    """A hipped roof through `tiers` (ring, height) of a faceted outline's count: plating on its long sides, light steel on
    its corners' facets, as the walls under them."""
    roof_axes['roof plating '+name] = axis
    for (low, z0), (high, z1) in zip(tiers, tiers[1:]):
        for i in range(len(low)):
            j = (i+1) % len(low)
            plate = math.dist(outline[i], outline[j]) > 9
            quad = [(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)]
            add('roof plating '+name if plate else 'roof hip', *((PLATING, (1, 1, 1)) if plate else (TRIM, RIM)), quad, [(0, 1, 2, 3)])


def leaning_glass(name, low, z0, high, z1, pitch=0.0, lit='night', key=h.DARK_GLASS, tint=k.GLAZING, half=.42):
    """Panes between two rings (a control room's leaning out, a lantern's in), a steel mullion at each corner and, `pitch`
    apart, between."""
    n = len(low)
    for i in range(n):
        j = (i+1) % n
        quad = [(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)]
        add(name, key, tint, quad, [(0, 1, 2, 3)], light=lit)
        nx, ny = outward(low[i], low[j])
        length = math.dist(low[i], low[j])
        count = max(1, round(length/pitch)) if pitch else 1
        for s in range(count):
            a, b = (tuple(p[m]+(q[m]-p[m])*s/count for m in range(2)) for p, q in ((low[i], low[j]), (high[i], high[j])))
            u.tube(name+' mullion', [(*a, z0), (*b, z1)], half, k.MATTE, FRAME, sides=4)


def control_room(name, ring, z0, sill, glass, head, out):
    """A glazed control room on a roof: a steel sill tapering in to its soffit, glass leaning out, a steel head bevelled to
    its jointed rim and plated roof; the desks' strip lights inside."""
    outline = [s[0] for s in faceted(ring, 6)]
    foot, z_glass, top = inset(outline, 2.2), z0+sill, z0+sill+glass
    frustum(name+' sill', foot, z0, outline, z0+sill*.6, k.MATTE, k.BEVEL)
    wall_ring(name+' sill', outline, z0+sill*.6, z_glass, k.MATTE, FRAME)
    add(name+' soffit', PAINT, JOINT, [(x, y, z0) for x, y in foot][::-1], [tuple(range(len(foot)))])
    head_ring = inset(outline, -out)
    leaning_glass(name+' glass', outline, z_glass, head_ring, top, pitch=11)
    # Set in front of the opaque panes: the strip lights under the ceiling.
    for i in range(len(outline)):
        j = (i+1) % len(outline)
        p, q = ([a[m]+(b[m]-a[m])*.72+n*.06 for m, n in zip(range(2), outward(outline[i], outline[j]))]
                for a, b in ((outline[i], head_ring[i]), (outline[j], head_ring[j])))
        z, length = z_glass+glass*.72, math.dist(p, q)
        if length > 9:
            lay(lambda: flat('window lamp', length*.2, length*.8, 0, .4, PAINT, (.50, .42, .26), -.1, light=(.62, .40, .16)), p, unit(p, q), z)
    wall_ring(name+' head', head_ring, top, top+head, k.MATTE, FRAME)
    inner = inset(outline, .6)
    frustum(name+' head', head_ring, top+head, inner, top+head+1.6, k.MATTE, k.BEVEL)
    for i in range(len(outline)):
        j = (i+1) % len(outline)
        length = math.dist(head_ring[i], head_ring[j])
        for t in (.02, .98) if length > 9 else ():
            lay(lambda: cuboid('head joint', -.7, .7, -.25, .1, -.2, head+.2, k.MATTE, JOINT, omit='bk'),
                tuple(head_ring[i][m]+(head_ring[j][m]-head_ring[i][m])*t for m in range(2)), unit(head_ring[i], head_ring[j]), top)
    rim_top = inset(inner, 1.4)
    frustum(name+' rim', inner, top+head+1.6, rim_top, top+head+1.6+.35, TRIM, RIM)
    inner = rim_top
    cap('roof plating '+name, inner, top+head+1.6)
    roof_axes['roof plating '+name] = unit(ring[0], ring[1])
    return top+head+1.6


def deck_markings(cx, cy, z, radius):
    """A landing pad's ring, white, broken in four by its ticks."""
    white = PAINT, (.80, .80, .77)
    steps = 14
    wide = .9
    for quarter in range(4):
        a0, a1 = math.radians(quarter*90+4), math.radians(quarter*90+86)
        ring = [(cx+r*math.cos(a0+(a1-a0)*s_/steps), cy+r*math.sin(a0+(a1-a0)*s_/steps), z) for r in (radius-wide, radius+wide) for s_ in range(steps+1)]
        add('pad ring', *white, ring, [(s_, steps+1+s_, steps+2+s_, s_+1) for s_ in range(steps)])
        t = math.radians(quarter*90)
        lay(lambda: deck('pad tick', radius-6, radius+wide, -wide, wide, z, *white), (cx, cy), (math.cos(t), math.sin(t)))


def bracket(x, y, z, sx, sy, size=8.0, width=1.4):
    """An orange L mark on a deck, its arms toward +sx and +sy."""
    for x0, x1, y0, y1 in ((x, x+sx*size, y, y+sy*width), (x, x+sx*width, y, y+sy*size)):
        deck('pad bracket', min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z, PAINT, ORANGE)


def radiator(x0, x1, y0, y1, height):
    """A heat radiator panel: a bevelled steel frame on battered shoes, upright fins on both faces of a dark core, orange
    clamps, a header along its top between two caps."""
    mid = (y0+y1)/2
    for a, b in ((x0-2, x0+7), (x1-7, x1+2)):
        frustum('radiator shoe', rect(a, b, y0-2, y1+2), .5, rect(a+1.4, b-1.4, y0-.4, y1+.4), 3.6, PAINT, DARK)
        cap('radiator shoe', rect(a+1.4, b-1.4, y0-.4, y1+.4), 3.6, PAINT, DARK)
        cuboid('radiator base', a-.5, b+.5, y0-2.5, y1+2.5, 0, .5, k.MATTE, JOINT, omit='b')
    cuboid('radiator core', x0+1.6, x1-1.6, mid-.8, mid+.8, 4, height-2, PAINT, (.10, .105, .11), omit='bt')
    count = round((x1-x0-4)/1.25)
    for i in range(count+1):
        x = x0+2+(x1-x0-4)*i/count
        for ya, yb, hide in ((y0+.5, mid-.8, 'k'), (mid+.8, y1-.5, 'f')):
            cuboid('radiator fins', x-.17, x+.17, ya, yb, 5, height-2.4, PAINT, (.31, .325, .34), omit='bt'+hide)
    # The frame's posts and rails, their outer edges bevelled.
    frame = rect(x0, x1, y0, y1)
    for xa, xb in ((x0, x0+2), (x1-2, x1)):
        cuboid('radiator frame', xa, xb, y0, y1, 3, height-2.8, k.MATTE, FRAME, omit='t')
    cuboid('radiator frame', x0+2, x1-2, y0, y1, 3, 5, k.MATTE, FRAME, omit='lr')
    cuboid('radiator frame', x0+2, x1-2, y0+.1, y1-.1, height*.52, height*.52+.7, k.MATTE, FRAME, omit='')
    wall_ring('radiator frame', frame, height-2.8, height-.8, k.MATTE, FRAME)
    frustum('radiator frame', frame, height-.8, inset(frame, .8), height, k.MATTE, k.BEVEL)
    cap('radiator frame', inset(frame, .8), height, TRIM, RIM)
    add('radiator frame', k.MATTE, FRAME, [(x, y, height-2.8) for x, y in frame][::-1], [(0, 1, 2, 3)])
    for z in (height*.24, height*.76):
        for xa, xb in ((x0-.4, x0+2.4), (x1-2.4, x1+.4)):
            cuboid('radiator clamp', xa, xb, y0-.4, y1+.4, z, z+1.3, PAINT, ORANGE, omit='')
    u.tube('radiator header', [(x0+3, mid, height+1.1), (x1-3, mid, height+1.1)], 1.1, PAINT, PIPE, sides=10)
    for x in (x0+4, x1-4):
        h.round_prism('radiator header cap', x, mid, height, height+2.4, 1.7, PAINT, JOINT, 12)
    # Risers up the outer edges, from the shoes to the header rail.
    for x, way in ((x0, -1), (x1, 1)):
        u.tube('radiator riser', c.bend([(x+way*.2, mid, 4), (x+way*1.1, mid, 4), (x+way*1.1, mid, height-4), (x+way*.2, mid, height-4)], .8), .6, PAINT, PIPE, sides=8)


def hoop(name, profile, y0, y1, out, key, colour, cx=0.0, inside=False):
    """A flat steel band round a section (x, z), left foot to right foot: from y0 to y1, standing `out` of it; its inner
    face too where glass shows it."""
    path = []
    for i, p in enumerate(profile):
        ways = [unit(a, b) for a, b in ((profile[i-1], p) if i else (p, profile[1]), (p, profile[i+1]) if i < len(profile)-1 else (profile[i-1], p))]
        nx, nz = (-(ways[0][1]+ways[1][1]), ways[0][0]+ways[1][0])
        scale = out/max(1e-6, (-ways[0][1]*nx+ways[0][0]*nz))
        path.append((p[0]+nx*scale, p[1]+nz*scale))
    for (a, b), (c_, d) in zip(zip(profile, profile[1:]), zip(path, path[1:])):
        at = lambda p, y: (cx+p[0], y, p[1])
        add(name, key, colour, [at(c_, y0), at(d, y0), at(d, y1), at(c_, y1)], [(0, 1, 2, 3)])
        add(name, key, colour, [at(a, y0), at(b, y0), at(d, y0), at(c_, y0)], [(0, 1, 2, 3)])
        add(name, key, colour, [at(a, y1), at(b, y1), at(d, y1), at(c_, y1)], [(3, 2, 1, 0)])
        if inside:
            add(name, key, colour, [at(a, y0), at(b, y0), at(b, y1), at(a, y1)], [(3, 2, 1, 0)])


def vault_profile(half, base, eave, ridge, top_half):
    """A glass tunnel's section (x, z) from one foot to the other: upright to the eave, chamfered to a flat top."""
    return [(-half, base), (-half, eave), (-top_half, ridge), (top_half, ridge), (half, eave), (half, base)]


def patch(quad, s0, s1, t0, t1):
    """Part of a face: from s0 to s1 along its first edge, t0 to t1 from that edge to the one across."""
    def at(s, t):
        return tuple((1-t)*((1-s)*quad[0][m]+s*quad[1][m])+t*((1-s)*quad[3][m]+s*quad[2][m]) for m in range(3))
    return [at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)]


def inlay(quad, key=h.GRILLE, colour=(.62, .64, .66), border=.9, height=.6):
    """A grille in a steel frame on a sloped face, over quad (counter-clockwise from outside)."""
    a, b, d = (quad[i] for i in (0, 1, 3))
    along, up = [b[m]-a[m] for m in range(3)], [d[m]-a[m] for m in range(3)]
    n = (along[1]*up[2]-along[2]*up[1], along[2]*up[0]-along[0]*up[2], along[0]*up[1]-along[1]*up[0])
    size = math.hypot(*n)
    s, t = border/math.hypot(*along), border/math.hypot(*up)
    lift = lambda ring, by: [tuple(p[m]+n[m]/size*by for m in range(3)) for p in ring]
    inner = patch(quad, s, 1-s, t, 1-t)
    add('roof grille', key, colour, lift(inner, height*.5), [(0, 1, 2, 3)])
    top, inside = lift(quad, height), lift(inner, height)
    for i in range(4):
        j = (i+1) % 4
        add('roof grille frame', TRIM, CASE, [quad[i], quad[j], top[j], top[i]], [(0, 1, 2, 3)])
        add('roof grille frame', TRIM, RIM, [top[i], top[j], inside[j], inside[i]], [(0, 1, 2, 3)])


def facet(tiers, i, tier=0):
    """A hipped roof's face over its outline's edge i, between two of its tiers."""
    (low, z0), (high, z1) = tiers[tier], tiers[tier+1]
    j = (i+1) % len(low)
    return [(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)]


def tank(radius=4.6, height=8.0):
    """A water tank on a dark ring: a drum with two hoops, a shallow domed head, a ladder and an orange valve."""
    def build(rng):
        sides = 20
        ring = lambda r, z: [(r*math.cos(math.tau*i/sides), r*math.sin(math.tau*i/sides), z) for i in range(sides)]
        rows = ring(radius, .8)+ring(radius, height-1.2)+ring(radius*.55, height)
        faces = [(r*sides+i, r*sides+(i+1) % sides, (r+1)*sides+(i+1) % sides, (r+1)*sides+i) for r in range(2) for i in range(sides)]
        u.add_mesh('tank', PAINT, (.58, .60, .61), rows, faces+[tuple(2*sides+i for i in range(sides))], smooth=30, stone_uv=False,
                   uvs=[(p[0]/18, p[2]/18) for p in rows])
        h.round_prism('tank ring', 0, 0, 0, .8, radius+.5, PAINT, DARK, sides)
        for z in (height*.3, height*.65):
            h.round_prism('tank hoop', 0, 0, z, z+.5, radius+.18, TRIM, CASE, sides)
        for x in (-.7, .7):
            cuboid('tank ladder', x-.12, x+.12, -radius-.9, -radius-.6, .4, height-.8, PAINT, ORANGE, omit='b')
        for i in range(6):
            z = 1.4+i*(height-3)/5
            cuboid('tank ladder', -.7, .7, -radius-.8, -radius-.65, z, z+.18, PAINT, ORANGE, omit='lr', detail=True)
        h.round_prism('tank valve', 0, 0, height, height+.9, 1.0, PAINT, ORANGE, 10)
    return build


def vent_fan(radius=4.0):
    """An axial fan on a round kerb of its own."""
    def build(rng):
        h.round_prism('fan kerb', 0, 0, 0, 1.0, radius+.4, PAINT, JOINT, 20)
        fan(0, 0, 1.0, radius)
    return build


# -- Medical Center: two long wards and a corridor between them (5 hexes, an H) ------------------

def medical_center():
    """Two wards two storeys tall (the sheet's tall containers: an airlock below, a row of windows above, one teal
    stripe), a raised corridor container between them, plant on the roofs, a teal cross on the west ward's."""
    ground = lambda door: [('med-blank', 5), (door, W), ('med-blank', 5)]
    modules = []
    for side, x in (('west', -52.0), ('east', 52.0)):
        ring = rect(x-23, x+23, -66, 66)
        door = 'airlock-med' if side == 'west' else 'airlock'
        faces = {0: lambda storey, door=door: ground(door) if storey == 0 else [('blank', 6), ('three', W), ('blank', 6)],
                 1: lambda storey: ['med-blank', 'med-box', 'med-blank'] if storey == 0 else 'big',
                 2: lambda storey: [('med-blank', 6), ('vent', W), ('med-blank', 6)] if storey == 0 else [('blank', 6), ('wide', W), ('blank', 6)],
                 3: lambda storey: ['med-box', 'med-blank', 'med-blank'] if storey == 0 else 'big'}
        modules.append(Module(side+' ward', ring, storeys=2, faces=faces, axis=(0, 1), continuous=True, radius=7, seams=22))
        volume(side+' ward', ring, 0, 2*LEVEL, radius=7)
    # The corridor: a lower container on skids between the wards, its ends inside them.
    modules.append(Module('corridor', rect(-31, 31, -14, 14), z0=4.0, lift=.95, faces={0: 'four', 2: 'four'}, hidden={1, 3},
                          axis=(1, 0), seams=20))
    for seed, module in enumerate(modules):
        build_module(module, seed)
    for x in (-14, 14):
        for y in (-11, 11):
            cuboid('corridor leg', x-1.2, x+1.2, y-1.2, y+1.2, 0, 4.4, PAINT, DARK, omit='bt')
            cuboid('corridor shoe', x-2.2, x+2.2, y-2.2, y+2.2, 0, .7, k.MATTE, JOINT, omit='b')
    volume('corridor', rect(-29, 29, -14, 14), 4, LEVEL-.1)
    top = 2*LEVEL
    for x in (-52.0, 52.0):
        fitting(hvac(20, 9, 5, 2), x+3, -4, top, 90)
        fitting(radome, x+4, 44, top)
        fitting(hatch, x-10, 33, top)
        pipe([(x-14, 54, top), (x-14, 54, top+1.7), (x-14, -50, top+1.7), (x-14, -50, top)], .7, 15, feet=top+ROOF_LIFT)
        pipe([(x-14, 4, top+1.7), (x-1, 4, top+1.7)], .7, 15)
    for x, y, turn in ((52+9, -34, 0), (52+9, -50, 0)):
        fitting(hatch, x, y, top, turn)
    fitting(solar, 52-5, -42, top, 90)
    fitting(lid, 52-8, 14, top)
    fitting(lid, -52+12, 24, top, 180)
    # The west ward's mark: a pale plate, its teal cross seen from the air.
    x, y, z = -52+2, -40.0, top+ROOF_LIFT
    cuboid('cross plate', x-10, x+10, y-10, y+10, z, z+.5, PAINT, (.70, .71, .70), omit='b')
    for a, b in ((7.4, 2.4), (2.4, 7.4)):
        deck('cross', x-a, x+a, y-b, y+b, z+.55 if a > b else z+.56, PAINT, TEAL)
    # And its sign over the airlock: a board on two posts at the roof's edge, the cross on it lit.
    for side in (-1, 1):
        cuboid('sign post', x-2+side*2.6-.3, x-2+side*2.6+.3, -62.3, -61.7, z, z+7.4, k.MATTE, FRAME, omit='b')
    cuboid('sign board', x-6, x+2, -63.1, -62.3, z+1.4, z+8.6, PAINT, DARK)
    for x0, x1, half in ((-3, -1, 1), (-1, 1, 2.9), (1, 3, 1)):
        side = [(x-2+x0, -63.15, z+5-half), (x-2+x1, -63.15, z+5-half), (x-2+x1, -63.15, z+5+half), (x-2+x0, -63.15, z+5+half)]
        add('sign cross', PAINT, TEAL, side, [facing(side, (0, -1, 0))], light=k.TEAL_LIGHT)
    corridor_top = 4+LEVEL*.95
    fitting(hatch, -14, -4, corridor_top)
    fitting(hvac(11, 7, 4), 6, -4, corridor_top)
    pipe([(-30, 7, corridor_top+1.4), (30, 7, corridor_top+1.4)], .6, 12, feet=corridor_top+ROOF_LIFT)


# -- Trade Exchange: a hexagonal hall, three wings (4 hexes) ------------------------------------------

def trade_exchange():
    """The hall in the centre hex, its roof hipped up to a glazed lantern; three shop wings into the north, south-east
    and south-west hexes, louvred at their ends; the airlock in the hall's south face between the south wings."""
    hall = regular(0, 0, 38, 6)
    faces = {0: 'wide', 1: 'wide', 2: 'wide', 3: 'wide', 4: [('wide', 4), ('airlock', W), ('wide', 4)], 5: 'wide'}
    lift = 1.3
    build_module(Module('hall', hall, faces=faces, roof=False, radius=4, lift=lift), seed=1)
    outline = [s[0] for s in faceted(hall, 4)]
    wall = LEVEL*lift
    tiers = [(inset(outline, CHAMFER), wall), (scaled(outline, .54), LEVEL+12.5)]
    hipped('hall', outline, tiers)
    # The lantern: a steel kerb, glass leaning in under a plated cap.
    high = tiers[-1][0]
    glass, head = scaled(high, .92), scaled(high, .72)
    wall_ring('lantern kerb', high, LEVEL+12.4, LEVEL+13.2, k.MATTE, FRAME)
    frustum('lantern kerb', high, LEVEL+13.2, glass, LEVEL+13.5, TRIM, RIM)
    leaning_glass('lantern glass', glass, LEVEL+13.5, head, LEVEL+16.2, pitch=5.5, half=.3)
    cornice = scaled(high, .8)
    wall_ring('lantern head', cornice, LEVEL+16.0, LEVEL+16.7, k.MATTE, FRAME)
    frustum('lantern head', cornice, LEVEL+16.7, scaled(high, .7), LEVEL+17, TRIM, RIM)
    cap('roof plating lantern', scaled(high, .7), LEVEL+17)
    lay(lambda: vent_fan(3.6)(None), (0, 0), (1, 0), LEVEL+17)
    h.fixtures.append((0, 0, LEVEL+14))
    # Framed grilles on the facets, the radome on a pad on the north-east one.
    edges = [i for i in range(len(outline)) if math.dist(outline[i], outline[i-len(outline)+1]) > 9]
    for n, i in enumerate(edges):
        face = facet(tiers, i)
        if n in (2, 4):
            for s in (.17, .53):
                inlay(patch(face, s, s+.3, .22, .72))
        elif n:
            inlay(patch(face, .3, .7, .24, .66), SLATS, LOUVRE)
    r_low, r_high = math.hypot(*tiers[0][0][1]), math.hypot(*high[1])
    on_roof = lambda r: wall+(r_low-r)/(r_low-r_high)*(LEVEL+12.5-wall)
    lay(lambda: (cuboid('radome pad', -3, 8, -4, 4, -4, 0, PAINT, JOINT, omit='b'), radome(None)), (22, 10), (math.cos(math.pi/6), math.sin(math.pi/6)), on_roof(24)-.2)
    volume('hall', hall, 0, LEVEL+17, radius=4)
    # A canopy over the airlock, the street's light under it.
    y = -38*math.cos(math.pi/6)
    cuboid('canopy', -8.5, 8.5, y-6.5, y, 18.2, 19.4, TRIM, JOINT, omit='k')
    cuboid('canopy light', -6, 6, y-5.6, y-5.0, 18.0, 18.2, PAINT, (.50, .42, .26), omit='tk', light=c.AMBER_LIGHT)
    for x in (-7, 7):
        u.tube('canopy strut', [(x, y-5.6, 19.3), (x, y+.6, 22.4)], .35, k.MATTE, DARK, sides=4)
    # The wings: one storey, their inner ends inside the hall.
    wing = rect(-17, 17, 26, 70)
    wing_faces = {1: ['wide', 'boxes'], 2: [('blank', 5), ('louvre', W), ('blank', 5)], 3: ['vent', 'wide']}
    plant = {'north': [(solar, -6.4, 52, 90), (hatch, 7, 50, 0), (lid, 7, 61, 0)],
             'south-east': [(hvac(15, 9, 4.6, 2), -5, 51, 90), (hatch, 7.5, 61, 0), (lid, 7.5, 50, 0)],
             'south-west': [(solar, 6.4, 52, 90), (hatch, -7, 61, 0), (hatch, -7, 50, 0)]}
    for seed, (name, angle) in enumerate((('north', 0), ('south-east', -120), ('south-west', 120))):
        a = math.radians(90+angle)
        build_module(Module(name+' wing', turned(wing, angle), faces=wing_faces, hidden={0}, axis=(math.cos(a), math.sin(a)), seams=15),
                     seed=20+seed)
        volume(name+' wing', turned(rect(-17, 17, 33, 70), angle), 0, LEVEL)
        for builder, x, y, turn in plant[name]:
            fitting(builder, *turned([(x, y)], angle)[0], LEVEL, turn+angle)


# -- Command & Comms: a two-storey block, a control room cantilevered at its front corner, a mast ------

def command_comms():
    """The ground storey's container (the airlock at its front left, a band of windows), the upper container over it,
    the control room standing out from the upper storey's front right, its glass leaning out; pipes along the storey
    line and down the side; on the roof a plant housing, grilles, pipes and a lattice mast with a dish, to about four
    levels."""
    x0, x1, y0, y1 = -5.0, 67.0, -18.0, 54.0
    ground = Module('ground', rect(x0, x1, y0, y1), axis=(1, 0), roof=False, groove=True,
                    faces={0: [('airlock', W), ('wide', W), ('boxes', 14)], 1: ['pair', 'vent', 'pair'], 2: ['four', 'pair', 'four'],
                           3: ['pair', 'single', 'pair']})
    upper = Module('upper', rect(x0, x1, y0, y1), z0=LEVEL, axis=(1, 0), seams=18,
                   faces={0: ['pair', 'blank', 'blank'], 1: ['pair', 'four', 'pair'], 2: ['pair', 'pair', 'single'], 3: ['pair', 'vent', 'pair']})
    for seed, module in enumerate((ground, upper)):
        build_module(module, seed)
    roof = control_room('control room', rect(28, 69, -34, 6), LEVEL, 2.4, 12.0, 3.0, 1.8)
    lay(lambda: k.chevrons(0, 0, 1.6), (56, -34), (1, 0), LEVEL+16.2)
    # Brackets under its overhang, from the ground storey's wall.
    for x in (36, 48.5, 61):
        add('overhang bracket', PAINT, JOINT, [(x+dx, y, z) for dx in (-.9, .9) for y, z in ((y0+.2, LEVEL-6), (y0+.2, LEVEL+.4), (y0-11, LEVEL+.4))],
            [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2)])
    h.fixtures.append((48, -32, LEVEL+8))
    volume('ground', rect(x0, x1, y0, y1), 0, LEVEL)
    volume('upper', rect(x0, x1, y0, y1), LEVEL, 2*LEVEL)
    volume('control room', rect(28, 69, -34, y0), LEVEL, 2*LEVEL-.1, radius=0, behind=0)
    # Pipes along the storey line and down the east side.
    pipe([(x0+8, y0, LEVEL-3.6), (x0+8, y0-1, LEVEL-3.6), (26, y0-1, LEVEL-3.6), (26, y0-1, LEVEL+4), (26, y0, LEVEL+4)], .6, 8)
    pipe([(x1, 30, 2*LEVEL-4), (x1+1, 30, 2*LEVEL-4), (x1+1, 30, 4), (x1+1, 12, 4), (x1, 12, 4)], .6, 8)
    top = 2*LEVEL
    fitting(hvac(24, 14, 6, 2), 27, 28, top)
    fitting(hatch, 52, 44, top)
    fitting(hatch, 52, 34, top)
    fitting(lid, 52, 20, top)
    fitting(lid, 36, 45, top, 180)
    fitting(solar, 7, 8, top, 90)
    mast(5, 44, top+ROOF_LIFT, 36, random.Random(4))
    pipe([(12, 45, top+1.7), (30, 45, top+1.7), (30, 34, top+1.7)], .7, 9, feet=top+ROOF_LIFT)
    fitting(radome, 56, -8, roof-ROOF_LIFT, 90)
    fitting(hatch, 40, -12, roof-ROOF_LIFT)
    fitting(lid, 40, -24, roof-ROOF_LIFT)


# -- Power & Thermal Plant: an octagonal core, two modules, two tall radiators (3 hexes) ----------------

def power_plant():
    """The core in the back hex, its walls a storey and a third under a roof hipped to a flat top with fans and a
    radome; a module against each of its front corners; a radiator behind each module, beside the core's flanks,
    piped from them."""
    core = regular(0, 0, 34, 8, 22.5)
    lift = 1.3
    faces = {5: [('blank', 2), ('airlock', W), ('blank', 2)], 4: 'vent', 6: 'vent', 3: 'louvre', 7: 'louvre', 0: 'panel', 1: 'blank', 2: 'panel'}
    build_module(Module('core', core, faces=faces, roof=False, radius=3, lift=lift), seed=2)
    outline = [s_[0] for s_ in faceted(core, 3)]
    wall = LEVEL*lift
    tiers = [(inset(outline, CHAMFER), wall), (scaled(outline, .86), wall+3), (scaled(outline, .62), wall+8)]
    hipped('core', outline, tiers, axis=(0, 1))
    top = tiers[-1][0]
    frustum('core top rim', top, wall+8, scaled(top, .92), wall+8.6, TRIM, RIM)
    cap('roof plating core top', scaled(top, .92), wall+8.6)
    roof_axes['roof plating core top'] = (0, 1)
    edges = [i for i in range(len(outline)) if math.dist(outline[i], outline[i-len(outline)+1]) > 9]
    for n, i in enumerate(edges):
        inlay(patch(facet(tiers, i, 1), .22, .78, .16, .8), *((h.GRILLE, (.62, .64, .66)) if n % 2 else (SLATS, LOUVRE)))
    for x in (-7, 7):
        fitting(vent_fan(5), x, -3, wall+8.6-ROOF_LIFT)
    fitting(radome, -1.5, 10, wall+8.3)
    fitting(lid, 0, -13, wall+8.6-ROOF_LIFT)
    volume('core', core, 0, 2*LEVEL-.1, radius=3)
    for side in (-1, 1):
        ring = rect(-66, -24, -54, -24) if side < 0 else rect(24, 66, -54, -24)
        faces = {0: ['pair', 'pair'], 1 if side > 0 else 3: ['vent'], 2: ['blank', 'blank'], 3 if side > 0 else 1: 'panel'}
        build_module(Module('module %d' % side, ring, faces=faces, axis=(1, 0), seams=14), seed=5+side)
        volume('module %d' % side, ring, 0, LEVEL)
        fitting(hvac(14, 9, 4.4, 1), side*49, -38, LEVEL, 0 if side > 0 else 180)
        fitting(lid, side*34, -43, LEVEL)
        fitting(hatch, side*34, -33, LEVEL)
        x0, x1 = (-64, -32) if side < 0 else (32, 64)
        radiator(x0, x1, -18, -12, 46)
        volume('radiator %d' % side, rect(x0+1, x1-1, -17.1, -12.9), 0, 46, radius=0, behind=0)
        # Two heavy pipes from the core's flank, out, back and up into the radiator's back at two thirds of its height.
        for i, y in enumerate((4, -3)):
            pipe([(side*30, y, 8+i*4), (side*38+side*i*5, y, 8+i*4), (side*38+side*i*5, -8, 8+i*4), (side*38+side*i*5, -8, 30),
                  (side*38+side*i*5, -12.5, 30)], 1.6, 11)


# -- Hydroponics: two glass tunnels and a two-storey service block (4 hexes) ---------------------------

def glass_tunnel(cx, y0, y1, half, base, rng):
    """A hydroponic tunnel along y: a plated base on skids, a glass vault of steel ribs, racks of greens under grow
    lights; its front a glazed gable over the base, an airlock in it. Its back end stands inside the service block."""
    eave, ridge, top_half = base+12.0, base+18.0, half-6.0  # Mostly upright glass: from iso the crops show through it.
    prof = vault_profile(half, base, eave, ridge, top_half)
    ring = rect(cx-half, cx+half, y0, y1)
    build_module(Module('tunnel base %d' % cx, ring, faces={1: 'blank', 3: 'blank'}, hidden={0, 2}, lift=base/LEVEL, roof=False,
                        radius=0), seed=int(cx))
    cap('tunnel floor', inset(ring, .2), base, PAINT, (.28, .285, .28))
    # The base's front, plated round the airlock.
    door = 5.4
    for a, b in ((cx-half, cx-door), (cx+door, cx+half)):
        add('tunnel front', PLATING, (1, 1, 1), [(a, y0, k.FOOT), (b, y0, k.FOOT), (b, y0, base), (a, y0, base)], [(0, 1, 2, 3)])
        lay(lambda: service_panel((b-a)/2, 2.6, 5, 3.6), (a, y0), (1, 0))
    cuboid('tunnel sill', cx-half, cx+half, y0-.5, y0+.4, base-.7, base+.5, k.MATTE, FRAME, omit='b')
    add('foot recess', PAINT, DARK, [(cx-half, y0+.8, 0), (cx+half, y0+.8, 0), (cx+half, y0+.8, k.FOOT), (cx-half, y0+.8, k.FOOT)], [(0, 1, 2, 3)])
    lay(lambda: k.airlock(rng, 'plain', face=False), (cx-W/2, y0), (1, 0), 0)
    h.fixtures.append((cx, y0-4, 12))
    # Glass along the vault, between ribs; the upright sides from the base's top.
    for (ax, az), (bx, bz) in zip(prof, prof[1:]):
        add('tunnel glass', DUSTY_GLASS, GLASS, [(cx+ax, y0, az), (cx+ax, y1, az), (cx+bx, y1, bz), (cx+bx, y0, bz)], [(3, 2, 1, 0)])
    gable = [(cx+x, y0, z) for x, z in prof]
    add('tunnel gable', DUSTY_GLASS, GLASS, gable, [tuple(range(len(gable)))[::-1]])
    # Ribs of light steel band, the last clear of the block's front; dark gussets where they bend, bolted in orange.
    ribs = max(2, round((y1-y0)/19))
    end = y1-3.4
    for i in range(ribs+1):
        y = y0+1.0+(end-y0-1.0)*i/ribs
        hoop('tunnel rib', prof, y-1.0, y+1.0, .8, TRIM, RIBS, cx, inside=True)
        for sign in (-1, 1):
            cuboid('rib shoe', cx+sign*half-1.0, cx+sign*half+1.0, y-1.7, y+1.7, base-.4, base+1.8, PAINT, DARK, omit='b')
            for x, z in ((half, eave), (top_half, ridge)):
                a = math.atan2(ridge-eave, half-top_half)/2+(math.pi/2-math.atan2(ridge-eave, half-top_half) if z == eave else 0)
                nx, nz = math.sin(a if z == ridge else math.pi/2-a+.0), math.cos(a if z == ridge else math.pi/2-a)
                u.tube('rib gusset', [(cx+sign*(x+nx*.35), y-1.5, z+nz*.35), (cx+sign*(x+nx*.35), y+1.5, z+nz*.35)], 1.0, PAINT, DARK, sides=6)
                u.tube('rib bolt', [(cx+sign*(x+nx*.5), y-1.75, z+nz*.5), (cx+sign*(x+nx*.5), y+1.75, z+nz*.5)], .42, PAINT, ORANGE, sides=6)
    for x, z in prof[1:-1]:
        u.tube('tunnel purlin', [(cx+x, y0, z), (cx+x, end, z)], .45, TRIM, RIBS, sides=4)
    # The gable's grid of mullions over the airlock.
    for x in (-top_half, -top_half/2, 0, top_half/2, top_half):
        low = base+5.6 if abs(x) < 5 else base+.5
        cuboid('gable mullion', cx+x-.35, cx+x+.35, y0-.45, y0+.2, low, ridge, k.MATTE, FRAME, omit='kbt')
    cuboid('gable mullion', cx-half, cx+half, y0-.5, y0+.2, eave-.4, eave+.4, k.MATTE, FRAME, omit='')
    # Racks of greens and their lights, along the tunnel, walks of steel grating between them.
    for x in (-half/2+.9, half/2-.9):
        deck('tunnel walk', cx+x-3.4, cx+x+3.4, y0+2, y1-3, base+.12, h.GRILLE, (.40, .41, .42))
    for x in (-(half-3.5), 0.0, half-3.5):
        cuboid('grow rack', cx+x-2.2, cx+x+2.2, y0+3, y1-3, base, base+2.2, PAINT, (.42, .44, .46), omit='b')
        # A soil trough on the rack, two rows of leafy greens in it.
        cuboid('rack trough', cx+x-2.0, cx+x+2.0, y0+3.2, y1-3.2, base+2.2, base+2.8, PAINT, (.22, .19, .15), omit='b')
        for row in (-1.05, 1.05):
            yy = y0+4.4+rng.uniform(0, 1.2)
            while yy < y1-4.4:
                u.shrub(cx+x+row+rng.uniform(-.25, .25), yy, base+2.8, rng.uniform(2.4, 3.4), rng)
                yy += rng.uniform(2.2, 2.9)
        # Under the glass over its rack: the flat top, or the chamfer over an outer rack.
        glass_z = ridge if abs(x) <= top_half else eave+(half-abs(x)-.4)/(half-top_half)*(ridge-eave)
        cuboid('grow light', cx+x-.4, cx+x+.4, y0+3, y1-3, glass_z-1.8, glass_z-1.4, PAINT, (.90, .88, .80), light=GROW_LIGHT)
    h.fixtures.append((cx, (y0+y1)/2, ridge-2))
    u.flush_cards()


GLASS = (1, 1, 1)  # The dusty glass as its material draws it.
RIBS = (.58, .60, .62)  # A frame's light steel where it lies under the sky.


def hydroponics():
    """Two glass tunnels side by side from the front, a tall service block across their backs."""
    rng = random.Random(11)
    for cx in (6.0, 56.0):
        glass_tunnel(cx, -30, 104, 24, 8.0, rng)
        volume('tunnel %d' % cx, rect(cx-24, cx+24, -30, 102), 0, LEVEL-.1, radius=0, behind=0)  # One level: no floor through the glass.
    cuboid('tunnel spine', 29.4, 32.6, -30, 104, 0, 17.0, k.MATTE, FRAME, omit='bk')
    pipe([(31, -26, 16), (31, -26, 18.6), (31, 103, 18.6)], 1.0, 12, feet=17)
    block = rect(-19, 81, 102, 140)
    faces = {0: 'blank', 1: lambda storey: ['louvre', 'panel'] if storey == 0 else ['pair', 'blank'],
             2: lambda storey: ['vent', 'panel', 'louvre', 'blank'] if storey == 0 else ['four', 'blank', 'four', 'blank'],
             3: lambda storey: ['panel', 'vent'] if storey == 0 else ['blank', 'pair']}
    build_module(Module('service block', block, storeys=2, continuous=True, faces=faces, axis=(1, 0), radius=6, lift=.8, seams=20), seed=3)
    volume('service block', block, 0, 2*LEVEL*.8, radius=6)
    top = 2*LEVEL*.8
    for x in (-4, 20):
        fitting(hvac(18, 9, 5, 2), x, 128, top)
    for x in (39, 51):
        fitting(tank(4.6, 8), x, 128, top)
    fitting(radome, 66, 128, top)
    fitting(hatch, 72, 113, top)
    fitting(hatch, 20, 113, top)
    fitting(lid, 4, 113, top)
    pipe([(-8, 123, top+1.7), (-8, 116.5, top+1.7), (62, 116.5, top+1.7), (62, 116.5, top)], .8, 12, feet=top+ROOF_LIFT)
    for x in (39, 51):
        pipe([(x, 124, top+1.7), (x, 116.5, top+1.7)], .7, 9)


# -- Fabrication Workshop: a gabled hall and a long annex (4 hexes) -----------------------------------

def fabrication_workshop():
    """The hall: plated walls under a chamfered roof, dark steel portal bands round it, a sectional door under a crane
    beam in its front gable; the annex along its east side, one storey, louvred, its airlock at the front."""
    x0, x1, y0, y1 = -15.0, 39.0, -24.0, 116.0
    wall, ridge, ridge_half = 24.0, 39.0, 9.0
    cx, half = (x0+x1)/2, (x1-x0)/2
    hall = rect(x0, x1, y0, y1)
    faces = {1: 'blank', 2: ['blank', 'vent'], 3: ['panel', 'louvre', 'blank', 'panel', 'louvre', 'blank']}
    build_module(Module('hall', hall, faces=faces, roof=False, lift=wall/LEVEL, hidden={0}, radius=0), seed=4)
    eave = half-CHAMFER  # The walls' top bevels reach the roof here.
    prof = [(-eave, wall), (-ridge_half, ridge), (ridge_half, ridge), (eave, wall)]
    for (ax, az), (bx, bz) in zip(prof, prof[1:]):
        add('roof plating hall', PLATING, (1, 1, 1), [(cx+ax, y0, az), (cx+bx, y0, bz), (cx+bx, y1, bz), (cx+ax, y1, az)], [(0, 1, 2, 3)])
    roof_axes['roof plating hall'] = (0, 1)
    for y, back in ((y0, False), (y1, True)):
        gable = [(cx-eave, y, wall), (cx+eave, y, wall), (cx+ridge_half, y, ridge), (cx-ridge_half, y, ridge)]
        add('gable plating', PLATING, (1, 1, 1), gable[::-1] if back else gable, [(0, 1, 2, 3)])
        cuboid('gable band', cx-eave, cx+eave, y-(0 if back else .5), y+(.5 if back else 0), wall-.2, wall+1.0, k.MATTE, FRAME, omit='f' if back else 'k')
    # Portal bands round walls and roof, shoes under them; steel strips where the roof bends.
    ribs = 5
    section = [(-half, 0), (-half, wall-CHAMFER*wall/LEVEL)]+prof+[(half, wall-CHAMFER*wall/LEVEL), (half, 0)]
    for i in range(ribs+1):
        ends = i in (0, ribs)
        wide = 1.6 if ends else 1.2
        y = y0+wide-.8+(y1-y0-2*wide+1.6)*i/ribs
        hoop('portal rib', section, y-wide, y+wide, 1.2, *((TRIM, RIBS) if ends else (PAINT, (.26, .27, .28))), cx, inside=ends)
        lay(lambda: (cuboid('portal shoe', -2.6, 2.6, -2.6, 0, 0, .8, k.MATTE, JOINT, omit='bk'),
                     frustum('portal shoe', rect(-2.2, 2.2, -2.3, 0), .8, rect(-1.7, 1.7, -1.5, 0), 4.6, PAINT, DARK),
                     k.marker(0, 2.4, -2.0)), (x0, y), (0, -1))
        for sign in (-1, 1):
            for x, z in ((eave, wall), (ridge_half, ridge)):
                cuboid('portal plate', cx+sign*x-1.8, cx+sign*x+1.8, y-wide-.3, y+wide+.3, z-1.2, z+1.35, PAINT, DARK, omit='b')
    # The flat top: ventilators between the bands, framed grilles down both slopes.
    bay = (y1-y0)/ribs
    west, east = ([(cx+sign*eave, y1 if sign < 0 else y0, wall), (cx+sign*eave, y0 if sign < 0 else y1, wall),
                   (cx+sign*ridge_half, y0 if sign < 0 else y1, ridge), (cx+sign*ridge_half, y1 if sign < 0 else y0, ridge)] for sign in (-1, 1))
    for i in range(ribs):
        y = y0+bay*(i+.5)
        if i % 2 == 0:
            lay(lambda: ventilator(16, 9), (cx, y), (0, 1), ridge)
        else:
            for dy in (-6, 6):
                lay(lambda: hatch(None), (cx, y+dy), (0, 1), ridge)
        for slope in (west, east):
            if i % 2:
                for s in (.14, .54):
                    inlay(patch(slope, (i+s)/ribs, (i+s+.32)/ribs, .28, .68))
            else:
                inlay(patch(slope, (i+.2)/ribs, (i+.8)/ribs, .3, .62), SLATS, LOUVRE)
    # The front: plated round a sectional door between orange posts, louvres beside it, a framed grille in the gable.
    door_w, door_h = 24.0, 19.0
    d0, d1 = cx-door_w/2, cx+door_w/2
    for a, b, za, zb in ((x0, d0-1.6, 0, wall), (d1+1.6, x1, 0, wall), (d0-1.6, d1+1.6, door_h+2.2, wall)):
        za = max(za, k.FOOT)
        add('hall front', PLATING, (1, 1, 1), [(a, y0, za), (b, y0, za), (b, y0, zb), (a, y0, zb)], [(0, 1, 2, 3)])
    add('foot recess', PAINT, DARK, [(x0, y0+.8, 0), (x1, y0+.8, 0), (x1, y0+.8, k.FOOT), (x0, y0+.8, k.FOOT)], [(0, 1, 2, 3)])
    for a, b in ((d0-1.8, d0), (d1, d1+1.8)):
        cuboid('door jamb', a, b, y0-1.6, y0, 0, door_h, PAINT, ORANGE, omit='kb')
        cuboid('door jamb shoe', a-.6, b+.6, y0-2.2, y0, 0, 1.6, PAINT, DARK, omit='kb')
    cuboid('door beam', d0-1.8, d1+1.8, y0-1.8, y0, door_h, door_h+2.2, PAINT, ORANGE, omit='k')
    add('door leaf', SECTIONAL, (.62, .66, .70), [(d0, y0-.2, 0), (d1, y0-.2, 0), (d1, y0-.2, door_h), (d0, y0-.2, door_h)], [(0, 1, 2, 3)])
    for i in range(4):
        x = d0+door_w*(i+.5)/4
        lay(lambda: (flat('door window frame', x-2.4, x+2.4, 10.6, 13.6, PAINT, DARK, -.28),
                     k.glass('door window', x-2, x+2, 11, 13.2, -.34, i in (1, 2))), (0, y0), (1, 0))
    lay(lambda: k.chevrons(0, 0, 2.2, 4), (cx-3.5, y0-.32), (1, 0), 3)
    # The crane beam over the door, on brackets, its hoist run to one side.
    for x in (cx-17, cx+17):
        cuboid('crane bracket', x-.8, x+.8, y0-3.6, y0, wall+1.0, wall+5.6, PAINT, JOINT, omit='kb')
    cuboid('crane beam', cx-20, cx+20, y0-3.4, y0-1.6, wall+2.6, wall+4.2, PAINT, CRANE, omit='')
    cuboid('crane hoist', cx+5, cx+10, y0-3.9, y0-1.1, wall+.4, wall+2.6, PAINT, JOINT, omit='')
    for x in (cx+7, cx+8):
        cuboid('crane chain', x-.12, x+.12, y0-2.6, y0-2.4, wall-3, wall+.4, k.STEEL, MAST, omit='tb')
    cuboid('crane hook', cx+6.6, cx+8.4, y0-3.0, y0-2.0, wall-4.2, wall-3, PAINT, ORANGE)
    for x in (cx-19.6, cx+19):
        cuboid('crane stop', x, x+.6, y0-3.7, y0-1.3, wall+2.3, wall+4.6, PAINT, DARK)
    for x in (d0-6.8, d1+6.8):
        lay(lambda: (cuboid('louvre frame', -3.4, 3.4, -.3, 0, 3.6, 11.8, PAINT, DARK, omit='k'), flat('louvre', -3, 3, 4, 11.4, SLATS, LOUVRE, -.32),
             flat('wall lamp', -1.6, 1.6, 15.2, 15.8, PAINT, (.50, .42, .26), -.36, light=c.AMBER_LIGHT),
             cuboid('wall lamp box', -2, 2, -.34, 0, 14.8, 16.2, PAINT, DARK, omit='k')), (x, y0), (1, 0), 0)
    inlay([(cx-9, y0, wall+6.6), (cx+9, y0, wall+6.6), (cx+7, y0, wall+12.4), (cx-7, y0, wall+12.4)])
    for x in (d0+3, d1-3):
        add('door light', PAINT, (.9, .8, .5), [(x-2.5, y0-1.9, door_h+.7), (x+2.5, y0-1.9, door_h+.7), (x+2.5, y0-1.9, door_h+1.5),
                                                (x-2.5, y0-1.9, door_h+1.5)], [(0, 1, 2, 3)], light=c.AMBER_LIGHT)
    h.fixtures.append((cx, y0-6, door_h))
    # Two levels: the volume stops under the third's floor, or the runtime's floor there would stand through the roof.
    volume('hall', hall, 0, 2*LEVEL-.1, radius=0)
    # The annex.
    annex = rect(x1-2, 67, y0, y1)
    build_module(Module('annex', annex, faces={0: [('blank', 6), ('airlock', W), ('blank', 6)],
                                               1: ['louvre', 'pair', 'louvre', 'panel', 'louvre', 'pair'], 2: 'panel'},
                        hidden={3}, axis=(0, 1), seams=23), seed=6)
    volume('annex', rect(x1, 67, y0, y1), 0, LEVEL)
    top = LEVEL
    for y in (6, 74):
        fitting(hvac(18, 9, 5, 2), 53, y, top, 90)
    fitting(radome, 53, 36, top, 90)
    fitting(tank(4.4, 7.5), 53, 98, top)
    fitting(hatch, 50, 54, top)
    fitting(lid, 52, -13, top)
    fitting(hatch, 50, 24, top)
    pipe([(61.5, 106, top), (61.5, 106, top+1.7), (61.5, -16, top+1.7), (61.5, -16, top)], .7, 14, feet=top+ROOF_LIFT)
    for y in (98, 6):
        pipe([(61.5, y, top+1.7), (55, y, top+1.7)], .7, 9)


CRANE = (.62, .47, .14)  # The crane's worn yellow.


def ventilator(length, width):
    """A ridge ventilator along x: a low casing with louvred flanks under a plated lid."""
    x, y = length/2, width/2
    cuboid('ventilator', -x, x, -y, y, 0, 1.7, TRIM, JOINT, omit='b')
    for sign in (-1, 1):
        side = [(-x+.6, sign*(y+.04), .3), (x-.6, sign*(y+.04), .3), (x-.6, sign*(y+.04), 1.4), (-x+.6, sign*(y+.04), 1.4)]
        add('ventilator louvre', SLATS, LOUVRE, side, [facing(side, (0, sign, 0))])
    for i in range(3):
        a = -x+.8+i*(length-1.6)/3
        cuboid('ventilator lid', a+.15, a+(length-1.6)/3-.15, -y+.8, y-.8, 1.7, 1.95, TRIM, CASE, omit='b')


# -- Cargo Terminal: a loading block, its roof a landing deck, a control tower at its back corner (4 hexes) --

def cargo_terminal():
    """The block one storey, three roll-up doors in front, battered steel piers at its corners; its roof a standable
    deck of jointed plates with a pad ring and corner marks, lights along its rim, a rail along the back; the tower at
    the back right: a storey on the deck and a glazed control room."""
    x0, x1, y0, y1 = -26.0, 88.0, -6.0, 112.0
    block = rect(x0, x1, y0, y1)
    faces = {0: [('blank', 8), ('rollup', 30), ('rollup', 30), ('rollup', 30), ('blank', 8)], 1: ['blank', 'vent', 'panel', 'louvre', 'blank'],
             2: ['blank', 'louvre', 'blank', 'louvre', 'panel'], 3: ['blank', 'vent', 'panel', 'boxes', 'blank']}
    top = LEVEL+ROOF_LIFT
    build_module(Module('block', block, faces=faces, radius=6, roof=False), seed=8)
    # The deck: its heavy fascia standing out round the block, bevelled, jointed under plates.
    outline = [s_[0] for s_ in faceted(block, 6)]
    fascia = inset(outline, -2.5)
    edge = inset(fascia, 1.0)
    wall_ring('deck fascia', fascia, LEVEL-3.5, top-1.0, k.MATTE, FRAME)
    frustum('deck fascia', fascia, top-1.0, edge, top, k.MATTE, k.BEVEL)
    add('deck fascia soffit', PAINT, DARK, [(x, y, LEVEL-3.5) for x, y in fascia][::-1], [tuple(range(len(fascia)))])
    inner = inset(edge, 2.6)
    frustum('deck edge', edge, top, inner, top, TRIM, CASE)
    cap('deck', inner, top, PAD, DECK_TONE)
    for i in range(len(fascia)):
        p, q = fascia[i], fascia[(i+1) % len(fascia)]
        length = math.dist(p, q)
        if length < 20:
            continue
        n = max(1, int(length//24))
        for j in range(n):
            t = length*(j+.5)/n
            lay(lambda: flat('deck light', t-2.2, t+2.2, -2.4, -1.7, PAINT, (.50, .42, .26), -.06, light=c.AMBER_LIGHT), p, unit(p, q), top)
        for j in range(n+1):
            t = min(max(length*j/n, 1.4), length-1.4)
            lay(lambda: (cuboid('fascia joint', t-1.1, t+1.1, -.3, 0, -3.9, -1.0, k.MATTE, JOINT, omit='k'),
                         frustum('fascia joint', rect(t-1.1, t+1.1, -.3, 0), -1.0, rect(t-1.1, t+1.1, .8, 1.0), .12, k.MATTE, JOINT)), p, unit(p, q), top)
    cx, cy = (x0+x1)/2-8, (y0+y1)/2-6
    # The plates' joints, and rings to lash cargo to.
    for i in range(1, 6):
        x, y = inner[0][0]-6+(x1-x0)*i/6, y0+(y1-y0)*i/6
        deck('deck joint', x-.22, x+.22, y0+2.5, y1-2.5, top+.02, PAINT, (.13, .135, .14))
        deck('deck joint', x0+2.5, x1-2.5, y-.22, y+.22, top+.025, PAINT, (.13, .135, .14))
    for x in (x0+13, cx, x1-13):
        for y in (y0+7, y1-26):
            h.round_prism('deck lashing', x, y, top, top+.3, .9, PAINT, ORANGE, 10)
    deck_markings(cx, cy, top+.04, 26)
    for sx, sy, x, y in ((1, 1, x0+8, y0+8), (-1, 1, x1-8, y0+8), (1, -1, x0+8, y1-10)):
        bracket(x, y, top+.04, sx, sy, 10, 1.8)
    # The lift down into the block: its leaves in a steel frame, orange at its corners.
    lx, ly = 70.0, 40.0
    for a, b, c0, d in ((-11.4, 11.4, -16.4, -15.4), (-11.4, 11.4, 15.4, 16.4), (-11.4, -10.4, -15.4, 15.4), (10.4, 11.4, -15.4, 15.4)):
        cuboid('lift frame', lx+a, lx+b, ly+c0, ly+d, top, top+.25, TRIM, JOINT, omit='b')
    for sx in (-1, 1):
        for sy in (-1, 1):
            bracket(lx+sx*9.6, ly+sy*14.6, top+.08, -sx, -sy, 5, 1.0)
    for y in (-7.7, 0, 7.7):
        deck('lift joint', lx-10.4, lx+10.4, ly+y-.2, ly+y+.2, top+.07, PAINT, (.07, .075, .08))
    deck('lift', lx-10.4, lx+10.4, ly-15.4, ly+15.4, top+.05, PAINT, (.19, .195, .20))
    # A rail along the back, up to the tower, and a crew hatch behind it.
    rail_y = y1-CHAMFER-1.4
    for x in range(int(x0+8), int(x1-36), 9):
        cuboid('rail post', x-.3, x+.3, rail_y-.3, rail_y+.3, top, top+3.6, k.MATTE, JOINT, omit='bt', detail=True)
        cuboid('rail shoe', x-.8, x+.8, rail_y-.8, rail_y+.8, top, top+.25, PAINT, DARK, omit='b', detail=True)
    for z in (3.4, 1.9):
        cuboid('rail', x0+8, x1-37, rail_y-.2, rail_y+.2, top+z, top+z+.35, PAINT, ORANGE, omit='', detail=z < 3)
    fitting(lid, x0+14, y1-13, LEVEL, 180)
    # Battered piers at the corners.
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        # Battered: wide on the ground, out past the corner, narrowing to meet the fascia.
        span = lambda out, reach: rect(*sorted((x-sx*out, x+sx*reach)), *sorted((y-sy*out, y+sy*reach)))
        cuboid('pier base', *sorted((x-sx*5, x+sx*12.6)), *sorted((y-sy*5, y+sy*12.6)), 0, .8, k.MATTE, JOINT, omit='b')
        frustum('pier', span(4.4, 12), .8, span(4.4, 12), 3.4, PAINT, (.30, .31, .32))
        frustum('pier', span(4.4, 12), 3.4, span(2.5, 12), LEVEL-4.4, PAINT, (.30, .31, .32))
        wall_ring('pier cap', span(3.0, 12.4), LEVEL-4.4, LEVEL-3.5, k.MATTE, FRAME)
        for face, along, px, py in ((0, (sx, 0), x, y-sy*4.45), (1, (0, sy), x-sx*4.45, y)):
            for t in (0, 8.5):
                a, b = (px+along[0]*(t-1.2), py+along[1]*(t-1.2)), (px+along[0]*(t+1.2), py+along[1]*(t+1.2))
                n = (0, -sy) if face == 0 else (-sx, 0)
                v = [(a[0]+n[0]*o, a[1]+n[1]*o, z) for o, z in ((.5, .8), (.5, 3.2), (0, 4.6))]+[(b[0]+n[0]*o, b[1]+n[1]*o, z) for o, z in ((.5, .8), (.5, 3.2), (0, 4.6))]
                for quad in ((0, 3, 4, 1), (1, 4, 5, 2)):
                    ring = [v[q] for q in quad]
                    add('pier gusset', PAINT, DARK, ring, [facing(ring, (*n, .3))])
        h.round_prism('pier light', x-sx*3.2, y-sy*3.2, 3.4, 4.2, .7, PAINT, (.50, .42, .26), 8, light=c.AMBER_LIGHT)
    # Pipes along the west and east walls, under the fascia.
    for x, out in ((x0, -1), (x1, 1)):
        pipe([(x, 14, 4.4), (x+out*1.1, 14, 4.4), (x+out*1.1, 92, 4.4), (x, 92, 4.4)], .7, 11)
    volume('block', block, 0, LEVEL, radius=6)
    # The tower: a storey on the deck and the control room over it.
    tower = rect(54, 84, 78, 108)
    build_module(Module('tower', tower, z0=LEVEL, faces={0: ['pair'], 3: ['pair'], 1: ['vent'], 2: ['panel']}, roof=False, radius=4), seed=12)
    roof = control_room('control room', rect(52, 86, 76, 110), 2*LEVEL, 2.5, 6.0, 2.5, 1.2)
    h.fixtures.append((69, 70, 2*LEVEL+6))
    fitting(radome, 74, 99, roof-ROOF_LIFT)
    fitting(hatch, 61, 100, roof-ROOF_LIFT)
    fitting(hvac(11, 7, 3.6), 68, 87, roof-ROOF_LIFT)
    volume('tower', rect(54, 84, 78, 108), LEVEL, roof, radius=4)


DECK_TONE = (.29, .30, .315)

BUILDINGS = {'trade-exchange': trade_exchange, 'command-comms': command_comms, 'power-plant': power_plant,
             'hydroponics': hydroponics, 'fabrication-workshop': fabrication_workshop, 'cargo-terminal': cargo_terminal,
             'medical-center': medical_center}


def build_scene(name):
    full = 'frontier-'+name
    h.weathered_material.__defaults__[0].clear()
    shared.fresh(full)
    shared.role = ''
    h.bins.clear()
    h.fixtures.clear()
    roof_axes.clear()
    h.SHIFT_Y = 0
    k.NUMBERED, k.feet = False, shoes
    BUILDINGS[name]()
    h.flush()
    for obj in shared.volumes:
        obj.hide_set(True)
    bpy.context.view_layer.update()
    for obj in shared.objects:
        if obj['board_material'] == PLATING and not obj.data.uv_layers:
            plating_uvs(obj)
        shared.project_uvs(obj)
    bpy.context.scene['asset_id'] = 'buildings/authored/'+full
    bpy.context.scene['hex_width'], bpy.context.scene['hex_height'], bpy.context.scene['level_height'] = 83.125, 72, LEVEL
    return full


def build(name):
    full = build_scene(name)
    near = shared.export_model(shared.objects, full+'-lod0', level=0, exact=True)
    helpers = shared.export_model(shared.volumes, full, helper=True)
    stats = {'vertices': sum(len(m['vertices'])//12 for m in near['meshes']),
             'triangles': sum(len(p['indices'])//3 for m in near['meshes'] for p in m['parts'])}
    assert stats['vertices'] < 65535, stats
    lights = [{'position': [x, z, -y], 'color': [1, .64, .29], 'power': .65, 'size': 13} for x, y, z in h.fixtures]
    write_glb(shared.DEST/(full+'.glb'), levels={0: near}, groups={'building_volumes': helpers}, extras={'mmNightLights': lights})
    print('RESULT', full, stats, 'lights', len(lights))
    return stats


if __name__ == '__main__' and '--' in sys.argv:
    args = sys.argv[sys.argv.index('--')+1:]
    build(args[0])
    if len(args) > 1:
        u.sheet(args[0], args[1], see_through=(DUSTY_GLASS,))
