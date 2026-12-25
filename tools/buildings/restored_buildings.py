"""The near levels of classic-church and neo-futurist-arena, the earlier designs restored from history.

Run: python tools/buildings/restored_buildings.py, then authored_far.py classic-church neo-futurist-arena for the distant ones.
They exist only as GLBs, so ORIGINALS names the commit whose geometry and pigments each starts from. Materials, extras and
helpers stay as the file under data/models holds them; only the near level is written again.
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS/'buildings'))
sys.path.insert(0, str(TOOLS/'blender/mm_materials'))
import glb
import weathering
from glb_geometry import display, linear

AUTH = ROOT/'data/models/buildings/authored'
ORIGINALS = {'classic-church': '2a3caa33cc', 'neo-futurist-arena': '5c10055fbc'}
# Neo's concrete pigments, by the display colour its original holds: its own palette, for walls of about .30 on the finish.
NEO_CONCRETE = {
    (.52, .55, .54): (.559, .591, .580),
    (.86, .88, .88): (.922, .943, .943),
    (.88, .87, .80): (.943, .933, .858),
    (.84, .87, .82): (.901, .933, .879),
    (.62, .64, .62): (.666, .687, .666),
    (.58, .61, .59): (.623, .655, .634),
    (.51, .54, .53): (.548, .580, .570),
    (.30, .44, .38): (.324, .473, .409),
    (.71, .74, .73): (.762, .794, .783),
    (.69, .71, .70): (.740, .762, .751),
}
# How rundown the classic church's concrete is, and the heights that shed soot: weathering.weather_vertices.
CLASSIC_WEATHER = .35, (18, 54)
COUNT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
DTYPE = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}
POSED = {'translation', 'rotation', 'scale', 'matrix'}


def read(doc, binary, index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    n = COUNT[a['type']]
    data = np.frombuffer(binary, dtype=DTYPE[a['componentType']], count=a['count']*n, offset=v.get('byteOffset', 0)+a.get('byteOffset', 0))
    return data.reshape(-1, n) if n > 1 else data


def original(stem):
    raw = subprocess.check_output(['git', 'show', f'{ORIGINALS[stem]}:data/models/buildings/authored/{stem}.glb'], cwd=ROOT)
    length = int.from_bytes(raw[12:16], 'little')
    return json.loads(raw[20:20+length]), raw[28+length:]


def level_root(doc, stem):
    return next(i for i, n in enumerate(doc['nodes']) if n.get('name') == stem+'-lod0')


def shell(doc, binary, stem, materials):
    """The stored near level joined to one module: (flat Z-up vertices, {material index in the file written: indices})."""
    vertices, parts = [], {}
    root = level_root(doc, stem)
    assert not POSED & set(doc['nodes'][root])
    for k in doc['nodes'][root]['children']:
        node = doc['nodes'][k]
        assert not POSED & set(node)
        primitives = doc['meshes'][node['mesh']]['primitives']
        at = primitives[0]['attributes']
        assert all(p['attributes'] == at for p in primitives)
        p, n, c, t = (read(doc, binary, at[key]) for key in ('POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0'))
        first = len(vertices)//weathering.STRIDE
        # glTF Y up to the model's Z up, and back in Writer.stored.
        vertices += np.column_stack((p[:, 0], -p[:, 2], p[:, 1], n[:, 0], -n[:, 2], n[:, 1], c, t)).astype(float).ravel().tolist()
        for q in primitives:
            key = materials[doc['materials'][q['material']]['name']]
            parts.setdefault(key, []).extend(first+int(i) for i in read(doc, binary, q['indices']))
    return vertices, parts


class Writer:
    """The file's buffer laid out again, one view per accessor."""

    def __init__(self, doc, binary):
        self.source, self.binary = doc, binary
        self.doc = copy.deepcopy(doc)
        self.doc['accessors'], self.doc['bufferViews'] = [], []
        self.blob = bytearray()
        self.copied = {}

    def add(self, array, kind, component, target, bounds=False):
        payload = array.astype(DTYPE[component]).tobytes()
        self.doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.blob), 'byteLength': len(payload), 'target': target})
        self.blob += payload
        self.blob += b'\0'*(-len(self.blob) % 4)
        accessor = {'bufferView': len(self.doc['bufferViews'])-1, 'componentType': component, 'count': len(array), 'type': kind}
        if bounds:
            accessor['min'], accessor['max'] = [float(x) for x in array.min(0)], [float(x) for x in array.max(0)]
        self.doc['accessors'].append(accessor)
        return len(self.doc['accessors'])-1

    def keep(self, index):
        if index not in self.copied:
            a = self.source['accessors'][index]
            target = self.source['bufferViews'][a['bufferView']].get('target', 34962)
            self.copied[index] = self.add(read(self.source, self.binary, index), a['type'], a['componentType'], target, 'min' in a)
            if a.get('normalized'):
                self.doc['accessors'][self.copied[index]]['normalized'] = True
        return self.copied[index]

    def stored(self, name, vertices, parts):
        """A new mesh of the given parts, its primitives named as the exporter names them."""
        v = np.asarray(vertices).reshape(-1, weathering.STRIDE)
        attributes = {
            'POSITION': self.add(np.column_stack((v[:, 0], v[:, 2], -v[:, 1])), 'VEC3', 5126, 34962, True),
            'NORMAL': self.add(np.column_stack((v[:, 3], v[:, 5], -v[:, 4])), 'VEC3', 5126, 34962),
            'COLOR_0': self.add(v[:, 6:10], 'VEC4', 5126, 34962),
            'TEXCOORD_0': self.add(v[:, 10:12], 'VEC2', 5126, 34962),
        }
        component = 5125 if len(v) > 65535 else 5123
        return {'name': name, 'primitives': [{'attributes': attributes, 'indices': self.add(np.asarray(indices), 'SCALAR', component, 34963),
                                'mode': 4, 'extras': {'mmPart': name+'-'+str(i)}, 'material': key}
                               for i, (key, indices) in enumerate(parts.items())]}


