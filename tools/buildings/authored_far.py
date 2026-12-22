"""Rebuild the two distant levels of a free-standing authored building.

    python authored_far.py [heritage-cathedral ...]

The first filters small hidden parts or keeps the theme's own model. The second uses
the same visible-surface selection as the bay kits. Neither step writes texture data.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'blender/mm_materials'))
import building_lod  # noqa: E402
import far_levels as fl  # noqa: E402
import glb  # noqa: E402

AUTHORED = HERE.parents[1]/'data/models/buildings/authored'
# The buildings whose far levels this makes.
BUILDINGS = ('heritage-administrative-offices', 'heritage-cathedral', 'heritage-church', 'heritage-commercial-center',
             'heritage-government-hall', 'heritage-medical-center', 'heritage-transit-terminal',
             'imperial-administrative-offices', 'imperial-commercial-center', 'imperial-courtyard-habitat',
             'imperial-government-hall', 'imperial-industrial-works', 'imperial-medical-center', 'imperial-transit-terminal',
             'frontier-cargo-terminal', 'frontier-command-comms', 'frontier-fabrication-workshop', 'frontier-hydroponics',
             'frontier-medical-center', 'frontier-power-plant', 'frontier-trade-exchange', 'civic-commercial-center',
             'civic-habitat2', 'civic-industrial-works', 'civic-medical-center', 'civic-offices')
LEVEL_PIXELS = {1: 88.0, 2: 26.4}  # The largest size each level shows: TreeLod.PROPS and its 10 % hysteresis.
PROPS_SIDE = 415.0  # The longest side that counts (TreeLod.PROPS_SIDE).
# Where a camera looks at a building from at the first far level's sizes, (elevation, azimuth) in degrees: the orbit
# camera's 10 to 90 degrees and a free-flight eye's gaze up to 10 degrees from below, every 15 degrees round.
SIGHTS = [(e, a) for e in (-10, -5, 0, 10, 20, 35.26, 50, 65, 80) for a in range(0, 360, 15)]+[(90, 0)]
SIGHT_SAMPLES = 4  # Depth samples a pixel along each side, at the largest size the first far level shows.
FAINTEST = 2.0  # A piece no longer than this corner to corner, in pixels, is left out of the first far level.
# Each building's lightest first far level that looks as its near level at the switch, measured against the near level
# by day and by night: its own speck length (a garden under glass is specks, together an area), or THEME.
THEME = 'theme'
FAINTER = {'civic-commercial-center': THEME, 'civic-habitat2': 3.0, 'civic-industrial-works': 3.0,
           'civic-medical-center': 3.0, 'civic-offices': THEME, 'frontier-cargo-terminal': 4.0,
           'frontier-command-comms': 3.0, 'frontier-fabrication-workshop': 3.0, 'frontier-hydroponics': 0.0,
           'frontier-medical-center': 3.0, 'frontier-power-plant': 4.0, 'frontier-trade-exchange': 4.0,
           'heritage-church': 3.0, 'heritage-transit-terminal': THEME, 'imperial-administrative-offices': THEME,
           'imperial-commercial-center': 3.0, 'imperial-courtyard-habitat': 3.0, 'imperial-government-hall': 3.0,
           'imperial-industrial-works': 3.0, 'imperial-medical-center': THEME}


def nearest(pos, chosen, hides, forward, right, up, scale, tolerance):
    """One view's depth buffer over the triangles chosen (indices into pos, (N,3,3)), drawn by those of them that hide:
    whether each chosen triangle is the nearest (or as near, within tolerance) at a sample or at its centroid."""
    xy = np.stack([pos[chosen]@right, pos[chosen]@up], axis=-1)*scale
    corner = xy.reshape(-1, 2).min(axis=0)-1
    xy -= corner
    width, height = np.ceil(xy.reshape(-1, 2).max(axis=0)).astype(int)+2
    depth = pos[chosen]@forward
    closest = np.full(width*height, np.inf)
    hiding = np.flatnonzero(hides[chosen])
    for t, sample, inside, w in fl.covering(xy[hiding], width, height):
        t = hiding[t]
        np.minimum.at(closest, sample[inside], sum(w[k]*depth[t, k, None] for k in range(3))[inside])
    c = pos[chosen].mean(axis=1)
    at = (np.clip(((c@up)*scale-corner[1]).astype(int), 0, height-1)*width
          + np.clip(((c@right)*scale-corner[0]).astype(int), 0, width-1))
    shown = c@forward <= closest[at]+tolerance
    for t, sample, inside, w in fl.covering(xy, width, height):
        d = sum(w[k]*depth[t, k, None] for k in range(3))
        shown[t] |= (inside & (d <= closest[sample]+tolerance)).any(axis=1)
    return shown


def seen_from(pos, front, hides, both, ground, pixel, chosen):
    """in_sight for the sights chosen."""
    shown = np.zeros(len(pos), dtype=bool)
    for elevation, azimuth in chosen:
        forward, right, up = fl.frame(elevation, azimuth)
        facing = np.flatnonzero(((front@forward < 0) | both) & ~ground)
        shown[facing[nearest(pos, facing, hides, forward, right, up, SIGHT_SAMPLES/pixel, .02*pixel)]] = True
    return shown


def in_sight(near, materials, pixel):
    """Which near triangles some sight (SIGHTS) shows, at SIGHT_SAMPLES depth samples a pixel: the nearest (or as near,
    within a fiftieth of a pixel) at a sample or at its centroid. A face is the side its winding makes
    (counter-clockwise), as GL culls; a double-sided material shows both. What lets the sky through (blended glass,
    cut-out leaves) hides nothing; the underside of the ground floor shows to no eye. The sights run in parallel."""
    pos = near['pos']
    front = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    hides = ~np.isin(near['mat'], [m['id'] for m in materials if m.get('alphaMode') == 'BLEND' or 'alphaTest' in m])
    both = np.isin(near['mat'], [m['id'] for m in materials if m.get('doubleSided')])
    ground = (pos[..., 2].max(axis=1) <= pos[..., 2].min()+1e-3*pixel) & (front[:, 2] < 0)
    workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(workers) as pool:
        return np.logical_or.reduce(list(pool.map(partial(seen_from, pos, front, hides, both, ground, pixel),
                                                  [SIGHTS[k::workers] for k in range(workers)])))


def first_level(near, materials, lights, side, faintest, sights=in_sight):
    """The first far level: the near triangles some sight shows, in their own materials ([(vertices, triangles,
    material)] as rewrite takes them), but for specks: pieces (welded, connected triangles) no longer than `faintest`
    pixels corner to corner, which draw a few pixels at most; what glows (a lamp, a lit window) stays whatever its size.
    A thin piece stays when it is long: a mast a tenth of a pixel wide still draws a line where it crosses pixel
    centres."""
    pixel = min(side, PROPS_SIDE)/LEVEL_PIXELS[1]
    pos = near['pos']
    piece = building_lod.connected_pieces(pos.reshape(-1, 3), np.arange(pos.size//3).reshape(-1, 3))[::3]
    _, piece = np.unique(piece, return_inverse=True)
    low, high = np.full((piece.max()+1, 3), np.inf), np.full((piece.max()+1, 3), -np.inf)
    np.minimum.at(low, piece, pos.min(axis=1))
    np.maximum.at(high, piece, pos.max(axis=1))
    long = (np.linalg.norm(high-low, axis=1) > faintest*pixel)[piece]
    kept = sights(near, materials, pixel) & (long | np.isin(near['mat'], lights))
    parts = []
    for key in np.unique(near['mat'][kept]).tolist():
        chosen = kept & (near['mat'] == key)
        rows = np.concatenate([near[k][chosen] for k in ('pos', 'nrm', 'col', 'uv')], axis=-1).reshape(-1, 12)
        vertices, triangles = np.unique(rows, axis=0, return_inverse=True)
        parts.append((vertices, triangles.reshape(-1, 3), key))
    return parts


def rewrite(path, levels):
    """Replace distant shell nodes while retaining every other root and its resources."""

    doc, binary = glb.read_glb(path)
    stem = path.stem
    out = {key: value for key, value in doc.items() if key not in ('nodes', 'meshes', 'materials', 'textures', 'images',
                                                                    'samplers', 'accessors', 'bufferViews', 'buffers', 'scenes')}
    out.update(scenes=[{'nodes': []}], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[], accessors=[],
               bufferViews=[])
    blob = bytearray()

    def view(payload, target=None):
        while len(blob) % 4:
            blob.append(0)
        out['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(payload),
                                   **({'target': target} if target else {})})
        blob.extend(payload)
        return len(out['bufferViews'])-1

    copied = {}

    def accessor(index):
        if index not in copied:
            source = doc['accessors'][index]
            buffer = doc['bufferViews'][source['bufferView']]
            size = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[source['type']]*{5126: 4, 5125: 4, 5123: 2, 5121: 1}[source['componentType']]
            start = buffer.get('byteOffset', 0)+source.get('byteOffset', 0)
            assert buffer.get('byteStride', size) == size
            out['accessors'].append({**{key: value for key, value in source.items() if key != 'byteOffset'},
                                     'bufferView': view(binary[start:start+size*source['count']], buffer.get('target'))})
            copied[index] = len(out['accessors'])-1
        return copied[index]

    def table(name, index, copy):
        """An entry of a top-level list copied once, by its index in the source."""
        memo = table.memo.setdefault(name, {})
        if index not in memo:
            out[name].append(copy(doc[name][index]))
            memo[index] = len(out[name])-1
        return memo[index]
    table.memo = {}

    def texture(source):
        result = dict(source)
        if 'sampler' in source:
            result['sampler'] = table('samplers', source['sampler'], dict)
        result['source'] = table('images', source['source'], image)
        return result

    def image(source):
        result = dict(source)
        if 'bufferView' in source:
            buffer = doc['bufferViews'][source['bufferView']]
            result['bufferView'] = view(binary[buffer.get('byteOffset', 0):buffer.get('byteOffset', 0)+buffer['byteLength']])
        return result

    def material(source):
        result = json.loads(json.dumps(source))
        for holder in (result, result.get('pbrMetallicRoughness', {})):
            for key, value in holder.items():
                if key.endswith('Texture'):
                    value['index'] = table('textures', value['index'], texture)
        return result

    def mesh(source):
        result = json.loads(json.dumps(source))
        for primitive in result['primitives']:
            primitive['attributes'] = {key: accessor(value) for key, value in primitive['attributes'].items()}
            primitive['indices'] = accessor(primitive['indices'])
            if 'material' in primitive:
                primitive['material'] = table('materials', primitive['material'], material)
        return result

    def node(index):
        source = doc['nodes'][index]
        result = {key: value for key, value in source.items() if key not in ('mesh', 'children')}
        if 'mesh' in source:
            result['mesh'] = table('meshes', source['mesh'], mesh)
        children = [node(child) for child in source.get('children', [])]
        if children:
            result['children'] = children
        out['nodes'].append(result)
        return len(out['nodes'])-1

    def far_node(level, parts):
        """Each part borrows its existing material from the near model."""
        name = f'{stem}-lod{level}-shell'
        primitives = []
        for k, (vertices, triangles, key) in enumerate(parts):
            # glTF is Y up.
            position = np.column_stack((vertices[:, 0], vertices[:, 2], -vertices[:, 1])).astype('<f4')
            normal = np.column_stack((vertices[:, 3], vertices[:, 5], -vertices[:, 4])).astype('<f4')
            attributes = {}
            for role, array, kind in (('POSITION', position, 'VEC3'), ('NORMAL', normal, 'VEC3'),
                                      ('COLOR_0', vertices[:, 6:10].astype('<f4'), 'VEC4'), ('TEXCOORD_0', vertices[:, 10:12].astype('<f4'), 'VEC2')):
                out['accessors'].append({'bufferView': view(array.tobytes(), 34962), 'componentType': 5126, 'count': len(array), 'type': kind})
                if role == 'POSITION':
                    out['accessors'][-1].update(min=array.min(axis=0).tolist(), max=array.max(axis=0).tolist())
                attributes[role] = len(out['accessors'])-1
            component, dtype = (5123, '<u2') if len(vertices) <= 65535 else (5125, '<u4')
            out['accessors'].append({'bufferView': view(triangles.astype(dtype).tobytes(), 34963), 'componentType': component,
                                     'count': triangles.size, 'type': 'SCALAR'})
            primitives.append({'attributes': attributes, 'indices': len(out['accessors'])-1, 'mode': 4,
                               'material': table('materials', names[key], material),
                               'extras': {'mmPart': f'{name}-{k}'}})
        out['meshes'].append({'name': name, 'primitives': primitives})
        out['nodes'].append({'name': name, 'mesh': len(out['meshes'])-1})
        out['nodes'].append({'name': f'{stem}-lod{level}', 'children': [len(out['nodes'])-1]})
        return len(out['nodes'])-1

    names = {source['name']: index for index, source in enumerate(doc['materials'])}
    far = {f'{stem}-lod{level}' for level in (1, 2, 3)}
    roots = [index for index in doc['scenes'][doc.get('scene', 0)]['nodes'] if doc['nodes'][index].get('name') not in far]
    assert doc['nodes'][roots[0]]['name'] == f'{stem}-lod0'
    for index in roots:
        out['scenes'][0]['nodes'].append(node(index))
        if doc['nodes'][index]['name'] == f'{stem}-lod0':
            for level, parts in sorted(levels.items()):
                out['scenes'][0]['nodes'].append(far_node(level, parts))
    out['buffers'] = [{'byteLength': len(blob)}]
    out = {key: value for key, value in out.items() if value != []}
    glb.validate(out, path, AUTHORED.parents[1])
    glb.write_glb(path, out, bytes(blob))


def near_level(path):
    """Join the near level's parts, preserving the original linear pigment values."""
    model, pieces = fl.near_pieces(path)
    near = {key: np.concatenate([piece[key] for piece in pieces.values()]) for key in next(iter(pieces.values()))}
    return near, model['materials']


