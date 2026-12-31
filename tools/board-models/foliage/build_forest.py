"""Export forest.blend with Blender: --background --python build_forest.py -- [--out BOARD] [names].

One editable set of branch curves and attached foliage sprays supplies all three mesh levels.
The lower levels retain the woody scaffold and spatially distributed crown samples; they never regrow a tree.
A species with a winter form is written twice: in leaf, and as `<name>-snow` on the same branches, bare, with fine
twigs at their ends and thin strips of snow along them (`winter`). The fourth level is written with the others. Palms, orchards and conifers use their
existing exporters. No authoring addon is required to rebuild this file.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import interpolate_bezier

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'tools')]
from build_trees import materials, noise, snow_cap, snow_uv
from glb_geometry import read_glb, write_glb
from prepare_tree_lods import billboard

BOARD = ROOT / 'data/models/board'
MANIFEST = ROOT / 'tools/board-models/manifest.json'
SOURCE = HERE / 'sources/forest.blend'
# A leaf card is one face, but counts for the two sides that the game draws of it.
BUDGETS = (32000, 10000, 2600)
# The bare winter crown per level: its thickest branches and their least radius, its fans of `twigs`, their radius and
# shade, and the fans that carry snow with its half width. Lengths are board units of the finished tree; a shrub takes
# fewer. A far twig is thicker and paler: thinner than a pixel, a dark one breaks up into specks on the snow.
WINTER = (dict(branches=600, least=.045, fans=1000, twigs=3, radius=.045, shade=.62, laden=750, wide=.09),
          dict(branches=130, least=.09, fans=330, twigs=2, radius=.14, shade=1.2, laden=260, wide=.15),
          dict(branches=40, least=.14, fans=140, twigs=2, radius=.33, shade=1.2, laden=110, wide=.33))
# The cover at which a texel of the bare crown's distant quad is drawn, so that it hides as much as the far level does:
# twigs crowd together in a slim crown and stand apart in a forked one (VulkanCanopyCheck measures the switch).
BARE = .39
BARE_FORMS = {**dict.fromkeys(('birch-snow', 'birch-tall-snow', 'birch-young-snow', 'tree-slender-snow',
                               'orchard-upright-snow', 'orchard-vase-snow', 'foliage-snow-3'), .43),
              **dict.fromkeys(('birch-forked-snow', 'tree-forked-snow'), .35)}
WINTER_SHRUBS = ('foliage-snow', 'foliage-snow-2', 'foliage-snow-3')
APPLES = dict(id='fruit', diffuse=[1, 1, 1], roughness=1, metallic=0, textures=[
    dict(id='fruit', type=role, filename=f'../textures/vegetation/apple-skin_{suffix}.png')
    for role, suffix in [('DIFFUSE', 'albedo'), ('NORMAL', 'normal'), ('AMBIENT', 'orm')]])
TINTS = {'tree': (.89, .97, .85), 'tree-broad': (.84, .94, .79), 'tree-slender': (.87, .96, .83),
         'tree-layered': (.91, .98, .86), 'tree-forked': (.90, .96, .80),
         'tree-volcano-crown': (.96, .90, .84), 'tree-volcano-forked': (.93, .88, .86),
         'tree-volcano-spire': (.98, .94, .89), 'willow': (.91, .97, .82), 'willow-broad': (.87, .95, .79),
         'birch': (.94, .99, .84), 'birch-tall': (.92, .99, .85), 'birch-young': (.95, 1, .86),
         'birch-spreading': (.92, .98, .81), 'birch-mature': (.93, .98, .83),
         'birch-forked': (.91, .98, .82), 'willow-arching': (.89, .96, .81),
         'tree-volcano-upright': (.96, .91, .86), 'tree-volcano-spreading': (.94, .89, .85)}


def surface(name):
    volcanic, birch, willow = 'volcano' in name, name.startswith('birch'), name.startswith('willow')
    return dict(bark_role='bark-birch' if birch else 'bark-volcano' if volcanic else 'bark',
                bark_texture='forest-birch-bark' if birch else 'forest-cinder-bark' if volcanic else 'forest-bark',
                bark_maps=('albedo', 'normal', 'orm'), leaves=TINTS[name], winter=False,
                cutout='forest-cinder' if volcanic else 'forest-willow' if willow else 'forest-broadleaf',
                snow_cutout='broadleaf')


def crown_order(polygons):
    """Nested farthest-point samples retain the same crown extremities at every distance."""
    points = np.array([p.center[:] for p in polygons])
    mesh = polygons[0].id_data
    # Preserve the actual tip-bearing sprays, not just the sprays with the outermost centres.
    chosen = list(dict.fromkeys(func(range(len(polygons)), key=lambda i: func(
        mesh.vertices[v].co[a] for v in polygons[i].vertices)) for a in range(3) for func in (min, max)))
    distances = np.min(np.sum((points[:, None] - points[chosen]) ** 2, axis=2), axis=1)
    distances[chosen] = -1
    while len(chosen) < min(len(points), 5000):
        k = int(np.argmax(distances))
        chosen.append(k)
        distances = np.minimum(distances, np.sum((points - points[k]) ** 2, axis=1))
        distances[chosen] = -1
    return [polygons[i] for i in chosen]


def branch_paths(splines):
    paths = []
    for spline in splines:
        source = spline.bezier_points
        points = []
        for a, b in zip(source, source[1:]):
            sample = interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, 4)
            points.extend((p, a.radius + (b.radius - a.radius) * i / 3) for i, p in enumerate(sample[:-1]))
        points.append((source[-1].co.copy(), source[-1].radius))
        paths.append(points)
    return paths


def tube(points, sides, vertex, indices, tint):
    """Parallel-transported rings give curved branches continuous bark UVs and circular cross sections."""
    rings, across, last, distance = [], None, points[0][0], 0
    for j, (point, radius) in enumerate(points):
        tangent = (points[min(j + 1, len(points) - 1)][0] - points[max(0, j - 1)][0]).normalized()
        if across is None:
            across = tangent.cross(Vector((0, 0, 1)))
            if across.length < .01:
                across = Vector((1, 0, 0))
        across = (across - tangent * across.dot(tangent)).normalized()
        side = tangent.cross(across).normalized()
        distance += (point - last).length
        last = point
        ring = []
        for k in range(sides + 1):
            angle = math.tau * k / sides
            radial = across * math.cos(angle) + side * math.sin(angle)
            # Broad shallow root flutes disappear up the stem rather than producing a regular cylinder. The foot
            # flares into uneven roots, dark with soil and moss.
            foot = math.exp(-max(0, point.z) / .22)
            flute = 1 + .08 * math.sin(angle * 5 + point.z * .8) * max(0, 1 - point.z / 1.4) + foot * (
                .42 + .2 * math.sin(angle * 3 + 1.1) + .12 * math.sin(angle * 5))
            p = point + radial * radius * flute
            shade = (.86 + .14 * min(1, point.z / 1.5)) * (1 - .42 * foot)
            ring.append(vertex(p, radial, tuple(c * shade for c in tint), (k / sides * 1.3, -distance * 1.7)))
        if rings:
            a, b = rings[-1], ring
            for k in range(sides):
                indices.extend((a[k], a[k+1], b[k+1], a[k], b[k+1], b[k]))
        rings.append(ring)


def wood(paths, lod, vertex, indices, birch, limit=None, floor=0):
    """Draw the branches and return their centre lines. A winter crown gives its own number and least radius."""
    cutoff = 0 if limit or lod == 2 else (.009, .05)[lod] * (.65 if birch else 1)
    tint = (.84, .80, .70) if birch else (.60, .53, .45)
    # Ordered by thickness so a twig can be reattached to the already simplified parent geometry.
    ordered = sorted(paths, key=lambda p: max(r for _, r in p), reverse=True)
    drawn = []
    for ordinal, path in enumerate(ordered):
        radius = max(r for _, r in path)
        if ordinal >= (limit or (len(paths), len(paths), 14)[lod]) or radius < cutoff:
            break
        stride = (3 if radius > .09 else 5, 5, 9)[lod]
        points = [path[i] for i in range(0, len(path) - 1, stride)] + [path[-1]]
        points = [(p.copy(), max(r, floor)) for p, r in points]
        if not ordinal and lod < 2:
            # The trunk's flare needs rings of its own.
            (low, wide), (high, narrow) = points[:2]
            points[1:1] = [(low.lerp(high, t), wide + (narrow - wide) * t)
                           for t in (z / max(high.z - low.z, .001) for z in ((.1, .28, .6), (.28,))[lod]) if t < .8]
        if drawn and points[0][0].z > .01:
            root = points[0][0]
            nearest, best = None, float('inf')
            for parent in drawn:
                for (a, _), (b, _) in zip(parent, parent[1:]):
                    delta = b - a
                    t = max(0, min(1, (root - a).dot(delta) / max(delta.length_squared, 1e-12)))
                    candidate = a + delta * t
                    distance = (candidate - root).length_squared
                    if distance < best:
                        nearest, best = candidate, distance
            if best < (radius * 3 + .06) ** 2:
                points[0] = (nearest, points[0][1])
        sides = (10 if radius > .13 else 6 if radius > .045 else 3 if limit else 4) if lod == 0 else (
            6 if radius > .13 else 4) if lod == 1 else 4
        tube(points, sides, vertex, indices, tint)
        drawn.append(points)
    return drawn


def spindle(start, end, radius, vertex, indices, tint):
    """A twig: three sides that close in a point."""
    axis = (end - start).normalized()
    across = axis.cross(Vector((.3, .2, 1))).normalized()
    side = axis.cross(across)
    ring = []
    for k in range(3):
        radial = across * math.cos(math.tau * k / 3) + side * math.sin(math.tau * k / 3)
        ring.append((vertex(start + radial * radius, radial, tint, (k * .3, 0)), radial))
    for k in range(3):
        (a, normal), (b, other) = ring[k], ring[(k + 1) % 3]
        indices.extend((a, b, vertex(end, (normal + other).normalized(), tint, (k * .3 + .15, 1))))


def strip(start, end, radius, half, vertex, indices, unit, ridge):
    """Snow along the upper side of a twig: a long lens on the wood itself, widest near its foot where the side shoots
    leave it, thin at both ends and gone where the twig is steep. A far level lays it flat."""
    along = (end - start).normalized()
    half *= max(0, min(1, (.92 - abs(along.z)) / .5)) * (.6 + .8 * noise(*start))
    if half < .025 * unit:
        return
    across = along.cross(Vector((0, 0, 1))).normalized()
    up = across.cross(along)
    middle = start.lerp(end, .25 + .3 * noise(*end))
    rim = [(start.lerp(end, .03) + up * radius, up), (middle + across * half + up * radius * .3, across * .6 + up),
           (start.lerp(end, .88) + up * radius * .3, up), (middle - across * half + up * radius * .3, up - across * .6)]
    ids = [vertex(p, n.normalized(), (1, 1, 1), snow_uv(p, unit))
           for p, n in rim + [(middle + up * (radius + half * .6), up)] * ridge]
    indices.extend((ids[k] for tri in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)) for k in tri) if ridge
                   else (ids[k] for k in (0, 1, 2, 0, 2, 3)))


def spray(leaves, poly):
    """The twig base, tip and half width a foliage quad grew along."""
    values = [(leaves.vertices[leaves.loops[i].vertex_index].co, leaves.uv_layers.active.data[i].uv)
              for i in poly.loop_indices]
    near = [p for p, uv in values if uv.y < .01]
    far = [p for p, uv in values if uv.y >= .01]
    return sum(near, Vector()) / 2, sum(far, Vector()) / 2, (near[1] - near[0]) / 2


def snow_load(polygons):
    """How open each spray lies to the sky: the snow falls on the top of the crown and thins below it."""
    points = np.array([p.center[:] for p in polygons])
    reach = np.ptp(points[:, 2]) * .07
    level = np.sum((points[:, None, :2] - points[None, :, :2]) ** 2, axis=2) < reach ** 2
    above = np.sum(level & (points[None, :, 2] > points[:, None, 2] + reach * .5), axis=1)
    return 1 / (1 + above / max(1, np.median(above)))


def winter(scene, name, lod, paths, sprays, spec=None, budgets=None, fruit=None):
    """The tree in winter: its own limbs, a fan of twigs where each spray of leaves grew, and snow lying on both.
    An orchard passes its own materials' `spec`, its budgets and a `fruit` that hangs the last apples."""
    budget = (budgets or scene.get('mm_budgets', BUDGETS))[lod]
    crown = WINTER[lod]
    # A shrub's smaller budget takes a like share of each.
    branches, fans, laden = (round(crown[k] * min(1, budget / BUDGETS[lod])) for k in ('branches', 'fans', 'laden'))
    leaves = next(o.data for o in scene.objects if o.type == 'MESH')
    height = scene.get('mm_height', 30)
    scale, width = height / max(v.co.z for v in leaves.vertices), scene['mm_width']
    unit = 1 / scale
    vertices, vertex = welder(scale, width, scene.get('mm_lean', 0))
    bark, snow, birch = [], [], name.startswith('birch')
    drawn = wood(paths, lod, vertex, bark, birch, branches, crown['least'] * unit)
    for points in drawn:
        snow_cap([[*p, r] for p, r in points], lambda p, n: vertex(Vector(p), Vector(n), (1, 1, 1), snow_uv(p, unit)),
                 snow, unit)
    tint = tuple(c * crown['shade'] for c in ((.42, .33, .29) if birch else (.80, .74, .68)))
    # Every twig grows from wood that this level draws, so none hangs in the air where a branch was left out.
    stems = [a.lerp(b, s / 4) for points in drawn for (a, _), (b, _) in zip(points, points[1:]) for s in range(5)]
    places = np.array([p[:] for p in stems])
    chosen = sprays[:fans]
    load, radius = snow_load(chosen), crown['radius'] * unit
    for k, poly in enumerate(chosen):
        base, tip, half = spray(leaves, poly)
        length = (tip - base).length
        root = stems[int(np.argmin(np.sum((places - np.array(base[:])) ** 2, axis=1)))]
        tip = base + (tip - base) * 1.15
        spindle(root, tip, radius, vertex, bark, tint)
        base = tip.lerp(root, min(1, length / max((tip - root).length, 1e-9)))
        for start, reach, turn in ((.2, .75, 1), (.45, .9, -1))[:crown['twigs'] - 1]:
            foot = base.lerp(tip, start)
            spindle(foot, base.lerp(tip, reach) + half * turn * .8, radius * .8, vertex, bark, tint)
        if k < laden:
            strip(base, tip, radius, crown['wide'] * unit * (.5 + .7 * load[k]), vertex, snow, unit, lod < 2)
    parts = dict(bark=bark, canopy=snow)
    if fruit:
        parts['fruit'] = fruit(vertex, bark)
    # The caps are snow on the shared winter leaf atlas, whatever the species wears in summer.
    spec = spec or (json.loads(scene['mm_surface']) if 'mm_surface' in scene else surface(name.removesuffix('-snow')))
    mats = materials('broadleaf', {**spec, 'winter': True, 'snow_cutout': 'broadleaf'}, True) + ([APPLES] if fruit else [])
    return record(f'{name}-lod{lod}', height, vertices, parts, mats, budget)


