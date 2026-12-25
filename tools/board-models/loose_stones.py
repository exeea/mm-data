"""Run: python tools/board-models/loose_stones.py [--out BOARD]

The loose stones VulkanStone draws over the scatter stand's supports, data/models/board/rocks/loose.glb: eight blocks and
eight boulders as rocks.py shapes them, each with the splinters that broke off it, at two distances. A stone fills the
unit circle and the height 0 to 1 and stands about .28 deep in the ground. Its vertices hold their own normals, its tone
as a grey pigment and how open it lies to the sky in TEXCOORD0.y. Needs Python and NumPy.
"""
import sys
from pathlib import Path

import numpy as np

from rocks import BOARD, edged, rock, unit, write_glb

GROUND = .28
# The seed of each stone, picked by eye for shapes that stand low and differ.
SEEDS = {'block': (31, 32, 33, 34, 35, 36, 37, 38), 'boulder': (31, 32, 33, 34, 35, 36, 37, 38)}


def normals(points, faces):
    """As in BoardShape: every face weighted by its area and its angle at the corner."""
    face = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    result = np.zeros_like(points)
    for i in range(3):
        u = unit(points[faces[:, (i + 1) % 3]] - points[faces[:, i]])
        v = unit(points[faces[:, (i + 2) % 3]] - points[faces[:, i]])
        angle = np.arccos((u * v).sum(axis=1).clip(-1, 1))
        np.add.at(result, faces[:, i], face * angle[:, None])
    return unit(result)


def pieces(kind, index):
    """Each piece's kind, seed, place, turn, tilt, half widths, height and foot, tone and triangles near and far."""
    random = np.random.default_rng(230 + index + 50 * (kind == 'block'))
    # The stone lies tumbled over, to one side of the circle; its splinters on the other, the largest at its foot.
    radius, side = random.uniform(.80, .92), random.uniform(0, 2 * np.pi)
    at = -(1 - radius) * .95 * np.array([np.cos(side), np.sin(side)])
    yield (kind, SEEDS[kind][index], at, side + np.pi / 2 + random.normal() * .5, random.uniform(.2, .5) * random.choice((-1, 1)),
           radius, random.uniform(.52, .85) * radius, 1, 0, 1, 170, 44)
    for k in range(3 + index % 3):
        size = random.uniform(.20, .29) if k == 0 else random.uniform(.08, .16)
        angle, out = side + random.normal() * (.35 if k == 0 else 1.0), random.uniform(.90, .995) - size
        yield (kind, SEEDS[kind][index] * 31 + k, (out * np.cos(angle), out * np.sin(angle)), random.uniform(0, 6.3), random.normal() * .4, size,
               size * random.uniform(.6, .95), size * random.uniform(1.0, 1.5), GROUND - size * random.uniform(.35, .6),
               random.uniform(.86, 1.12), 24, 10)


def stone(kind, index):
    """The triangles of the near and the far level with each corner's tone."""
    levels = [[], []]
    for shape, seed, (x, y), turn, tilt, wide, deep, high, foot, tone, near, far in pieces(kind, index):
        fine = near > 100
        shapes = rock(shape, seed, (2 * wide, 2 * deep, high), near, (far,), .02 * wide if fine else .05 * wide, 4 if fine else 2)
        over = np.array([[np.cos(tilt), 0, np.sin(tilt)], [0, 1, 0], [-np.sin(tilt), 0, np.cos(tilt)]])
        shapes = [triangles @ over for triangles in shapes]
        corners = shapes[0].reshape(-1, 3)
        middle, low = (corners.max(axis=0) + corners.min(axis=0)) / 2, corners[:, 2].min()
        reach = np.linalg.norm(corners[:, :2] - middle[:2], axis=1).max()
        for level, triangles in zip(levels, (shapes[0], edged(shapes[1]))):
            p = (triangles - (*middle[:2], low)) * (wide / reach, wide / reach, high / np.ptp(corners[:, 2]))
            p = p @ np.array([[np.cos(turn), np.sin(turn), 0], [-np.sin(turn), np.cos(turn), 0], [0, 0, 1]]) + (x, y, foot)
            p[..., :2] /= np.maximum(1, np.linalg.norm(p[..., :2], axis=-1, keepdims=True))
            level.append((p.clip((-1, -1, 0), 1), tone))
    return levels


def model():
    mesh, nodes = {'attributes': ['POSITION', 'NORMAL', 'COLOR', 'TEXCOORD0'], 'vertices': [], 'parts': []}, []
    for kind in SEEDS:
        for index in range(8):
            for level, batch in enumerate(stone(kind, index)):
                indices = []
                for triangles, tone in batch:
                    points, faces = np.unique(triangles.reshape(-1, 3).round(7), axis=0, return_inverse=True)
                    faces = faces.reshape(-1, 3)
                    normal = normals(points, faces)
                    # Dust lies on what faces up, soil clings to the foot, and the ground takes half the light down there.
                    above = np.clip((points[:, 2] - GROUND) * 2.4, 0, 1)
                    pigment = (tone * (.86 + .14 * normal[:, 2]) * (.52 + .48 * above)).clip(0, 1)
                    indices.extend((faces.ravel() + len(mesh['vertices']) // 12).tolist())
                    for p, n, shade, open_ in zip(points, normal, pigment, .55 + .45 * above, strict=True):
                        mesh['vertices'].extend([*p, *n, shade, shade, shade, 1, 0, open_])
                name = f'loose-{kind}-{index}-lod{level}'
                mesh['parts'].append({'id': name, 'type': 'TRIANGLES', 'indices': indices})
                nodes.append({'id': name, 'parts': [{'meshpartid': name, 'materialid': 'geometry'}]})
    print([len(part['indices']) // 3 for part in mesh['parts']], len(mesh['vertices']) // 12, 'vertices')
    return {'meshes': [mesh], 'nodes': nodes, 'materials': [{'id': 'geometry', 'diffuse': [1, 1, 1]}]}


if __name__ == '__main__':
    target = Path(sys.argv[2]) if sys.argv[1:2] == ['--out'] else BOARD
    write_glb(target / 'rocks/loose.glb', model(), linear_colors=True)