def theme_level(path):
    """The first far level the file holds, as its theme script wrote it, in the form rewrite takes ([(vertices, triangles,
    material)]): each primitive with only the vertices its triangles use (the theme scripts' levels share one buffer)."""
    doc, binary = glb.read_glb(path)
    root = next(i for i in doc['scenes'][0]['nodes'] if doc['nodes'][i].get('name') == f'{path.stem}-lod1')

    def data(index):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]
        assert a['componentType'] in (5125, 5123, 5121) or (a['componentType'] == 5126 and not a.get('normalized'))
        start = view.get('byteOffset', 0)+a.get('byteOffset', 0)
        return np.frombuffer(binary, dtype, a['count']*width, start).reshape(a['count'], width)

    parts = []
    for child in doc['nodes'][root].get('children', []):
        node = doc['nodes'][child]
        assert not {'translation', 'rotation', 'scale', 'matrix', 'children'} & node.keys()
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            pos, nrm, col, uv = (data(primitive['attributes'][key]).astype(float)
                                 for key in ('POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0'))
            used, triangles = np.unique(data(primitive['indices']).ravel(), return_inverse=True)
            # glTF is Y up.
            vertices = np.column_stack((pos[:, 0], -pos[:, 2], pos[:, 1], nrm[:, 0], -nrm[:, 2], nrm[:, 1], col, uv))[used]
            parts.append((vertices, triangles.reshape(-1, 3), doc['materials'][primitive['material']]['name']))
    return parts


