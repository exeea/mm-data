"""Rebuild the two distant levels of a free-standing authored building from its near one.

    python authored_far.py [heritage-cathedral ...]

far_simplify.py makes both out of the near level's own surfaces, materials and colours, judged by pictures of it at the
sizes the game switches at. Neither step writes texture data. Run it after a building's script rewrites its near level, and
after tools/face_overlaps.py --fix has parted that level's faces. The far levels come out parted.
"""
import functools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'blender/mm_materials'), str(HERE.parent)]
import building_lod  # noqa: E402
import face_overlaps  # noqa: E402
import far_levels as fl  # noqa: E402
import far_simplify  # noqa: E402
import glb  # noqa: E402
from tres import read_material  # noqa: E402

AUTHORED = HERE.parents[1]/'data/models/buildings/authored'
# The buildings whose far levels this makes.
BUILDINGS = ('civic-arena', 'civic-church', 'civic-citadel', 'civic-commercial-center', 'civic-habitat', 'civic-habitat2',
             'civic-industrial-works', 'civic-medical-center', 'civic-offices', 'civic-tower', 'classic-church',
             'frontier-cargo-terminal', 'frontier-command-comms', 'frontier-fabrication-workshop', 'frontier-hydroponics',
             'frontier-medical-center', 'frontier-power-plant', 'frontier-trade-exchange',
             'heritage-administrative-offices', 'heritage-cathedral', 'heritage-church', 'heritage-commercial-center',
             'heritage-government-hall', 'heritage-medical-center', 'heritage-transit-terminal', 'hpg-headquarters',
             'imperial-administrative-offices', 'imperial-commercial-center', 'imperial-courtyard-habitat',
             'imperial-government-hall', 'imperial-industrial-works', 'imperial-medical-center', 'imperial-transit-terminal',
             'neo-futurist-arena')
# The game cuts these buildings into hexes, whose width on screen picks the level (BoardIndustrial.level): the units of the
# largest pixel each level shows at, with the 10 % hysteresis: made for 80 and 24 pixels a hex. The game takes the first
# from 100 (TreeLod.PROPS), where it passes as well.
PIXEL = {1: 83.125/88, 2: 83.125/26.4}
SAMPLES = {1: 1, 2: 3}  # A pixel's samples along each side.
PICTURE = 1000  # The most samples across a picture: only the HPG is too large for the rest.
SHARE = .4  # Of the triangles of the level before,
MOST = {1: 12000, 2: 4000}  # and no more than this for a building of up to five hexes; the HPG gets more by its size,
LARGEST = {1: 16000, 2: 6400}  # but no more than this.
CELL = {1: 1.0, 2: 1.6}  # Windows closer than this many pixels become one.
# Lattice masts, (foot, height of a bay). Their members are a tenth of the second level's pixel and would show as loose dots.
MASTS = {'civic-tower': (410, 6.25)}
# What the pictures would drop, dark on a dark floor or shallow: every piece within these boxes (low corner, high corner) goes by its
# shape alone, up to the level before them. Shadows come from the near level, so a roof that sinks lies in its own shadow.
MACHINES = {'hpg-headquarters': ((2, (136, -194, 0), (213, -99, 46)), (2, (242, -169, 8), (282, -97, 31)),  # The generators,
                                 (2, (-569, -23, 54), (-468, 16, 68)), (2, (-265, -81, 54), (-135, 49, 70)),  # guns and bearing,
                                 (1, (-477, 121, -1), (-403, 218, 41.5)), (1, (-477, -218, -1), (-403, -121, 41.5)),  # round towers,
                                 (1, (356, 113, 32), (415, 175, 60)), (1, (235, 135, 17.5), (285, 165, 24)),  # turret, annex
                                 (1, (330, -62, 35.8), (470, 64, 52)), (1, (161, 8, 35), (178, 32, 46)))}  # and the wing's roof.
# Finishes that take no colour from what went: on this dark brown a few pale fittings would turn the whole roof grey.
PLAIN = {'hpg-headquarters': ('structures/lunar/regolith-concrete',)}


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


