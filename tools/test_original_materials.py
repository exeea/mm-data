"""Check original map provenance and Material Maker exports without opening an editor or writing images."""
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

from materials import export

sys.path.insert(0, str(Path(__file__).parent / 'blender/mm_materials'))
from tres import read_material  # noqa: E402


class OriginalMaterialsTest(unittest.TestCase):
    def test_catalog_and_sources(self):
        catalog = json.loads((export.BAKED / 'materials.json').read_bytes())
        resources = {p.relative_to(export.BAKED).with_suffix('').as_posix(): p
                     for p in export.BAKED.rglob('*.tres')}
        self.assertEqual(set(resources), set(catalog['loose']) | set(catalog['constrained']))
        inputs = set()
        for project in export.ROOT.rglob('*.ptex'):
            self.assertIn(project.parent.relative_to(export.ROOT).as_posix(), resources)
            for node in export.nodes(json.loads(project.read_bytes())):
                if node['type'] == 'image':
                    path = (project.parent / node['parameters']['image'].removeprefix('%PROJECT_PATH%/')).resolve()
                    self.assertTrue(path.is_file(), path)
                    inputs.add(path)
        # Only retained local illustrations live beside the graphs. Provider images are shared with the game.
        self.assertEqual(set(export.ROOT.rglob('*.png')), {p for p in inputs if p.is_relative_to(export.ROOT)})
        maps = {(tres.parent / name).resolve() for tres in resources.values()
                for name in re.findall(r'path="([^"]+\.png)"', tres.read_text())}
        # The flat debug swatch, floe field and solid crown footprints are read independently.
        maps.add(export.BAKED / 'structures/buildings/debug-white.png')
        maps.add(export.BAKED / 'terrain/ice/ice-sheet_floes.png')
        maps.update((export.BAKED / 'vegetation/impostors').glob('*_crown.png'))
        self.assertEqual(set(export.BAKED.rglob('*.png')), maps)
        # The game reads 8 bits per channel, and install_original.py installs them.
        for path in maps:
            with path.open('rb') as image:
                self.assertLessEqual(image.read(25)[24], 8, path)

    def test_originals(self):
        manifest = json.loads((export.ROOT / 'originals.json').read_bytes())
        projects = {p.parent.relative_to(export.ROOT).as_posix(): p for p in export.ROOT.rglob('*.ptex')
                    if export.target(p) == export.ORIGINAL_TARGET}
        self.assertEqual(projects.keys(), manifest['materials'].keys())
        for key, record in manifest['materials'].items():
            with self.subTest(material=key):
                path = projects[key]
                graph = json.loads(path.read_bytes())
                node = export.material(graph)
                targets = node['shader_model']['exports']
                self.assertEqual(list(targets), [export.ORIGINAL_TARGET])
                files = targets[export.ORIGINAL_TARGET]['files']
                self.assertEqual([(f['type'], f['file_name']) for f in files], [('template', '$(path_prefix).tres')])
                # A graph that repairs a supplied map reads it from the sources and exports its own.
                repaired = {n['parameters']['suffix'].removeprefix('$project_')
                            for n in export.nodes(graph) if n['type'] == 'export'}
                inputs = {(path.parent / n['parameters']['image'].removeprefix('%PROJECT_PATH%/')).resolve()
                          for n in export.nodes(graph) if n['type'] == 'image'}
                resource = export.BAKED / (key + '.tres')
                spec = read_material(resource, export.BAKED)
                self.assertEqual(spec['albedo'], export.BAKED / (key + '_albedo.png'))
                references = {(resource.parent / f).resolve()
                              for f in re.findall(r'path="([^"]+\.png)"', resource.read_text())}
                supplied, shipped = set(), set()
                for role, original in record['maps'].items():
                    asset, name = original.split('/', 1) if '/' in original else (record['asset'], original)
                    provider = manifest['assets'][asset]
                    source = provider['files'][name]
                    self.assertIn(provider['provider'], ('ambientCG', 'Poly Haven'))
                    self.assertTrue((source.get('download') or provider['download']).startswith('https://'))
                    # A map may be another material's identical file: the .tres names the one this role reads.
                    own = export.BAKED / f'{key}_{role}.png'
                    installed = own if own in references else next(
                        (file for file in references if file.stem.endswith(f'_{role}')), own)
                    shipped.add(installed)
                    image, digest = installed, source.get('installedSha256', source['sha256'])
                    if role in repaired:
                        image, digest = path.parents[1] / 'sources' / name, source['sha256']
                    self.assertEqual(hashlib.sha256(image.read_bytes()).hexdigest(), digest, str(image))
                    supplied.add(image)
                self.assertLessEqual(repaired, record['maps'].keys())
                self.assertEqual(inputs, supplied)
                self.assertEqual(references, shipped)


if __name__ == '__main__':
    unittest.main()