def second_level(parts, materials):
    triangles = np.concatenate([vertices[indices] for vertices, indices, _ in parts])
    piece = {'pos': triangles[..., :3], 'nrm': triangles[..., 3:6],
             'mat': np.concatenate([np.full(len(indices), key) for _, indices, key in parts])}
    span = np.ptp(piece['pos'].reshape(-1, 3)[:, :2], axis=0).max()
    kept = fl.distant(piece, materials, min(span, PROPS_SIDE)/LEVEL_PIXELS[2])
    result = []
    offset = 0
    for vertices, indices, key in parts:
        chosen = indices[kept[offset:offset+len(indices)]]
        offset += len(indices)
        if len(chosen):
            used, new = np.unique(chosen, return_inverse=True)
            result.append((vertices[used], new.reshape(-1, 3), key))
    return result


def build(stem):
    path = AUTHORED/(stem+'.glb')
    near, materials = near_level(path)
    points = near['pos'].reshape(-1, 3)
    side = float(max(np.ptp(points[:, 0]), np.ptp(points[:, 1])))
    faintest = FAINTER.get(stem, FAINTEST)
    middle = theme_level(path) if faintest == THEME else first_level(near, materials, fl.lights(materials), side, faintest)
    levels = {1: middle, 2: second_level(middle, materials)}
    rewrite(path, levels)
    return {'near': len(near['pos']), **{f'lod{level}': sum(len(t) for _, t, _ in parts) for level, parts in levels.items()}}


if __name__ == '__main__':
    for stem in sys.argv[1:] or BUILDINGS:
        print('FAR', stem, build(stem), flush=True)
