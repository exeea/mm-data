"""The looks' accessories: small props in each look's own finishes, to dress a district between its buildings. Pure
decoration: a placed prop is no building and blocks nothing; its lamps glow but light no ground.

Run: blender -b --factory-startup --python look_accessories.py -- [look[/name] ...]   (none: all)
Writes data/models/board/scenery/<look>/<name>.glb, front to -y, standing on the ground about its origin. A hex is 83
across and a level 18 tall: 3 units to the metre. A prop is built once for each level the game draws it at (LOD): the
parts of Craft leave out by themselves what is under a pixel at the zoom where that level takes over (PIXEL).
Each look's props are listed in the editor under its buildings (blueprint.json, section buildings/<look>-accessories);
a new prop takes its id from tools/move_model.py --stamp.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import authored_examples as shared
import civic_blocks as c
import civic_habitat as h
import frontier_buildings as f
import heritage_buildings as hb
import heritage_kit as hk
import imperial_buildings as ib
import imperial_kit as ik
import kit_blocks as kb
import theme_kits as k
import utopia_buildings as u
from civic_habitat import CAST, PAINT, PALE_GLASS, PANELS, SLATS, STEEL, add, cuboid
from glb_geometry import write_glb
from kit_blocks import facing

SCENERY = k.DATA/'models/board/scenery'
WATER = 'scenery/pool-water'
CONCRETE, CONCRETE_DARK = (.86, .86, .83), (.56, .56, .54)
AMBER = (.95, .80, .50)
LIMIT = 5200  # A crafted prop's near level: a pavilion's; most take under 2,000.


# -- Craft: what the four districts' props are made of ----------------------------------------------

LOD, PIXEL = 0, 0.0  # The level being built, and a pixel's size at the zoom where the game takes it (0 near): what each part sheds.
SWITCHES = 80, 24, 8  # The longest side in pixels under which the game draws levels 1, 2 and 3 (TreeLod.SMALL_PROPS).
SMALL = 83.125/4  # A prop of a smaller diagonal has the fourth level (TreeLod.SMALL_OBJECT).
GRANITE, ROCK, MOSS, GRAVEL = 'scenery/rubble-fines', 'scenery/deposit-rock', 'terrain/surfaces/tundra-mat', 'terrain/surfaces/concrete-ground'
PLANK, LEAF, MULCH = 'scenery/rubble-timber', 'vegetation/hedge-foliage', 'terrain/surfaces/concrete-mulch'
LANES = 0, .158, .307, .457, .603, .738, .874, 1  # Where the plank texture's boards meet, across it.
# How many units one repeat of a finish covers on a prop, and its shift: the cast concrete's joint keeps off the middle.
FINISH = {CAST: (18, .5), PANELS: (12, .25), GRANITE: (7, 0), ROCK: (9, 0), MOSS: (10, 0), GRAVEL: (18, 0), MULCH: (9, 0), LEAF: (4, 0),
          WATER: (9, 0), hk.STONE: (12, 0), u.STONE: (30, .3), PAINT: (12, 0), STEEL: (12, 0), u.TURF: (16, 0)}
TIMBER, OAK = (.80, .70, .60), (1, .90, .78)  # Boards: weathered, oiled.


def shows(size):
    """Whether something this wide still shows at this level: well over half a pixel, on the last one a whole one."""
    return size >= (.7 if LOD < 3 else 1)*PIXEL


def stout(radius, keep):
    """A thin part's radius where it has to stay: at least `keep` of a pixel (.3 for one of many, .5 for one alone)."""
    return max(radius, (.3 if keep is True else keep)*(1 if LOD < 3 else .6)*PIXEL)


def sides(radius, count):
    """A round part's sides at this level: at most `count`, as few as keep its outline within half a pixel."""
    if not LOD:
        return count
    return min(count, max(4 if LOD < 3 else 3, math.ceil(math.pi/math.acos(max(0.0, 1-.5*PIXEL/max(radius, 1e-6))))))


def thin(points):
    """A line without the bends that stand out of it by less than half a pixel."""
    if not LOD or len(points) < 3:
        return list(points)
    a, b = (np.array(points[i], float) for i in (0, -1))
    line = b-a
    far, at = 0.0, 0
    for i, p in enumerate(points[1:-1], 1):
        t = min(1.0, max(0.0, np.dot(np.array(p, float)-a, line)/max(np.dot(line, line), 1e-9)))
        off = np.linalg.norm(np.array(p, float)-a-line*t)
        far, at = max((far, at), (off, i))
    return [points[0], points[-1]] if far < .45*PIXEL else thin(points[:at+1])[:-1]+thin(points[at:])


def slab(name, ring, z0, z1, key, colour, edge=.12, foot=.80, top=True, **flags):
    """An upright block over an outline, its top edge broken by `edge`, a little darker at its foot."""
    xs, ys = zip(*ring)
    if not shows(sorted((max(xs)-min(xs), max(ys)-min(ys), z1-z0))[1]):
        return
    edge = edge if edge and shows(edge/2) else 0
    n = len(ring)
    verts = [(x, y, z0) for x, y in ring]+[(x, y, z1-edge) for x, y in ring]
    faces = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    if edge:
        verts += [(x, y, z1) for x, y in f.inset(ring, edge)]
        faces += [(n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i) for i in range(n)]
    if top:
        faces.append(tuple(range(len(verts)-n, len(verts))))
    add(name, key, colour, verts, faces, weights=[foot]*n+[1]*(len(verts)-n), **flags)


def block(name, x0, x1, y0, y1, z0, z1, key, colour, edge=.12, corner=0, **flags):
    """A box with its top edges broken, its upright ones cut by `corner`."""
    ring = f.rect(x0, x1, y0, y1)
    if corner and shows(corner):
        ring = [(x+a*corner, y+b*corner) for (x, y), ways in zip(ring, (((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((0, -1), (-1, 0)),
                                                                        ((1, 0), (0, -1)))) for a, b in ways]
    slab(name, ring, z0, z1, key, colour, edge, **flags)


def part(name, x0, x1, y0, y1, z0, z1, key, colour, **flags):
    """A small box, on the levels where it shows."""
    if shows(sorted((x1-x0, y1-y0, z1-z0))[1]):
        cuboid(name, x0, x1, y0, y1, z0, z1, key, colour, **flags)


def glow(name, x0, x1, y0, y1, z0, z1, colour=AMBER, light='night', **flags):
    """A lamp's lit body, on the levels where it shows: at night a thinner line does."""
    if shows(1.4*sorted((x1-x0, y1-y0, z1-z0))[1]):
        cuboid(name, x0, x1, y0, y1, z0, z1, PAINT, colour, light=light, **flags)


def lathe(name, profile, count, key, colour, x=0.0, y=0.0, start=0.0, top=True, keep=False, lean=0.0, **flags):
    """A part turned about an upright axis: (radius, height) points from its foot up, closed at a radius of 0 or by a flat
    top; darker in its necks. `keep` holds a thin one at every level (`stout`); `lean` moves it along x with its height."""
    widest = max(r for r, _ in profile)
    if not (keep or shows(2*widest)):
        return
    weights = {z: .72+.28*r/max(q for q, h in profile if abs(h-z) < widest*.6) for r, z in profile if r > 0}
    profile, n = thin(profile), sides(widest, count)
    if keep:
        profile = [(stout(r, keep) if r > 0 else 0, z) for r, z in profile]
    verts, tones, faces, last = [], [], [], None
    for r, z in profile:
        ring = [len(verts)+i for i in range(n if r > 0 else 1)]
        verts += [(*p, z) for p in f.regular(x+lean*z, y, r, n, start)] if r > 0 else [(x+lean*z, y, z)]
        tones += [weights.get(z, 1)]*len(ring)
        if last and len(last) > 1:
            faces += [(last[i], last[(i+1) % n], ring[(i+1) % n], ring[i]) if len(ring) > 1 else (last[i], last[(i+1) % n], ring[0]) for i in range(n)]
        last = ring
    if len(last) > 1 and top:
        faces.append(tuple(last))
    add(name, key, colour, verts, faces, weights=tones, **flags)


def moulded(name, ring, profile, key, colour, whole=False, **flags):
    """A moulding round an outline: (how far out of it, height) points from its foot up, all of them with `whole`."""
    rows = profile if whole else thin(profile)
    for (a, z0), (b, z1) in zip(rows, rows[1:]):
        f.frustum(name, f.inset(ring, -a), z0, f.inset(ring, -b), z1, key, colour, **flags)


def rod(name, path, radius, key, colour, count=6, closed=False, keep=False):
    """A round bar along a path; one too thin to show goes, unless `keep` holds it."""
    if keep or shows(2*radius):
        path = thin(path) if not closed else path
        obj = u.tube(name, path, stout(radius, keep) if keep else radius, key, colour,
                     sides=3 if LOD and radius < .75*PIXEL else sides(radius, count), closed=closed, smooth=62)
        obj['own'] = True


def arched(name, line, section, key, colour, **flags):
    """A beam along x that rises and falls: its (y, height) outline carried along a line of (x, z) points."""
    line, n = thin(line), len(section)
    if sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(section, section[1:]+section[:1])) < 0:
        section = section[::-1]
    verts = [(x, y, z+rise) for x, z in line for y, rise in section]
    faces = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(line)-1) for i in range(n)]
    add(name, key, colour, verts, faces+[tuple(range(n))[::-1], tuple(range(len(verts)-n, len(verts)))], **flags)


def arced(name, section, a0, a1, count, key, colour, cy=0.0, light=None):
    """A (radius, height) outline carried round (0, cy) from angle a0 to a1, `count` pieces to the full turn, ends closed."""
    if sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(section, section[1:]+section[:1])) < 0:
        section = section[::-1]
    steps, n = max(4 if LOD < 3 else 2, round(sides(max(r for r, _ in section), count)*(a1-a0)/360)), len(section)
    turns = [math.radians(a0+(a1-a0)*i/steps) for i in range(steps+1)]
    verts = [(r*math.cos(a), cy+r*math.sin(a), z) for a in turns for r, z in section]
    faces = [(q*n+i, (q+1)*n+i, (q+1)*n+(i+1) % n, q*n+(i+1) % n) for q in range(steps) for i in range(n)]
    faces += [tuple(range(n)), tuple(range(len(verts)-n, len(verts)))[::-1]]
    if key != PLANK:
        low, tall = min(z for _, z in section), max(z for _, z in section)
        add(name, key, colour, verts, faces, weights=[.84+.16*(z-low)/max(tall-low, .1) for _, _, z in verts], light=light)
        return
    uvs = [(.02+.1*i/(n-1), r*(a-turns[0])/3.6) for a in turns for i, (r, _) in enumerate(section)]
    u.add_mesh(name, key, colour, verts, faces, smooth=40, uvs=uvs)['own'] = True


