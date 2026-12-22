"""Check the cutout masks that the board and shadow passes share."""
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS / 'blender/mm_materials'))
from tres import read_material  # noqa: E402

TEXTURES = TOOLS.parent / 'data/models/board/textures'


class PlantMaterialTest(unittest.TestCase):
    def test_card_uvs_keep_whole_leaflets(self):
        plants = TEXTURES / 'vegetation'
        files = [*plants.rglob('*-cutout.tres'), plants / 'marsh-sedge.tres']
        self.assertIn(plants / 'palm-frond-cutout.tres', files)
        self.assertIn(plants / 'date-palm-frond-cutout.tres', files)
        for path in files:
            with self.subTest(plant=path.stem):
                spec = read_material(path, TEXTURES)
                self.assertTrue(spec['transparent'])
                with Image.open(spec['albedo']) as pigment, Image.open(spec['opacity']) as mask:
                    self.assertEqual(mask.size, pigment.size)
                    opacity = np.asarray(mask)
                    if opacity.ndim == 3:
                        opacity = opacity[..., 0]
                    threshold = .5 if opacity.dtype == bool else np.iinfo(opacity.dtype).max * .5
                    u, v = spec['uv_offset']
                    w, h = spec['uv_scale']
                    self.assertTrue(0 <= u < u + w <= 1 and 0 <= v < v + h <= 1)
                    x, y = round(u * mask.width), round(v * mask.height)
                    right, bottom = round((u + w) * mask.width), round((v + h) * mask.height)
                    visible = opacity[y:bottom, x:right] >= threshold
                    self.assertGreater(visible.mean(), .05)
                    self.assertFalse(visible[[0, -1], :].any() or visible[:, [0, -1]].any(),
                                     'Card outline cuts through a leaf')


if __name__ == '__main__':
    unittest.main()
