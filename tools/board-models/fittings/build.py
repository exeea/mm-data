"""Builds the roof, colony and frontier fittings.

Run: python tools/board-models/fittings/build.py [folder or folder/name ...]   (none: all; e.g. roofs colony/airlock)
Writes data/models/board/scenery/<folder>/<name>.glb with three levels of detail, four for a small object. The shapes and
the rule that draws each level are in shapes.py, the props in roofs.py, colony.py and frontier.py. The same output each
run.
"""
import sys

from colony import COLONY
from frontier import FRONTIER
from roofs import GENERATOR_SLOTS, ROOFS
from shapes import build

FOLDERS = {'roofs': ROOFS, 'colony': COLONY, 'frontier': FRONTIER}
SLOTS = {'generator-ring': GENERATOR_SLOTS, 'generator-slit': GENERATOR_SLOTS}

if __name__ == '__main__':
    wanted = sys.argv[1:]
    for folder, props in FOLDERS.items():
        for name, draw in props.items():
            if wanted and folder not in wanted and f'{folder}/{name}' not in wanted:
                continue
            levels = build(f'scenery/{folder}/{name}', draw, SLOTS.get(name))
            triangles = [level[0] for level in levels]
            print(f'{folder}/{name}:', ' / '.join(map(str, triangles)))
