"""The far levels of the kits modelled in Blender: walls, gun emplacements and turrets' parts, whose files hold named modules.

    python far_modules.py [walls/light/pier standard/gun-emplacement-light turrets/modular/ppc ...]

Each module is reduced (far_levels.py) by itself, its box, joints and names kept, with the near level's own materials. The
near level, and a middle one modelled in Blender, stay as they are but for faces in one plane (far_levels.repaired), glaring decks
(toned) and the heavier gun emplacements' corners (cornered). Run it after exporting a near level from Blender.
"""
import copy
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent/'blender/mm_materials')]
import face_overlaps  # noqa: E402
import building_lod  # noqa: E402
import far_levels as fl  # noqa: E402
import glb  # noqa: E402

BUILDINGS = fl.DATA/'models/buildings'
# Which files get which levels, made from the one before, and the units of a pixel where each starts to draw. A kit's hexes
# switch as far_levels.py says; a turret's farthest level at 32 pixels of its whole length (FormationLod.MEK_LOD2_PIXELS).
FAR = {2: fl.PIXEL[2]}  # The civilian walls' scaffold is thinner than a pixel throughout: its middle level is modelled.
FILES = {'walls/civilian/*.glb': FAR, 'walls/[!c]*/*.glb': fl.PIXEL, 'walls/castle_brian/*.glb': fl.PIXEL,
         'standard/gun-emplacement-*.glb': fl.PIXEL, 'turrets/modular/*.glb': {2: 1.1}}
# The wall families' finishes and tones, by what a material's name says it dresses (every steel and concrete of theirs has 18 units
# a repeat): ribs of their wall's concrete, and gunmetal painted, not bare, which shows its panels on the shaded side. Castle
# Brian's trim, its broad pillars, is dark concrete: painted, their sloped feet mirrored the sun white.
CONCRETE, PAINTED = 'cast-concrete', 'painted-steel'
TONES = {'heavy': {'concrete': (CONCRETE, (.84, .83, .80)), 'armor': (CONCRETE, (.62, .62, .61)), 'trim': (CONCRETE, (.50, .51, .51)),
                   'frame': (None, (.22, .23, .24)), 'deck': (None, (.38, .38, .38))},
         'hardened': {'armor': (PAINTED, (.17, .185, .21)), 'frame': (PAINTED, (.08, .088, .10)), 'trim': (PAINTED, (.25, .27, .30))},
         'castle_brian': {'armor': (PAINTED, (.09, .098, .115)), 'trim': (CONCRETE, (.27, .28, .30)), 'frame': (PAINTED, (.045, .05, .06))}}
# A gun emplacement's outline from above tells its class: the medium one keeps the square blocks at its corners that Blender holds;
# these stand in place of them on the heavier ones, inside the same box (half its breadth), in (the corners' material, tone).
CORNERS = {'gun-emplacement-heavy': ('bastion', 25, 'cast-concrete', (.87, .87, .87)),
           'gun-emplacement-hard': ('arrowhead', 26, 'satin-steel', (.15, .175, .20)),
           'gun-emplacement-castle-brian': ('tower', 26.3, 'satin-steel', (.085, .097, .12))}
UV = 12.0  # Units a repeat on them.
TOP = 17.8  # Their height: just under the deck, which lies over their inner ends.
DECK = .6  # No deck of plate is brighter: bare steel mirrors the sky white over a whole roof.
TYPES = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}
SIZES = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def ring(sides, radius, middle, z, turn=.5):
    """A regular polygon round a corner's middle on its diagonal."""
    angles = (np.arange(sides)+turn)*2*np.pi/sides
    return np.stack([middle+radius*np.cos(angles), middle+radius*np.sin(angles), np.full(sides, z)], axis=1)


def outline(z, *points):
    return np.array([(x, y, z) for x, y in points], dtype=float)


def square(low, high, z):
    return outline(z, (low, low), (high, low), (high, high), (low, high))


