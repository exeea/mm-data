"""The cargo crate's two farthest levels, from its own second one (python tools/board-models/military/build_cargo_crate_lods.py).

Level 2 keeps the faces that look out of the crate at its sides and top: the panels, the frame and the number. The
bottom, and the frame's inner sides under the panels, go. Level 3 is the five panels drawn out to the crate's box, in
their colour with the frame's darker share in it, and the number. Levels 0 and 1 stay as modelled.
"""
import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOLS))
from glb_geometry import read_glb, write_glb  # noqa: E402

CRATE = TOOLS.parent/'data/models/board/scenery/military/cargo-crate.glb'
RIM = .4  # How deep under the box's side a face still shows: the panels lie .1 to .15 in, the door's a little more.
FRAMED = .82  # The panel's colour with the frame round it, as the third level shows both.
SIDES = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1)]


def level(source, number):
    """The source level's faces that show, as the level of that number (a row: a vertex and its colour slot)."""
    name = f'{CRATE.stem}-lod{number}'
    vertices = np.c_[np.array(source['meshes'][0]['vertices'], float).reshape(-1, 12), source['meshes'][0]['slots']]
    low, high = vertices[:, :3].min(0), vertices[:, :3].max(0)
    corners, parts, entries = [], [], []
    for part, entry in zip(source['meshes'][0]['parts'], source['nodes'][0]['parts']):
        faces = vertices[np.array(part['indices'])].reshape(-1, 3, 13)
        cross = np.cross(faces[:, 1, :3]-faces[:, 0, :3], faces[:, 2, :3]-faces[:, 0, :3])
        area = np.linalg.norm(cross, axis=1)
        kept = []
        for axis, sign in SIDES:
            depth = (high[axis]-faces[:, :, axis] if sign > 0 else faces[:, :, axis]-low[axis]).max(1)
            side = faces[(cross[:, axis]*sign > .95*area) & (depth < RIM)].copy()
            if number == 3 and entry['materialid'] != CRATE.stem:
                side[:, :, axis] = (high if sign > 0 else low)[axis]+.02*sign  # The number lies on the drawn out panel.
            elif number == 3:
                # The panel is the side's largest faces (the end's is two leaves).
                sizes = np.linalg.norm(np.cross(side[:, 1, :3]-side[:, 0, :3], side[:, 2, :3]-side[:, 0, :3]), axis=1)
                side = side[sizes > .4*sizes.max()]
                points = side.reshape(-1, 13)
                near, far = points[:, :3].min(0), points[:, :3].max(0)
                for k in range(3):
                    points[:, k] = (high if sign > 0 else low)[k] if k == axis else \
                        low[k]+(points[:, k]-near[k])/(far[k]-near[k])*(high[k]-low[k])
                points[:, 6:9] *= FRAMED
                side = points.reshape(-1, 3, 13)
            kept.append(side)
        points, order = np.unique(np.concatenate(kept).reshape(-1, 13).round(5), axis=0, return_inverse=True)
        parts.append({'id': f"{name}/{entry['materialid']}", 'type': 'TRIANGLES',
                      'indices': (order.reshape(-1)+sum(map(len, corners))).tolist()})
        entries.append({'meshpartid': parts[-1]['id'], 'materialid': entry['materialid']})
        corners.append(points)
    points = np.concatenate(corners)
    mesh = {**source['meshes'][0], 'vertices': points[:, :12].reshape(-1).tolist(), 'parts': parts,
            'slots': points[:, 12].astype(int).tolist()}
    return {**source, 'id': name, 'meshes': [mesh], 'nodes': [{**source['nodes'][0], 'id': name, 'parts': entries}]}


if __name__ == '__main__':
    near = [read_glb(CRATE, level=index) for index in (0, 1)]
    levels = {0: near[0], 1: near[1], 2: level(near[1], 2), 3: level(near[1], 3)}
    write_glb(CRATE, levels=levels, extras=near[0]['extras'])
    print([sum(len(part['indices'])//3 for part in model['meshes'][0]['parts']) for model in levels.values()])
