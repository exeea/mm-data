"""The board's folder, and its shared materials as the model generators write them into a GLB (standard library only)."""
from pathlib import Path

BOARD = Path(__file__).resolve().parents[2]/'data/models/board'
TEXTURES = BOARD/'textures'


def material(key, depth):
    """A board material as the generators write it: the maps its folder holds."""
    textures = []
    for kind, suffix in (('DIFFUSE', 'albedo'), ('NORMAL', 'normal'), ('AMBIENT', 'orm'), ('METALLIC_ROUGHNESS', 'orm')):
        if (TEXTURES/f'{key}_{suffix}.png').is_file():
            textures.append({'id': key, 'type': kind, 'filename': f'{depth}textures/{key}_{suffix}.png', 'wrapS': 10497, 'wrapT': 10497,
                             'minFilter': 9987, 'magFilter': 9729})
    assert textures and textures[0]['type'] == 'DIFFUSE', key
    return {'id': key, 'diffuse': [1.0, 1.0, 1.0], 'roughness': 1.0, 'metallic': 1.0, 'textures': textures}
