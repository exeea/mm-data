"""Run in Blender: blender -b --factory-startup --python tools/board-models/alien_lods.py -- <family> [names...]
[--out FOLDER]. With --out the models go to another folder for a look and the manifest stays as it is.

Rebuilds the alien plants' mesh levels from their original authored meshes, the Mars corals (`mars`) and the fungal
colonies (`fungus`): each source GLB's first level (the authored sculpt) is welded, weathered in its corner colours and
decimated in Blender to the alien budgets below, smooth-shaded, and written to data/models/board/<family>/<name>.glb
with its material unchanged and the camera-facing fourth level of tools/prepare_tree_lods.py.
The fungal cliff's hanging mycelium (`RETEXTURED`) keeps its levels and takes the `mycelium`
material, whose emission map makes it glow.
A coral of layered rock (`STRATA`) wears a cliff's bedded stone in place of the coral's skin, its layers dipping a little.
The cliff's cups (`FAR`) keep their two near levels; their third is collapsed from the second, all three cups standing.
The sources are the original GLBs as committed before the grown versions replaced them, read from git (`SOURCE`), never
the tool's own output, which is already decimated.
"""
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from glb_geometry import read_glb, write_glb  # noqa: E402
from prepare_tree_lods import billboard  # noqa: E402

BOARD = ROOT / 'data/models/board'
MANIFEST = ROOT / 'tools/board-models/manifest.json'
# The commit whose data/models/board/<family>/<name>.glb are the authored originals.
SOURCE = 'e5e46803e5^'
# Triangles per mesh level and family, the far level as a start. The corals are knobbed, folded and pierced sculpts:
# at 3,200 triangles they read as crumpled paper, so their near level keeps more.
BUDGETS = {'mars': (8000, 1200, 96), 'fungus': (3200, 820, 96)}
# The far level takes over from the middle one at this projected diameter (TreeLod's second threshold, in pixels). Its
# silhouette there, from above and from the board's isometric view all round, keeps at least COVERAGE of the middle
# level's: a sculpt's thin fans and spires collapse first, so its budget grows by GROWTH until they stay,
# up to LIMIT of the middle level's triangles.
SWITCH, COVERAGE, GROWTH, LIMIT = 48, .92, 1.25, .6
# Per family: the plants; `flare`, how far a plant opens outward as it rises (a share of its reach added per unit of
# height, so sea fans and the lattice catch the sky and read as cover from above instead of dark upright sheets); the
# weathering in linear light: crevices (Blender's vertex dirt on the sculpt) darken toward `crevice`, sky-facing skin
# bleaches toward `bleach` and gathers `dust`, and the foot darkens toward `foot` at the ground over its lowest
# FOOT units; `tints`, linear factors for the corner colours of each atlas quadrant (left/right, top/bottom of the
# image), and `stalk`, the share of the height below which the top-left quadrant takes the second tint instead;
# `far`, the far level's budget for plants whose colour needs more there (the cups' lips and bowls).
FAMILIES = {
    'mars': dict(names=('tube-grove', 'tube-crown', 'organ-pipes', 'finger-spires', 'finger-crown', 'antler-crown',
                        'lattice-spires', 'fan-scalloped', 'fan-folded', 'plate-terraces', 'spiral-whorls',
                        'brain-lobes'),
                 flare={'fan-scalloped': .15, 'fan-folded': .15, 'lattice-spires': .1},
                 crevice=.75, bleach=1.12, dust=(.62, .3, .18), foot=1, tints={}, stalk=None),
    # The concept art's orange-red cups: the skin (top left, lifted to burnt orange in the atlas) loses its mauve, a
    # warm brown on the stalks below the cups, darker at the foot; the bowls (bottom left) turn dark red-brown, the lips
    # (top right) a warm yellow-orange and the pods (bottom right) crimson. Corner colours stay within 1.
    'fungus': dict(names=('cup-chalice', 'cup-forked', 'cup-frilled', 'cup-trumpet', 'spore-cluster', 'spore-pear',
                          'spore-round'),
                   flare={}, crevice=.7, bleach=1, dust=None, foot=.5,
                   tints={(0, 0): (1, .95, .8), (0, 1): (2, 1.4, .7), (1, 0): (1, .95, .8), (1, 1): (1.3, .8, .75)},
                   stalk=(.4, (.85, .68, .45)),
                   far=dict.fromkeys(('cup-chalice', 'cup-forked', 'cup-frilled', 'cup-trumpet'), 192)),
}
RETEXTURED = {'fungus': ('cliff-mycelium',)}
# Wall fungi whose far level is made from their middle one, and its triangles.
FAR = {'fungus': {'cliff-cups': 250}}
MYCELIUM = {'id': 'mycelium', 'diffuse': [1, 1, 1], 'roughness': 1, 'metallic': 0, 'textures': [
    {'id': 'mycelium', 'type': 'DIFFUSE', 'filename': '../textures/vegetation/fungus/mycelium_albedo.png'}]}
