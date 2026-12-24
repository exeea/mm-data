"""Choose distant geometry for the bay kits without producing any images.

Run after building a near kit, e.g. python far_levels.py building-hard civic/civic
The far view uses the same material, UVs, paint, light and shadow response as the near view.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent/'blender/mm_materials'))

import kit_json  # noqa: E402
from glb_geometry import read_glb, write_glb  # noqa: E402
import building_lod  # noqa: E402
from tres import read_material  # noqa: E402

ROOT = HERE.parents[1]
DATA = ROOT/'data'
TEXTURES = DATA/'models/board/textures'


def near_pieces(glb):
    """The near level's pieces: name -> triangles (N,3,3), their normals (N,3,3), colours (N,3,4), UVs (N,3,2), materials."""
    model = read_glb(glb, 0, linear_colors=True)
    # Level groups named after another stem (hangar_light_a-pieces-lod0): the game takes any name ending in its level.
    roots = [node for node in model['nodes'] if not node['parts'] and node['children'] and node['id'].rsplit('-lod', 1)[-1].isdigit()]
    if roots:
        model['nodes'] = next(node for node in roots if node['id'].endswith('-lod0'))['children']
    # The file's materials of this level alone: a far level written before has its own.
    used = {ref['materialid'] for node in model['nodes'] for ref in node['parts']}
    model['materials'] = [m for m in model['materials'] if m['id'] in used]
    return model, piece_triangles(model)


def piece_triangles(model):
    mesh = model['meshes'][0]
    vertices = np.asarray(mesh['vertices'], dtype=np.float64).reshape(-1, 12)
    parts = {p['id']: np.asarray(p['indices'], dtype=np.int64).reshape(-1, 3) for p in mesh['parts']}
    result = {}
    for node in model['nodes']:
        indices, materials = [], []
        for ref in node['parts']:
            indices.append(parts[ref['meshpartid']])
            materials += [ref['materialid']]*len(parts[ref['meshpartid']])
        if indices:
            tri = vertices[np.concatenate(indices)]
            result[node['id'].rsplit('-lod', 1)[0]] = {'pos': tri[..., 0:3], 'nrm': tri[..., 3:6], 'col': tri[..., 6:10],
                                                       'uv': tri[..., 10:12], 'mat': np.array(materials)}
    return result


def lights(materials):
    """The material's light is shared by all levels. Keep the GLB's explicit off switch."""
    result = []
    for material in materials:
        key = material['id']
        if material.get('extras', {}).get('mmEmission') == 'off' or '#emission-off' in key:
            continue
        path = TEXTURES/(key.split('#')[0]+'.tres')
        if any(material.get('emissive', [])) or (path.is_file() and read_material(path, TEXTURES)['emission'] is not None):
            result.append(key)
    return result



def frame(elevation, azimuth):
    """A view from (elevation, azimuth) in degrees: its forward, right and up axes."""
    e, a = math.radians(elevation), math.radians(azimuth)
    forward = np.array([-math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)])
    right = np.cross(forward, (0, 0, 1.0)) if elevation < 90 else np.array([1.0, 0, 0])
    right /= np.linalg.norm(right)
    return forward, right, np.cross(right, forward)