@functools.lru_cache(None)
def mean_colour(path):
    """A texture's mean, linear."""
    texels = np.asarray(Image.open(path).convert('RGB').resize((64, 64), Image.BOX), dtype=float)/255
    return np.where(texels <= .04045, texels/12.92, ((texels+.055)/1.055)**2.4).reshape(-1, 3).mean(axis=0)


def paint(material):
    """A material's look for the pictures: (its mean albedo, its light), linear."""
    key = material['id']
    file = fl.TEXTURES/(key.split('#')[0]+'.tres')
    source = read_material(file, fl.TEXTURES) if file.is_file() else None
    albedo, light = np.array(material['diffuse'][:3], dtype=float), np.array(material.get('emissive', [0, 0, 0]), dtype=float)
    if source:
        albedo = albedo*mean_colour(source['albedo'])
    if material.get('extras', {}).get('mmEmission') == 'off' or '#emission-off' in key:
        light = np.zeros(3)
    elif source and source['emission'] is not None:
        light = (light if light.any() else np.ones(3))*mean_colour(source['emission'])
    return albedo, light


def parts_of(soup, materials):
    """A soup as rewrite takes it: [(vertices, triangles, material)], corners that agree in everything shared. The materials
    keep the near model's order: where a pane and its wall come to one depth, what is drawn last shows."""
    parts = []
    for key in materials:
        chosen = soup['mat'] == key
        if not chosen.any():
            continue
        rows = np.concatenate([soup[k][chosen] for k in ('pos', 'nrm', 'col', 'uv')], axis=-1).reshape(-1, 12)
        vertices, triangles = np.unique(rows, axis=0, return_inverse=True)
        parts.append((vertices, triangles.reshape(-1, 3), key))
    return parts


def closed_mast(soup, foot, bay):
    """The soup with the lattice above foot as solid bays, half as wide and each in the paint most of it has. Lamps stay."""
    height = soup['pos'][..., 2].mean(axis=1)
    lattice = height > foot
    lamps = lattice & np.array([building_lod.is_lit(key) for key in soup['mat']])
    area = np.linalg.norm(far_simplify.cross(soup['pos']), axis=1)
    out = {key: [value[~lattice | lamps]] for key, value in soup.items()}
    for k in range(int(np.ceil((soup['pos'][..., 2].max()-foot)/bay))):
        mine = np.flatnonzero(lattice & (soup['mat'] == 'structures/common/painted-steel') & (np.floor((height-foot)/bay) == k))
        paints = np.unique(soup['col'][mine].mean(axis=1).round(2), axis=0, return_inverse=True)[1].ravel()
        mine = mine[paints == np.bincount(paints, area[mine]).argmax()]
        radius = max(1.5, .5*np.linalg.norm(soup['pos'][mine, :, :2], axis=-1).max())
        ring = [(radius*np.cos(a), radius*np.sin(a)) for a in np.pi/2+np.arange(3)*2*np.pi/3]
        low, high = foot+k*bay, min(foot+(k+1)*bay, soup['pos'][..., 2].max())
        for p, q in zip(ring, ring[1:]+ring[:1]):
            quad = np.array([(*p, low), (*q, low), (*q, high), (*p, high)])
            normal = far_simplify.unit(np.cross(quad[1]-quad[0], quad[2]-quad[0]))
            for corners in (quad[[0, 1, 2]], quad[[0, 2, 3]]):
                for key, value in dict(pos=corners, nrm=np.tile(normal, (3, 1)), col=np.tile(soup['col'][mine].mean(axis=(0, 1)), (3, 1)),
                                       uv=corners[:, 1:]/18, mat=soup['mat'][mine[0]]).items():
                    out[key].append(np.asarray(value)[None])
    return {key: np.concatenate(value) for key, value in out.items()}


def within(soup, boxes):
    """Which triangles belong to a connected piece that lies in one of the boxes, bolts and the like apart."""
    piece = far_simplify.pieces_of(soup)
    low, high = np.full((piece.max()+1, 3), np.inf), np.full((piece.max()+1, 3), -np.inf)
    np.minimum.at(low, piece, soup['pos'].min(axis=1))
    np.maximum.at(high, piece, soup['pos'].max(axis=1))
    inside = np.any([((low >= a) & (high <= b)).all(axis=1) for a, b in boxes], axis=0)
    return (inside & ((high-low).max(axis=1) > 7))[piece]