def profile_y(name, outline, y0, y1, key, colour, **flags):
    """An (x, z) outline extruded along y."""
    if sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(outline, outline[1:]+outline[:1])) < 0:
        outline = outline[::-1]
    n = len(outline)
    add(name, key, colour, [(x, y, z) for y in (y0, y1) for x, z in outline],
        [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[((i+1) % n, i, n+i, n+(i+1) % n) for i in range(n)], **flags)


def boards(name, start, along, across, count, pitch, wide, thick, rng, colour=TIMBER, out=(0, -.2, 1), back=False):
    """Boards side by side: the first one's face from its corner `start`, `along` it (a vector as long as it is), the others
    each a `pitch` on, `across`; `thick` behind their faces, grain along them, each a board of its own in the texture.
    One sheet where the gaps no longer show."""
    along, across, start = (np.array(v, float) for v in (along, across, start))
    if LOD and pitch-wide < .75*PIXEL or not shows(wide):
        wide, count, lanes = pitch*count-(pitch-wide), 1, True
    else:
        lanes = False
    normal = np.cross(along, across)
    normal *= math.copysign(1, normal @ np.array(out, float))/np.linalg.norm(normal)
    verts, faces, uvs = [], [], []
    for i in range(count):
        a = start+across*pitch*i
        lane, rise = rng.randrange(7), rng.random()
        u0, u1 = (0, wide/3.6) if lanes else (LANES[lane]+.012, LANES[lane+1]-.012)
        long, w, d = along, across*wide, -normal*thick
        run, side = rise+np.linalg.norm(along)/3.6, thick/3.6
        quads = [((a, a+long, a+long+w, a+w), ((u0, rise), (u0, run), (u1, run), (u1, rise)), normal),
                 ((a, a+long, a+long+d, a+d), ((u0, rise), (u0, run), (u0+side, run), (u0+side, rise)), -across),
                 ((a+w, a+w+long, a+w+long+d, a+w+d), ((u1-side, rise), (u1-side, run), (u1, run), (u1, rise)), across),
                 ((a, a+w, a+w+d, a+d), ((u0, rise), (u1, rise), (u1, rise+side), (u0, rise+side)), -along),
                 ((a+long, a+long+w, a+long+w+d, a+long+d), ((u0, rise), (u1, rise), (u1, rise+side), (u0, rise+side)), along)]
        if back:
            quads.append(((a+d, a+long+d, a+long+w+d, a+w+d), ((u0, rise), (u0, run), (u1, run), (u1, rise)), -normal))
        for quad, coords, face in quads if not LOD else quads[:1]+quads[5:]:
            order = k.facing([tuple(p) for p in quad], face)
            faces.append(tuple(len(verts)+j for j in order))
            verts += [tuple(p) for p in quad]
            uvs += coords
    u.add_mesh(name, PLANK, colour, verts, faces, smooth=None, uvs=uvs)['own'] = True


def boulder(x, y, z, half, tall, rng, deep=None, key=ROCK, colour=(.86, .84, .80), count=9):
    """A weathered rock half sunk in the ground, no two alike."""
    if not shows(half):
        return
    n = max(5, count-2*LOD) if LOD < 3 else 4
    deep, spin, lean = deep or half*rng.uniform(.7, .95), rng.uniform(0, 360), (rng.uniform(-.18, .18)*half, rng.uniform(-.18, .18)*half)
    bumps = [rng.uniform(.84, 1.14) for _ in range(12)]
    rows = ([(1, -.12), (1.03, .28), (.82, .68), (.42, .96)], [(1.02, -.1), (.92, .5), (.45, .95)], [(1.02, -.1), (.6, .9)])[min(LOD, 2)]
    verts, tones = [], []
    for row, (r, h) in enumerate(rows):
        for i in range(n):
            a = math.radians(spin)+math.tau*i/n
            k0 = r*bumps[(i*12//n+row*5) % 12]
            verts.append((x+half*k0*math.cos(a)+lean[0]*h, y+deep*k0*math.sin(a)+lean[1]*h, z+tall*h*(bumps[(i*12//n+row*7+3) % 12]*.3+.7 if row else 1)))
            tones.append((.62, .9, 1, 1)[row] if not LOD else (.7, 1, 1)[row])
    verts.append((x+lean[0], y+lean[1], z+tall))
    faces = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(rows)-1) for i in range(n)]
    top = (len(rows)-1)*n
    add('rock', key, colour, verts, faces+[(top+i, top+(i+1) % n, top+n) for i in range(n)], weights=tones+[1])


def shrub(x, y, z, half, tall, rng, tint=(.80, .92, .62), leaves=16, deep=None):
    """A shrub: a rounded body of leaves `half` wide, `tall` with its sprigs, which stand out of it on the near levels."""
    if not shows(half):
        return
    n, spin, deep, body = (10, 7, 5, 4)[LOD], rng.uniform(0, math.tau), deep or half, tall*(.86 if LOD < 2 else .97)
    rows = ([(.72, 0, .5), (.96, .34, .72), (.84, .7, .92), (.46, .94, 1)], [(.8, 0, .55), (.94, .42, .8), (.6, .9, 1)],
            [(.9, 0, .6), (.88, .66, .95)])[min(LOD, 2)]
    verts, tones = [], []
    bumps = [rng.uniform(.88, 1.06) for _ in range(20)]
    for r, h, tone in rows:
        for i in range(n):
            a, b = spin+math.tau*i/n, bumps[(i*7+int(h*10)) % 20]
            verts.append((x+half*r*b*math.cos(a), y+deep*r*b*math.sin(a), z+body*h*(bumps[(i*3+int(h*20)) % 20] if h > .3 else 1)))
            tones.append(tone)
    verts.append((x, y, z+body))
    faces = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(rows)-1) for i in range(n)]
    top = (len(rows)-1)*n
    add('planting body', LEAF, tint, verts, faces+[(top+i, top+(i+1) % n, top+n) for i in range(n)], weights=tones+[1])
    size = min(half, tall)*.42
    turns = [(math.tau*(i*.618034)+spin, 1-(i+.5)/leaves*.86) for i in range(leaves)]
    for a, up in (turns, turns[::3], (), ())[LOD]:
        out, s = math.sqrt(1-up*up)*.8, size*rng.uniform(.85, 1.15)*(1, 1.4)[LOD]
        u.tilted(u.SPIKE, tuple(min(1, v*1.12) for v in tint), x+half*out*math.cos(a), y+deep*out*math.sin(a), z+body*up*.9, s*.75, s*1.3, a,
                 math.radians(12+62*(1-up)))


def blooms(x, y, z, half, rng, colour, count, size=.55):
    """Flower heads over a clump of foliage: upturned cards, on the near levels."""
    for i in range((count, count//2, 0, 0)[LOD]):
        a, d = rng.uniform(0, math.tau), half*math.sqrt(rng.random())
        s = size*rng.uniform(.8, 1.2)*(1, 1.35)[min(LOD, 1)]
        u.tilted(u.FLOWER, colour, x+d*math.cos(a)-.5*s*math.cos(a), y+d*math.sin(a)-.5*s*math.sin(a), z+rng.uniform(-.1, .15), s, s, a,
                 math.radians(rng.uniform(62, 80)))


def lilies(x, y, z, spread, count, rng):
    """Lily pads afloat round a point, each with its notch, a flower among them."""
    for i in range((count, count//2, 0, 0)[LOD]):
        a, d, r, spin = math.tau*i*.382, spread*math.sqrt((i+.3)/count), rng.uniform(.42, .8), rng.uniform(0, 360)
        px, py = x+d*math.cos(a), y+d*math.sin(a)*.8
        rim = [(px+r*math.cos(math.radians(spin+t)), py+r*math.sin(math.radians(spin+t))) for t in range(20, 341, 40 if not LOD else 80)]
        f.cap('lily pad', [(px, py)]+rim, z+.03+.01*(i % 3), PAINT, rng.choice(((.24, .34, .16), (.30, .38, .18), (.20, .30, .15))))
        if i % 4 == 0:
            blooms(px, py, z+.12, .2, rng, (.90, .80, .80), 2, .6)


def water(name, ring, z, tint=None):
    """Still water: dark and clear over a stone floor (the swimming pools' own colour is a bright blue)."""
    f.cap(name+' water', ring, z, WATER, tint or CLEAR)


CLEAR, GARDEN = (1, .37, .32), (.70, .27, .18)  # A basin's water, a planted pond's.


def crafted(obj):
    """Joins a part's faces, shades what is round smooth and what is cut sharp, and lays its finish at a prop's scale."""
    key = obj['board_material']
    if obj.get('own') or key.endswith('-cutout'):
        return
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-4)
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(62 if key in (LEAF, MOSS) else 47 if key == ROCK else 40))
    if key not in FINISH:
        return
    repeat, shift = FINISH[key]
    layer = obj.data.uv_layers.active or obj.data.uv_layers.new(name='UVMap')
    for face in obj.data.polygons:
        n = [abs(v) for v in face.normal]
        a, b = (0, 1) if n[2] >= .7*max(n) else (1, 2) if n[0] > n[1] else (0, 2)
        for li, vi in zip(face.loop_indices, face.vertices):
            co = obj.data.vertices[vi].co
            layer.data[li].uv = co[a]/repeat+shift, co[b]/repeat+shift


# -- Imperial ---------------------------------------------------------------------------------------

LANTERN_STONE, STEPPING = (.92, .92, .92), (.84, .84, .82)  # Grey granite: a lantern's, a garden's stepping stones.
FLOOR = (.62, .46, .36)  # Oiled planks.
PAPER_LIT = (.92, .80, .58)


def roofing(name, hx, hy, z, rise, lift, ridge, lip=.42):
    """A hipped seamed roof in a curve, steep at its ridge and flat at its eaves, over the rectangle of half sides hx and hy:
    its eaves sweep up `lift` to tips that run out; a bronze lip, dark rolls down the hips, a flat soffit. The ridge is
    `ridge` long either side (0: a point); gives its height."""
    along, up = (12, 6, 4)[min(LOD, 2)], (6, 3, 2)[min(LOD, 2)]
    if not shows(lift/2):
        lift = 0

    def at(way, t, s):
        """A point of the side facing `way` (0 front, 1 right, 2 back, 3 left): t from -1 to 1 along it, s up its slope."""
        tip = abs(t)**5*(1-s)**2
        long, half, far, top = (hx, hy, ridge, 0) if way % 2 == 0 else (hy, hx, 0, ridge)
        a, b = t*((long+(far-long)*s)+lift*.6*tip), half+(top-half)*s+lift*.6*tip
        h0 = z+rise*(.64*s+.36*s*s)+lift*tip
        return ((a, -b, h0), (b, a, h0), (-a, b, h0), (-b, -a, h0))[way]
    for way in range(4):
        rows = [[at(way, 2*i/along-1, s/up) for i in range(along+1)] for s in range(up+1)]
        verts = [p for row in rows for p in row]
        m = along+1
        faces = [(s*m+i, s*m+i+1, (s+1)*m+i+1, (s+1)*m+i) for s in range(up) for i in range(along)]
        level = 0 if way % 2 == 0 else 1
        run = [0.0]
        for s in range(up):
            run.append(run[-1]+math.dist(at(way, 0, s/up), at(way, 0, (s+1)/up)))
        obj = u.add_mesh(name+' roofing', ik.SEAMED, (1, 1, 1), verts, faces, smooth=50,
                         uvs=[(p[level]/ik.SEAM_REPEAT, run[i//m]/ik.SEAM_REPEAT) for i, p in enumerate(verts)])
        obj['own'] = True
        # The lip: a face down to the soffit, a top laid back on the roofing.
        eave, back = rows[0], [at(way, 2*i/along-1, .35/(hy if way % 2 == 0 else hx)) for i in range(along+1)]
        n = ((0, -1), (1, 0), (0, 1), (-1, 0))[way]
        for i in range(along):
            p, q, b, c0 = eave[i], eave[i+1], back[i+1], back[i]
            up1 = lambda v, d: (v[0], v[1], v[2]+d)
            facing(name+' lip', PAINT, ik.BRONZE, [up1(p, -lip), up1(q, -lip), up1(q, .12), up1(p, .12)], (*n, 0))
            facing(name+' lip', PAINT, ik.BRONZE, [up1(p, .12), up1(q, .12), up1(b, .1), up1(c0, .1)], (0, 0, 1))
            if LOD < 2:
                facing(name+' soffit', PAINT, ik.SOFFIT, [up1(p, -lip), up1(q, -lip), (q[0]*.55, q[1]*.55, z-lip+.1), (p[0]*.55, p[1]*.55, z-lip+.1)],
                       (0, 0, -1))
    peak = z+rise
    for way in range(4):  # The rolls down the hips, to a bronze end over each tip.
        path = [at(way, 1, s/up) for s in range(up+1)]
        rod(name+' hip roll', [(x, y, h0+.1) for x, y, h0 in path], .2, PAINT, ib.RIB, 6, keep=LOD < 3)
        if shows(.4):
            x, y, h0 = path[0]
            lathe(name+' hip end', [(.12, h0-.12), (.27, h0+.08), (.24, h0+.34), (0, h0+.52)], 8, PAINT, ik.BRONZE, x*.985, y*.985)
    if ridge:
        section = [(-.42, -.1), (-.36, .4), (-.26, .46), (-.3, .56), (-.16, .72), (.16, .72), (.3, .56), (.26, .46), (.36, .4), (.42, -.1)]
        section = section if shows(.25) else [(-.4, -.1), (-.25, .7), (.25, .7), (.4, -.1)]
        ends = ridge+.5
        arched(name+' ridge', [(-ends, peak+.16), (-ends*.75, peak+.05), (-ends*.4, peak), (ends*.4, peak), (ends*.75, peak+.05), (ends, peak+.16)],
               section, PAINT, ib.RIB)
        for side in (-1, 1):  # Its bronze end tiles.
            if shows(.5):
                profile_y(name+' ridge end', [(side*(ends-.1), peak-.25), (side*(ends+.28), peak-.1), (side*(ends+.3), peak+.6), (side*(ends+.42), peak+.86),
                                              (side*(ends+.05), peak+.9), (side*(ends-.1), peak+.84)], -.32, .32, PAINT, ik.BRONZE)
    return peak


def lacquer_post(x, y, z0, z1, half=.7):
    """A square lacquer post with cut edges on a granite foot, bronze at its base and its head."""
    block('post foot', x-half*1.7, x+half*1.7, y-half*1.7, y+half*1.7, z0, z0+half*1.1, GRANITE, LANTERN_STONE, edge=.14, corner=.18)
    foot = z0+half*1.1
    ring = lambda out: [(x+a*(half+out)-(a*.22*half if cut else 0), y+b*(half+out)-(0 if cut else b*.22*half)) for a, b, cut in
                        ((-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0), (-1, -1, 0))] if shows(.3*half) else \
        f.rect(x-half-out, x+half+out, y-half-out, y+half+out)
    slab('post', ring(0), foot, z1, PAINT, ik.LACQUER, edge=0, top=False, foot=.8)
    if shows(.3):
        for low, high in ((foot, foot+.75), (z1-.5, z1-.05)):
            slab('post collar', ring(.05), low, high, PAINT, ik.BRONZE, edge=.03)


def beam_x(name, x0, x1, y, z0, z1, half, colour, ends=ik.BRONZE):
    """A beam along x with its edges cut, caps on ends that stand free."""
    c0 = .12 if shows(.12) else 0
    section = [(y-half+c0, z0), (y+half-c0, z0), (y+half, z0+c0), (y+half, z1-c0), (y+half-c0, z1), (y-half+c0, z1), (y-half, z1-c0),
               (y-half, z0+c0)] if c0 else \
        [(y-half, z0), (y+half, z0), (y+half, z1), (y-half, z1)]
    h.profile_x(name, section, x0, x1, PAINT, colour)
    if ends and shows(.3):
        for x, way in ((x0, -1), (x1, 1)):
            part(name+' end', min(x-way*.35, x+way*.05), max(x-way*.35, x+way*.05), y-half-.05, y+half+.05, z0-.05, z1+.05, PAINT, ends)


def beam_y(name, x, y0, y1, z0, z1, half, colour):
    """A beam along y likewise."""
    block(name, x-half, x+half, y0, y1, z0, z1, PAINT, colour, edge=.1, foot=.86)
    if shows(.3):
        for y, way in ((y0, -1), (y1, 1)):
            part(name+' end', x-half-.05, x+half+.05, min(y-way*.35, y+way*.05), max(y-way*.35, y+way*.05), z0-.05, z1+.05, PAINT, ik.BRONZE)


def paper_lantern(x, y, top, radius=.62, tall=1.5):
    """A round paper lantern hung from `top`: lit, dark at its rims, ribbed."""
    rod('hanger', [(x, y, top), (x, y, top-.5)], .05, PAINT, ik.DARK, 3)
    z = top-.5-tall
    lathe('paper lantern', [(radius*.55, z), (radius*.9, z+tall*.2), (radius, z+tall*.5), (radius*.9, z+tall*.8), (radius*.55, z+tall)], 12, PAINT,
          PAPER_LIT, x, y, light='night')
    for low, high in ((z-.1, z+.08), (z+tall-.08, z+tall+.12)):
        lathe('paper lantern rim', [(radius*.6, low), (radius*.6, high)], 10, PAINT, ik.DARK, x, y)


def torii_gate(rng):
    """A lacquer gate: two tapered round posts leaning a little inwards, black at their base, on granite feet; a wedged tie
    beam through them, a tablet over it, a lintel under a charcoal cap, both in one curve up to their ends."""
    half, top = 9.0, 17.2
    lean = -.8/17
    for side in (-1, 1):
        x = side*(half+.5)
        lathe('gate foot', [(1.7, 0), (1.7, .45), (1.56, .62), (1.5, 1.0), (1.32, 1.2)], 18, GRANITE, LANTERN_STONE, x)
        lathe('gate post', [(1.08, 1.1), (1.05, 5), (.86, top+.2)], 16, PAINT, ik.LACQUER, x, lean=side*lean, top=False)
        lathe('gate post sleeve', [(1.16, 1.15), (1.15, 3.1), (1.07, 3.16)], 16, PAINT, ik.DARK, x, lean=side*lean, top=False)
        lathe('gate post collar', [(1.2, 3.1), (1.2, 3.3), (1.05, 3.32)], 16, PAINT, ik.BRONZE, x, lean=side*lean, top=False)
        lathe('gate post collar', [(.98, top-.55), (1.12, top-.3), (1.2, top-.05)], 16, PAINT, ik.LACQUER, x, lean=side*lean, top=False)
        at = side*(half-.2)
        for off in (-1.12, 1.12):
            if shows(.4):
                profile_y('gate wedge', [(at+off-.36, 14.68), (at+off+.36, 14.68), (at+off+.2, 15.05), (at+off-.2, 15.05)], -.5, .5, PAINT, ik.DARK)
    beam_x('gate tie', -half-2.2, half+2.2, 0, 13.2, 14.7, .46, ik.LACQUER, ends=ik.DARK)
    if shows(.8):  # The tablet: a dark board in a bronze frame, its field bare.
        block('gate tablet', -.95, .95, -.62, .3, 14.75, 17.1, PAINT, ik.BRONZE, edge=.06)
        h.wall_y('gate tablet field', -.72, .72, -.64, 14.98, 16.85, PAINT, ik.DARK)
        h.wall_y('gate tablet back', -.95, .95, .3, 14.75, 17.1, PAINT, ik.DARK, 1)
    curve = lambda ends, z, lift: [(x, z+lift*max(0.0, abs(x)/14-.25)**2/.5625) for x in (ends*i/8 for i in range(-8, 9))]
    arched('gate lintel', curve(13.1, top, 1.5), [(-.72, 0), (.72, 0), (.78, 1.2), (-.78, 1.2)], PAINT, ik.LACQUER)
    arched('gate lintel band', curve(13.3, top+1.2, 1.5), [(-.95, 0), (.95, 0), (.95, .22), (-.95, .22)] if shows(.3) else [(-.9, 0), (.9, 0),
                                                                                                                            (0, .2)], PAINT, ik.BRONZE)
    arched('gate cap', curve(13.95, top+1.42, 1.5), [(-1.62, 0), (1.62, 0), (1.7, .12), (1.62, .24), (.3, .68), (-.3, .68), (-1.62, .24),
                                                     (-1.7, .12)] if shows(.3)
           else [(-1.7, 0), (1.7, 0), (0, .68)], PAINT, ib.RIB)


def stone_lantern(rng):
    """A granite lantern: a lotus foot on two hexagonal steps, a ringed round shaft, a fire box with latticed lit panes, a wide
    cap sweeping up to its corners, a jewel on a lotus."""
    key, tone = GRANITE, LANTERN_STONE
    lathe('lantern foot', [(2.7, 0), (2.7, .45), (2.55, .6)], 6, key, tone)
    lathe('lantern foot', [(2.1, .58), (2.1, 1.0), (1.98, 1.12)], 6, key, tone)
    lathe('lantern lotus', [(1.75, 1.1), (1.7, 1.28), (1.35, 1.52), (.95, 1.66)], 16, key, tone, top=False)
    lathe('lantern shaft', [(.92, 1.6), (.76, 2.0), (.70, 3.35), (.90, 3.46), (.92, 3.72), (.70, 3.84), (.72, 5.1), (.88, 5.5)], 16, key, tone,
          top=False, keep=True)
    lathe('lantern platform', [(.85, 5.35), (1.25, 5.62), (1.9, 5.92), (2.36, 6.08), (2.4, 6.45), (2.26, 6.6)], 6, key, tone)
    low, high = 6.6, 9.35
    box = f.regular(0, 0, 1.62, 6)
    slab('lantern fire box sill', f.regular(0, 0, 1.72, 6), low, low+.35, key, tone, edge=.06)
    slab('lantern fire box head', f.regular(0, 0, 1.72, 6), high-.35, high, key, tone, edge=0, top=False)
    for i in range(6):
        p, q = box[i], box[(i+1) % 6]
        n = f.outward(p, q)
        lathe('lantern post', [(.27, low+.3), (.27, high-.3)], 4, key, tone, p[0]*.95, p[1]*.95, 60*i+45, top=False)
        inner = [(x-n[0]*.16, y-n[1]*.16) for x, y in (p, q)]
        add('lantern light', PAINT, PAPER_LIT, [(*inner[0], low+.3), (*inner[1], low+.3), (*inner[1], high-.3), (*inner[0], high-.3)], [(0, 1, 2, 3)],
            light='night')
        if not LOD:
            at = lambda t, z: (inner[0][0]+(inner[1][0]-inner[0][0])*t+n[0]*.02, inner[0][1]+(inner[1][1]-inner[0][1])*t+n[1]*.02, z)
            for t in (.35, .65):
                rod('lantern lattice', [at(t, low+.3), at(t, high-.3)], .045, PAINT, ik.DARK, 3)
            for z in (7.6, 8.35):
                rod('lantern lattice', [at(.05, z), at(.95, z)], .045, PAINT, ik.DARK, 3)
    # The cap: six swept fields, their eave lowest at the middle of a side, a rounded rib up each corner.
    steps, rows = (4, 2, 1, 1)[LOD], ((3.4, 9.55), (2.5, 10.05), (1.55, 10.75), (.75, 11.35)) if LOD < 2 else ((3.4, 9.55), (1.6, 10.6), (.75, 11.35))
    rim = []
    for i in range(6):
        for s in range(steps):
            t = s/steps
            a, b = math.radians(60*i), math.radians(60*(i+1))
            turn = (math.cos(a)*(1-t)+math.cos(b)*t, math.sin(a)*(1-t)+math.sin(b)*t)
            rim.append((turn, (2*t-1)**2 if t else 1))
    n = len(rim)
    verts, tones = [], []
    for row, (r, z) in enumerate([(1.6, 9.3), (3.4, 9.12)]+list(rows)):
        for turn, corner in rim:
            rise = .55*corner*max(0.0, (r-1.55)/1.85)**2 if row else 0
            verts.append((r*turn[0], r*turn[1], z+rise-(.1 if row > 1 else 0)))
            tones.append((.5, .7)[row] if row < 2 else 1)
    faces = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(rows)+1) for i in range(n)]
    add('lantern cap', key, tone, verts, faces, weights=tones)
    if shows(.2):
        for i in range(6):
            a = math.radians(60*i)
            rod('lantern cap rib', [(r*math.cos(a), r*math.sin(a), z+.55*max(0.0, (r-1.55)/1.85)**2-.12) for r,
                                    z in ((3.34, 9.55), (2.5, 10.05), (1.55, 10.75), (.8, 11.35))], .14, key, tone, 6)
    lathe('lantern jewel', [(.72, 11.15), (.86, 11.42), (.6, 11.62), (.42, 11.7), (.74, 11.98), (.70, 12.25), (.34, 12.55), (0, 12.8)], 12, key, tone)


def roofed_gate(rng):
    """A roofed lacquer gate: two posts with braces on granite feet, a tie beam and a lintel through them, brackets under a
    curved seamed roof, a paper lantern either side of the way."""
    for x in (-9, 9):
        lacquer_post(x, 0, 0, 13.4, 1.0)
        for y in (-2.6, 2.6):  # A lighter post before and behind each, tied to it.
            block('gate brace foot', x-.75, x+.75, y-.75, y+.75, 0, .6, GRANITE, LANTERN_STONE, edge=.12)
            block('gate brace', x-.36, x+.36, y-.36, y+.36, .6, 8.4, PAINT, ik.LACQUER, edge=0)
            block('gate brace cap', x-.46, x+.46, y-.46, y+.46, 8.4, 8.75, PAINT, ib.RIB, edge=.14)
        for z in (3.2, 7.0):
            beam_y('gate brace tie', x, -3.2, 3.2, z, z+.6, .2, ik.LACQUER)
        paper_lantern(x*.72, 0, 9.7, .7, 1.9)
    beam_x('gate tie', -10.9, 10.9, 0, 9.7, 11.0, .5, ik.LACQUER)
    beam_x('gate lintel', -11.6, 11.6, 0, 13.0, 14.4, .85, ik.LACQUER)
    for i in range(5):  # Struts over the tie, brackets under the roof's purlins.
        x = -9+4.5*i
        if 0 < i < 4:
            block('gate strut', x-.35, x+.35, -.35, .35, 11.0, 13.0, PAINT, ik.LACQUER, edge=0)
        if shows(.7):
            block('gate bracket', x-.4, x+.4, -1.0, 1.0, 14.4, 14.8, PAINT, ik.LACQUER, edge=0, foot=.7)
            block('gate bracket', x-.35, x+.35, -2.2, 2.2, 14.8, 15.2, PAINT, ik.LACQUER, edge=0, foot=.7)
    for y in (-2.0, 2.0):
        beam_x('gate purlin', -12.0, 12.0, y, 15.1, 15.6, .25, ik.LACQUER, ends=None)
    roofing('gate roof', 13.45, 4.35, 15.6, 2.4, .85, 9.4)


def rock_garden(rng):
    """A dry garden: gravel raked in rings round three islands of moss and weathered rock, in straight furrows between them,
    in a kerb of granite blocks; clipped shrubs in a corner."""
    top = .62
    for x0, x1, y0, y1, count in ((-17, 17, -11, -10, 8), (-17, 17, 10, 11, 8), (-17, -16, -10, 10, 5), (16, 17, -10, 10, 5)):
        count = count if shows(.4) else 1
        wide = x1-x0 > 2
        for i in range(count):
            a, b = i/count, (i+1)/count
            gap = .05 if count > 1 else 0
            spot = (x0+(x1-x0)*a+gap, x0+(x1-x0)*b-gap, y0, y1) if wide else (x0, x1, y0+(y1-y0)*a+gap, y0+(y1-y0)*b-gap)
            tone = rng.uniform(.88, 1.04)
            block('garden kerb', *spot, 0, .95, GRANITE, tuple(v*tone for v in LANTERN_STONE), edge=.13)
    f.cap('garden gravel', f.rect(-16.02, 16.02, -10.02, 10.02), top, GRAVEL,
          (.96, .94, .88) if LOD < 2 else (.80, .78, .73))  # As dark, far off, as with its furrows.
    islands = ((-8.2, 1.6, 3.6, 2.9), (-.6, -4.4, 2.3, 1.9), (7.6, -1.6, 3.0, 2.5))  # Middle, half sides of the moss.
    rake, crest = ((.94, .92, .86), (.86, .84, .79))[min(LOD, 1)], .13
    wide, rings, turns = ((.62, 4, 30), (1.24, 2, 16), (0, 0, 0))[min(LOD, 2)]

    def ridge(p, q, half):
        """A raked ridge: two slopes meeting in a crest."""
        d = f.unit(p, q)
        ox, oy = -d[1]*half, d[0]*half
        add('garden rake', GRAVEL, rake, [(p[0]-ox, p[1]-oy, top), (q[0]-ox, q[1]-oy, top), (*q, top+crest), (*p, top+crest), (p[0]+ox, p[1]+oy, top),
                                          (q[0]+ox, q[1]+oy, top)],
            [(0, 1, 2, 3), (3, 2, 5, 4)], weights=[.6, .6, 1, 1, .6, .6])
    if wide:
        reach = rings*wide+.15
        inside = lambda x, y, more: any(((x-cx)/(a+more))**2+((y-cy)/(b+more))**2 < 1 for cx, cy, a, b in islands)
        for i in range(int(19.6/wide)):  # The furrows along the bed, stopping at the rings.
            y, start = -9.6+wide*(i+.5), None
            for j in range(161):
                x = -15.9+31.8*j/160
                open_here = j < 160 and not inside(x, y, reach) and not (x > 9.2 and y > 4.0)
                if open_here and start is None:
                    start = x
                elif not open_here and start is not None:
                    if x-start > 1:
                        ridge((start, y), (x, y), wide*.42)
                    start = None
        for index, (cx, cy, a, b) in enumerate(islands):
            for i in range(rings):
                d = wide*(i+.5)+.1
                ring = [(cx+(a+d)*math.cos(t), cy+(b+d)*math.sin(t)) for t in (math.tau*j/turns for j in range(turns))]
                for p, q in zip(ring, ring[1:]+ring[:1]):
                    m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
                    if abs(m[0]) < 15.8 and abs(m[1]) < 9.8 and not any(((m[0]-ox)/(oa+d))**2+((m[1]-oy)/(ob+d))**2 < .98 for ox, oy, oa,
                                                                        ob in islands[:index]+islands[index+1:]):
                        ridge(p, q, wide*.42)
    n = max(8, sides(3.2, 20))
    for cx, cy, a, b in islands+((12.9, 7.2, 3.2, 2.6),):
        for (r0, z0, w0), (r1, z1, w1) in zip(((1, top-.05, .7), (.86, top+.3, .9)), ((.86, top+.3, .9), (.45, top+.55, 1))):
            for i in range(n):
                t0, t1 = math.tau*i/n, math.tau*(i+1)/n
                bump = lambda t: 1+.06*math.sin(3*t+cx)+.04*math.sin(5*t+cy)
                quad = [(cx+a*r*bump(t)*math.cos(t), cy+b*r*bump(t)*math.sin(t), z) for r, z, t in ((r0, z0, t0), (r0, z0, t1), (r1, z1, t1), (r1, z1, t0))]
                add('garden moss', MOSS, (.62, .86, .42), quad, [(0, 1, 2, 3)], weights=[w0, w0, w1, w1])
        f.cap('garden moss', [(cx+a*.45*(1+.06*math.sin(3*t+cx)+.04*math.sin(5*t+cy))*math.cos(t),
                               cy+b*.45*(1+.06*math.sin(3*t+cx)+.04*math.sin(5*t+cy))*math.sin(t))
                              for t in (math.tau*i/n for i in range(n))], top+.55, MOSS, (.62, .86, .42))
    for x, y, half, tall in ((-8.6, 2.0, 1.75, 3.05), (-6.4, .5, 1.2, 1.5), (-10.4, .5, .95, 1.0), (-.9, -4.3, 1.25, 1.15), (.8, -4.7, .7, .7),
                             (7.2, -1.3, 1.5, 2.1), (9.0, -2.4, 1.05, 1.1)):
        boulder(x, y, top+.2, half, tall, rng, half*.8, count=10)
    for x, y, half, tall, tint in ((12.2, 7.6, 1.9, 2.5, (.62, .78, .50)), (14.4, 6.6, 1.35, 1.7, (.74, .88, .56)), (10.6, 6.3, 1.1, 1.25, (.70, .84, .52))):
        shrub(x, y, top+.1, half, tall, rng, tint, leaves=14)


def footbridge(rng):
    """An arched lacquer footbridge: separate planks over two curved beams, round posts under bronze onions, curved rails,
    a granite landing at each end."""
    half, wide, rise = 14.0, 3.75, 4.6
    height = lambda x: rise*(1-(x/half)**2)+.4
    line = [(half*i/10, height(half*i/10)) for i in range(-10, 11)]
    count = (30, 12, 6)[min(LOD, 2)]
    for i in range(count):  # The planks, each its own on the near level.
        x0, x1 = -half+2*half*i/count, -half+2*half*(i+1)/count
        long = math.dist((x0, height(x0)), (x1, height(x1)))
        boards('bridge plank', (x0, -wide, height(x0)+.16), (0, 2*wide, 0), ((x1-x0)/long, 0, (height(x1)-height(x0))/long), 1, long,
               long-(.1 if not LOD else 0), .16, rng, FLOOR)
    for side in (-1, 1):
        y = side*(wide+.1)
        arched('bridge beam', [(x, z) for x, z in line], [(y-.32, -.42), (y+.32, -.42), (y+.38, -.34), (y+.38, .2), (y+.28, .3), (y-.28, .3),
                                                          (y-.38, .2), (y-.38, -.34)] if shows(.14)
               else [(y-.38, -.42), (y+.38, -.42), (y+.38, .3), (y-.38, .3)], PAINT, ik.LACQUER)
        for rail, radius in ((2.6, .23), (1.45, .14)):
            rod('bridge rail', [(x, y, z+rail) for x, z in line], radius, PAINT, ik.LACQUER, 8, keep=radius > .2)
        for i in range(5):
            x = -13.4+6.7*i
            z = height(x)
            lathe('bridge post', [(.42, max(.05, z-.7)), (.42, z+2.85)], 10, PAINT, ik.LACQUER, x, y, keep=True)
            lathe('bridge post cap', [(.5, z+2.8), (.5, z+3.0), (.3, z+3.1), (.46, z+3.35), (.40, z+3.57), (.12, z+3.77), (0, z+4.0)], 10, PAINT,
                  ik.BRONZE, x, y)
            if i < 4 and shows(.3):
                for t in (1/3, 2/3):
                    xs = x+6.7*t
                    rod('bridge strut', [(xs, y, height(xs)+.2), (xs, y, height(xs)+2.55)], .13, PAINT, ik.LACQUER, 5)
        block('bridge landing', side*14.0-1.2, side*14.0+1.2, -4.6, 4.6, 0, .55, GRANITE, LANTERN_STONE, edge=.12)
        block('bridge landing', side*13.55-.75, side*13.55+.75, -4.35, 4.35, .55, .85, GRANITE, LANTERN_STONE, edge=.1)
    if LOD < 2:
        lower = thin(line)
        for (x0, z0), (x1, z1) in zip(lower, lower[1:]):
            add('bridge soffit', PAINT, ik.SOFFIT, [(x0, -wide, z0-.1), (x1, -wide, z1-.1), (x1, wide, z1-.1), (x0, wide, z0-.1)], [(3, 2, 1, 0)])


def tea_pavilion(rng):
    """An open tea house: a planked floor on a stone base with a step, lacquer posts, a low balustrade on three sides, a bench
    and a tea table, paper lanterns, under a curved seamed roof rising to a bronze jewel."""
    block('pavilion base', -9, 9, -9, 9, 0, .62, GRANITE, LANTERN_STONE, edge=.14)
    block('pavilion base', -8.5, 8.5, -8.5, 8.5, .62, .92, GRANITE, tuple(v*.9 for v in LANTERN_STONE), edge=0)
    boards('pavilion floor', (-8.3, -8.3, 1.12), (0, 16.6, 0), (1, 0, 0), 14, 16.6/14, 16.6/14-.09, .2, rng, FLOOR)
    if shows(.6):
        block('pavilion step', -2.6, 2.6, -9.6, -8.5, 0, .5, GRANITE, LANTERN_STONE, edge=.1)
    for x in (-7, 7):
        for y in (-7, 7):
            lacquer_post(x, y, 1.0, 11.2, .62)
            if shows(.6):  # Crossed bracket arms on its head.
                block('pavilion bracket', x-1.5, x+1.5, y-.3, y+.3, 10.0, 10.5, PAINT, ik.LACQUER, edge=0, foot=.8)
                block('pavilion bracket', x-.3, x+.3, y-1.5, y+1.5, 10.0, 10.5, PAINT, ik.LACQUER, edge=0, foot=.8)
    for y in (-7, 7):
        beam_x('pavilion tie', -8.4, 8.4, y, 9.0, 9.75, .3, ik.LACQUER)
        beam_x('pavilion beam', -9.0, 9.0, y, 10.5, 11.6, .5, ik.LACQUER)
        beam_y('pavilion beam', y, -9.0, 9.0, 10.5, 11.6, .5, ik.LACQUER)
    # The balustrade: open in front, a gap for the step.
    for p, q in (((-7, -7), (-7, 7)), ((7, -7), (7, 7)), ((-7, 7), (7, 7))):
        for z, radius in ((3.5, .17), (2.9, .1), (1.75, .1)):
            rod('pavilion rail', [(*p, z), (*q, z)], radius, PAINT, ik.LACQUER, 5, keep=radius > .15 and LOD < 3)
        for i in range(1, 6):
            t = i/6
            if shows(.26):
                x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
                lathe('pavilion baluster', [(.13, 1.12), (.13, 3.5)], 4, PAINT, ik.LACQUER, x, y, 45, top=False)
    if shows(.5):
        boards('pavilion bench', (-5.4, 4.9, 2.55), (10.8, 0, 0), (0, 1, 0), 3, .5, .44, .2, rng, FLOOR, back=True)
        for x in (-4.6, 0, 4.6):
            block('pavilion bench leg', x-.18, x+.18, 5.0, 6.2, 1.12, 2.35, PAINT, ik.TIMBER, edge=0)
        block('tea table', -1.7, 1.7, -1.3, 1.1, 1.9, 2.15, PAINT, ik.TIMBER, edge=.08)
        for x in (-1.4, 1.4):
            block('tea table leg', x-.14, x+.14, -1.1, .9, 1.12, 1.9, PAINT, ik.TIMBER, edge=0)
        for x in (-3.1, 3.1):
            block('tea cushion', x-.75, x+.75, -.85, .65, 1.12, 1.4, PAINT, (.36, .16, .14), edge=.16, corner=.2)
        lathe('teapot', [(.2, 2.15), (.36, 2.35), (.32, 2.55), (.12, 2.65), (0, 2.75)], 8, PAINT, ik.DARK, .2, -.1)
    for x in (-3.6, 3.6):
        paper_lantern(x, -7, 9.0, .62, 1.6)
    peak = roofing('pavilion roof', 11.1, 11.1, 11.75, 4.35, 1.05, 0)
    lathe('pavilion jewel', [(1.0, peak-.45), (.95, peak-.1), (.55, peak+.05), (.42, peak+.25), (.62, peak+.5), (.55, peak+.8), (.2, peak+1.1),
                             (0, peak+1.35)], 12, PAINT, ik.BRONZE)


def koi_pond(rng):
    """A garden pond: dark water in a mossy bank set with weathered rocks, stepping stones across it, lily pads, koi, iris at
    the water's edge: what the footbridge crosses."""
    count = (30, 18, 12)[min(LOD, 2)]
    edge = lambda t: 1+.045*math.sin(2*t+.6)-.04*math.sin(3*t+2)-.025*math.sin(5*t)
    shore = [(13.9*edge(t)*math.cos(t), 9.4*edge(t)*math.sin(t)) for t in (math.tau*i/count for i in range(count))]
    rows = ((1.085, 0, .62), (1.05, .5, .9), (1.0, .72, 1), (.955, .3, .5)) if LOD < 2 else ((1.085, 0, .7), (1.02, .7, 1), (.955, .3, .5))
    for (a, z0, w0), (b, z1, w1) in zip(rows, rows[1:]):
        for i in range(count):
            p, q = shore[i], shore[(i+1) % count]
            add('pond bank', MOSS, (.62, .84, .44), [(p[0]*a, p[1]*a, z0), (q[0]*a, q[1]*a, z0), (q[0]*b, q[1]*b, z1), (p[0]*b, p[1]*b, z1)],
                [(0, 1, 2, 3)], weights=[w0, w0, w1, w1])
    water('pond', f.scaled(shore, .975), .44, GARDEN)
    spot = lambda t, out=1.0: (13.9*edge(t)*math.cos(t)*out, 9.4*edge(t)*math.sin(t)*out)
    for t, half, tall in ((3.19, 1.5, 1.35), (3.56, .9, .8), (3.94, 1.25, 1.1), (4.64, 1.0, .85), (4.89, 1.6, 1.4), (5.44, .85, .7), (5.89, 1.3, 1.2),
                          (6.24, 1.5, 1.6),
                          (.36, .8, .7), (.81, 1.35, 1.1), (1.41, .95, .8), (1.71, 1.45, 1.3), (2.21, .8, .65), (2.66, 1.2, 1.0)):
        x, y = spot(t, .985)
        boulder(x, y, .3, half, tall, rng, count=9)
    for x, y, r in ((9.6, 3.6, 1.35), (6.4, 2.0, 1.2), (3.3, .9, 1.4), (-.1, -.3, 1.15), (-3.4, -.2, 1.3), (-6.5, -1.3, 1.2), (-9.5, -2.6, 1.35)):
        n, spin = max(5, sides(r, 9)), rng.uniform(0, 50)
        slab('pond stone', [(x+r*rng.uniform(.86, 1.06)*math.cos(math.radians(spin)+math.tau*i/n),
                             y+r*.86*rng.uniform(.86, 1.06)*math.sin(math.radians(spin)+math.tau*i/n)) for i in range(n)],
             .36, .74, GRANITE, STEPPING, edge=.12, foot=.6)
    lilies(4.6, -4.6, .44, 1.9, 9, rng)
    lilies(-5.6, 4.4, .44, 1.7, 7, rng)
    if shows(.45):
        for x, y, turn, colour in ((1.2, 3.8, .5, (.74, .30, .12)), (-.9, 4.9, .1, (.86, .80, .72)), (-2.0, -3.4, 2.6, (.78, .34, .14)),
                                   (8.0, -1.4, 1.2, (.84, .78, .70)), (-.4, -4.6, 2.9, (.70, .26, .12))):
            dx, dy = math.cos(turn), math.sin(turn)
            line = ((-.95, .30), (-.62, .05), (-.1, .24), (.45, .22), (.78, 0), (.45, -.22), (-.1, -.24), (-.62, -.05), (-.95, -.30))[::-1]
            f.cap('pond koi', [(x+dx*a-dy*b, y+dy*a+dx*b) for a, b in line], .455, PAINT, colour)
    for t in (4.29, 5.69, 1.11, 2.46):  # Iris at the water's edge.
        x, y = spot(t, .95)
        for i in range((6, 3, 0)[min(LOD, 2)]):
            u.tilted(u.SPIKE, (.62, .80, .46), x+rng.uniform(-.7, .7), y+rng.uniform(-.5, .5), .4, .9, 1.45, math.tau*i/6, math.radians(rng.uniform(12, 34)))
        blooms(x, y, 1.45, .6, rng, (.60, .52, .74), 3, .5)


IMPERIAL = {'torii-gate': torii_gate, 'stone-lantern': stone_lantern, 'roofed-gate': roofed_gate, 'rock-garden': rock_garden,
            'footbridge': footbridge, 'tea-pavilion': tea_pavilion, 'koi-pond': koi_pond}


# -- Heritage ---------------------------------------------------------------------------------------

LAMP_GLASS = (.66, .62, .50)  # A lantern's pane by day: unlit.
CARVED, DRESSED, WORN = u.STONE, (.92, .83, .74), (.80, .72, .64)  # Limestone without joints, for what is carved of one block; its shade.
BANDSTAND = (.15, .21, .18)  # Cast iron under dark green paint.
THREAD = (1, 1, 1)  # Falling water: bright also in a basin's shade.


def iron_lantern(x, y, z, size=1.0, colour=hk.IRON):
    """A street lantern `size` metres tall or so: lit panes widening upwards in an iron frame, a vented cap to a spike."""
    at = lambda half, h: [(x+a*half*size, y+b*half*size, z+h*size) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lathe('lamp seat', [(.2*size, z-.1*size), (.62*size, z+.12*size), (.62*size, z+.2*size)], 4, PAINT, colour, x, y, 45)
    low, high = at(.40, .2), at(.60, 1.75)
    add('lamp', PAINT, LAMP_GLASS, low+high, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)], light='night')
    for p, q in zip(low, high):
        rod('lamp frame', [p, q], .07*size, PAINT, colour, 4)
    lathe('lamp cap', [(1.0*size, z+1.7*size), (1.0*size, z+1.82*size), (.52*size, z+2.25*size), (.52*size, z+2.4*size), (.22*size, z+2.52*size),
                       (.1*size, z+2.66*size), (0, z+3.0*size)], 4, PAINT, colour, x, y, 45)


def gate_pier(x, y, half, tall, courses=4):
    """A pier of channelled courses on a moulded foot, under a moulded cap with a shallow weathered top."""
    ring = f.rect(x-half, x+half, y-half, y+half)
    slab('pier foot', f.inset(ring, -.3), 0, 1.0, hk.STONE, hk.RUSTIC, edge=.1)
    moulded('pier foot moulding', ring, [(.22, 1.0), (.2, 1.15), (.06, 1.3), (0, 1.5)], CARVED, DRESSED)
    rise, profile = (tall-1.5)/courses, []
    for i in range(courses):
        z = 1.5+rise*i
        profile += [(0, z), (0, z+rise-.18), (-.11, z+rise-.12), (-.11, z+rise-.06)]
    moulded('pier', ring, profile+[(0, tall)], hk.STONE, hk.WALL)
    moulded('pier cap', ring, [(0, tall), (.08, tall+.08), (.1, tall+.18), (.3, tall+.3), (.3, tall+.55), (.18, tall+.64), (-half*.62, tall+.95)],
            CARVED, DRESSED)
    f.cap('pier cap', f.inset(ring, half*.62), tall+.95, CARVED, DRESSED)
    return tall+.95


def ironwork(name, p, q, z0, top, count, rails, spears=True, colour=hk.IRON, bar=.085):
    """Wrought railings from p to q: upright bars from z0 to top(t) through flat rails (each a height or a height(t)), spear
    heads on them; where bars no longer show one by one, every third stands for three."""
    (px, py), (qx, qy) = p, q
    at = lambda t, z: (px+(qx-px)*t, py+(qy-py)*t, z)
    level = lambda z: z if callable(z) else lambda t: z
    top = level(top)
    for z in map(level, rails):
        rod(name+' rail', [at(t, z(t)) for t in ((i/6 for i in range(7)) if z(0) != z(.5) else (0, 1))], .13, PAINT, colour, 4, keep=True)
    step, wide = (1, bar) if LOD < 2 else (3, bar*2.2)
    for i in range(0, count, step):
        t = (i+.5)/count
        x, y, z = at(t, top(t))
        lathe(name+' bar', [(wide, z0), (wide, z)], 4, PAINT, colour, x, y, 45, top=not spears, keep=True)
        if spears and LOD < 2:
            lathe(name+' spear', [(.07, z), (.2, z+.22), (0, z+.8)] if not LOD else [(.17, z), (0, z+.8)], 4, PAINT, colour, x, y, 45, keep=True)


def fountain(rng):
    """A stone fountain: an octagonal basin under a moulded coping, a turned pedestal carrying two bowls, water falling in
    threads from each bowl's lip into the one below, a jet."""
    ring = f.regular(0, 0, 9.0, 8, 22.5)
    moulded('fountain basin', ring, [(0, 0), (0, .3), (-.16, .45), (-.16, 1.55), (-.04, 1.72)], hk.STONE, hk.WALL)
    moulded('fountain coping', ring, [(-.04, 1.72), (0, 1.8), (0, 2.2), (-.14, 2.36), (-1.0, 2.4), (-1.12, 2.3), (-1.12, 1.6)], CARVED, DRESSED)
    water('fountain', f.inset(ring, 1.12), 1.85)
    lathe('fountain pedestal', [(2.3, 1.6), (2.3, 2.1), (2.1, 2.25), (1.45, 2.4), (1.0, 2.9), (.86, 3.7), (1.0, 4.5), (1.45, 4.85), (1.15, 5.05)], 18,
          CARVED, DRESSED, top=False)
    lathe('fountain bowl', [(1.15, 5.0), (2.5, 5.35), (3.6, 5.95), (4.1, 6.6), (4.2, 6.9), (4.05, 7.05), (3.8, 7.0), (3.7, 6.8)], 24, CARVED, DRESSED,
          top=False)
    water('fountain bowl', f.regular(0, 0, 3.72, sides(3.72, 24)), 6.88)
    lathe('fountain stem', [(.95, 6.8), (.8, 7.1), (.45, 7.4), (.4, 8.0), (.7, 8.35), (.55, 8.45)], 14, CARVED, DRESSED, top=False)
    lathe('fountain top bowl', [(.55, 8.42), (1.2, 8.62), (1.7, 9.0), (1.8, 9.2), (1.68, 9.28), (1.52, 9.16)], 18, CARVED, DRESSED, top=False)
    water('fountain top', f.regular(0, 0, 1.54, sides(1.54, 18)), 9.18)
    lathe('fountain jet', [(.24, 9.18), (.13, 9.7), (.11, 10.3), (.17, 10.5), (0, 10.8)], 6, PAINT, THREAD, keep=True)
    # The falling threads: off a lip, down in a curve, a patch of foam where each lands.
    for lip, z0, z1, count, phase in ((4.2, 6.98, 1.87, 16, 11.25), (1.8, 9.22, 6.9, 10, 0)):
        for i in range(count):
            a = math.radians(phase+360*i/count)
            drop = z0-z1
            path = [((lip+out)*math.cos(a), (lip+out)*math.sin(a), z0-drop*d) for out, d in ((-.22, 0), (.06, .01), (.2, .12), (.32, .45), (.4, 1))]
            if shows(.2) and i % (LOD+1) == 0:
                rod('fountain fall', path[:4], .062, PAINT, THREAD, 4, keep=True)
                rod('fountain fall', path[3:], .04, PAINT, THREAD, 3, keep=True)
            if not LOD:
                x, y = path[-1][0], path[-1][1]
                for r in (.5, .26):  # The rings where it lands.
                    r *= rng.uniform(.85, 1.15)
                    f.frustum('fountain ripple', f.regular(x, y, r, 8), z1+.02, f.regular(x, y, r-.07, 8), z1+.05, PAINT, (.50, .60, .60))


def street_lamp(rng):
    """An iron lamp post: a stepped cast base, a ringed shaft to a spike, two lanterns on scrolled arms."""
    lathe('lamp post', [(.95, 0), (.95, .28), (.78, .42), (.70, .95), (.82, 1.1), (.80, 1.22), (.50, 1.42), (.40, 1.9), (.36, 2.7), (.48, 2.82), (.48, 2.95),
                        (.31, 3.1), (.24, 9.7), (.38, 9.85), (.38, 10.05), (.26, 10.2), (.24, 11.8), (.40, 12.0), (.24, 12.25), (.16, 12.9), (.30, 13.15),
                        (0, 14.65)], 12, PAINT, hk.IRON, start=45*(LOD > 1), keep=.5)  # Four-sided far off, at its widest from the usual side.
    for way in (-1, 1):
        arm = [(way*x, 0, z) for x, z in ((.2, 9.9), (.75, 10.02), (1.5, 10.55), (2.15, 10.75), (2.62, 10.72), (2.8, 11.0), (2.8, 11.5))]
        rod('lamp arm', arm, .12, PAINT, hk.IRON, 6, keep=True)
        if shows(.14):
            rod('lamp scroll', [(way*(1.05+.42*math.cos(t)), 0, 10.98+.42*math.sin(t)) for t in (math.tau*i/10 for i in range(10))], .06, PAINT,
                hk.IRON, 4, closed=True)
            rod('lamp tie', [(way*.2, 0, 11.55), (way*1.3, 0, 11.5), (way*2.7, 0, 11.3)], .07, PAINT, hk.IRON, 4)
        iron_lantern(way*2.8, 0, 11.6, .9)


def park_bench(rng):
    """A park bench: oak slats following a curved seat and back, on cast iron ends with scrolled arms."""
    for x in (-3.25, 0, 3.25):
        end = abs(x) > 1
        rod('bench leg', [(x, -.88, 0), (x, -.70, .45), (x, -.80, 1.05), (x, -.84, 1.34), (x, -.3, 1.26), (x, .42, 1.22), (x, .62, 1.6),
                          (x, .92, 3.28)], .09, PAINT, hk.IRON, 5, keep=True)
        rod('bench leg', [(x, .95, 0), (x, .66, .5), (x, .5, 1.2)], .09, PAINT, hk.IRON, 5, keep=True)
        if shows(.12):
            rod('bench stretcher', [(x, -.72, .5), (x, 0, .72), (x, .66, .5)], .06, PAINT, hk.IRON, 4)
        if end:
            rod('bench arm', [(x, .76, 2.25), (x, .1, 2.36), (x, -.62, 2.32), (x, -.88, 2.12), (x, -.86, 1.86), (x, -.68, 1.8), (x, -.62, 1.95)], .09,
                PAINT, hk.IRON, 5, keep=True)
            rod('bench arm', [(x, -.70, 1.4), (x, -.66, 1.8)], .07, PAINT, hk.IRON, 4)
    for y, z, dy, dz, count in ((-.95, 1.44, 1, -.05, 4), (.24, 1.36, .5, .24, 1), (.55, 1.62, .18, 1, 6)):
        n = math.hypot(dy, dz)
        boards('bench slat', (-3.4, y, z), (6.8, 0, 0), (0, dy/n, dz/n), count, .295, .235, .08, rng, (.86, .66, .48), out=(0, -1, .8), back=True)


def iron_fence(rng):
    """A run of iron railings on a stone plinth, a stone pier under a ball at its left end: runs set end to end share a pier."""
    top = gate_pier(-12, 0, 1.2, 6.7, courses=3)
    lathe('pier ball', [(.42, top), (.30, top+.12), (.36, top+.2), (.55, top+.5), (.56, top+.72), (.38, top+1.02), (0, top+1.14)], 12, CARVED, DRESSED, -12, 0)
    h.profile_x('fence plinth', [(-.5, 0), (-.5, .95), (-.34, 1.2), (.34, 1.2), (.5, .95), (.5, 0)], -10.8, 12, hk.STONE, hk.RUSTIC)
    ironwork('fence', (-10.8, 0), (12, 0), 1.2, 6.1, 19, (1.75, 5.65))
    if shows(.16):
        for x in (-4.2, 4.2):  # Raking stays behind the run.
            rod('fence stay', [(x, .1, 5.6), (x, .42, 1.1)], .08, PAINT, hk.IRON, 4)


def gateway(rng):
    """A stone gateway: two tall piers under lanterns, wrought iron gates standing open: arched tops, dog bars, a band of
    rings."""
    for side in (-1, 1):
        top = gate_pier(side*7.5, 0, 1.6, 11.0, courses=5)
        lathe('pier pedestal', [(.9, top), (.8, top+.2), (.5, top+.3)], 4, CARVED, DRESSED, side*7.5, 0, 45)
        iron_lantern(side*7.5, 0, top+.4, 1.05)
        x, near, far = side*5.2, -.3, -5.9
        crown = lambda t: 9.4-1.5*t-.5*math.sin(math.pi*t)
        for y, z in ((near, 9.6), (far, 7.9)):
            lathe('gate leaf stile', [(.15, .5), (.15, z)], 4, PAINT, hk.IRON, x, y, 45, keep=True)
            if shows(.36):
                lathe('gate leaf ball', [(.1, z), (.2, z+.12), (0, z+.34)], 8, PAINT, hk.IRON, x, y)
        ironwork('gate leaf', (x, near), (x, far), .6, crown, 9, (.75, 3.0, 3.75, lambda t: crown(t)-.5))
        if not LOD:
            ironwork('gate leaf dog bar', (x, near-.3), (x, far+.3), .75, 3.0, 9, (), spears=False, bar=.06)
            for i in range(6):
                y = near+(far-near)*(i+.5)/6
                rod('gate leaf ring', [(x, y+.3*math.cos(t), 3.375+.3*math.sin(t)) for t in (math.tau*j/8 for j in range(8))], .05, PAINT, hk.IRON, 3,
                    closed=True)
        for z in (1.6, 8.2):
            if shows(.3):
                part('gate leaf hinge', min(x, side*5.95), max(x, side*5.95), -.45, -.15, z-.15, z+.15, PAINT, hk.IRON, omit='k')


def bandstand(rng):
    """A bandstand: a moulded octagonal plinth with cheeked steps, slim iron columns joined by arched brackets and railings,
    a bell-cast copper roof with seams and rolls up to a louvred cupola, lanterns on its columns."""
    ring = f.inset(f.regular(0, 0, 10.0, 8, 22.5), -.6)
    moulded('bandstand plinth', ring, [(0, 0), (0, .35), (-.15, .5), (-.15, 1.8)], hk.STONE, hk.RUSTIC)
    moulded('bandstand coping', ring, [(-.15, 1.8), (0, 1.92), (0, 2.22), (-.12, 2.36), (-1.0, 2.4)], CARVED, DRESSED)
    f.cap('bandstand floor', f.inset(ring, 1.0), 2.4, hk.STONE, hk.WALL)
    posts = f.inset(ring, 1.4)
    for x, y in posts:
        lathe('bandstand post', [(.48, 2.4), (.48, 2.75), (.3, 2.95), (.3, 3.7), (.36, 3.8), (.21, 3.95), (.19, 9.2), (.32, 9.35), (.24, 9.55),
                                 (.38, 10.3)], 8, PAINT, BANDSTAND, x, y,
              top=False, keep=True)
    for i in range(8):
        p, q = posts[i], posts[(i+1) % 8]
        at = lambda t, z: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, z)
        rod('bandstand arch', [at(.03+.94*j/10, 10.3-1.7*abs(2*j/10-1)**2.6) for j in range(11)], .085, PAINT, BANDSTAND, 4, keep=LOD < 2)
        if i != 5:  # Open at its front, over the steps.
            ironwork('bandstand rail', p, q, 2.4, 5.1, 9, (2.95, 5.1), spears=False, colour=BANDSTAND, bar=.055)
    # The entablature on the columns, a boarded soffit out to the eave, its gutter.
    moulded('bandstand beam', f.inset(posts, -.3), [(0, 10.4), (0, 10.95), (.12, 11.05), (.12, 11.3)], PAINT, (.70, .66, .56))
    eave = f.inset(f.regular(0, 0, 11.6, 8, 22.5), 0)
    for i in range(8):
        facing('bandstand soffit', PAINT, hk.SOFFIT, [(*eave[i], 11.35), (*eave[(i+1) % 8], 11.35), (0, 0, 11.35)], (0, 0, -1))
    moulded('bandstand gutter', eave, [(-.3, 11.35), (-.12, 11.45), (0, 11.75), (0, 12.0), (-.14, 12.05), (-.3, 11.95)], PAINT, BANDSTAND)
    slope = thin([(11.3, 11.95), (9.4, 12.65), (7.0, 13.75), (4.7, 15.1), (3.0, 16.5), (2.35, 17.3)])
    lathe('bandstand roof', slope, 8, hk.COPPER, (1, 1, 1), start=22.5, top=False)
    corner = lambda r, i: (r*math.cos(math.radians(22.5+45*i)), r*math.sin(math.radians(22.5+45*i)))
    for i in range(8):
        rod('bandstand roll', [(*corner(r, i), z+.04) for r, z in slope], .15, PAINT, hb.VERDIGRIS, 5, keep=LOD < 2)
        for t in (.25, .5, .75) if shows(.13) else ():  # The seams of its sheets, down each facet.
            line = []
            for r, z in slope:
                (ax, ay), (bx, by) = corner(r, i), corner(r, i+1)
                line.append((ax+(bx-ax)*t, ay+(by-ay)*t, z+.02))
            rod('bandstand seam', line, .06, hk.COPPER, (.62, .62, .62), 3)
    drum = f.regular(0, 0, 2.0, 8, 22.5)
    f.wall_ring('bandstand cupola', drum, 17.1, 18.3, SLATS, (.42, .50, .46))
    lathe('bandstand cupola roof', [(2.0, 18.2), (2.55, 18.3), (2.55, 18.42), (1.6, 18.75), (.8, 19.15), (.3, 19.35), (.24, 19.45), (.34, 19.58),
                                    (.2, 19.75), (.1, 19.85), (0, 20.2)],
          8, hk.COPPER, (1, 1, 1), start=22.5)
    for x, y in posts[::2]:  # A lantern on every second column, outside the rail.
        rod('bandstand lamp bracket', [(x, y, 6.3), (x*1.05, y*1.05, 6.2), (x*1.09, y*1.09, 6.35)], .07, PAINT, BANDSTAND, 4)
        iron_lantern(x*1.09, y*1.09, 6.4, .62, BANDSTAND)
    for i in range(4):
        z = .6*(i+1)
        block('bandstand step', -3.2, 3.2, -13.2+.95*i, -9.6, z-.6, z, CARVED, DRESSED, edge=.07, foot=.7)
    for x in (-3.9, 3.2):
        h.profile_x('bandstand cheek', [(-13.4, 0), (-13.4, .8), (-13.0, 1.0), (-10.0, 2.55), (-9.6, 2.55), (-9.6, 0)], x, x+.7, CARVED, WORN)


def obelisk(rng):
    """A memorial: a stone obelisk on two steps and a moulded pedestal with blank bronze tablets, unmarked, chained off by
    iron posts at its corners."""
    square = lambda half: f.rect(-half, half, -half, half)
    slab('obelisk step', square(5.0), 0, .85, hk.STONE, hk.RUSTIC, edge=.12)
    slab('obelisk step', square(3.9), .85, 1.7, hk.STONE, hk.WALL, edge=.12)
    ring = square(2.45)
    moulded('obelisk pedestal', ring, [(.35, 1.7), (.35, 2.05), (.22, 2.15), (.1, 2.35), (0, 2.45), (0, 4.75), (.06, 4.82), (.1, 4.95), (.32, 5.12),
                                       (.4, 5.3), (.4, 5.55), (.28, 5.66), (-.4, 5.8)], CARVED, DRESSED)
    for n, off in (((0, -1), 0), ((1, 0), 0), ((0, 1), 0), ((-1, 0), 0)):
        if shows(.4):
            h.wall_quad('obelisk tablet frame', n[0]*2.45, n[1]*2.45, n, -1.55, 1.55, 2.75, 4.5, .03, PAINT, (.26, .20, .12))
            h.wall_quad('obelisk tablet', n[0]*2.45, n[1]*2.45, n, -1.4, 1.4, 2.9, 4.35, .06, PAINT, ik.BRONZE)
    lathe('obelisk base', [(2.05*1.4142, 5.78), (2.05*1.4142, 6.1), (1.86*1.4142, 6.25)], 4, CARVED, DRESSED, start=45, top=False)
    cut = lambda half, c: [(half-c, -half), (half, -half+c), (half, half-c), (half-c, half), (-half+c, half), (-half, half-c), (-half, -half+c),
                           (-half+c, -half)] if shows(c*2) else square(half)
    low, high = cut(1.8, .16), cut(1.18, .12)
    n = len(low)
    steps = (6.2, 9.0, 21.9) if LOD < 2 else (6.2, 21.9)
    rows = [[(a[0]+(b[0]-a[0])*(z-6.2)/15.7, a[1]+(b[1]-a[1])*(z-6.2)/15.7, z) for a, b in zip(low, high)] for z in steps]
    add('obelisk', hk.STONE, hk.WALL, [v for row in rows for v in row], [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n,
                                                                          (q+1)*n+i) for q in range(len(rows)-1) for i in range(n)],
        weights=[.78]*n+[1]*n*(len(rows)-1))
    lathe('obelisk point', [(1.18*1.4142, 21.88), (.36*1.4142, 23.55)], 4, CARVED, DRESSED, start=45, top=False)
    lathe('obelisk tip', [(.38*1.4142, 23.5), (0, 24.25)], 4, PAINT, ik.BRONZE, start=45)
    corners = [(x*4.45, y*4.45) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i, (x, y) in enumerate(corners):
        lathe('obelisk post', [(.3, .85), (.3, 1.0), (.15, 1.12), (.12, 2.6), (.24, 2.72), (.3, 2.95), (.2, 3.16), (0, 3.24)], 8, PAINT, hk.IRON, x, y)
        bx, by = corners[(i+1) % 4]
        if shows(.12):
            rod('obelisk chain', [(x+(bx-x)*t, y+(by-y)*t, 2.55-.75*(1-(2*t-1)**2)) for t in (j/8 for j in range(9))], .06, PAINT, hk.IRON, 4)


def balustrade(rng):
    """A stone balustrade: turned balusters between a moulded plinth and rail, a pier carrying a planted urn at its left end."""
    ring = f.rect(-12.0, -9.6, -1.2, 1.2)
    slab('balustrade pier foot', f.inset(ring, -.22), 0, .7, hk.STONE, hk.RUSTIC, edge=.1)
    moulded('balustrade pier', ring, [(.16, .7), (.06, .9), (0, 1.05), (0, 4.3), (.08, 4.4), (.1, 4.5), (.3, 4.68), (.3, 5.0), (.2, 5.1),
                                      (-.5, 5.25)], CARVED, DRESSED)
    f.cap('balustrade pier', f.inset(ring, .5), 5.25, CARVED, DRESSED)
    for y, n in ((-1.2, (0, -1)), (1.2, (0, 1))):
        if shows(.3):
            h.wall_quad('balustrade panel', -10.8, y, n, -.72, .72, 1.5, 3.85, .02, CARVED, tuple(v*.74 for v in DRESSED))
            h.wall_quad('balustrade panel', -10.8, y, n, -.6, .6, 1.62, 3.73, .04, CARVED, tuple(v*.96 for v in DRESSED))
    lathe('balustrade urn', [(.62, 5.25), (.62, 5.42), (.30, 5.55), (.26, 5.75), (.55, 5.95), (1.0, 6.45), (1.15, 7.05), (1.0, 7.4), (.88, 7.55),
                             (1.12, 7.75), (1.16, 7.9), (.95, 7.92), (.9, 7.7)], 16,
          CARVED, DRESSED, -10.8, 0, top=False)
    shrub(-10.8, 0, 7.6, .85, 1.6, rng, (.72, .86, .56), leaves=14)
    profile = [(-.9, 0), (-.9, .5), (-.72, .66), (-.66, .9), (.66, .9), (.72, .66), (.9, .5), (.9, 0)]
    h.profile_x('balustrade plinth', profile if shows(.3) else [(-.9, 0), (-.8, .9), (.8, .9), (.9, 0)], -9.6, 12, hk.STONE, hk.RUSTIC)
    rail = [(-.58, 3.98), (-.66, 4.12), (-.92, 4.24), (-1.0, 4.34), (-1.0, 4.54), (-.84, 4.7), (.84, 4.7), (1.0, 4.54), (1.0, 4.34), (.92, 4.24),
            (.66, 4.12), (.58, 3.98)]
    h.profile_x('balustrade rail', rail if shows(.3) else [(-.7, 3.98), (-1.0, 4.3), (-.9, 4.7), (.9, 4.7), (1.0, 4.3), (.7, 3.98)], -9.6, 12, CARVED, DRESSED)
    for i in range(11):
        x = -8.6+2.0*i
        if not LOD:
            for z0, z1 in ((.9, 1.12), (3.76, 3.98)):
                part('baluster block', x-.46, x+.46, -.46, .46, z0, z1, CARVED, DRESSED, omit='bt'[z0 < 2])
        lathe('baluster', [(.36, .9), (.36, 1.12), (.42, 1.22), (.30, 1.36), (.50, 1.85), (.52, 2.05), (.30, 2.75), (.25, 3.2), (.38, 3.4),
                           (.30, 3.52), (.36, 3.98)], 9, CARVED, DRESSED, x, 0, top=False, keep=True)


HERITAGE = {'fountain': fountain, 'street-lamp': street_lamp, 'park-bench': park_bench, 'iron-fence': iron_fence, 'gateway': gateway,
            'bandstand': bandstand, 'obelisk': obelisk, 'balustrade': balustrade}


# -- Civic ------------------------------------------------------------------------------------------

MEMBRANE, CASE = (.66, .70, .74), (.24, .26, .27)  # A flat roof's gravel, dark steel casings.
MAST = (.52, .55, .56)
LAMPLIT = (.90, .86, .74)


def framed(name, x0, x1, z0, z1, y, bar, deep, key, colour, face=-1):
    """A flat frame on a wall facing -y (or +y with `face` 1): four bars `deep` out of it."""
    out = y+face*deep
    a, b = min(y, out), max(y, out)
    omit = 'bk' if face < 0 else 'bf'
    for x, xx, z, zz in ((x0, x1, z1-bar, z1), (x0, x1, z0, z0+bar), (x0, x0+bar, z0+bar, z1-bar), (x1-bar, x1, z0+bar, z1-bar)):
        part(name, x, xx, a, b, z, zz, key, colour, omit=omit)


def bus_shelter(rng):
    """A concrete shelter: a slab roof with a gravel field and domed roof lights on three battered fins, a glazed back in
    steel frames that glows at night, oak benches, a timetable, a lit amber fascia and a route sign."""
    block('shelter stand', -9.2, 9.2, -3.2, 3.5, 0, .3, CAST, CONCRETE_DARK, edge=.08)
    for x in (-8.5, -.45, 7.6):  # The fins, their front edge raked.
        low, high = f.rect(x, x+.9, -1.5, 3.2), f.rect(x, x+.9, -2.7, 3.2)
        add('shelter fin', CAST, CONCRETE, [(*p, .3) for p in low]+[(*p, 8.2) for p in high], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            weights=[.74]*4+[.9]*4)
    roof = f.rect(-9.4, 9.4, -3.6, 3.6)
    slab('shelter roof', roof, 8.2, 9.3, CAST, CONCRETE, edge=.14, foot=.9, top=False)
    lip = f.inset(roof, .14)
    f.frustum('shelter roof lip', lip, 9.3, f.inset(roof, .55), 9.3, CAST, CONCRETE)
    moulded('shelter roof well', f.inset(roof, .55), [(0, 9.3), (-.05, 9.05)], CAST, CONCRETE_DARK)
    f.cap('shelter roof field', f.inset(roof, .6), 9.05, GRANITE, MEMBRANE)
    for x in (-6.3, -2.6, 2.6, 6.3) if LOD < 2 else ():
        lathe('shelter roof light curb', [(1.12, 9.05), (1.12, 9.2), (.95, 9.24)], 16, PAINT, MAST, x, .1, top=False)
        lathe('shelter roof light', [(.98, 9.2), (.86, 9.28), (.5, 9.3), (0, 9.3)], 14, PALE_GLASS, (.78, .86, .86), x, .1)
    soffit = 8.2
    add('shelter soffit', CAST, (.50, .50, .48), [(-9.4, -3.6, soffit), (9.4, -3.6, soffit), (9.4, 3.6, soffit), (-9.4, 3.6, soffit)], [(3, 2, 1, 0)])
    for x0, x1 in ((-7.6, -.45), (.45, 7.6)):
        mid = (x0+x1)/2
        for a, b in ((x0+.14, mid-.07), (mid+.07, x1-.14)):
            pane = [(a, 2.8, 1.3), (b, 2.8, 1.3), (b, 2.8, 7.9), (a, 2.8, 7.9)]
            add('shelter glass', PALE_GLASS, c.TEAL_GLASS, pane, [(0, 1, 2, 3)], light='night')
            add('shelter glass back', PALE_GLASS, c.TEAL_GLASS, [(x, 2.84, z) for x, _, z in pane], [(3, 2, 1, 0)], light='night')
        for a, b, z, zz in ((x0, x1, 1.1, 1.3), (x0, x1, 7.9, 8.2), (x0, x0+.14, 1.3, 7.9), (x1-.14, x1, 1.3, 7.9), (mid-.07, mid+.07, 1.3, 7.9),
                            (x0, x1, 4.5, 4.62)):
            if shows(min(b-a, zz-z)):
                part('shelter glass frame', a, b, 2.66, 2.98, z, zz, PAINT, CASE, omit='b')
        for x in (x0+1.0, x1-1.4):
            part('shelter bench foot', x, x+.4, .9, 2.2, .3, 1.45, CAST, CONCRETE_DARK, omit='bt')
        boards('shelter bench', (x0+.5, .7, 1.75), (x1-x0-1.0, 0, 0), (0, 1, 0), 3, .56, .46, .22, rng, OAK)
    part('shelter timetable', -6.6, -4.9, 2.3, 2.66, 3.0, 6.4, PAINT, CASE, omit='bk')
    glow('shelter sheet', -6.45, -5.05, 2.26, 2.3, 3.2, 6.2, (.80, .80, .74), omit='kb')
    part('shelter fascia frame', -9.1, 9.1, -3.64, -3.6, 8.38, 9.1, PAINT, CASE, omit='bk')
    glow('shelter light', -8.9, 8.9, -3.66, -3.64, 8.5, 8.98, omit='kb')
    # The route sign on the end fin, a litter bin at the other end.
    part('shelter sign case', 8.5, 8.72, -1.6, 1.6, 4.8, 7.8, PAINT, CASE, omit='lb')
    glow('shelter sign', 8.72, 8.76, -1.4, 1.4, 5.0, 7.6, (.30, .44, .44), (.02, .10, .09), omit='lb')
    lathe('shelter bin', [(.52, .3), (.58, 2.3), (.66, 2.35), (.66, 2.55), (.45, 2.6)], 12, PAINT, CASE, -7.0, -1.4, top=False)
    lathe('shelter bin mouth', [(.45, 2.5), (0, 2.4)], 8, PAINT, (.08, .08, .08), -7.0, -1.4)


def concrete_planter(rng):
    """A long concrete trough on a recessed foot, its rim broken, planted with rounded shrubs, grasses and a few blooms."""
    outer, rim = f.rect(-7, 7, -2.2, 2.2), .42
    block('planter foot', -6.6, 6.6, -1.85, 1.85, 0, .35, CAST, (.34, .34, .33), edge=0)
    low = f.rect(-6.85, 6.85, -2.08, 2.08)
    f.frustum('planter', low, .35, outer, .55, CAST, CONCRETE)
    slab('planter', outer, .55, 2.8, CAST, CONCRETE, edge=.12, foot=.80, top=False)
    f.frustum('planter rim', f.inset(outer, .12), 2.8, f.inset(outer, rim), 2.8, CAST, CONCRETE)
    moulded('planter inside', f.inset(outer, rim), [(0, 2.8), (-.02, 2.3)], CAST, CONCRETE_DARK)
    f.cap('planter soil', f.inset(outer, rim), 2.35, MULCH, (.80, .74, .66))
    for x in (-3.5, 0, 3.5):  # The casting's joints.
        for y, way in ((-2.21, -1), (2.21, 1)):
            if shows(.1):
                h.wall_y('planter joint', x-.05, x+.05, y, .6, 2.68, CAST, (.40, .40, .38), way)
    if LOD == 3:  # One mass of green.
        shrub(0, 0, 2.3, 6.4, 2.6, rng, (.62, .72, .50), deep=1.7)
    for x, half, tall, tint in () if LOD == 3 else ((-4.9, 1.35, 2.5, (.78, .90, .60)), (-1.9, 1.15, 1.8, (.62, .74, .52)),
                                                    (1.4, 1.4, 2.6, (.80, .92, .60)), (4.8, 1.25, 2.0, (.66, .78, .52))):
        shrub(x+rng.uniform(-.2, .2), rng.uniform(-.2, .2), 2.3, half, tall, rng, tint, leaves=22)
    for x in (-3.4, -.3, 3.1, 6.0):
        for i in range((5, 3, 0, 0)[LOD]):
            u.tilted(u.SPIKE, (.80, .92, .66), x, rng.uniform(-.9, .9), 2.3, .9, 1.4, math.tau*i/5+x, math.radians(rng.uniform(18, 48)))
        blooms(x, -.7, 2.9, .9, rng, (.92, .82, .60), 4, .6)


def bollards(rng):
    """A row of five concrete bollards on cast feet, a lit ring in the neck under each steel cap."""
    for i in range(5):
        x = -8+4*i
        lathe('bollard', [(.72, 0), (.72, .14), (.60, .20), (.57, 2.45), (.52, 2.52)], 16, CAST, CONCRETE, x, top=LOD > 1, keep=True)
        lathe('bollard light', [(.50, 2.5), (.50, 2.88)], 16, PAINT, AMBER, x, top=False, light='night', keep=LOD < 3)
        lathe('bollard head', [(.50, 2.84), (.62, 2.88), (.62, 3.12), (.54, 3.24), (.28, 3.3), (0, 3.31)], 16, PAINT, CASE, x, keep=True)


def mast_light(rng):
    """A street light: a tapered steel mast with a door and collars, bolted to a concrete foot, swept over into an arm
    that carries a flat head, its lens hanging lit below it."""
    block('light foot', -1.1, 1.1, -1.1, 1.1, 0, 1.0, CAST, CONCRETE_DARK, edge=.14, corner=.2)
    lathe('light flange', [(.82, 1.0), (.82, 1.16), (.60, 1.18)], 12, PAINT, CASE)
    for a in range(4):
        dx, dy = .66*math.cos(math.radians(45+90*a)), .66*math.sin(math.radians(45+90*a))
        lathe('light bolt', [(.09, 1.16), (.09, 1.36), (0, 1.38)], 6, PAINT, MAST, dx, dy)
    lathe('light mast', [(.56, 1.18 if LOD < 3 else 0), (.56, 3.4), (.48, 3.5), (.32, 15.4), (.27, 15.5)], 12, PAINT, MAST, start=45*(LOD > 1),
          top=False, keep=.5)
    lathe('light collar', [(.42, 9.2), (.42, 9.45)], 12, PAINT, CASE, top=False)
    part('light door', -.2, .2, -.60, -.5, 1.7, 3.0, PAINT, CASE, omit='bk')
    arm = [(0, 0, 15.4), (0, -.10, 16.3), (0, -.55, 17.1), (0, -1.4, 17.6), (0, -2.6, 17.78), (0, -4.0, 17.72)]
    rod('light arm', arm, .25, PAINT, MAST, 8, keep=.15)
    head = [(-.55, -3.4), (.55, -3.4), (1.0, -4.3), (1.0, -6.1), (.55, -6.6), (-.55, -6.6), (-1.0, -6.1), (-1.0, -4.3)][::-1]
    ring = head if f.cross((head[1][0]-head[0][0], head[1][1]-head[0][1]), (head[2][0]-head[1][0], head[2][1]-head[1][1])) > 0 else head[::-1]
    moulded('light head', ring, [(-.12, 17.32), (0, 17.45), (0, 17.68), (-.22, 17.94)], PAINT, (.42, .44, .45))
    f.cap('light head', f.inset(ring, .22), 17.94, PAINT, (.42, .44, .45))
    for y in (-4.6, -5.1, -5.6):  # Cooling fins over the lamps.
        if shows(.12):
            part('light fin', -.6, .6, y-.06, y+.06, 17.9, 18.0, PAINT, CASE, omit='b')
    glow('light lens', -.72, .72, -6.2, -3.9, 17.16, 17.34, LAMPLIT, omit='t')


def kiosk(rng):
    """A concrete kiosk: a serving hatch open on its lit shelves under a rolled shutter, a steel counter, a ribbed canopy with
    a lit fascia, a sign box, a door under a lamp, a louvre, and an air conditioner on its gravel roof."""
    body = f.rect(-5.0, 5.0, -3.6, 3.6)
    block('kiosk plinth', -5.12, 5.12, -3.72, 3.6, 0, .9, CAST, CONCRETE_DARK, edge=.12)
    # Its walls, the front one round the hatch.
    x0, x1, sill, head = -3.8, 3.8, 3.2, 6.9
    for a, b in ((1, 2), (2, 3), (3, 0)):
        h.grid_wall('kiosk wall', body[a], body[b], .9, 9.0, 10, 2.7, CONCRETE, PANELS, shade=(.86, 1))
    for a, b, z, zz in ((-5.0, x0, .9, 9.0), (x1, 5.0, .9, 9.0), (x0, x1, .9, sill), (x0, x1, head, 9.0)):
        h.wall_y('kiosk wall', a, b, -3.6, z, zz, PANELS, CONCRETE)
    deep = -2.0
    for quad, way in (([(x0, -3.6, sill), (x0, deep, sill), (x0, deep, head), (x0, -3.6, head)], (1, 0, 0)),
                      ([(x1, -3.6, sill), (x1, deep, sill), (x1, deep, head), (x1, -3.6, head)], (-1, 0, 0)),
                      ([(x0, -3.6, sill), (x1, -3.6, sill), (x1, deep, sill), (x0, deep, sill)], (0, 0, 1))):
        facing('kiosk hatch', PAINT, (.44, .42, .38), quad, way)
    add('kiosk shelves', PAINT, ik.WARM_ROOM, [(x0, deep, sill), (x1, deep, sill), (x1, deep, head), (x0, deep, head)], [(0, 1, 2, 3)], light=ik.SHOP_GLOW)
    for z in (4.3, 5.4):
        if shows(.12):
            part('kiosk shelf', x0, x1, deep-.7, deep, z, z+.1, PAINT, (.60, .58, .54), omit='bklr')
            x = x0+.3
            while x < x1-.5 and shows(.3):
                w, tall = rng.uniform(.3, .6)*(1, 2.4)[min(LOD, 1)], rng.uniform(.4, .85)
                part('kiosk goods', x, x+w, deep-.55, deep-.15, z+.1, z+.1+tall, PAINT,
                     rng.choice(((.52, .24, .18), (.62, .54, .34), (.24, .36, .40), (.70, .68, .62))),
                       omit='bk')
                x += w+rng.uniform(.06, .3)
    part('kiosk shutter box', x0-.2, x1+.2, -3.95, -3.6, 6.9, 7.7, PAINT, CASE, omit='bk')
    h.wall_y('kiosk shutter', x0, x1, -3.5, 6.3, 6.95, SLATS, c.SHUTTER)
    block('kiosk counter', -4.2, 4.2, -4.5, -2.3, 2.95, 3.2, STEEL, (.62, .64, .65), edge=.06)
    for x in (-3.4, 0, 3.4):
        if shows(.2):
            facing('kiosk counter bracket', PAINT, CASE, [(x-.1, -3.6, 2.95), (x-.1, -4.3, 2.95), (x-.1, -3.6, 2.1)], (-1, 0, 0))
            facing('kiosk counter bracket', PAINT, CASE, [(x+.1, -3.6, 2.95), (x+.1, -4.3, 2.95), (x+.1, -3.6, 2.1)], (1, 0, 0))
            facing('kiosk counter bracket', PAINT, CASE, [(x-.1, -4.3, 2.95), (x+.1, -4.3, 2.95), (x+.1, -3.6, 2.1), (x-.1, -3.6, 2.1)], (0, -1, -1))
    for x in (-4.9, 4.0):  # The price boards beside the hatch.
        glow('kiosk board', x, x+.9, -3.68, -3.6, 3.8, 6.2, (.74, .72, .64), omit='kb')
    # The canopy: a slab on ribs, its front edge a lit box.
    canopy = f.rect(-6.0, 6.0, -6.5, -3.4)
    slab('kiosk canopy', canopy, 8.3, 9.0, CAST, CONCRETE, edge=.12, foot=.88)
    for x in (-5.0, -2.5, 0, 2.5, 5.0):
        if shows(.3):
            h.profile_x('kiosk canopy rib', [(-3.6, 7.6), (-6.2, 8.1), (-6.2, 8.3), (-3.6, 8.3)], x-.15, x+.15, CAST, CONCRETE_DARK)
    part('kiosk fascia', -5.9, 5.9, -6.62, -6.5, 8.24, 8.96, PAINT, CASE, omit='k')
    cuboid('kiosk light', -5.7, 5.7, -6.66, -6.62, 8.36, 8.84, PAINT, AMBER, light='night', omit='kb' if not LOD else 'kbtlr')
    # The roof: a coping round gravel, the sign box, the plant.
    f.frustum('kiosk coping', f.inset(body, -.1), 8.7, f.inset(body, -.1), 9.25, CAST, CONCRETE)
    f.frustum('kiosk coping', f.inset(body, -.1), 9.25, f.inset(body, .45), 9.3, CAST, CONCRETE)
    moulded('kiosk roof edge', f.inset(body, .45), [(0, 9.3), (-.02, 9.0)], CAST, CONCRETE_DARK)
    f.cap('kiosk roof', f.inset(body, .45), 9.02, GRANITE, MEMBRANE)
    part('kiosk sign case', -4.7, 4.7, -3.9, -3.3, 9.1, 10.4, PAINT, CASE, omit='b')
    glow('kiosk sign', -4.5, 4.5, -3.96, -3.9, 9.25, 10.25, (.30, .44, .44), (.02, .10, .09), omit='kb')
    for x in (-3.6, 3.6):
        rod('kiosk sign stay', [(x, -3.3, 10.0), (x, -1.9, 9.05)], .08, PAINT, CASE, 4)
    block('kiosk air conditioner', .6, 3.6, -.2, 1.9, 9.15, 10.3, PAINT, (.66, .67, .64), edge=.1, corner=.1)
    lathe('kiosk fan', [(.8, 10.3), (.8, 10.36), (.68, 10.36), (.66, 10.31), (0, 10.31)], 16, PAINT, (.13, .14, .14), 1.7, .85)
    for i in range(4):
        if shows(.12):
            a = math.radians(45*i)
            rod('kiosk fan guard', [(1.7-.7*math.cos(a), .85-.7*math.sin(a), 10.36), (1.7+.7*math.cos(a), .85+.7*math.sin(a), 10.36)], .035, PAINT, MAST, 3)
    lathe('kiosk vent', [(.28, 9.0), (.28, 9.8), (.46, 9.85), (.46, 10.0), (0, 10.2)], 10, PAINT, MAST, -3.4, 1.8)
    # The door at its side: a frame, a leaf with its handle, a step, a lamp over it.
    x = 5.0
    for y0, y1, z0, z1 in ((-1.85, -1.6, .9, 6.9), (1.2, 1.45, .9, 6.9), (-1.6, 1.2, 6.6, 6.9)):
        part('kiosk door frame', x, x+.14, y0, y1, z0, z1, PAINT, CASE, omit='bl')
    h.wall_x('kiosk door', x+.05, -1.6, 1.2, .9, 6.6, PAINT, (.36, .42, .42))
    part('kiosk door handle', x+.05, x+.2, .75, .85, 3.4, 4.2, STEEL, MAST, omit='bl')
    h.wall_x('kiosk door kickplate', x+.08, -1.4, 1.0, 1.0, 1.7, STEEL, MAST)
    block('kiosk step', x, 6.0, -1.7, 1.3, 0, .8, CAST, CONCRETE_DARK, edge=.1)
    part('kiosk door lamp case', x, x+.45, -.7, .3, 7.3, 7.55, PAINT, CASE, omit='bl')
    glow('kiosk door lamp', x, x+.4, -.6, .2, 7.05, 7.3, LAMPLIT, omit='tl')
    # Its back: a louvre in a steel frame, a cabinet, a downpipe.
    framed('kiosk louvre frame', -3.2, 1.8, 4.6, 7.7, 3.6, .2, .12, PAINT, CASE, 1)
    h.wall_y('kiosk louvre', -3.0, 1.6, 3.62, 4.8, 7.5, SLATS, h.LOUVRE, 1)
    rod('kiosk downpipe', [(4.3, 3.62, 9.0), (4.3, 3.62, .3)], .16, PAINT, MAST, 6)


def plaza_bench(rng):
    """A concrete bench: oak boards on a seat cantilevered out of a board-marked wall, boards at its back, a strip of light
    under its front edge."""
    block('bench wall', -5.0, 5.0, .68, 1.4, 0, 3.6, PANELS, CONCRETE, edge=.13, corner=.13)
    if LOD < 3:
        block('bench foot', -4.3, 4.3, -.6, .7, 0, 1.25, CAST, (.40, .40, .38), edge=0)
    block('bench seat', -5.0, 5.0, -1.6, .7, 1.2, 1.68, CAST, CONCRETE, edge=.1, corner=.12)
    boards('bench slat', (-4.75, -1.46, 1.84), (9.5, 0, 0), (0, 1, 0), 4, .53, .45, .16, rng, OAK)
    boards('bench back', (-4.75, .52, 2.28), (9.5, 0, 0), (0, 0, 1), 2, .56, .46, .17, rng, OAK, out=(0, -1, .2))
    for x in (-3.2, 0, 3.2):
        if shows(.16):
            part('bench bracket', x-.08, x+.08, .52, .69, 2.1, 3.45, PAINT, CASE, omit='bk')
    glow('bench light', -4.6, 4.6, -1.5, -1.3, 1.02, 1.2, omit='tkb')


def monolith(rng):
    """A plaza's monolith: two leaning slabs of cast concrete, ribbed on their broad faces and tied by bronze pins, on a
    stepped plinth with a bed of stone at their feet, amber lights in its rim."""
    block('monolith step', -4.6, 4.6, -3.4, 3.4, 0, .42, CAST, CONCRETE_DARK, edge=.1)
    rim = f.rect(-4.25, 4.25, -3.05, 3.05)
    if LOD < 3:
        slab('monolith plinth', rim, .42, .85, CAST, CONCRETE, edge=.1, top=False)
        f.frustum('monolith plinth', f.inset(rim, .1), .85, f.inset(rim, .5), .85, CAST, CONCRETE)
    f.cap('monolith bed', f.inset(rim, .5), .72, 'terrain/surfaces/rock-floor', (.86, .84, .80))
    for x0, x1, lean, tall, tone in ((-3.4, -.6, 1.0, 17.0, 1.0), (.6, 3.4, -1.4, 13.0, .92)):
        cut, colour = .22, tuple(v*tone for v in CONCRETE)
        low = [(x0+cut, -2.2), (x1-cut, -2.2), (x1, -2.2+cut), (x1, 2.2-cut), (x1-cut, 2.2), (x0+cut, 2.2), (x0, 2.2-cut), (x0, -2.2+cut)] if shows(cut) \
            else f.rect(x0, x1, -2.2, 2.2)
        at = lambda t, inset=0.0: [(x+lean*t, y*(1-.2*t)) for x, y in (f.inset(low, inset) if inset else low)]
        n, stops = len(low), (0, .06, .5, 1) if LOD < 2 else (0, 1)
        brow = .16 if shows(.3) else 0  # Its head's broken edge.
        z = lambda t: .7+(tall-brow-.7)*t
        verts = [(*p, z(t)) for t in stops for p in at(t)]
        faces = [(q*n+i, q*n+(i+1) % n, (q+1)*n+(i+1) % n, (q+1)*n+i) for q in range(len(stops)-1) for i in range(n)]
        add('monolith', PANELS, colour, verts, faces, weights=[w for t in stops for w in [.66+.34*min(1, t*3+.1)]*n])
        if brow:
            f.frustum('monolith head', at(1), tall-brow, at(1, brow), tall, CAST, colour)
        f.cap('monolith head', at(1, brow), tall, CAST, colour)
        for side in (-1, 1):  # The ribs, tapering and leaning with the face they stand on.
            for i in range(6):
                u0 = x0+.42+(x1-x0-.84)*(i+.18)/6
                u1 = x0+.42+(x1-x0-.84)*(i+.82)/6
                if not shows(u1-u0):
                    continue
                foot, head = .08, .955
                y = lambda t, out: side*(2.2*(1-.2*t)+out)
                p = [(u0+lean*foot, y(foot, 0), z(foot)), (u1+lean*foot, y(foot, 0), z(foot)), (u1+lean*head, y(head, 0), z(head)),
                     (u0+lean*head, y(head, 0), z(head))]
                q = [(u0+.07+lean*foot, y(foot, .16), z(foot)+.1), (u1-.07+lean*foot, y(foot, .16), z(foot)+.1),
                     (u1-.07+lean*head, y(head, .16), z(head)-.1), (u0+.07+lean*head, y(head, .16), z(head)-.1)]
                facing('monolith rib', PANELS, colour, q, (0, side, 0))
                for a, way in ((0, (0, side*.2, -1)), (1, (1, 0, 0)), (2, (0, side*.2, 1)), (3, (-1, 0, 0))):
                    b = (a+1) % 4
                    if LOD < 1 or a % 2:
                        facing('monolith rib', PANELS, tuple(v*.86 for v in colour), [p[a], p[b], q[b], q[a]], way)
    for y in (-1.0, 1.0):  # Bronze pins tie the slabs where they part.
        rod('monolith tie', [(-.9, y, 4.6), (1.0, y, 4.6)], .14, PAINT, ik.BRONZE, 8)
    for x in (-3.4, 0.0, 3.4):
        for y in (-2.78, 2.78):
            if not LOD:
                part('monolith lamp case', x-.4, x+.4, y-.2, y+.2, .85, 1.0, PAINT, CASE, omit='b')
            glow('monolith light', x-.28, x+.28, y-.12, y+.12, 1.0, 1.05, omit='b' if not LOD else 'bflrk')


CIVIC = {'bus-shelter': bus_shelter, 'planter': concrete_planter, 'bollards': bollards, 'street-light': mast_light, 'kiosk': kiosk,
         'bench': plaza_bench, 'monolith': monolith}


# -- Utopia -----------------------------------------------------------------------------------------

WHITE, SHADE = k.STONE_TINT, k.STONE_SHADE
DECKING = (1, .84, .66)  # The buildings' pale oak.
BLOOM = ((.86, .60, .66), (.92, .84, .56), (.94, .93, .88), (.70, .60, .82))
GREENS = ((.74, .86, .56), (.62, .76, .50), (.84, .92, .60), (.70, .84, .62))
WARM_GLASS = (.70, .64, .52)


def oval(half_x, half_y, count):
    """An oval's outline, as many points as it needs at this level."""
    return [(half_x*math.cos(a), half_y*math.sin(a)) for n in (4*math.ceil(sides(max(half_x, half_y), count)/4),) for a in (math.tau*i/n for i in range(n))]


def kerb(name, ring, tall, wide, inside):
    """A white kerb round an outline: its foot set back, its lip rounded, down inside to the height `inside`."""
    if not shows(.3):
        return moulded(name, ring, [(-.05, 0), (-.02, tall), (-wide, tall), (-wide, inside)][:4 if LOD < 3 else 3], u.STONE, WHITE, whole=True)
    moulded(name, ring, [(-.14, 0), (-.14, .16), (0, .24), (0, tall-.2), (-.07, tall-.06), (-.2, tall), (-wide+.15, tall), (-wide, tall-.1),
                         (-wide, inside)], u.STONE, WHITE)


def drift(spots, z, rng, tall):
    """Planting in drifts: low shrubs at (x, y, half) spots, every other one in flower."""
    for i, (x, y, half) in enumerate(spots):
        high = tall*rng.uniform(.75, 1)
        shrub(x, y, z, half, high, rng, GREENS[i % 4], leaves=10)
        if i % 2 == 0:
            blooms(x, y, z+high*.8, half*.75, rng, BLOOM[i//2 % 4], 7, .62)


def garden_pavilion(rng):
    """A round garden pavilion: two steps, a ring of flared columns under a smooth dome with a ribbed glass eye, curved screens of
    warm glass in three of its bays, a curved bench, a planted bed at its middle."""
    lathe('pavilion floor', [(10.4, 0), (10.4, .32), (10.3, .4), (9.9, .4), (9.9, .72), (9.8, .8)], 48, u.STONE, WHITE)
    if LOD < 2:
        f.cap('pavilion paving', f.regular(0, 0, 9.2, sides(9.2, 48)), .82, u.STONE, SHADE)
    for i in range(8):
        a = math.radians(22.5+45*i)
        lathe('pavilion column', [(.72, .8), (.70, 1.0), (.42, 1.35), (.36, 3.0), (.36, 7.6), (.46, 8.8), (.78, 9.6), (1.25, 10.1)], 10, u.STONE,
              WHITE, 8.4*math.cos(a), 8.4*math.sin(a), top=False, keep=True)
    lathe('pavilion soffit', [(2.6, 10.6), (9.8, 10.05), (10.4, 10.12)][::-1], 48, u.STONE, SHADE, top=False)
    lathe('pavilion roof', [(10.35, 10.1), (10.6, 10.25), (10.6, 10.5), (10.45, 10.68), (8.9, 11.45), (7.2, 12.15), (5.4, 12.72), (3.7, 13.08),
                            (3.15, 13.12), (3.15, 13.34), (3.0, 13.4), (2.75, 13.4), (2.7, 13.2)],
          48, u.STONE, WHITE, top=False)
    if not LOD:  # The shell's joints.
        shell = [(10.45, 10.68), (8.9, 11.45), (7.2, 12.15), (5.4, 12.72), (3.7, 13.08), (3.18, 13.12)]
        for i in range(16):
            a = math.radians(22.5*i+7.5)
            way, side = (math.cos(a), math.sin(a)), (-math.sin(a)*.04, math.cos(a)*.04)
            strip = [(r*way[0]+e*side[0], r*way[1]+e*side[1], z+.02) for r, z in shell for e in (-1, 1)]
            add('pavilion joint', PAINT, (.62, .61, .58), strip, [(2*j, 2*j+2, 2*j+3, 2*j+1)[::-1] for j in range(len(shell)-1)])
    eye = [(2.75, 13.22), (2.1, 13.52), (1.2, 13.74), (0, 13.82)]
    lathe('pavilion eye', eye, 16, PALE_GLASS, (.94, .94, .80), light='night')
    for i in range(8):
        a = math.radians(45*i)
        rod('pavilion eye rib', [(r*math.cos(a), r*math.sin(a), z+.03) for r, z in eye], .07, PAINT, u.FRAME_TINT, 3)
    for bay in (0, 3, 5):  # Screens in three bays round the ring: one faces every view.
        a0, a1 = 22.5+45*bay+3.5, 67.5+45*bay-3.5
        arced('pavilion glass', [(8.36, .8), (8.44, .8), (8.44, 9.4), (8.36, 9.4)], a0, a1, 48, PAINT, WARM_GLASS, light='night')
        for z, tall in ((.8, .3), (6.6, .16), (9.3, .3)):
            if shows(tall):
                arced('pavilion glass frame', [(8.24, z), (8.56, z), (8.56, z+tall), (8.24, z+tall)], a0, a1, 48, PAINT, u.FRAME_TINT)
        for i in range(5):
            if shows(.2):
                a = math.radians(a0+(a1-a0)*i/4)
                lathe('pavilion glass frame', [(.17, .8), (.17, 9.5)], 4, PAINT, u.FRAME_TINT, 8.4*math.cos(a), 8.4*math.sin(a), 45, top=False)
    arced('pavilion bench', [(6.2, .8), (6.2, 1.9), (6.05, 2.05), (6.05, 2.25), (7.7, 2.25), (7.7, 2.05), (7.5, 1.9),
                             (7.5, .8)] if shows(.3) else [(6.05, .8), (6.05, 2.25), (7.7, 2.25), (7.7, .8)],
          40, 140, 48, u.STONE, WHITE)
    arced('pavilion bench slats', [(6.2, 2.25), (6.2, 2.4), (7.5, 2.4), (7.5, 2.25)], 41, 139, 48, PLANK, DECKING)
    lathe('pavilion bed', [(2.6, .8), (2.7, 1.5), (2.6, 1.6), (2.3, 1.6), (2.25, 1.45)], 32, u.STONE, WHITE)
    drift(((0, 0, 1.5), (1.3, .7, .9), (-1.1, .9, .9), (.1, -1.3, .9)), 1.4, rng, 2.2)


def pergola(rng):
    """A white pergola: six posts flaring into two long beams with cut ends, shaped slats over them, oak benches between the
    posts on one side, climbers up two corners and over the slats."""
    for x in (-8, 0, 8):
        for y in (-3.6, 3.6):
            ring = f.rect(x-.36, x+.36, y-.36, y+.36)
            block('pergola foot', x-.7, x+.7, y-.7, y+.7, 0, .45, u.STONE, SHADE, edge=.1)
            moulded('pergola post', ring, [(.1, .45), (0, .75), (0, 7.6), (.12, 8.4), (.34, 9.0)], u.STONE, WHITE)
            if shows(.5):
                part('pergola shoe', x-.42, x+.42, y-.42, y+.42, .45, .7, PAINT, u.FRAME_TINT, omit='b')
    ends = lambda half, z0, z1, cut: [(-half, z1-.18), (-half+cut, z0), (half-cut, z0), (half, z1-.18), (half, z1), (-half, z1)]
    for y in (-3.6, 3.6):
        for off in (-.3, .3) if LOD < 2 else (0,):  # A pair of beams, one either side of the posts' heads.
            half = .15 if LOD < 2 else .42
            profile_y('pergola beam', ends(9.4, 8.9, 9.65, .7), y+off-half, y+off+half, u.STONE, WHITE)
    count = 17 if LOD < 2 else 9
    for i in range(count):
        x, half = -8.96+17.92*i/(count-1), .15 if LOD < 2 else .24
        h.profile_x('pergola slat', ends(4.6, 9.6, 10.18, .5), x-half, x+half, u.STONE, SHADE)
    for x0 in (-7.0, 1.0):
        for x in (x0+.6, x0+4.8):
            block('pergola bench foot', x, x+.7, 3.0, 4.2, 0, 1.2, u.STONE, SHADE, edge=0)
        boards('pergola bench', (x0, 2.85, 1.42), (6.0, 0, 0), (0, 1, 0), 3, .52, .45, .22, rng, DECKING)
    for x, y, way in ((8, 3.6, -1), (-8, -3.6, 1)):  # The climbers: up a post, over the slats beside it.
        shrub(x, y-.25*math.copysign(1, y), 0, .95, 1.4, rng, GREENS[1], leaves=10)
        for i in range((7, 4, 0)[min(LOD, 2)]):
            z, high = (.8+1.15*i, 2.3) if not LOD else (.8+2.0*i, 2.6)
            shrub(x+.12*math.cos(2.4*i), y+.12*math.sin(2.4*i), z, .74+.1*(i % 2), high, rng, GREENS[1], leaves=9)
        for i, (dx, dy, half) in enumerate(((.7, -.5, .95), (1.9, -.8, 1.0), (3.1, -.5, .85), (1.1, -2.0, .85), (4.3, -.7, .7))):
            at = x+way*dx, y+(dy if y > 0 else -dy)
            shrub(*at, 9.45, half, .66, rng, GREENS[i % 3], leaves=8)
            if i % 2:
                blooms(*at, 9.85, half*.6, rng, BLOOM[3], 5, .5)


def reflecting_pool(rng):
    """A long oval pool: a white kerb with a rounded lip on a recessed foot, a coping of darker stone inside it, still water, lilies
    at one end."""
    ring = oval(13, 6.5, 56)
    kerb('pool kerb', ring, 1.2, .95, .8)
    inner = f.inset(ring, .95)
    f.frustum('pool ledge', inner, .86, f.inset(inner, .5), .86, u.STONE, (.62, .62, .60))
    water('pool', f.inset(inner, .5), .82)
    lilies(-7.6, .6, .82, 2.2, 10, rng)
    lilies(7.9, -1.4, .82, 1.1, 4, rng)


def flower_bed(rng):
    """A raised oval bed: a white kerb with a rounded lip on a recessed foot, low shrubs and grasses in drifts, in flower."""
    ring = oval(8, 3.6, 40)
    kerb('bed kerb', ring, 1.15, .62, .8)
    f.cap('bed soil', f.inset(ring, .62), .92, MULCH, (.72, .66, .58))
    if LOD == 3:  # One mass of green.
        return shrub(0, 0, .9, 6.6, .95, rng, tuple(v*.8 for v in GREENS[0]), deep=2.5)
    drift(((-5.5, .1, 1.3), (-3.8, 1.1, 1.2), (-3.6, -1.0, 1.3), (-1.8, .3, 1.35), (-.3, 1.5, 1.15), (-.2, -1.4, 1.2), (1.5, .3, 1.4),
           (3.1, -1.2, 1.2), (3.2, 1.15, 1.25), (4.9, .1, 1.3)), .85, rng, 1.12)
    for x, y in ((-6.6, -.1), (-1.9, -1.9), (-2.1, 2.0), (1.5, -2.0), (1.4, 2.1), (6.3, .1)) if LOD < 2 else ():  # Low edging between them.
        shrub(x, y, .85, .75, .6, rng, GREENS[2], leaves=7)


def ring_garden(rng):
    """A round lawn in a white kerb, drifts of flowers round a shrub at its middle, inside a floating ring of a bench with oak
    slats, open at its front, a line of light under its edge."""
    lawn = f.regular(0, 0, 6.9, sides(6.9, 48))
    kerb('garden kerb', lawn, .75, .5, .5)
    f.cap('garden lawn', f.inset(lawn, .5), .58, u.TURF, (.78, .90, .66))
    spots = [(0, 0, 1.7)]+[(3.2*math.cos(a), 3.2*math.sin(a), half) for a,
                           half in zip((math.tau*i/9+.3 for i in range(9)), (1.2, .95, 1.1, .9, 1.2, 1.0, .95, 1.15, .9))]
    shrub(0, 0, .55, 1.8, 2.15 if LOD < 2 else 2.5, rng, GREENS[1], leaves=18)
    drift(spots[1:], .55, rng, 1.25)
    arced('garden bench foot', [(8.2, 0), (8.2, 1.15), (9.4, 1.15), (9.4, 0)], -58, 238, 64, u.STONE, SHADE)
    section = [(7.8, 1.2), (7.8, 1.62), (7.95, 1.78), (9.65, 1.78), (9.8, 1.62), (9.8, 1.2)] if shows(.2) else [(7.8, 1.1), (7.8, 1.78), (9.8, 1.78),
                                                                                                                (9.8, 1.1)]
    arced('garden bench', section, -62, 242, 64, u.STONE, WHITE)
    for r in (8.1, 8.52, 8.94, 9.36) if LOD < 2 else ():
        half = .17
        for a in (-58, -8, 42, 92, 142, 192) if not LOD else (-58,):  # Slats in six lengths.
            arced('garden bench slat', [(r-half, 1.76), (r-half, 1.88), (r+half, 1.88), (r+half, 1.76)], a, a+46.4 if not LOD else 238, 64, PLANK, DECKING)
    if LOD == 2:
        arced('garden bench slat', [(8.0, 1.7), (8.0, 1.86), (9.5, 1.86), (9.5, 1.7)], -58, 238, 64, PLANK, DECKING)
    if shows(.3):
        arced('garden bench light', [(9.42, .86), (9.42, 1.1), (9.5, 1.1), (9.5, .86)], -56, 236, 64, PAINT, AMBER, light='night')


def curved_bench(rng):
    """A white stone bench on a quarter circle: seat and back cast in one, floating on a recessed foot over a line of light, oak
    slats on its seat."""
    arced('bench foot', [(7.6, 0), (7.6, 1.2), (8.6, 1.2), (8.6, 0)], 230, 310, 72, u.STONE, SHADE, cy=9)
    section = [(7.0, 1.25), (7.0, 1.55), (7.13, 1.7), (8.45, 1.7), (8.58, 1.85), (8.66, 3.05), (8.76, 3.2), (8.9, 3.2), (9.0, 3.08), (9.0, 1.4), (8.85, 1.25)]
    arced('bench seat', section if shows(.2) else [(7.0, 1.25), (7.0, 1.7), (8.5, 1.7), (8.66, 3.2), (9.0, 3.2), (9.0, 1.25)], 225, 315, 72, u.STONE,
          WHITE, cy=9)
    for r in (7.28, 7.66, 8.04) if LOD < 2 else ():
        arced('bench slat', [(r, 1.68), (r, 1.84), (r+.31, 1.84), (r+.31, 1.68)], 226.5, 313.5, 72, PLANK, DECKING, cy=9)
    if LOD > 1:
        arced('bench slat', [(7.25, 1.6), (7.25, 1.84), (8.35, 1.84), (8.35, 1.6)], 226.5, 313.5, 72, PLANK, DECKING, cy=9)
    if shows(.2):
        arced('bench light', [(8.6, .92), (8.6, 1.14), (8.68, 1.14), (8.68, .92)], 231, 309, 72, PAINT, AMBER, cy=9, light='night')


def light_column(rng):
    """A slim white column flaring from a round foot, its head a band of warm light behind fins under a rounded cap."""
    lathe('column', [(.8, 0), (.8, .16), (.72, .26), (.5, .5), (.42, 1.2), (.38, 5.0), (.42, 8.0), (.56, 8.8), (.62, 9.0), (.5, 9.05)], 20, u.STONE,
          WHITE, keep=.5)
    lathe('column light', [(.46, 9.0), (.46, 10.95)], 16, PAINT, (.90, .84, .70), top=False, light='night', keep=True)
    for i in range(10):
        a = math.tau*i/10
        if shows(.12):
            lathe('column fin', [(.05, 9.0), (.05, 11.0)], 4, PAINT, u.FIN, .56*math.cos(a), .56*math.sin(a), 45+36*i, top=False)
    lathe('column cap', [(.6, 10.92), (.78, 11.0), (.8, 11.16), (.68, 11.32), (.3, 11.4), (0, 11.4)], 20, u.STONE, WHITE, keep=True)


UTOPIA = {'garden-pavilion': garden_pavilion, 'pergola': pergola, 'reflecting-pool': reflecting_pool, 'flower-bed': flower_bed,
          'ring-garden': ring_garden, 'curved-bench': curved_bench, 'light-column': light_column}


LOOKS = {'imperial': (IMPERIAL, ib.finish), 'heritage': (HERITAGE, hb.finish), 'civic': (CIVIC, None), 'utopia': (UTOPIA, None)}


def box_of(level):
    """An exported level's lowest and highest corner."""
    rows = np.concatenate([np.reshape(mesh['vertices'], (-1, 12))[:, :3] for mesh in level['meshes']])
    return rows.min(axis=0), rows.max(axis=0)


def build(look, name):
    """Writes one prop in its levels."""
    global LOD, PIXEL
    props, finish = LOOKS[look]
    levels, LOD, PIXEL = {}, 0, 0.0

    def finished(obj):
        if finish:
            finish(obj)
        crafted(obj)
    while not levels or LOD < (4 if small else 3):
        kb.build_scene(name, lambda: props[name](random.Random(sum(map(ord, look+name)))), finished, lambda obj: False)
        levels[LOD] = shared.export_model(shared.objects, f'{name}-lod{LOD}', level=LOD, exact=True)
        if not LOD:
            low, high = box_of(levels[0])
            small = np.linalg.norm(high-low) < SMALL
        PIXEL = max(high-low)/(*SWITCHES, 1)[LOD]
        LOD += 1
    for level in levels.values():
        for material in level['materials']:
            for texture in material.get('textures', ()):
                # The exporter names textures from a building's folder; a prop's lies two under models/board.
                texture['filename'] = texture['filename'].replace('../../board/textures/', '../../textures/')
    triangles = [sum(len(part['indices'])//3 for mesh in level['meshes'] for part in mesh['parts']) for level in levels.values()]
    assert triangles[0] <= LIMIT, (look, name, triangles)
    folder = SCENERY/look
    folder.mkdir(parents=True, exist_ok=True)
    write_glb(folder/(name+'.glb'), levels=levels)
    print('RESULT', look, name, 'triangles', *triangles, 'box', *(high-low).round(2),
          'far boxes', *(max(abs(np.concatenate(box_of(level))-np.concatenate((low, high)))/max(high-low)).round(3) for level in levels.values()))


if __name__ == '__main__' and '--' in sys.argv:
    wanted = sys.argv[sys.argv.index('--')+1:]
    for look, (props, _) in LOOKS.items():
        for name in props:
            if not wanted or look in wanted or f'{look}/{name}' in wanted:
                build(look, name)