def rewrite(stem, vertices, parts):
    """Writes the near level over the file's; the file's other content stays."""
    path = AUTH/(stem+'.glb')
    doc, binary = glb.read_glb(path)
    writer = Writer(doc, binary)
    out = writer.doc
    root = level_root(doc, stem)
    written = {doc['nodes'][k]['mesh'] for k in doc['nodes'][root]['children']}
    for index, mesh in enumerate(out['meshes']):
        if index not in written:
            for p in mesh['primitives']:
                p['attributes'] = {k: writer.keep(a) for k, a in p['attributes'].items()}
                p['indices'] = writer.keep(p['indices'])
    scene = out['scenes'][out.get('scene', 0)]
    name = stem+'-lod0-shell'
    out['meshes'].append(writer.stored(name, vertices, parts))
    out['nodes'].append({'name': name, 'mesh': len(out['meshes'])-1})
    out['nodes'][root]['children'] = [len(out['nodes'])-1]
    # What the scene no longer reaches goes.
    live, pending = set(), list(scene['nodes'])
    while pending:
        i = pending.pop()
        live.add(i)
        pending += out['nodes'][i].get('children', [])
    order = sorted(live)
    new_node = {old: new for new, old in enumerate(order)}
    used = sorted({out['nodes'][i]['mesh'] for i in live if 'mesh' in out['nodes'][i]})
    new_mesh = {old: new for new, old in enumerate(used)}
    for i in order:
        node = out['nodes'][i]
        if 'mesh' in node:
            node['mesh'] = new_mesh[node['mesh']]
        if 'children' in node:
            node['children'] = [new_node[c] for c in node['children']]
    out['nodes'] = [out['nodes'][i] for i in order]
    out['meshes'] = [out['meshes'][i] for i in used]
    scene['nodes'] = [new_node[i] for i in scene['nodes']]
    out['buffers'] = [{'byteLength': len(writer.blob)}]
    glb.validate(out, path, ROOT/'data/models')
    glb.write_glb(path, out, bytes(writer.blob))
    print(stem, sum(len(i) for i in parts.values())//3, 'triangles')


def repaint(vertices, parts, concrete):
    """Gives the concrete its authored pigment; a vertex no other finish shares."""
    other = {i for key, part in parts.items() if key not in concrete for i in part}
    for i in {i for key, part in parts.items() if key in concrete for i in part}:
        assert i not in other, 'shared vertex would change another finish'
        at = i*weathering.STRIDE+6
        pigment = NEO_CONCRETE[tuple(round(display(c), 2) for c in vertices[at:at+3])]
        vertices[at:at+3] = [linear(c) for c in pigment]


def weather(vertices, parts, concrete):
    amount, ledges = CLASSIC_WEATHER
    weathering.weather_vertices(vertices, [part for key, part in parts.items() if key in concrete],
                                [part for key, part in parts.items() if key not in concrete], amount, ledges, float)


def build(stem, finish):
    current, _ = glb.read_glb(AUTH/(stem+'.glb'))
    materials = {m['name']: i for i, m in enumerate(current['materials'])}
    vertices, parts = shell(*original(stem), stem, materials)
    finish(vertices, parts, {i for name, i in materials.items() if 'cast-concrete' in name})
    rewrite(stem, vertices, parts)


if __name__ == '__main__':
    build('classic-church', weather)
    build('neo-futurist-arena', repaint)