def by_shape(soup, pixel, flush):
    """The soup simplified without pictures. flush: its slits close, and the lights sunk in them come up onto the shell."""
    if not flush:
        return far_simplify.collapse(soup, .32*pixel)
    lit = np.array([building_lod.is_lit(key) for key in soup['mat']])
    shell, lights = (far_simplify.collapse(far_simplify.take(soup, chosen), tolerance*pixel)
                     for chosen, tolerance in ((~lit, .45), (lit, .22)))
    lights['pos'] = lights['pos']+lights['nrm']*.8*pixel
    return {key: np.concatenate([shell[key], lights[key]]) for key in soup}


def part_overlaps(path, levels):
    """Lift each far triangle that lies in the plane of a larger one and looks different, until no two compete for one depth.
    Triangle by triangle, as the crack that leaves is a twentieth of a pixel."""
    for _ in range(8):
        doc, blob = face_overlaps.load(path)
        drawn = face_overlaps.groups(path, doc)
        lifted = False
        for level, parts in levels.items():
            faces = face_overlaps.Faces(doc, blob, drawn[f'lod{level}'])
            rivals, step = {}, {}
            for *_, i, j in faces.overlaps():
                rivals.setdefault(i, []).append(j), rivals.setdefault(j, []).append(i)
            first = np.cumsum([0]+[len(triangles) for _, triangles, _ in parts])
            for k in sorted(rivals, key=lambda k: (-faces.area[k], k)):
                step[k] = 1+max((step[r] for r in rivals[k] if r in step), default=-1)
                if not step[k]:
                    continue
                part = np.searchsorted(first, faces.order[k], 'right')-1
                vertices, triangles, key = parts[part]
                triangle = faces.order[k]-first[part]
                corners = vertices[triangles[triangle]]
                x, y, z = faces.n[k]*face_overlaps.LIFT*step[k]  # glTF is Y up.
                corners[:, :3] += x, -z, y
                triangles[triangle] = len(vertices)+np.arange(3)
                parts[part] = np.concatenate([vertices, corners]), triangles, key
                lifted = True
        if not lifted:
            return
        rewrite(path, levels)


def build(stem):
    path = AUTHORED/(stem+'.glb')
    near, materials = near_level(path)
    looks = {m['id']: paint(m) for m in materials}
    windows = {key for key in looks if building_lod.is_lit(key)}
    clear = {m['id'] for m in materials if m.get('alphaMode') == 'BLEND'}
    cards = {m['id'] for m in materials if 'alphaTest' in m}
    # See-through glass stays as it is: behind it the pictures show what stands there.
    count, levels, glass = {0: len(near['pos'])}, {}, np.isin(near['mat'], list(clear))
    near, glass = far_simplify.take(near, ~glass), far_simplify.take(near, glass)
    span = np.ptp(near['pos'].reshape(-1, 3), axis=0).max()
    for level, pixel in PIXEL.items():
        pixel = max(pixel, span/PICTURE)
        samples = max(1, min(SAMPLES[level], int(PICTURE*pixel/span)))
        budget = int(min(MOST[level]*max(1, span/415), SHARE*count[level-1], LARGEST[level]))
        if level == 2 and stem in MASTS:
            near = closed_mast(near, *MASTS[stem])
        rest, aside = near, [glass]
        if stem in MACHINES:
            apart = within(near, [box for last, *box in MACHINES[stem] if level <= last])
            rest = far_simplify.take(near, ~apart)
            aside.append(by_shape(far_simplify.take(near, apart), pixel, level == 2))
        budget -= sum(len(part['pos']) for part in aside)
        # At the second a window's reveal is a third of a pixel: the panes lie flush on a closed wall.
        soup = far_simplify.far_level(rest, looks, windows, cards, pixel, samples, budget, CELL[level],
                                      flush=level == 2, plain=PLAIN.get(stem, ()))
        soup = {key: np.concatenate([part[key] for part in [soup, *aside]]) for key in soup}
        count[level], levels[level] = len(soup['pos']), parts_of(soup, looks)
    rewrite(path, levels)
    part_overlaps(path, levels)
    return stem, count


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        for stem, count in pool.map(build, sys.argv[1:] or BUILDINGS):
            print('FAR', stem, *count.values(), flush=True)
