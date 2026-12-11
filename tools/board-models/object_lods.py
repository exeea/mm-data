"""Run in Blender: blender -b --factory-startup --python tools/board-models/object_lods.py -- [--out DIR] [names...]

The scenery objects' missing far levels (data/models/board/scenery/**.glb; a name is a path under scenery without
".glb", none means every file). The game draws a placed object's second level while its longest side is under 80
pixels, its third under 24 and a small object's fourth under 8 (TreeLod.SMALL_PROPS), and an object without a level
keeps drawing the one before: a picnic table drew 108 triangles and a hen 1,050 at two pixels. A file keeps every
level it has, byte for byte; the levels it lacks are appended (the fourth only for objects under a quarter of a hex,
the ones the game keeps drawing when a hex is a few pixels wide).
A file's own far level whose switch shows in the game is made again (redone).

A new level is the lightest of these that still shows what the file's last level shows where the game switches to it:
the file's last level collapsed in Blender (the decimate modifier, corners welded first); where that finds none, one
skin round it (a voxel remesh, for an animal of many small pieces) collapsed likewise; or its connected pieces as
boxes, neighbours of one surface merged while they fill their common box (a table's planks become its top). That is
judged on pictures of both levels from straight above and from the isometric view all round, at the switch's size in
pixels: each surface in its material's colour and texture and its corners' colours, lit from one side; the two may
differ by a share of what the file's level covers (TOLERANCE), and no pixel by more than PEAK. A level that saves
less than a quarter of the level before is left out. The pictures know no water, glass or lamp as the game draws
them, so every new level is then captured in the game on both sides of its switch: object_lods_checked.json holds,
per file and level, the share of both limits that level was made with after a switch that showed (.5), or 0 for a
level that still showed and is not made, and the first of a file's own levels whose switch showed ("redo").
Run it again after a script rewrites a file's near levels.
"""
import json
import math
import struct
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tools/buildings'))
from building_lod import connected_pieces  # noqa: E402
from glb_geometry import read_glb, write_glb  # noqa: E402

SCENERY = ROOT / 'data/models/board/scenery'
# The measured side on screen, in pixels, at which the game takes each level (TreeLod.SMALL_PROPS and its
# hysteresis: a level is still drawn a tenth over its threshold when zooming in).
SWITCHES = {1: 88, 2: 26.4, 3: 8.8}
# The fourth level is for small objects: a box's diagonal under a quarter of a hex's width, 83.125 units
# (TreeLod.SMALL_OBJECT).
SMALL = 83.125 / 4
# The share of the file's level's picture a level may differ by: TOLERANCE[0] where the object is LARGE pixels long
# at its switch or more, TOLERANCE[1] where it is TINY or less (a pixel's shift is a large share of a few pixels).
TOLERANCE, LARGE, TINY = (.16, .3), 26.4, 8.8
# No pixel may change by more than PEAK, in cover or in a colour: an edge stays within half a pixel, and nothing half
# a pixel wide comes or goes.
PEAK = .5
# A mast on a small foot is still LONGEST pixels tall or more at a switch: it gets no level there.
LONGEST = 400
# The pictures' samples a pixel's side, and a colour texture's texels a side as they sample it (a far level's mip).
SUPER, TEXELS = 4, 64
# A level must save this share of the level before; collapse budgets grow by GROWTH from FEWEST triangles.
SAVING, GROWTH, FEWEST = .25, 1.2, 6
# Boxes: pieces merge while they fill this share of their common box and lie within GAPS pixels of each other, and a
# piece thinner than THIN pixels on its two smaller sides goes; each pair of settings is tried.
FILL, BOXES = .8, ((0, 0), (.5, .25), (1, .5), (2, 1), (1e9, 1))
# The skin's voxel, in pixels at the level's switch.
SKIN = .5
# Per file: per level, the share of the limits to make it with (0: not made), and "redo", the first of its own levels
# to make again: the outcome of the captures in the game (megamek_temp work/object-lods/gate.py).
CHECKED = json.loads((Path(__file__).with_name('object_lods_checked.json')).read_text())
# These have groups the game reads as data beside their levels (a cut, stands).
SKIPPED = {'military/fortification', 'military/sandbags', 'military/trench'}


