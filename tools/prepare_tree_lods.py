"""Refresh the camera-facing fourth level of a board plant with Python and NumPy.

Only the quad, its numeric lighting factors and its alpha cutoff belong in the GLB. MegaMek projects
the last mesh at load time. Editing a material or changing cutout opacity needs no geometry rebuild.
"""

import argparse
import json
from pathlib import Path
import shutil

import numpy

from glb_geometry import read_glb, write_glb

BOARD = Path(__file__).resolve().parents[1] / 'data/models/board'
MANIFEST = Path(__file__).resolve().parent / 'board-models/manifest.json'


def sphere(model):
    """The impostor's centre, on the plant's axis at the height where the sphere about it that holds the mesh is
    smallest, and that sphere's radius, with room for filtering at the edges."""
    points = numpy.asarray(model['meshes'][0]['vertices']).reshape(-1, 12)[:, :3]
    across = (points[:, :2] ** 2).sum(axis=1)
    reach = lambda z: float(numpy.sqrt((across + (points[:, 2] - z) ** 2).max()))
    low, high = float(points[:, 2].min()), float(points[:, 2].max())
    for _ in range(60):
        a, b = low + (high - low) / 3, high - (high - low) / 3
        low, high = (low, b) if reach(a) < reach(b) else (a, high)
    z = (low + high) / 2
    return z, reach(z) * 1.04


def billboard(model, name, previous=None):
    height, radius = sphere(model)
    # Preserve the authored light response and winter variants when the mesh changes. New plants
    # start with a matte finish. A winter branch is solid for the purpose of wind-driven tint.
    # Thin needles and the bare twigs of a winter crown cover less of a projected sample than broad leaves.
    thin = any('/conifer-' in t['filename'] or 'canopy-snow' in m['id']
               for m in model['materials'] for t in m.get('textures', ()))
    material = {'id': 'impostor', 'diffuse': [1, 1, 1], 'alphaTest': .2 if thin else .465}
    leafy = any('alphaTest' in m and 'snow' not in m['id'] for m in model['materials'])
    light = [1, 0 if leafy else 1, 1, 0]
    if previous:
        old = next(m for m in previous['materials'] if m['id'] == 'impostor')
        material['alphaTest'] = old['alphaTest']
        light = previous['meshes'][0]['vertices'][6:10]
    if any('mmSnow' in m.get('extras', {}) for m in model['materials']):
        material['extras'] = old['extras'] if previous and 'extras' in old else {
            'mmSnow': {'colours': [[1, 1, 1, 0]] * 4}}
    vertices = []
    # The top view occupies the first column of the last row of eight by four views.
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        vertices.extend([round(x * radius, 6), round(y * radius, 6), round(height, 6), 0, 0, 1, *light,
                         (x + 1) / 16, (7 - y) / 8])
    asset = f'{name}-lod3'
    return {'id': asset,
            'meshes': [{'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': vertices,
                        'colorData': True,
                        'parts': [{'id': 'impostor', 'type': 'TRIANGLES', 'indices': [0, 1, 2, 0, 2, 3]}]}],
            'nodes': [{'id': asset, 'parts': [{'meshpartid': 'impostor', 'materialid': 'impostor'}]}],
            'materials': [material]}


def refresh(source, target, depth):
    levels = {i: read_glb(source, i, linear_colors=True) for i in range(3)}
    previous = read_glb(source, 3, linear_colors=True) if depth == 4 else None
    for model in levels.values():
        model['materials'] = [m for m in model['materials'] if m['id'] != 'impostor']
    levels[3] = billboard(levels[2], source.stem, previous)
    if target != source:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)  # Retain named spore emitters.
    write_glb(target, levels=levels, linear_colors=True, extras=levels[0].get('extras'), preserve_groups=('spores',))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plants', nargs='*', help='Plant names or manifest keys. Default to all plants.')
    parser.add_argument('--out', type=Path, default=BOARD, help='Write a separate model tree for inspection.')
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_bytes())
    names = {k for k, v in manifest.items() if k.split('/')[0] in ('vegetation', 'mars', 'fungus') and 'lods' in v}
    lookup = {Path(k).name: k for k in names}
    chosen = {lookup.get(k, k) for k in args.plants} or names
    if unknown := chosen - names:
        parser.error('Unknown plants ' + ', '.join(sorted(unknown)))
    files = {manifest[k]['mesh'] for k in chosen}
    for mesh in sorted(files):
        key = mesh.removesuffix('.glb')
        refresh(BOARD / mesh, args.out / mesh, len(manifest[key]['lods']))
        print(mesh)
    if args.out.resolve() == BOARD:
        for key in names:
            entry = manifest[key]
            if entry['mesh'] in files:
                entry['lods'][3:] = [{'node': Path(key).name + '-lod3', 'triangles': 2, 'vertices': 4}]
        MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