def corner(shape, box, tone):
    """One corner (east and north of the middle) as (points, 'body' or the material of its own, a tone a point) polygons."""
    faces, tone, steel, dark = [], np.array(tone), np.array((.15, .17, .20)), np.array((.02, .025, .03))

    def solid(*rings, key='body', tone=tone, foot=.5, lid=True):
        """Walls from ring to ring, dark at the ground, and a lid."""
        for low, high in zip(rings, rings[1:]):
            shade = [foot if z == 0 else 1 for z in (low[0, 2], high[0, 2])]
            for i in range(len(low)):
                j = (i+1) % len(low)
                faces.append((np.array([low[i], low[j], high[j], high[i]]), key, [tone*shade[0]]*2+[tone*shade[1]]*2))
        if lid:
            faces.append((rings[-1], key, [tone]*len(rings[-1])))

    def port(low, high):
        """An embrasure in the wall between two rings' sides: a steel frame with a dark opening."""
        across, up = low[1]-low[0], (high[0]+high[1]-low[0]-low[1])/2
        out, middle = np.cross(across, up)/np.linalg.norm(np.cross(across, up)), low.mean(axis=0)
        for half, foot, top, step, key, colour in ((.36, .54, .90, .25, 'satin-steel', steel), (.24, .62, .82, .32, 'matte-steel', dark)):
            quad = [middle+across*s+up*v+out*step for s, v in ((-half, foot), (half, foot), (half, top), (-half, top))]
            faces.append((np.array(quad), key, [colour]*4))
            if key == 'satin-steel':
                for i in range(4):
                    a, b = quad[i], quad[(i+1) % 4]
                    faces.append((np.array([a-out*step, b-out*step, b, a]), key, [colour*.7]*4))

    if shape == 'bastion':  # A round drum under an armoured cupola.
        radius = 6.7
        middle = box-radius
        low, high = ring(12, radius/np.cos(np.pi/12), middle, 0), ring(12, 5.6, middle, 16.2)
        low[:, :2] = low[:, :2].clip(max=box)
        solid(low, high)
        solid(ring(8, 3.7, middle, 16.2), ring(8, 2.7, middle, TOP), key='satin-steel', tone=steel)
        for i in (11, 2):  # Its sides to the east and the north.
            port(low[[i, (i+1) % 12]], high[[i, (i+1) % 12]])
    elif shape == 'arrowhead':  # A star fort's: its tip at the corner, its flanks drawn in, a sunk lid inside a pale rim.
        def head(tip, flank, back, z):
            return outline(z, (back, back), (flank, back), (tip, tip), (back, flank))

        low, high = head(box, 20.4, 11.9, 0), head(23.6, 18.8, 12.4, TOP)
        solid(low, high, lid=False)
        inner, floor = head(21.9, 17.9, 13.4, TOP), head(21.9, 17.9, 13.4, TOP-.8)
        solid(high, inner, floor, tone=tone*1.5, lid=False)
        faces.append((floor, 'body', [tone*.6]*4))
        for i in (1, 2):
            port(low[[i, i+1]], high[[i, i+1]])
    else:  # A broad tower: its cap on a flare, merlons at the corners of it that the deck does not cover.
        low, neck, cap = square(11.9, box, 0), square(12.9, 23.4, 14.6), square(11.4, 24.9, 16.0)
        solid(low, neck, lid=False)
        solid(neck, square(11.4, 24.9, 15.2), cap, tone=tone*1.35, lid=False)
        faces.append((cap, 'body', [tone*.75]*4))
        for x, y in ((20.6, 11.4), (20.6, 20.6), (11.4, 20.6)):
            solid(*(outline(z, (x, y), (x+4.3, y), (x+4.3, y+4.3), (x, y+4.3)) for z in (16.0, TOP)), tone=tone*1.6)
        for i in (1, 2):
            port(low[[i, i+1]], neck[[i, i+1]])
    return faces