def redone(name):
    """The level from which a file's own levels are made again, because their switch shows in the game (a road sign's
    second level had no back plate, the cargo crate's third was black); 4 for a file whose own levels stay."""
    return CHECKED.get(name, {}).get('redo', 4)


def level_count(path):
    """The file's levels: its highest <name>-lodN group plus one."""
    raw = path.read_bytes()
    document = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
    names = {document['nodes'][i].get('name') for i in document['scenes'][document.get('scene', 0)]['nodes']}
    return max(level + 1 for level in range(4) if f'{path.stem}-lod{level}' in names)


def surfaces(level):
    """The level's triangles apart: corners (n, 3, 12) and each one's surface, its material and colour slot."""
    mesh = level['meshes'][0]
    vertices = numpy.asarray(mesh['vertices'], dtype=numpy.float64).reshape(-1, 12)
    slots = numpy.asarray(mesh.get('slots', [0] * len(vertices)))
    materials = {}

    def walk(node):
        for part in node['parts']:
            materials[part['meshpartid']] = part['materialid']
        for child in node['children']:
            walk(child)
    for node in level['nodes']:
        walk(node)
    corners, keys = [], []
    for part in mesh['parts']:
        indices = numpy.asarray(part['indices']).reshape(-1, 3)
        corners.append(vertices[indices])
        keys.extend((materials[part['id']], int(slot)) for slot in slots[indices[:, 0]])
    return numpy.concatenate(corners), keys