def covering(px, width, height):
    """The samples of a width x height grid (centres at half units) that triangles projected to (N,3,2) cover, in chunks:
    (the chunk's triangles, each one's samples by index into the grid, whether it covers each, its barycentrics there)."""
    low = np.floor(px.min(axis=1)).astype(int)
    span = np.ceil(np.log2(np.maximum(1, (np.ceil(px.max(axis=1)).astype(int)-low).max(axis=1)+1))).astype(int)
    area = (px[:, 1, 0]-px[:, 0, 0])*(px[:, 2, 1]-px[:, 0, 1])-(px[:, 2, 0]-px[:, 0, 0])*(px[:, 1, 1]-px[:, 0, 1])
    for size in np.unique(span):
        side = 1 << size
        gx, gy = (g.ravel() for g in np.meshgrid(np.arange(side), np.arange(side)))
        members = np.flatnonzero((span == size) & (np.abs(area) > 1e-12))
        step = max(1, 2_000_000//side**2)
        for start in range(0, len(members), step):
            t = members[start:start+step]
            x, y = low[t, :1]+gx, low[t, 1:]+gy
            (ax, ay), (bx, by), (cx, cy) = (px[t, k].T[..., None] for k in range(3))
            w0 = ((bx-x-.5)*(cy-y-.5)-(cx-x-.5)*(by-y-.5))/area[t, None]
            w1 = ((cx-x-.5)*(ay-y-.5)-(ax-x-.5)*(cy-y-.5))/area[t, None]
            w2 = 1-w0-w1
            inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & (x >= 0) & (x < width) & (y >= 0) & (y < height)
            yield t, np.clip(y*width+x, 0, width*height-1), inside, (w0, w1, w2)



def visible_samples(pos, facing, forward, right, up, scale):
    """Count the nearest samples owned by each triangle in a single view."""
    p = pos[facing]
    xy = np.stack([p@right, p@up], axis=-1)*scale
    xy -= xy.reshape(-1, 2).min(axis=0)-1
    width, height = np.ceil(xy.reshape(-1, 2).max(axis=0)).astype(int)+2
    depth = p@forward
    nearest = np.full(width*height, np.inf)
    winner = np.full(width*height, -1)
    for t, point, inside, weights in covering(xy, width, height):
        samples = point[inside]
        distance = sum(weights[k]*depth[t, k, None] for k in range(3))[inside]
        np.minimum.at(nearest, samples, distance)
        front = distance <= nearest[samples]
        winner[samples[front]] = facing[t[np.nonzero(inside)[0][front]]]
    return np.bincount(winner+1, minlength=len(pos)+1)[1:]


def distant(piece, materials, pixel, bay=False, panel=False):
    """Select whole triangles from the preceding level, from the board's low, oblique and overhead views.

    A wall only shows from the street. Roof details and stand-alone buildings show from all sides.
    Keep panes and lights even when small. Glass and foliage must never hide what stands behind them.
    """
    pos, normals, names = piece['pos'], piece['nrm'], piece['mat']
    cross = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    front = cross*np.sign((cross*normals.sum(axis=1)).sum(axis=1))[:, None]
    glass = np.isin(names, [m['id'] for m in materials if m.get('alphaMode') == 'BLEND'])
    cards = np.isin(names, [m['id'] for m in materials if 'alphaTest' in m])
    solid = ~(glass | cards)
    count = np.zeros(len(pos), dtype=int)
    bearings = range(-60, 61, 30) if panel else range(0, 360, 45)
    views = [(e, a) for e in (10, 38) for a in bearings]+[(90, 0)]
    for elevation, bearing in views:
        view = frame(elevation, bearing)
        faces = np.flatnonzero((front@view[0] < 0) & solid)
        if len(faces):
            samples = (1.35 if bay else 1.75)/pixel
            count = np.maximum(count, visible_samples(pos, faces, *view, samples))
        if elevation >= 38 and cards.any():
            count = np.maximum(count, visible_samples(pos, np.flatnonzero(cards), *view, 1.7/pixel))
    kept = (count >= 2) | glass
    lit = np.array(['#emission-' in k and 'emission-off' not in k for k in names])
    kept |= lit
    kept |= ((count > 0) & (cards | (np.char.find(names, 'glass') >= 0)))
    # Keep a whole connected panel whenever a sliver of it is visible. Cutting
    # individual triangles would leave holes in buttresses and window jambs.
    points = pos.reshape(-1, 3)
    groups = building_lod.connected_pieces(points, np.arange(len(points)).reshape(-1, 3))[::3]
    kept = np.bincount(groups, kept)[groups] > 0
    # The underside and the back of a bay are hidden by the floor or wall.
    outward = np.linalg.norm(front[:, :2], axis=1)
    kept &= (outward > -front[:, 2]*.15) | glass | cards
    if panel:
        kept &= (front[:, 1] <= 0) | (front[:, 2] > 0) | (np.abs(front[:, 0]) > .15*outward) | glass | cards
    # Fixtures can point down or shine through a glass panel from inside the building.
    kept |= lit
    if bay:
        # ConnectedKit measures width and storey height from the remaining geometry.
        for axis in (0, 2):
            for edge in (pos[..., axis].min(), pos[..., axis].max()):
                if not np.any(pos[kept, :, axis] == edge):
                    touching = np.flatnonzero((pos[..., axis] == edge).any(axis=1))
                    kept[touching[np.linalg.norm(cross[touching], axis=1).argmax()]] = True
    return kept


def fortress_hull(name, piece):
    """Fit the near kit's openings to the light fortress's closed distant hull.

    One hex can repeat a bay on six sides of every storey. Keep the panes and the
    entrance on the wall section, so the interior cut still has one continuous edge.
    """
    prefix = 'structures/buildings/fortress-'
    points = piece['pos']
    width, _, height = points.max(axis=(0, 1))
    faces, materials = [], []

    def face(material, a, b, c, d):
        faces.extend(((a, b, c), (a, c, d)))
        materials.extend((prefix+material, prefix+material))

    # Keep the front at the top coping's projection. The end pieces and the
    # adjoining bays have to be on the same line, even above a ground plinth.
    def panel(x0, x1, z0, z1, material='wall', y=-1.55):
        face(material, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

    if name == 'battlements-merlon':
        # Continuous parapet and raised concrete block with an uninterrupted roof edge.
        z, front, back = 1.75, -1.74, 2.62
        crest = points[points[..., 2] == height, 0]
        left, right = crest.min(), crest.max()
        panel(0, width, 0, z, 'concrete', front)
        panel(width, 0, .6, z, 'concrete', back)
        face('concrete', (0, front, z), (width, front, z), (width, back, z), (0, back, z))
        face('roof', (0, front, 0), (width, front, 0), (width, back, 0), (0, back, 0))
        panel(left, right, z, height, 'concrete', front)
        panel(right, left, z, height, 'concrete', back)
        face('concrete', (left, back, z), (left, front, z), (left, front, height), (left, back, height))
        face('concrete', (right, front, z), (right, back, z), (right, back, height), (right, front, height))
        rim = np.array([(left, front), (right, front), (right, back), (left, back)])
        inner = rim + np.array([[.8, .8], [-.8, .8], [-.8, -.8], [.8, -.8]])
        for i in range(4):
            face('concrete', (*rim[i-1], height), (*rim[i], height), (*inner[i], height), (*inner[i-1], height))
        face('dark', *((*pt, height) for pt in inner))
    else:
        panel(0, width, 0, height)
        if not name.endswith('-plain'):
            # Separate the narrow frame from the cross-section used to measure rooms.
            door = name.endswith('-door')
            surface = 'steel' if door else 'glass'
            opening = points[(piece['mat'] == prefix+surface) & (piece['nrm'][:, 0, 1] < -.99)]
            left, _, bottom = opening.min(axis=(0, 1))
            right, _, top = opening.max(axis=(0, 1))
            inset = .12 if door else .24
            middle = (left+right)*.5
            panel(left, right, bottom, top, 'dark', -1.59)
            panel(left+inset, middle-inset/2, bottom+inset, top-inset, surface, -1.63)
            panel(middle+inset/2, right-inset, bottom+inset, top-inset, surface, -1.63)

    pos = np.asarray(faces)
    normal = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    uv = pos[:, :, [0, 2]]
    for i, axis in enumerate((0, 2)):
        side = np.abs(normal[:, axis]) > .5
        uv[side, :, i] = pos[side, :, 1]
    materials = np.array(materials)
    colours = np.ones((*pos.shape[:2], 4))
    if name == 'battlements-merlon':
        for key in set(materials):
            colours[materials == key] = piece['col'][piece['mat'] == key].mean(axis=(0, 1))
    return dict(pos=pos, nrm=np.repeat(normal[:, None], 3, axis=1), col=colours,
                uv=uv/[12, -12], mat=materials)


def far_kit(kit, folder):
    model, near = near_pieces(DATA/'models/buildings'/folder/f'{kit}-pieces.glb')
    if kit == 'building-light':
        return model, {k: fortress_hull(k, p) for k, p in near.items() if k.startswith('battlements-')}
    pieces = {}
    for name, piece in near.items():
        panel = not any(token in name for token in ('roof', 'vent', 'hatch', 'stack', 'seam', 'parapet', 'tank',
                                                     'fan-', 'spire', 'ledge', 'chimney'))
        keep = distant(piece, model['materials'], pixel=1, bay=True, panel=panel)
        pieces[name] = {key: value[keep] for key, value in piece.items()}
    return model, pieces


def write(kit, model, faces, folder='standard', out=None):
    """Write the pieces and kit layout. All image files are independent of this command."""
    source = DATA/'models/buildings'/folder
    directory = out/folder if out else source
    layout = {}
    if kit == 'building-light':
        # The default light building shares this GLB. Keep its original distant pieces,
        # the editor layout and the measured hull. Only the battlements used the retired atlas.
        far = read_glb(source/f'{kit}-pieces.glb', 1, linear_colors=True)
        layout = {node['id']: node for node in far['nodes']}
        faces = piece_triangles(far) | faces
        used = {m['id'] for m in model['materials']}
        used.update(material for item in faces.values() for material in item['mat'])
        model['materials'] = [m for m in far['materials'] if m['id'] in used]
    vertices, parts, nodes, kept = [], [], [], set()
    for name, item in faces.items():
        by_material = {}
        for t, key in enumerate(item['mat'].tolist()):
            first = len(vertices)//12
            for k in range(3):
                vertices.extend([*item['pos'][t, k], *item['nrm'][t, k], *item['col'][t, k], *item['uv'][t, k]])
            by_material.setdefault(key, []).extend((first, first+1, first+2))
        kept.update(by_material)
        refs = []
        for k, (key, indices) in enumerate(by_material.items()):
            parts.append({'id': f'{name}-far-{k}', 'type': 'TRIANGLES', 'indices': indices})
            refs.append({'meshpartid': f'{name}-far-{k}', 'materialid': key})
        key = name+'-lod1'
        nodes.append({**layout.get(key, {}), 'id': key, 'parts': refs, 'children': []})
    far = {'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': vertices, 'parts': parts}],
           'nodes': nodes,
           'materials': [m for m in model['materials'] if m['id'] in kept]}
    directory.mkdir(parents=True, exist_ok=True)
    write_glb(directory/f'{kit}-pieces.glb', levels={0: model, 1: far}, linear_colors=True, extras=model.get('extras') or None)
    count = sum(len(p['indices'])//3 for p in parts)
    if kit == 'building-light':
        if out:
            (directory/f'{kit}.json').write_bytes((source/f'{kit}.json').read_bytes())
        return count
    spec = json.loads((source/f'{kit}.json').read_text(encoding='utf-8'))
    for owner in [*spec['roofs'].values(), *spec['variants'], spec.get('shared', {})]:
        for runs in [owner.get('runs', [])] + [owner.get(role, []) for role in ('base', 'floor', 'top')]:
            for run in runs if isinstance(runs, list) else [runs]:
                run.pop('far', None)
    for roof in spec['roofs'].values():
        roof['heights'] = roof['heights'][:1]
    # The original walls need their roof slab at all distances.
    spec.get('shared', {}).pop('hull', None)
    (directory/f'{kit}.json').write_text(kit_json.dumps(spec)+'\n', encoding='utf-8', newline='\n')
    return count


if __name__ == '__main__' and len(sys.argv) > 1:
    arguments = sys.argv[1:]
    out = None
    if arguments[0] == '--out':
        out, arguments = Path(arguments[1]), arguments[2:]
    for name in arguments:
        # A kit of another folder as <folder>/<kit>: civic/civic.
        folder, _, kit = name.rpartition('/')
        folder = folder or 'standard'
        model, faces = far_kit(kit, folder)
        triangles = write(kit, model, faces, folder, out=out)
        print('FAR', kit, 'pieces', len(faces), 'triangles', triangles)