def welder(scale, width, lean=0):
    """One vertex list whose equal vertices are shared, scaled to board units. An old orchard tree leans."""
    vertices, unique = [], {}

    def vertex(point, normal, color, uv):
        normal = Vector((normal.x / width, normal.y / width, normal.z - lean * normal.x / width)).normalized()
        value = (point.x * scale * width + point.z * scale * lean, point.y * scale * width, max(0, point.z * scale),
                 *normal, *color, 1, *uv)
        key = tuple(round(v, 7) for v in value)
        if key not in unique:
            unique[key] = len(vertices) // 12
            vertices.extend(value)
        return unique[key]

    return vertices, vertex


def record(asset, height, vertices, parts, mats, budget):
    """One mesh level of the plant: its bark, its crown and what else it carries, each with its material. It ends at
    the authored height, whichever spray, twig or cap of snow is its highest."""
    top = max(vertices[2::12])
    vertices[2::12] = [z * height / top for z in vertices[2::12]]
    assert len(vertices) // 12 < 65536, (asset, len(vertices) // 12)
    triangles = sum(map(len, parts.values())) // 3
    assert triangles <= budget, (asset, triangles)
    # The photographs cover about a third of each spray. Preserve those leaves under mip filtering.
    mats[1]['alphaTest'] = .3
    parts = [dict(id=role, type='TRIANGLES', indices=indices) for role, indices in parts.items()]
    return dict(id=asset, meshes=[dict(attributes=['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], vertices=vertices,
                                       parts=parts)], materials=mats,
                nodes=[dict(id=asset, parts=[dict(meshpartid=p['id'], materialid=m['id'])
                                             for p, m in zip(parts, mats)])])


def boughs(leaves, sprays):
    """Gather the sprays round their boughs. Each bough draws its own together and stands out of the crown or back
    into it by its own share, so the crown has joined lobes with gaps between them and an uneven outline. High in the
    crown the sprays round the hollow between the limbs draw in over it, so the top closes above the trunk.
    Returns every spray's bough centre and its shift."""
    points = np.array([p.center[:] for p in leaves.polygons])
    seeds = np.array([p.center[:] for p in sprays[:24]])
    for _ in range(3):
        nearest = np.argmin(np.sum((points[:, None] - seeds) ** 2, axis=2), axis=1)
        seeds = np.array([points[nearest == k].mean(axis=0) for k in range(len(seeds))])
    middle = points.mean(axis=0)
    moved = np.array([middle + (seed - middle) * (.86 + .34 * noise(*seed)) for seed in seeds])
    placed = moved[nearest] + (points - seeds[nearest]) * .88
    out = placed[:, :2] - middle[:2]
    distance = np.hypot(*out.T)
    inner = np.clip(1 - distance / (1.8 * np.percentile(distance, 10)), 0, 1)
    high = np.clip(.5 + (placed[:, 2] - middle[2]) / (np.ptp(points[:, 2]) * .3), 0, 1)
    drawn = np.zeros_like(points)
    drawn[:, :2] = -out * (inner * high)[:, None]
    return moved[nearest] + drawn, placed + drawn - points


def in_plane(faces, placed):
    """Whether one of these triangles lies in the plane of a placed one that it can overlap: the two would flicker."""
    centres, normals, reach = placed[:, :3], placed[:, 3:6], placed[:, 6]
    return any(np.any((np.abs(normals @ normal) > .999) & (np.abs((centres - centre) @ normal) < .1)
                      & (np.linalg.norm(centres - centre, axis=1) < reach + size))
               for *centre, nx, ny, nz, size in faces for normal in [np.array((nx, ny, nz))])


def model(scene, name, lod, paths, sprays):
    spec = json.loads(scene['mm_surface']) if 'mm_surface' in scene else surface(name)
    if spec.get('cutout') == 'conifer':
        spec['cutout'] = 'forest-' + spec['cutout']
    budgets = scene.get('mm_budgets', BUDGETS)
    leaves = next(o.data for o in scene.objects if o.type == 'MESH')
    lobed = 'mm_surface' not in scene and 'volcano' not in name
    bough, shift = boughs(leaves, sprays) if lobed else (None, np.zeros((len(leaves.polygons), 3)))
    corners = [[leaves.vertices[v].co + Vector(shift[p.index]) for v in p.vertices] for p in leaves.polygons]
    bounds = [(min(p[a] for quad in corners for p in quad), max(p[a] for quad in corners for p in quad))
              for a in range(3)]
    height = bounds[2][1]
    scale, width = scene.get('mm_height', 30) / height, scene['mm_width']
    vertices, vertex = welder(scale, width)
    bark, canopy = [], []
    wood(paths, lod, vertex, bark, name.startswith('birch'))
    # A forest crown's near sprays keep their grown size, each a flat card. A shrub folds fewer and larger ones. A dry
    # shrub has many flat ones, this `slim` for their length, and a share of its twigs is `bare`. Its few far sprays
    # are wider, or the crown would thin out.
    slim, bare = spec.get('slim', 1) ** (1, .7, .3)[lod], spec.get('bare', 0)
    folds = lod == 0 and not lobed and slim == 1
    count = min(len(sprays), scene.get('mm_sprays', (4600, 1600, 360) if lobed else (2600, 1200, 360))[lod],
                (budgets[lod] - len(bark) // 3) // (8 if folds else 4))
    assert count > 0, (name, lod, 'Branch geometry exceeds the mesh budget')
    chosen = sprays[:count]
    placed, drawn = np.empty((count * 4, 7)), 0
    expansion = (1.1 if lobed else 1) * (len(leaves.polygons) / count) ** (.36 if lod == 2 else .44)
    for poly in chosen:
        centre = poly.center + Vector(shift[poly.index])
        envelope = Vector((centre.x, centre.y, (centre.z - height * .58) * 1.1 + height * .06)).normalized()
        normal = poly.normal.copy()
        if normal.dot(envelope) < 0:
            normal.negate()
        shade = .92 + .08 * math.sin(poly.index * 1.618)
        if lobed:
            # Every bough is lit as its own round mass, and its under and inner side lies in its shade. Light from the
            # sky and through the leaves keeps that shade green.
            out = centre - Vector(bough[poly.index])
            normal = (normal * .2 + out.normalized() * .35 + envelope * .35 + Vector((0, 0, .5))).normalized()
            shade *= .96 + .1 * max(-.8, min(.8, out.dot(envelope + Vector((0, 0, .6))) / (height * .09)))
        else:
            normal = (normal * .25 + envelope * .75).normalized()
        tint = tuple(v * shade for v in spec['leaves'])
        values = [(p, leaves.uv_layers.active.data[i].uv) for p, i in zip(corners[poly.index], poly.loop_indices)]
        base = sum((p for p, uv in values if uv.y < .01), Vector()) / 2
        if slim < 1:
            twig = poly.center + Vector(shift[poly.index]) - base
            values = [(base + (p - base).lerp((p - base).project(twig), 1 - slim), uv) for p, uv in values]
        # Limit the entire spray uniformly. Clamping each corner separately flattened upper sprays into roofs.
        spread = expansion
        for point, uv in values:
            delta = point - base
            for a in range(3):
                if abs(delta[a]) > 1e-8:
                    edge = bounds[a][1 if delta[a] > 0 else 0]
                    spread = min(spread, max(0, (edge - base[a]) / delta[a]))
        stem = sum((p for p, uv in values if uv.y >= .01), Vector()) / 2 - base
        if poly.index * .618 % 1 < bare and poly not in chosen[:12]:
            spindle(base, base + stem * spread, .07 / scale * (1, 1.6, 2.4)[lod], vertex, bark, (.80, .74, .66))
            continue
        for turn in range(4):
            # Turn a spray a little about its twig while it lies in the plane of another one.
            turned = Matrix.Rotation(math.radians(5 * turn), 3, stem)
            # Keep the spray's twig base fixed. Larger coarse sprays retain the near model's outer bounds.
            expanded_points = [(base + turned @ (point - base) * spread, uv.copy()) for point, uv in values]
            if folds:
                # A shallow midrib fold makes the spray a small volume rather than a flat roof plate.
                a, b, c, d = expanded_points
                reach = ((b[0] + c[0] - a[0] - d[0]) / 2).length
                bottom = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2)
                folded = (b[0] + c[0]) / 2 + turned @ poly.normal * reach * .12
                folded = Vector([max(bounds[k][0], min(bounds[k][1], folded[k])) for k in range(3)])
                top = (folded, (b[1] + c[1]) / 2)
                quads = ((a, b, top, bottom), (bottom, top, c, d))
            else:
                quads = (expanded_points,)
            faces = []
            for quad in quads:
                a, b, c, d = (p * Vector((width, width, 1)) * scale for p, _ in quad)
                for corner in (b, d):
                    faces.append((*(a + c + corner) / 3, *(corner - a).cross(c - a).normalized(), (c - a).length * .67))
            if not in_plane(faces, placed[:drawn]):
                break
        placed[drawn:drawn + len(faces)] = faces
        drawn += len(faces)
        for quad in quads:
            a, b, c, d = (vertex(p, normal, tint, (uv.x, .978 - .958 * uv.y)) for p, uv in quad)
            canopy.extend((a, b, c, a, c, d))
    return record(f'{name}-lod{lod}', scene.get('mm_height', 30), vertices, dict(bark=bark, canopy=canopy),
                  materials('broadleaf', spec, False), budgets[lod])


def quad(mesh, stem, bare):
    """The fourth level of a plant. A crown in leaf keeps the light of its shipped quad; a bare one has none to keep."""
    shipped = BOARD / f'vegetation/{stem}.glb'
    level = billboard(mesh, stem, read_glb(shipped, 3) if not bare and shipped.exists() else None)
    if bare:
        level['materials'][0]['alphaTest'] = BARE_FORMS.get(stem, BARE)
    return level


def enter(entries):
    """Write rebuilt plants into the manifest. It is read again here: a rebuild takes minutes and others edit it too."""
    manifest = json.loads(MANIFEST.read_text())
    for stem, (source, levels) in entries.items():
        entry = manifest.setdefault(f'vegetation/{stem}', {})
        entry.update(source=source, triangles=levels[0]['triangles'], vertices=levels[0]['vertices'], lods=levels,
                     mesh=f'vegetation/{stem}.glb')
        entry.pop('variant', None)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')


def build(board=BOARD, names=None, source=SOURCE):
    """Export every plant of the source, or the `names`: a species with its winter form, or one file alone."""
    previous = bpy.context.window.scene
    with bpy.data.libraries.load(str(source), link=False) as (available, loaded):
        loaded.scenes = [s for s in available.scenes if s.startswith(('ForestSource-', 'ShrubSource-'))]
    entries, counts = {}, {}
    try:
        for scene in loaded.scenes:
            name = scene['mm_asset']
            if names and not names & {name, f'{name}-snow'}:
                continue
            bpy.context.window.scene = scene
            bpy.context.view_layer.update()
            tree = next(o for o in scene.objects if o.type == 'CURVE')
            leaves = next(o.data for o in scene.objects if o.type == 'MESH')
            paths, sprays = branch_paths(tree.data.splines), crown_order(leaves.polygons)
            files = {} if name in WINTER_SHRUBS else {name: model}
            if name in WINTER_SHRUBS:
                files[name] = winter
            elif 'mm_surface' not in scene and 'volcano' not in name:
                files[f'{name}-snow'] = winter
            for stem, form in files.items():
                if names and not names & {name, stem}:
                    continue
                path = Path(board)/f'vegetation/{stem}.glb'
                path.parent.mkdir(parents=True,exist_ok=True)
                levels = {i:form(scene,stem,i,paths,sprays) for i in range(3)}
                levels[3] = quad(levels[2], stem, form is winter)
                write_glb(path,levels=levels)
                counts[stem]=[dict(node=f'{stem}-lod{i}',triangles=sum(len(p['indices'])//3 for p in m['meshes'][0]['parts']),
                                   vertices=len(m['meshes'][0]['vertices'])//12) for i,m in levels.items()]
                entries[stem] = (scene.get('mm_exporter', 'tools/board-models/foliage/build_forest.py'), counts[stem])
                print(stem,[v['triangles'] for v in counts[stem]],flush=True)
        if Path(board).resolve()==BOARD.resolve():
            enter(entries)
        return counts
    finally:
        bpy.context.window.scene=previous
        for scene in loaded.scenes:
            for obj in list(scene.objects):
                data,kind=obj.data,obj.type
                bpy.data.objects.remove(obj,do_unlink=True)
                if data.users==0:
                    (bpy.data.curves if kind=='CURVE' else bpy.data.meshes).remove(data)
            bpy.data.scenes.remove(scene)


if __name__=='__main__':
    arguments=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    board, source = BOARD, SOURCE
    while arguments and arguments[0] in ('--out', '--source'):
        if arguments[0] == '--out':
            board = Path(arguments[1])
        else:
            source = Path(arguments[1])
        arguments = arguments[2:]
    build(board, set(arguments), source)