def paint(level, folder):
    """Each material's look in the pictures: its colour and its colour texture (the image's top row first, at most
    TEXELS a side, in linear light; None without one), read beside the file in `folder` or from the file itself."""
    result = {}
    for material in level['materials']:
        texels = None
        for texture in material.get('textures', ()):
            if texture['type'] != 'DIFFUSE':
                continue
            path = folder / texture['filename']
            if 'data' in texture:
                path = Path(tempfile.gettempdir()) / 'object-lods-texture'
                path.write_bytes(texture['data'])
            image = bpy.data.images.load(str(path))
            width, height = image.size
            pixels = numpy.empty(width * height * 4, dtype=numpy.float32)
            image.pixels.foreach_get(pixels)
            bpy.data.images.remove(image)
            pixels = pixels.reshape(height, width, 4)[::-1, :, :3].astype(numpy.float64) ** 2.2
            # Averaged over blocks, down to TEXELS a side at most.
            rows, columns = (numpy.arange(min(TEXELS, n)) * n // min(TEXELS, n) for n in (height, width))
            texels = numpy.add.reduceat(numpy.add.reduceat(pixels, rows, axis=0), columns, axis=1)
            texels /= numpy.diff(numpy.append(rows, height))[:, None, None]
            texels /= numpy.diff(numpy.append(columns, width))[None, :, None]
        result[material['id']] = (numpy.asarray(material.get('diffuse', (1, 1, 1)), dtype=numpy.float64), texels)
    return result


ELEVATION = math.atan(1 / math.sqrt(2))
VIEWS = [(numpy.array((1., 0, 0)), numpy.array((0, 1., 0)))] + [
    (numpy.array((math.cos(turn), math.sin(turn), 0)),
     numpy.array((-math.sin(turn) * math.sin(ELEVATION), math.cos(turn) * math.sin(ELEVATION), math.cos(ELEVATION))))
    for turn in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
SUN = numpy.array((.45, -.35, .82)) / numpy.linalg.norm((.45, -.35, .82))
SLOT_TINT = numpy.array(((1, 1, 1), (.9, .5, .3), (.3, .6, .9), (.5, .9, .4), (.9, .8, .2)))


def pictures(corners, keys, colours, box, scale):
    """The triangles drawn from every view at `scale` pixels a unit, as display colour and cover per pixel (h, w, 4)."""
    tint = numpy.array([colours[material][0] * SLOT_TINT[slot] for material, slot in keys])
    textures = [colours[material][1] for material, _ in keys]
    normal = corners[:, :, 3:6].mean(axis=1)
    normal /= numpy.maximum(numpy.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    flat = corners[:, :, 6:9].mean(axis=1) * tint * (.6 + .4 * normal @ SUN)[:, None]
    # One frame for both levels: the nearer level's box, a pixel's margin round it.
    ends = numpy.array([[box[i][0], box[j][1], box[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    size = SUPER * (int(math.ceil(numpy.linalg.norm(box[1] - box[0]) * scale)) + 3)
    points = corners[:, :, :3]
    result = []
    for right, up in VIEWS:
        x = (points @ right - (ends @ right).min()) * scale * SUPER + SUPER
        y = (points @ up - (ends @ up).min()) * scale * SUPER + SUPER
        z = points @ numpy.cross(right, up)
        image, depth = numpy.zeros((size, size, 4)), numpy.full((size, size), -numpy.inf)
        for t in range(len(corners)):
            (ax, bx, cx), (ay, by, cy) = x[t], y[t]
            area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            x0, x1 = max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 1, size - 1)
            y0, y1 = max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 1, size - 1)
            if abs(area) < 1e-12 or x0 > x1 or y0 > y1:
                continue
            xs, ys = numpy.meshgrid(numpy.arange(x0, x1 + 1) + .5, numpy.arange(y0, y1 + 1) + .5)
            wa = ((bx - xs) * (cy - ys) - (by - ys) * (cx - xs)) / area
            wb = ((cx - xs) * (ay - ys) - (cy - ys) * (ax - xs)) / area
            deep = wa * z[t, 0] + wb * z[t, 1] + (1 - wa - wb) * z[t, 2]
            window = depth[y0:y1 + 1, x0:x1 + 1]
            inside = (wa >= 0) & (wb >= 0) & (wa + wb <= 1) & (deep > window)
            window[inside] = deep[inside]
            colour = flat[t]
            if textures[t] is not None:
                u, v = ((wa * corners[t, 0, k] + wb * corners[t, 1, k] + (1 - wa - wb) * corners[t, 2, k])[inside]
                        for k in (10, 11))
                high, wide, _ = textures[t].shape
                colour = colour * textures[t][numpy.floor(v * high).astype(int) % high,
                                              numpy.floor(u * wide).astype(int) % wide]
            # As the eye takes it: in linear light a dark pond and its dark bank are nearly one colour.
            image[y0:y1 + 1, x0:x1 + 1][inside, :3] = numpy.clip(colour, 0, 1) ** (1 / 2.2)
            image[y0:y1 + 1, x0:x1 + 1][inside, 3] = 1
        result.append(image.reshape(size // SUPER, SUPER, size // SUPER, SUPER, 4).mean(axis=(1, 3)))
    return result


def difference(near, far):
    """How far the far level's pictures are from the nearer one's: as a share of what the nearer one covers, and the
    most any one pixel changes (in cover, or in a colour)."""
    worst = peak = 0
    for a, b in zip(near, far):
        colour, cover = numpy.abs(a[:, :, :3] - b[:, :, :3]), numpy.abs(a[:, :, 3] - b[:, :, 3])
        worst = max(worst, (colour.mean(axis=2) + cover).sum() / max(a[:, :, 3].sum(), 1e-9))
        peak = max(peak, colour.max(), cover.max())
    return worst, peak


def blender_mesh(corners, keys, name):
    """The triangles as a Blender mesh, corners welded so that a collapse keeps the surface closed; each corner keeps
    its normal, colour and texture coordinates, each face its surface."""
    data = bpy.data.meshes.new(name)
    data.from_pydata(corners[:, :, :3].reshape(-1, 3).tolist(), [],
                     numpy.arange(len(corners) * 3).reshape(-1, 3).tolist())
    normals = data.attributes.new('nrm', 'FLOAT_VECTOR', 'CORNER')
    colours = data.attributes.new('col', 'FLOAT_COLOR', 'CORNER')
    uvs = data.uv_layers.new(name='UV')
    surface = data.attributes.new('surface', 'INT', 'FACE')
    order = sorted(set(keys))
    flat = corners.reshape(-1, 12)
    for loop in data.loops:
        row = flat[loop.vertex_index]
        normals.data[loop.index].vector = row[3:6]
        colours.data[loop.index].color = row[6:10]
        uvs.data[loop.index].uv = row[10:12]
    for polygon in data.polygons:
        surface.data[polygon.index].value = order.index(keys[polygon.index])
    work = bmesh.new()
    work.from_mesh(data)
    bmesh.ops.remove_doubles(work, verts=work.verts, dist=1e-4)
    work.to_mesh(data)
    work.free()
    return data, order


def skinned(corners, keys, order, data, voxel):
    """One closed skin round the mesh (a voxel remesh of `data`), for an object of many small pieces, which a collapse
    shrinks one by one: a Blender mesh as blender_mesh's, each corner's colour and texture coordinates and each
    face's surface taken from the nearest point of the mesh itself. None where the remesh leaves nothing."""
    obj = bpy.data.objects.new('skin-work', data)
    bpy.context.scene.collection.objects.link(obj)
    remesh = obj.modifiers.new('remesh', 'REMESH')
    remesh.mode, remesh.voxel_size, remesh.adaptivity = 'VOXEL', voxel, 0
    triangulate = obj.modifiers.new('triangulate', 'TRIANGULATE')
    triangulate.min_vertices = 4
    bpy.context.view_layer.update()
    skin = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    if not len(skin.polygons):
        bpy.data.meshes.remove(skin)
        return None
    tree = BVHTree.FromPolygons(corners[:, :, :3].reshape(-1, 3).tolist(),
                                numpy.arange(len(corners) * 3).reshape(-1, 3).tolist())
    normals = skin.attributes.new('nrm', 'FLOAT_VECTOR', 'CORNER')
    colours = skin.attributes.new('col', 'FLOAT_COLOR', 'CORNER')
    uvs = skin.uv_layers.new(name='UV')
    surface = skin.attributes.new('surface', 'INT', 'FACE')
    for polygon in skin.polygons:
        surface.data[polygon.index].value = order.index(keys[tree.find_nearest(polygon.center)[2]])
        for loop_index in polygon.loop_indices:
            vertex = skin.vertices[skin.loops[loop_index].vertex_index]
            point, _, triangle, _ = tree.find_nearest(vertex.co)
            weights = poly_3d_calc([Vector(row[:3]) for row in corners[triangle]], point)
            row = sum(weight * corners[triangle][i] for i, weight in enumerate(weights))
            normals.data[loop_index].vector = vertex.normal
            colours.data[loop_index].color = row[6:10]
            uvs.data[loop_index].uv = row[10:12]
    return skin


def collapsed(data, order, budget):
    """The mesh collapsed to about `budget` triangles: (corners, keys), or None where nothing is left."""
    obj = bpy.data.objects.new(data.name + '-work', data)
    bpy.context.scene.collection.objects.link(obj)
    modifier = obj.modifiers.new('decimate', 'DECIMATE')
    modifier.decimate_type, modifier.use_collapse_triangulate = 'COLLAPSE', True
    modifier.ratio = min(1.0, budget / len(data.polygons))
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    corners, keys = [], []
    normals, colours, uvs = mesh.attributes['nrm'].data, mesh.attributes['col'].data, mesh.uv_layers['UV'].data
    surface = mesh.attributes['surface'].data
    for polygon in mesh.polygons:
        rows = []
        for loop_index in polygon.loop_indices:
            normal = numpy.asarray(normals[loop_index].vector)
            length = numpy.linalg.norm(normal)
            normal = normal / length if length > 1e-6 else numpy.asarray(polygon.normal)
            rows.append([*mesh.vertices[mesh.loops[loop_index].vertex_index].co, *normal, *colours[loop_index].color,
                         *uvs[loop_index].uv])
        a, b, c = (numpy.asarray(row[:3]) for row in rows)
        if numpy.linalg.norm(numpy.cross(b - a, c - a)) > 1e-9:
            corners.append(rows)
            keys.append(order[surface[polygon.index].value])
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(obj)
    return (numpy.asarray(corners), keys) if corners else None


# A box's six faces: the axis it faces, its side there (0 low, 1 high), and its corners counter-clockwise from outside.
FACES = [(axis, side, [[side if a == axis else (u if a == (axis + 1) % 3 else v) for a in range(3)]
                       for u, v in (((0, 0), (1, 0), (1, 1), (0, 1)) if side else ((0, 0), (0, 1), (1, 1), (1, 0)))])
         for axis in range(3) for side in (0, 1)]


def boxed(corners, keys, pixel, gap, thin):
    """The pieces as boxes: (corners, keys). Pieces of one surface within `gap` pixels merge while they fill their
    common box; one under `thin` pixels on its two smaller sides goes. A face's corners take the colour and texture
    coordinates of the piece's nearest corner facing its way."""
    piece = connected_pieces(corners[:, :, :3].reshape(-1, 3), numpy.arange(len(corners) * 3).reshape(-1, 3))[::3]
    a, b, c = (corners[:, i, :3] for i in range(3))
    areas = numpy.linalg.norm(numpy.cross(b - a, c - a), axis=1) / 2
    boxes = []
    for label in numpy.unique(piece):
        chosen = numpy.flatnonzero(piece == label)
        points = corners[chosen, :, :3].reshape(-1, 3)
        weight = {}
        for t in chosen:
            weight[keys[t]] = weight.get(keys[t], 0) + areas[t]
        boxes.append([points.min(axis=0), points.max(axis=0), max(weight, key=weight.get), list(chosen)])

    def volume(low, high):
        return float(numpy.prod(numpy.maximum(high - low, 1e-6)))
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                p, q = boxes[i], boxes[j]
                if p[2] != q[2] or (numpy.maximum(p[0], q[0]) - numpy.minimum(p[1], q[1])).max() > gap * pixel:
                    continue
                low, high = numpy.minimum(p[0], q[0]), numpy.maximum(p[1], q[1])
                inside = volume(numpy.maximum(p[0], q[0]), numpy.minimum(p[1], q[1])) \
                    if (numpy.minimum(p[1], q[1]) > numpy.maximum(p[0], q[0])).all() else 0
                if volume(p[0], p[1]) + volume(q[0], q[1]) - inside >= FILL * volume(low, high):
                    boxes[i] = [low, high, p[2], p[3] + q[3]]
                    del boxes[j]
                    merged = True
                    break
            if merged:
                break
    out, out_keys = [], []
    for low, high, key, chosen in boxes:
        if numpy.sort(high - low)[1] < thin * pixel:
            continue
        rows = corners[chosen].reshape(-1, 12)
        for axis, side, quad in FACES:
            facing = rows[:, 3 + axis] * (1 if side else -1)
            pool = rows[facing > .5] if (facing > .5).any() else rows
            normal = [0, 0, 0]
            normal[axis] = 1 if side else -1
            made = []
            for corner in quad:
                point = numpy.where(corner, high, low)
                nearest = pool[numpy.argmin(numpy.linalg.norm(pool[:, :3] - point, axis=1))]
                made.append([*point, *normal, *nearest[6:12]])
            out.extend(([made[0], made[1], made[2]], [made[0], made[2], made[3]]))
            out_keys.extend((key, key))
    return (numpy.asarray(out), out_keys) if out else None


def far_level(source, colours, side, level, before, strict):
    """The lightest stand-in for `source` (the file's last level) that shows what it shows at the level's switch,
    within `strict` of the limits: (corners, keys, difference), or None where none saves enough of the `before`
    triangles of the level before."""
    corners, keys = surfaces(source)
    points = corners[:, :, :3].reshape(-1, 3)
    box = (points.min(axis=0), points.max(axis=0))
    scale = SWITCHES[level] / side
    length = float((box[1] - box[0]).max()) * scale
    if length > LONGEST:
        return None
    near = pictures(corners, keys, colours, box, scale)
    limit, found = before * (1 - SAVING), None
    tolerance = TOLERANCE[0] + (TOLERANCE[1] - TOLERANCE[0]) * min(1, max(0, (LARGE - length) / (LARGE - TINY)))
    tolerance, limit_peak = tolerance * strict, PEAK * strict

    def offer(made):
        nonlocal found
        if made is None or len(made[0]) > limit or found is not None and len(made[0]) >= len(found[0]):
            return False
        gap, peak = difference(near, pictures(*made, colours, box, scale))
        passed = gap <= tolerance and peak <= limit_peak
        if passed:
            found = (*made, gap)
        return passed
    own = (corners, keys)
    for gap, thin in BOXES:
        offer(boxed(*own, 1 / scale, gap, thin))
    data, order = blender_mesh(*own, 'source')

    def ladder(mesh):
        budget = FEWEST
        while (budget <= limit and (found is None or budget < len(found[0]))
               and not offer(collapsed(mesh, order, budget))):
            budget = max(budget + 2, int(budget * GROWTH))
    ladder(data)
    if found is None:
        skin = skinned(*own, order, data, SKIN / scale)
        if skin is not None:
            ladder(skin)
            bpy.data.meshes.remove(skin)
    bpy.data.meshes.remove(data)
    return found


def model(name, level, reference, corners, keys):
    """The level as the exporter's arrays: one node as the reference level's, vertices shared where equal."""
    materials = {material['id']: material for material in reference['materials']}
    vertices, slots, index, parts = [], [], {}, {}
    for triangle, (material, slot) in zip(corners, keys):
        for row in triangle:
            key = (*(round(float(v), 5) for v in row), slot)
            if key not in index:
                index[key] = len(index)
                vertices.extend(float(v) for v in row)
                slots.append(slot)
            parts.setdefault(material, []).append(index[key])
    stem = f'{name}-lod{level}'
    node = {**reference['nodes'][0], 'id': stem, 'children': [],
            'parts': [{'meshpartid': f'{stem}/{material}', 'materialid': material} for material in parts]}
    mesh = {'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': vertices,
            'parts': [{'id': f'{stem}/{material}', 'type': 'TRIANGLES', 'indices': indices}
                      for material, indices in parts.items()]}
    if any(slots):
        mesh['slots'] = slots
    # Textures stay with the file's own materials: an appended level names them only.
    return {'id': stem, 'meshes': [mesh], 'nodes': [node],
            'materials': [{k: v for k, v in materials[m].items() if k != 'textures'} for m in parts]}


def appended(path, out, levels, count):
    """Write the file with `levels` ({level: model}) after its own first `count`, which keep their bytes; a level of
    its own past them leaves the scene (its data stays in the file, unread)."""
    raw = path.read_bytes()
    length = struct.unpack_from('<I', raw, 12)[0]
    document = json.loads(raw[20:20 + length])
    scene = document['scenes'][document.get('scene', 0)]
    gone = {f'{path.stem}-lod{level}' for level in range(count, 4)}
    scene['nodes'] = [i for i in scene['nodes'] if document['nodes'][i].get('name') not in gone]
    binary = bytearray(raw[28 + length:28 + length + struct.unpack_from('<I', raw, 20 + length)[0]])
    names = {material['name']: i for i, material in enumerate(document['materials'])}
    for level, geometry in sorted(levels.items()):
        scratch = out / '_level.glb'
        write_glb(scratch, levels={0: geometry}, linear_colors=True)
        added = scratch.read_bytes()
        scratch.unlink()
        size = struct.unpack_from('<I', added, 12)[0]
        extra = json.loads(added[20:20 + size])
        binary.extend(b'\0' * (-len(binary) % 4))
        offset, views, accessors = len(binary), len(document['bufferViews']), len(document['accessors'])
        meshes, nodes = len(document['meshes']), len(document['nodes'])
        binary.extend(added[28 + size:28 + size + struct.unpack_from('<I', added, 20 + size)[0]])
        document['bufferViews'].extend({**view, 'byteOffset': view.get('byteOffset', 0) + offset}
                                       for view in extra['bufferViews'])
        document['accessors'].extend({**accessor, 'bufferView': accessor['bufferView'] + views}
                                     for accessor in extra['accessors'])
        for mesh in extra['meshes']:
            for primitive in mesh['primitives']:
                primitive['attributes'] = {k: v + accessors for k, v in primitive['attributes'].items()}
                primitive['indices'] += accessors
                primitive['material'] = names[extra['materials'][primitive['material']]['name']]
            document['meshes'].append(mesh)
        for node in extra['nodes']:
            node = dict(node)
            if 'mesh' in node:
                node['mesh'] += meshes
            if 'children' in node:
                node['children'] = [child + nodes for child in node['children']]
            if node['name'] == '_level-lod0':
                node['name'] = f'{path.stem}-lod{level}'
            document['nodes'].append(node)
        document['scenes'][document.get('scene', 0)]['nodes'].extend(i + nodes for i in extra['scenes'][0]['nodes'])
    document['buffers'] = [{'byteLength': len(binary)}]
    encoded = json.dumps(document, separators=(',', ':'), allow_nan=False).encode('utf-8')
    encoded += b' ' * (-len(encoded) % 4)
    binary += b'\0' * (-len(binary) % 4)
    data = struct.pack('<III', 0x46546c67, 2, 28 + len(encoded) + len(binary))
    data += struct.pack('<II', len(encoded), 0x4e4f534a) + encoded
    data += struct.pack('<II', len(binary), 0x004e4942) + binary
    target = out / path.relative_to(SCENERY)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def build(name, out):
    """Append the file's missing levels; returns its triangles a level and what was done."""
    path = SCENERY / f'{name}.glb'
    count = min(level_count(path), redone(name))
    own = [read_glb(path, level, linear_colors=True) for level in range(count)]
    counts = [len(surfaces(level)[0]) for level in own]
    if any(len(level['nodes']) != 1 or level['nodes'][0]['children'] for level in own):
        return f'{counts} several nodes, left'
    points = numpy.asarray(own[0]['meshes'][0]['vertices']).reshape(-1, 12)[:, :3]
    scale = max(own[0]['nodes'][0].get('scale', (1, 1, 1)))
    extent = (points.max(axis=0) - points.min(axis=0)) * scale
    # The game's measure of a placed object (GpuTerrain.Prop#detail): its longest side, its height too.
    small, side = numpy.linalg.norm(extent) < SMALL, float(extent.max())
    levels, notes = {}, []
    colours, fewest = paint(own[0], path.parent), counts[-1]
    for level in range(count, 4 if small else 3):
        strict = CHECKED.get(name, {}).get(str(level), 1)
        made = far_level(own[-1], colours, side, level, fewest, strict) if strict else None
        if made is None:
            continue
        corners, keys, gap = made
        levels[level], fewest = model(path.stem, level, own[0], corners, keys), len(corners)
        notes.append(f'lod{level} {len(corners)} ({gap:.2f})')
    if levels:
        appended(path, out, levels, count)
    return f'{counts} + ' + (', '.join(notes) or 'nothing')


if __name__ == '__main__':
    arguments = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = SCENERY
    if '--out' in arguments:
        out = Path(arguments[arguments.index('--out') + 1])
        del arguments[arguments.index('--out'):arguments.index('--out') + 2]
    out.mkdir(parents=True, exist_ok=True)
    names = arguments or sorted(str(p.relative_to(SCENERY).with_suffix('')).replace('\\', '/')
                                for p in SCENERY.rglob('*.glb'))
    for name in names:
        print('RESULT', name, 'left: groups' if name in SKIPPED else build(name, out), flush=True)
