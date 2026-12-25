"""Distant buildings use their own existing surfaces, with lighting and transparency intact."""
import json
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent/'buildings'))
import authored_far  # noqa: E402

BUILDINGS = authored_far.AUTHORED.parent
UNSEEN = ('glass-', 'base-glass-')  # The frontier greenhouse's grow lights shine down, out of any camera's sight.


class DistantMaterialsTest(unittest.TestCase):
    def check_levels(self, path, level, prefix=''):
        with path.open('rb') as stream:
            stream.seek(12)
            length, = struct.unpack('<I', stream.read(4))
            stream.read(4)
            model = json.loads(stream.read(length))
        for image in model.get('images', []):
            self.assertIn('uri', image)
            self.assertTrue((path.parent/image['uri']).is_file(), image)
        meshes = {m['name']: m['primitives'] for m in model['meshes']}
        previous = current = 0
        for name, parts in meshes.items():
            if not name.startswith(prefix) or f'-lod{level}' not in name:
                continue
            source = meshes[name.replace(f'-lod{level}', f'-lod{level-1}')]
            near = {p['material'] for p in source}
            far = {p['material'] for p in parts}
            self.assertLessEqual(far, near, name)
            for index in near:
                m = model['materials'][index]
                # The fortress glass gets its night emission from the board material.
                if (any(m.get('emissiveFactor', [])) and not name.startswith(UNSEEN) or m.get('alphaMode') == 'BLEND'
                        or m['name'] == 'structures/buildings/fortress-glass'):
                    self.assertIn(index, far, f"{name} lost {m['name']}")
            previous += sum(model['accessors'][p['indices']]['count'] for p in source)
            current += sum(model['accessors'][p['indices']]['count'] for p in parts)
        self.assertGreater(current, 0)
        self.assertLess(current, previous)

    def test_authored_buildings(self):
        for stem in authored_far.BUILDINGS:
            model = authored_far.AUTHORED/(stem+'.glb')
            with self.subTest(model=model.name):
                self.check_levels(model, 2)

    def test_fortress_uses_the_same_materials_at_distance(self):
        self.check_levels(BUILDINGS/'standard/building-light-pieces.glb', 1, 'battlements-')

    def test_bay_kits(self):
        for file in BUILDINGS.glob('*/*.json'):
            spec = json.loads(file.read_bytes())
            if spec.get('style') == 'bays' and file.stem != 'building-light':  # Its far walls are its author's.
                with self.subTest(kit=file.name):
                    self.check_levels(file.parent/spec['pieces'], 1)