def z_up(v):
    return np.stack([v[..., 0], -v[..., 2], v[..., 1]], axis=-1)


def y_up(v):
    return np.stack([v[..., 0], v[..., 2], -v[..., 1]], axis=-1)


class File:
    def __init__(self, path):
        self.path = path
        self.doc, binary = glb.read_glb(path)
        self.binary = bytearray(binary)

    def group(self, level):
        """The scene's node of a level, or None."""
        return next((i for i in self.doc['scenes'][0]['nodes'] if self.doc['nodes'][i]['name'].endswith(f'-lod{level}')), None)

    def values(self, index):
        item = self.doc['accessors'][index]
        view, dtype, size = self.doc['bufferViews'][item['bufferView']], np.dtype(TYPES[item['componentType']]), SIZES[item['type']]
        assert view.get('byteStride', dtype.itemsize*size) == dtype.itemsize*size
        rows = np.frombuffer(self.binary, dtype, item['count']*size, view.get('byteOffset', 0)+item.get('byteOffset', 0)).reshape(-1, size).copy()
        return rows/np.iinfo(dtype).max if item.get('normalized') else rows

    def add(self, rows, kind, target, **more):
        self.binary.extend(b'\0'*(-len(self.binary) % 4))
        component = next(code for code, name in TYPES.items() if np.dtype(name) == rows.dtype)
        self.doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.binary), 'byteLength': rows.nbytes, 'target': target})
        self.binary.extend(rows.tobytes())
        self.doc['accessors'].append({'bufferView': len(self.doc['bufferViews'])-1, 'componentType': component, 'count': len(rows), 'type': kind, **more})
        return len(self.doc['accessors'])-1

    def soup(self, mesh):
        """A mesh's triangles as far_levels.py takes them; a material's name is its number, a lamp's says that it shines."""
        parts = []
        for primitive in self.doc['meshes'][mesh]['primitives']:
            index, attributes = self.values(primitive['indices']).ravel(), primitive['attributes']
            assert not set(attributes)-{'POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0'}

            def read(key, other):
                rows = np.tile(np.array(other, dtype=float), (len(index), 1))
                if key in attributes:
                    own = self.values(attributes[key])[index]
                    rows[:, :own.shape[1]] = own  # A colour may lack its alpha.
                return rows.reshape(-1, 3, len(other))

            material = self.doc['materials'][primitive['material']]
            name = str(primitive['material'])+('#emission-on' if any(material.get('emissiveFactor', [0])) else '')
            parts.append({'pos': z_up(read('POSITION', (0, 0, 0))), 'nrm': z_up(read('NORMAL', (0, 0, 1))), 'col': read('COLOR_0', (1, 1, 1, 1)),
                          'uv': read('TEXCOORD_0', (0, 0)), 'mat': np.full(len(index)//3, name)})
        return fl.joined(*parts)

    def mesh(self, name, soup, coloured):
        """Write a mesh of the soup, a primitive a material, equal corners shared; its number."""
        primitives = []
        for key in sorted(set(soup['mat'].tolist()), key=lambda key: int(key.split('#')[0])):
            chosen = soup['mat'] == key
            rows = np.concatenate([y_up(soup['pos'][chosen]), y_up(soup['nrm'][chosen]), soup['uv'][chosen], soup['col'][chosen]], axis=2)
            rows, index = np.unique(rows.reshape(-1, 12).round(5), axis=0, return_inverse=True)
            point = rows[:, :3].astype('<f4')
            attributes = {'POSITION': self.add(point, 'VEC3', 34962, min=point.min(axis=0).tolist(), max=point.max(axis=0).tolist()),
                          'NORMAL': self.add(rows[:, 3:6].astype('<f4'), 'VEC3', 34962), 'TEXCOORD_0': self.add(rows[:, 6:8].astype('<f4'), 'VEC2', 34962)}
            if coloured:
                attributes['COLOR_0'] = self.add((rows[:, 8:].clip(0, 1)*65535).round().astype('<u2'), 'VEC4', 34962, normalized=True)
            primitives.append({'attributes': attributes, 'indices': self.add(index.astype('<u2').reshape(-1, 1), 'SCALAR', 34963),
                               'material': int(key.split('#')[0])})
        self.doc['meshes'].append({'name': name, 'primitives': primitives})
        return len(self.doc['meshes'])-1

    def far(self, level, pixel):
        """Copy the group of the level before with its modules reduced."""
        nodes, materials = self.doc['nodes'], self.doc['materials']
        # Wire hides nothing behind it, as glass.
        clear = [{'id': str(i), 'alphaMode': 'BLEND'} for i, m in enumerate(materials) if m.get('alphaMode', 'OPAQUE') != 'OPAQUE']

        def copied(index):
            node = copy.deepcopy(nodes[index])
            node['name'] = node['name'].replace(f'-lod{level-1}', f'-lod{level}')
            if 'mesh' in node:
                near = self.soup(node['mesh'])
                own = fl.reduced(near, clear, level, box=True, pixel=pixel)
                corners = near['pos'].reshape(-1, 3)
                own['pos'] = own['pos'].clip(corners.min(axis=0), corners.max(axis=0))
                coloured = any('COLOR_0' in p['attributes'] for p in self.doc['meshes'][node['mesh']]['primitives'])
                node['mesh'] = self.mesh(node['name'], own, coloured)
            if 'children' in node:
                node['children'] = [copied(child) for child in node['children']]
            nodes.append(node)
            return len(nodes)-1

        old, scene = self.group(level), self.doc['scenes'][0]['nodes']
        made = copied(self.group(level-1))
        if old is not None:
            scene.remove(old)
        scene.append(made)

    def texture(self, finish):
        """The number of a shared board material's texture, added where the file has none."""
        textures, images = self.doc['textures'], self.doc['images']
        for index, texture in enumerate(textures):
            if images[texture['source']]['uri'].endswith(f'/{finish}_albedo.png'):
                return index
        uri = images[0]['uri']
        images.append({**images[0], 'uri': uri[:uri.rindex('/')+1]+finish+'_albedo.png'})
        textures.append({**textures[0], 'source': len(images)-1})
        return len(textures)-1

    def toned(self):
        """Give a wall family's parts their finish and tone (TONES), and darken the other decks' vertex colours to DECK."""
        for primitive in (p for mesh in self.doc['meshes'] for p in mesh['primitives']):
            name, attributes = self.doc['materials'][primitive['material']]['name'], primitive['attributes']
            finish, tone = next((look for part, look in TONES.get(self.path.parent.name, {}).items() if f'_{part}_' in name), (None, None))
            if finish:
                self.doc['materials'][primitive['material']]['pbrMetallicRoughness']['baseColorTexture']['index'] = self.texture(finish)
            if tone is None and 'diamond' not in name and '_deck_' not in name:
                continue
            colour = np.ones((self.doc['accessors'][attributes['POSITION']]['count'], 4))
            if 'COLOR_0' in attributes:
                own = self.values(attributes['COLOR_0'])
                colour[:, :own.shape[1]] = own
            wanted = colour[:, :3].clip(max=DECK) if tone is None else np.tile(tone, (len(colour), 1))
            if np.abs(colour[:, :3]-wanted).max() > .001:
                colour[:, :3] = wanted
                attributes['COLOR_0'] = self.add((colour*65535).round().astype('<u2'), 'VEC4', 34962, normalized=True)

    def cornered(self):
        """Give a heavier gun emplacement its class's corners (CORNERS) in place of whatever stands at the ground storey's."""
        if self.path.stem not in CORNERS:
            return
        shape, box, body, tone = CORNERS[self.path.stem]
        node = next(node for node in self.doc['nodes'] if node['name'].endswith('-lod0-base0'))
        near = self.soup(node['mesh'])
        points = near['pos'].reshape(-1, 3)
        parts = building_lod.connected_pieces(points.round(3), np.arange(len(points)).reshape(-1, 3))[::3]
        for part in np.unique(parts):
            low = np.abs(near['pos'][parts == part].reshape(-1, 3)[:, :2]).min(axis=0)
            if min(low) > 11 and np.ptp(np.sign(near['pos'][parts == part][..., :2]), axis=(0, 1)).max() == 0:
                parts[parts == part] = -1
        numbers = {m['name']: str(i) for i, m in enumerate(self.doc['materials'])}
        made = {key: [] for key in near}
        for points, key, tones in corner(shape, box, tone):
            for i in range(1, len(points)-1):
                own = points[[0, i, i+1]]
                normal = np.cross(own[1]-own[0], own[2]-own[0])
                normal = normal/np.linalg.norm(normal)
                along = np.array([-normal[1], normal[0], 0]) if abs(normal[2]) < .9 else np.array([1., 0, 0])
                along = along/np.linalg.norm(along)
                uv = np.stack([own@along, -(own@np.cross(normal, along))], axis=1)/UV
                colour = np.array([[*tones[k], 1] for k in (0, i, i+1)])
                for quarter in range(4):
                    turn = np.linalg.matrix_power(np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]), quarter)
                    for name, rows in (('pos', own@turn.T), ('nrm', np.tile(normal@turn.T, (3, 1))), ('col', colour), ('uv', uv)):
                        made[name].append(rows)
                    made['mat'].append(numbers[body if key == 'body' else key])
        kept = parts != -1
        node['mesh'] = self.mesh(node['name'], fl.joined({key: rows[kept] for key, rows in near.items()}, {key: np.array(rows) for key, rows in made.items()}), True)

    def packed(self):
        """Drop what no node in the scene uses."""
        doc, source, kept = self.doc, self.binary, {key: {} for key in ('nodes', 'meshes', 'materials', 'accessors')}

        def use(key, index, walk):
            if index not in kept[key]:
                kept[key][index] = None  # Its place, before what it holds.
                kept[key][index] = walk(copy.deepcopy(doc[key][index]))
            return list(kept[key]).index(index)

        def node(item):
            if 'mesh' in item:
                item['mesh'] = use('meshes', item['mesh'], mesh)
            if 'children' in item:
                item['children'] = [use('nodes', child, node) for child in item['children']]
            return item

        def mesh(item):
            for primitive in item['primitives']:
                primitive['attributes'] = {key: use('accessors', index, dict) for key, index in primitive['attributes'].items()}
                primitive['indices'] = use('accessors', primitive['indices'], dict)
                if 'material' in primitive:
                    primitive['material'] = use('materials', primitive['material'], dict)
            return item

        doc['scenes'][0]['nodes'] = [use('nodes', index, node) for index in doc['scenes'][0]['nodes']]
        self.binary, views = bytearray(), []
        for item in kept['accessors'].values():
            view = dict(doc['bufferViews'][item['bufferView']])
            size = np.dtype(TYPES[item['componentType']]).itemsize*SIZES[item['type']]*item['count']
            start = view.get('byteOffset', 0)+item.pop('byteOffset', 0)
            self.binary.extend(b'\0'*(-len(self.binary) % 4))
            views.append({**view, 'byteOffset': len(self.binary), 'byteLength': size})
            self.binary.extend(source[start:start+size])
            item['bufferView'] = len(views)-1
        used = sorted({m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in kept['materials'].values()
                       if 'baseColorTexture' in m.get('pbrMetallicRoughness', {})})
        for material in kept['materials'].values():
            if 'baseColorTexture' in material.get('pbrMetallicRoughness', {}):
                slot = material['pbrMetallicRoughness']['baseColorTexture']
                slot['index'] = used.index(slot['index'])
        doc['textures'] = [doc['textures'][index] for index in used]
        sources = sorted({texture['source'] for texture in doc['textures']})
        doc['images'] = [doc['images'][index] for index in sources]
        for texture in doc['textures']:
            texture['source'] = sources.index(texture['source'])
        doc.update({key: list(items.values()) for key, items in kept.items()}, bufferViews=views, buffers=[{'byteLength': len(self.binary)}])

    def triangles(self, level):
        def count(index):
            node = self.doc['nodes'][index]
            own = sum(self.doc['accessors'][p['indices']]['count']//3 for p in self.doc['meshes'][node['mesh']]['primitives']) if 'mesh' in node else 0
            return own+sum(count(child) for child in node.get('children', []))
        return count(self.group(level))


def tilt(points, top):
    """Raise a roof's arm (glTF, Y up, north -Z) from nothing at the hex's edge to a hand over its junction's deck, and lower its
    crown under the junction's, one side more than the other, so that two arms never meet in one plane."""
    points[:, 1] += np.clip((36+points[:, 2])/11, 0, 1)*(.15+.08*points[:, 0]/15)*np.interp(points[:, 1], (top-1, top), (1, -1))


def parted(path):
    """Set apart the faces in one plane where a wall's arm lies over its junction or the arm beside it: face_overlaps.py looks at
    each module alone."""
    doc, blob = face_overlaps.load(path)
    nodes = {node['name']: node for node in doc['nodes'] if 'mesh' in node}
    turn = face_overlaps.matrix({'rotation': [0, .5, 0, .75**.5]})  # To the next hexside.

    def faces(*parts):
        return face_overlaps.Faces(doc, blob, [(primitive, m@face_overlaps.matrix(node)) for node, m in parts
                                               for primitive in doc['meshes'][node['mesh']]['primitives']])

    for name, arm in nodes.items():
        if not name.endswith('-link-n'):
            continue
        if '-roof0' in name and faces((arm, np.eye(4)), (arm, turn)).overlaps():
            points = [face_overlaps.view(doc, blob, index) for index in
                      {primitive['attributes']['POSITION'] for primitive in doc['meshes'][arm['mesh']]['primitives']}]
            top = max(own[:, 1].max() for own in points)
            for own in points:
                tilt(own, top)
        for _ in range(5):
            both = faces((nodes[name.removesuffix('-link-n')], np.eye(4)), (arm, np.eye(4)))
            for (accessor, vertex), shift in both.lift(both.overlaps()).items():
                face_overlaps.view(doc, blob, accessor)[vertex] += shift.astype(np.float32)
    face_overlaps.save(path, doc, blob)


def storey(node):
    """What keeps its height (ConnectedKit): every module and a storey's arms, each by itself; a roof's arms are tilted."""
    return node if '-base0' in node or '-floor0' in node or '-roof0' in node and '-link' not in node else None


def repaired(path):
    def mend(path):
        for _ in range(2):  # What the second lifts can meet a face of its own module.
            parted(path)
            fl.lifted(path)

    fl.repaired(path, storey, mend)


def build(path, pixels):
    repaired(path)
    file = File(path)
    file.toned()
    file.cornered()
    for level, pixel in pixels.items():
        file.far(level, pixel)
    file.packed()
    glb.check_part_names(file.doc)
    glb.write_glb(path, file.doc, bytes(file.binary))
    repaired(path)
    print('FAR', path.relative_to(BUILDINGS).with_suffix('').as_posix(), *(file.triangles(level) for level in range(3)), flush=True)


if __name__ == '__main__':
    for pattern, pixels in FILES.items():
        for path in sorted(BUILDINGS.glob(pattern)):
            if not sys.argv[1:] or path.relative_to(BUILDINGS).with_suffix('').as_posix() in sys.argv[1:]:
                build(path, pixels)