# The corals of layered rock: their material, the units one repeat of it covers, how far its layers dip, and the linear
# factors that turn the stone into beds of pale and of rusty sandstone, about BED units thick. The material's own colour
# takes the warm cliff scan back to grey first.
STRATA = {'mars': ('spiral-whorls',)}
BEDS = {'id': 'coral', 'diffuse': [.5, .69, .925], 'roughness': 1, 'metallic': 0, 'textures': [
    {'id': 'coral', 'type': 'DIFFUSE', 'filename': '../textures/terrain/surfaces/temperate-cliff_albedo.png'}]}
BEDS_REPEAT, DIP, BED = 20, .3, 2.6
PALE, RUSTY = (1, .8, .58), (.8, .36, .19)
FOOT = 4
# How many model units of strand one repeat of the mycelium texture covers.
MYCELIUM_REPEAT = 4


def flared(data, flare):
    """Open the mesh outward from its foot as it rises."""
    top = max(v.co.z for v in data.vertices)
    for vertex in data.vertices:
        share = 1 + flare * vertex.co.z / top
        vertex.co.x, vertex.co.y = vertex.co.x * share, vertex.co.y * share
    data.update()


def weathered(data, family):
    """Darken the sculpt's crevices and its foot, tint its atlas parts, and bleach and dust its sky-facing skin, in its
    corner colours."""
    obj = bpy.data.objects.new(data.name + '-dirt', data)
    bpy.context.scene.collection.objects.link(obj)
    dirt = data.color_attributes.new('Dirt', 'BYTE_COLOR', 'POINT')
    data.color_attributes.active_color = dirt
    for other in bpy.context.selected_objects:
        other.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='VERTEX_PAINT')
    bpy.ops.paint.vertex_color_dirt(blur_strength=1, blur_iterations=2, clean_angle=180, dirt_angle=0, dirt_only=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    colors, uvs = data.color_attributes['Color'], data.uv_layers['UV']
    crevice, bleach, dust, foot = family['crevice'], family['bleach'], family['dust'], family['foot']
    low, high = min(v.co.z for v in data.vertices), max(v.co.z for v in data.vertices)
    for loop in data.loops:
        occlusion = data.color_attributes['Dirt'].data[loop.vertex_index].color[0]
        up = max(0.0, data.vertices[loop.vertex_index].normal.z)
        ground = foot + (1 - foot) * min(1.0, (data.vertices[loop.vertex_index].co.z - low) / FOOT)
        u, v = uvs.data[loop.index].uv
        quadrant = (int(u >= .5), int(v >= .5))
        tint = family['tints'].get(quadrant, (1, 1, 1))
        stalk = family['stalk']
        if stalk and quadrant == (0, 0) and data.vertices[loop.vertex_index].co.z < low + stalk[0] * (high - low):
            tint = stalk[1]
        rgba = list(colors.data[loop.index].color)
        for c in range(3):
            value = rgba[c] * tint[c] * ground * (crevice + (1 - crevice) * occlusion) * (1 + (bleach - 1) * up)
            rgba[c] = min(1.0, value + (dust[c] - value) * .35 * up ** 2 if dust else value)
        colors.data[loop.index].color = rgba
    data.color_attributes.remove(data.color_attributes['Dirt'])
    bpy.data.objects.remove(obj)


def blender_mesh(level, name):
    """The level's interleaved vertices as a Blender mesh, corners welded so decimation keeps the surface closed."""
    mesh = level['meshes'][0]
    source = mesh['vertices']
    data = bpy.data.meshes.new(name)
    vertices = [source[i:i + 3] for i in range(0, len(source), 12)]
    faces = [part['indices'][i:i + 3] for part in mesh['parts'] for i in range(0, len(part['indices']), 3)]
    data.from_pydata(vertices, [], faces)
    colors = data.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    uvs = data.uv_layers.new(name='UV')
    for loop in data.loops:
        index = loop.vertex_index * 12
        colors.data[loop.index].color = source[index + 6:index + 10]
        uvs.data[loop.index].uv = (source[index + 10], source[index + 11])
    work = bmesh.new()
    work.from_mesh(data)
    bmesh.ops.remove_doubles(work, verts=work.verts, dist=.002)
    work.to_mesh(data)
    work.free()
    return data


def decimated(data, budget):
    """A smooth-shaded copy of the mesh collapsed to at most `budget` triangles, as interleaved vertices and indices.
    A lattice whose holes keep collapse above the budget is first remeshed (its small holes close, as they cannot show
    at that level's distance) and takes the original's texture coordinates and colours back from its nearest faces."""
    obj = bpy.data.objects.new(data.name + '-work', data.copy())
    bpy.context.scene.collection.objects.link(obj)
    # A coarser remesh for a smaller budget (about 1.6 voxels per triangle's edge across), coarser again if needed.
    cells = 1.6 * budget ** .5
    while collapsed(obj, budget) > budget:
        obj.modifiers.clear()
        obj.data = data.copy()
        remesh = obj.modifiers.new('remesh', 'REMESH')
        remesh.mode, remesh.voxel_size = 'VOXEL', max(obj.dimensions) / cells
        apply(obj)
        obj.data.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        obj.data.uv_layers.new(name='UV')
        source = bpy.data.objects.new(data.name + '-source', data)
        bpy.context.scene.collection.objects.link(source)
        for kind in ('UV', 'COLOR_CORNER'):
            transfer = obj.modifiers.new(kind, 'DATA_TRANSFER')
            transfer.object, transfer.use_loop_data = source, True
            transfer.data_types_loops = {kind}
            transfer.loop_mapping = 'POLYINTERP_NEAREST'
        apply(obj)
        bpy.data.objects.remove(source)
        cells *= .75
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.shade_smooth()
    colors, uvs = mesh.color_attributes['Color'], mesh.uv_layers['UV']
    corners, indices = {}, []
    for polygon in mesh.polygons:
        for loop_index in polygon.loop_indices:
            corner = (*mesh.vertices[mesh.loops[loop_index].vertex_index].co, *mesh.corner_normals[loop_index].vector,
                      *colors.data[loop_index].color, *uvs.data[loop_index].uv)
            # Triangles share the corners that are the same in everything, only texture and colour seams split.
            indices.append(corners.setdefault(corner, len(corners)))
    vertices = [value for corner in corners for value in corner]
    obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(obj)
    return vertices, indices


def diagonal(vertices):
    points = numpy.asarray(vertices, dtype=numpy.float64).reshape(-1, 12)[:, :3]
    return float(numpy.linalg.norm(points.max(0) - points.min(0)))


def silhouettes(vertices, indices, scale):
    """The pixels a level covers at `scale` pixels a unit, from straight above and from the isometric view (35.26
    degrees up) at four turns: one count per view."""
    points = numpy.asarray(vertices, dtype=numpy.float64).reshape(-1, 12)[:, :3]
    triangles = points[numpy.asarray(indices).reshape(-1, 3)]
    elevation = math.atan(1 / math.sqrt(2))
    views = [numpy.eye(3)[:2]]
    for turn in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        right = numpy.array((math.cos(turn), math.sin(turn), 0))
        up = numpy.array((-math.sin(turn) * math.sin(elevation), math.cos(turn) * math.sin(elevation), math.cos(elevation)))
        views.append(numpy.stack((right, up)))
    counts = []
    for axes in views:
        flat = triangles @ axes.T * scale
        flat -= flat.reshape(-1, 2).min(0)
        size = int(numpy.ceil(flat.max())) + 2
        covered = numpy.zeros((size, size), dtype=bool)
        for a, b, c in flat:
            low, high = numpy.floor(numpy.minimum(numpy.minimum(a, b), c)).astype(int), numpy.ceil(numpy.maximum(numpy.maximum(a, b), c)).astype(int)
            xs, ys = numpy.meshgrid(numpy.arange(low[0], high[0] + 1) + .5, numpy.arange(low[1], high[1] + 1) + .5)
            edges = [(q[0] - p[0]) * (ys - p[1]) - (q[1] - p[1]) * (xs - p[0]) for p, q in ((a, b), (b, c), (c, a))]
            inside = ((edges[0] >= 0) & (edges[1] >= 0) & (edges[2] >= 0)) | ((edges[0] <= 0) & (edges[1] <= 0) & (edges[2] <= 0))
            covered[low[1]:high[1] + 1, low[0]:high[0] + 1] |= inside
        counts.append(int(covered.sum()))
    return counts


def apply(obj):
    """Bake the object's modifiers into a mesh of its own."""
    bpy.context.view_layer.update()
    obj.data = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()


def collapsed(obj, budget):
    """Collapse the object's mesh (a decimate modifier) toward `budget` triangles; returns the count it reached."""
    modifier = obj.modifiers.new('decimate', 'DECIMATE')
    modifier.decimate_type, modifier.use_collapse_triangulate = 'COLLAPSE', True
    modifier.ratio = min(1.0, budget / max(1, sum(len(p.vertices) - 2 for p in obj.data.polygons)))
    count = 0
    for _ in range(8):
        bpy.context.view_layer.update()
        count = len(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)
        obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
        if count <= budget:
            break
        modifier.ratio *= budget / count * .995
    return count


def authored(family_name, name, index=0):
    """A level of the authored GLB, from git."""
    blob = subprocess.run(['git', '-C', str(ROOT), 'show', f'{SOURCE}:data/models/board/{family_name}/{name}.glb'],
                          capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / f'{name}.glb'
        path.write_bytes(blob)
        return read_glb(path, index, linear_colors=True)


def target(family_name, name, out):
    """The file to write. A copy outside the board first takes over the shipped file, whose spore emitters stay."""
    path = out / f'{family_name}/{name}.glb'
    if out != BOARD:
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BOARD / f'{family_name}/{name}.glb', path)
    return path


def retextured(family_name, name, out):
    """The authored levels with their untextured mycelium as the `mycelium` material: its strands take texture
    coordinates from their position, the fibres running down the hanging strands."""
    levels = {}
    for index in range(3):
        level = authored(family_name, name, index)
        materials = {part['meshpartid']: part['materialid'] for node in level['nodes'] for part in node['parts']}
        mesh = level['meshes'][0]
        for part in mesh['parts']:
            if materials[part['id']] == 'mycelium':
                for i in set(part['indices']):
                    x, y, z = mesh['vertices'][i * 12:i * 12 + 3]
                    mesh['vertices'][i * 12 + 10:i * 12 + 12] = [(x + y) / MYCELIUM_REPEAT, -z / MYCELIUM_REPEAT]
        level['materials'] = [MYCELIUM if material['id'] == 'mycelium' else material for material in level['materials']]
        levels[index] = level
    write_glb(target(family_name, name, out), levels=levels, linear_colors=True, preserve_groups=('spores',))
    return [sum(len(part['indices']) for part in levels[index]['meshes'][0]['parts']) // 3 for index in range(3)]


def far(family_name, name, out):
    """The shipped levels with a new third one: the second collapsed as a whole, so no cup drops out of the outline."""
    path = target(family_name, name, out)
    levels = {index: read_glb(path, index, linear_colors=True) for index in range(3)}
    middle = levels[1]
    vertices, indices = decimated(blender_mesh(middle, name), FAR[family_name][name])
    part = {'id': f'{name}-lod2-fungus', 'type': 'TRIANGLES', 'indices': indices}
    levels[2] = {**levels[2], 'materials': middle['materials'],
                 'meshes': [{**middle['meshes'][0], 'vertices': vertices, 'parts': [part]}],
                 'nodes': [{'id': f'{name}-lod2', 'parts': [{'meshpartid': part['id'],
                                                             'materialid': middle['materials'][0]['id']}]}]}
    write_glb(path, levels=levels, linear_colors=True, preserve_groups=('spores',))
    return [sum(len(part['indices']) for part in levels[index]['meshes'][0]['parts']) // 3 for index in range(3)]


def blend_cup_skin(vertices):
    """The stalk and cap share skin but have different corner colours at the weld.
    Join their linear RGB after each decimation, keeping the lip, gills and UV seams intact.
    """
    skin = {}
    for i in range(0, len(vertices), 12):
        u, v = vertices[i + 10:i + 12]
        if u < .5 and v < .5:
            skin.setdefault(tuple(vertices[i:i + 3]), []).append(i + 6)
    for corners in skin.values():
        colors = {tuple(vertices[i:i + 3]) for i in corners}
        if len(colors) > 1:
            shared = [sum(channel) / len(colors) for channel in zip(*colors)]
            for i in corners:
                vertices[i:i + 3] = shared


def build(family_name, name, out):
    family = FAMILIES[family_name]
    original = authored(family_name, name)
    data = blender_mesh(original, name)
    if name in family['flare']:
        flared(data, family['flare'][name])
    weathered(data, family)
    layered = name in STRATA.get(family_name, ())
    material = BEDS if layered else original['materials'][0]
    levels, budgets = {}, BUDGETS[family_name]
    heights = original['meshes'][0]['vertices'][2::12]
    low, high = min(heights), max(heights)
    for index, budget in enumerate((*budgets[:2], family.get('far', {}).get(name, budgets[2]))):
        while True:
            vertices, indices = decimated(data, budget)
            # Collapse moves the roots and tips a little: every level keeps the original's ground and height exactly.
            bottom, top = min(vertices[2::12]), max(vertices[2::12])
            for i in range(2, len(vertices), 12):
                vertices[i] = low + (vertices[i] - bottom) * (high - low) / (top - bottom)
            if index < 2:
                break
            middle = levels[1]['meshes'][0]
            scale = SWITCH / diagonal(middle['vertices'])
            kept = min(far / near for far, near in zip(silhouettes(vertices, indices, scale),
                                                       silhouettes(middle['vertices'], middle['parts'][0]['indices'], scale)))
            if kept >= COVERAGE or budget * GROWTH > budgets[1] * LIMIT:
                break
            budget = int(budget * GROWTH)
        if name.startswith('cup-'):
            blend_cup_skin(vertices)
        if layered:
            for i in range(0, len(vertices), 12):
                x, y, z = vertices[i:i + 3]
                height = z - DIP * y
                vertices[i + 10:i + 12] = [(x + y) / BEDS_REPEAT, -height / BEDS_REPEAT]
                rust = .5 + .5 * math.sin(math.pi * height / BED + 1.5 * math.sin(height * .55))
                for c in range(3):
                    vertices[i + 6 + c] *= PALE[c] + (RUSTY[c] - PALE[c]) * rust
        node = f'{name}-lod{index}'
        part = f'{node}-{material["id"]}'
        levels[index] = {'id': node, 'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'],
                                                  'vertices': vertices, 'parts': [{'id': part, 'type': 'TRIANGLES',
                                                                                   'indices': indices}]}],
                         'nodes': [{'id': node, 'parts': [{'meshpartid': part, 'materialid': material['id']}]}],
                         'materials': [material]}
    bpy.data.meshes.remove(data)
    levels[3] = billboard(levels[2], name, read_glb(BOARD / f'{family_name}/{name}.glb', 3, linear_colors=True))
    write_glb(target(family_name, name, out), levels=levels, linear_colors=True, preserve_groups=('spores',))
    counts = [{'node': f'{name}-lod{index}', 'triangles': len(levels[index]['meshes'][0]['parts'][0]['indices']) // 3,
               'vertices': len(levels[index]['meshes'][0]['vertices']) // 12} for index in range(4)]
    if out != BOARD:
        return [c['triangles'] for c in counts]
    manifest = json.loads(MANIFEST.read_text())
    entry = manifest.setdefault(f'{family_name}/{name}', {'mesh': f'{family_name}/{name}.glb', 'lods': []})
    entry['lods'] = counts
    entry.update(source='tools/board-models/alien_lods.py', triangles=counts[0]['triangles'],
                 vertices=counts[0]['vertices'])
    MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')
    return [c['triangles'] for c in counts]


if __name__ == '__main__':
    arguments = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    out = BOARD
    if '--out' in arguments:
        at = arguments.index('--out')
        out = Path(arguments[at + 1]).resolve()
        del arguments[at:at + 2]
    family = arguments[0]
    names = arguments[1:] or FAMILIES[family]['names'] + RETEXTURED.get(family, ()) + tuple(FAR.get(family, ()))
    for name in names:
        make = retextured if name in RETEXTURED.get(family, ()) else far if name in FAR.get(family, ()) else build
        print(name, make(family, name, out), flush=True)
