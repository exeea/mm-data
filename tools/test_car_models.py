"""Check the deployed road cars, including the three reduced meshes used at board scale."""
import math
from pathlib import Path
import sys
import unittest

from glb_geometry import read_glb
from unit_model_geometry import cross, sub

sys.path.insert(0, str(Path(__file__).resolve().parent / 'vehicle-assets'))
from car_body import CARS, PANE, TRIANGLE_BUDGETS  # noqa: E402
from photo_shell import BOARD, TEXTURES  # noqa: E402

VEHICLES = BOARD / 'scenery/vehicles'


class RoadCarTest(unittest.TestCase):
    def test_scale_contact_and_winding(self):
        for name, spec in CARS.items():
            previous = math.inf
            for lod, budget in enumerate(TRIANGLE_BUDGETS):
                with self.subTest(car=name, level=lod):
                    mesh = read_glb(VEHICLES / (name+'.glb'), lod)['meshes'][0]
                    vertices = mesh['vertices']
                    self.assertTrue(all(map(math.isfinite, vertices)))
                    points = [vertices[i:i+3] for i in range(0, len(vertices), 12)]
                    normals = [vertices[i+3:i+6] for i in range(0, len(vertices), 12)]
                    self.assertTrue(all(abs(math.hypot(*n)-1) < 1e-5 for n in normals))
                    length = max(p[1] for p in points) - min(p[1] for p in points)
                    # Lamps, plates and bumpers may stand up to 5 cm (.13) off either end of the body.
                    self.assertGreater(length, spec['length']-.06)
                    self.assertLess(length, spec['length']+.26)
                    self.assertAlmostEqual(min(p[2] for p in points), 0)
                    contacts = {(x > 0, round(y, 4)) for x, y, z in points if abs(z) < 1e-6}
                    # A round tyre touches the ground in one line. The farthest level's flat tyre stands on its whole length.
                    feet = [y+r*end for y, r in spec['wheels'] for end in ((-1, 1) if lod == 3 else (0,))]
                    self.assertEqual(contacts, {(side, round(y, 4)) for side in (False, True) for y in feet})
                    triangles = sum(len(part['indices']) for part in mesh['parts']) // 3
                    self.assertLessEqual(triangles, budget)
                    self.assertLess(triangles, previous)
                    previous = triangles
                    for part in mesh['parts']:
                        indices = part['indices']
                        for i in range(0, len(indices), 3):
                            triangle = indices[i:i+3]
                            a, b, c = (points[k] for k in triangle)
                            face = cross(sub(b, a), sub(c, a))
                            alignment = sum(x*y for k in triangle for x, y in zip(face, normals[k]))
                            self.assertGreater(alignment, 0, (part['id'], i//3))

    def test_only_bodywork_can_be_repainted_and_only_near_glass_blends(self):
        self.assertEqual({'car', 'car-minivan', 'car-wagon', 'car-hatchback'}, set(CARS))
        glass = (TEXTURES / 'structures/vehicles/car-glass.tres').read_text()
        self.assertIn('transparency = 1', glass)
        self.assertIn('blend_mode = 4', glass)
        body = 'structures/vehicles/car'
        self.assertIn('metadata/mmPaintMask = true', (TEXTURES / (body+'.tres')).read_text())
        for name in CARS:
            for lod in range(3):
                with self.subTest(car=name, level=lod):
                    model = read_glb(VEHICLES / (name+'.glb'), lod)
                    slot, = model['extras']['mmColourSlots']
                    self.assertEqual('Paint', slot['name'])
                    self.assertEqual(19, len(dict(slot['presets'])))
                    self.assertEqual(slot['colour'], dict(slot['presets'])['Red'])
                    mesh = model['meshes'][0]
                    materials = {m['id']: m for m in model['materials']}
                    parts = {p['meshpartid']: p['materialid'] for p in model['nodes'][0]['parts']}
                    self.assertIn(body, parts.values())
                    self.assertIn('../../textures/'+body+'_albedo.png',
                                  [texture['filename'] for texture in materials[body]['textures']])
                    self.assertEqual(lod == 0, PANE in parts.values())
                    for part in mesh['parts']:
                        key = parts[part['id']]
                        material = materials[key]
                        self.assertEqual(key == PANE, material.get('alphaMode') == 'BLEND')
                        if key == PANE:
                            self.assertTrue(material['doubleSided'])
                        self.assertNotIn('alphaTest', material)
                        self.assertEqual({int(key == body)}, {mesh['slots'][i] for i in part['indices']})
                        for texture in material['textures']:
                            self.assertNotIn('data', texture)
                            self.assertTrue((VEHICLES / texture['filename']).is_file(), texture['filename'])


if __name__ == '__main__':
    unittest.main()
