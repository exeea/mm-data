"""Photographic hessian for the paved fortification. Run with Python, Pillow, NumPy and SciPy:
python tools/board-models/military/sandbag_atlas.py [output_directory]

Eight padded unwraps. Each is a folded end and a continuous strip running from the far
underside over the crown to the near underside. The bottom band is a whole wall for the
two distant meshes. Coordinates are in PNG pixels and shared with build_sandbags.py.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = 'fortified-sandbag'
SIZE, WIDTH, ROW = 2048, 512, 896
LEFT, RIGHT = 24, 488
CROWN = 548
END_X, END_Y = 256, 106
END_W, END_H = 144, 80
PARAPET = 2 * ROW
WALL = PARAPET + 112
REPEAT = SIZE // WIDTH * 4  # number of sacks across each distant band

# Rectangles in the two studies. Keep the turned-over hems and gathers but exclude
# the deep line of contact with the neighbouring sack. The mesh supplies that shadow.
TOPS = [(248, 55, 870, 317), (912, 53, 1498, 321), (1532, 61, 2024, 316),
        (50, 396, 638, 652), (660, 397, 1157, 646), (1191, 397, 1794, 654)]
SIDES = [(256, 98, 660, 180), (687, 96, 1063, 174), (1092, 99, 1480, 175),
         (476, 221, 854, 293), (887, 214, 1283, 291), (270, 334, 650, 411),
         (1084, 333, 1486, 411), (493, 460, 871, 530), (907, 459, 1298, 528),
         (289, 575, 669, 650), (714, 576, 1066, 647), (1119, 579, 1492, 654)]


def origin(i):
    return i % 4 * WIDTH, i // 4 * ROW


def cloth(image, rect, size, flip):
    """Even out the study's directional light before wrapping it over rounded geometry."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    patch = np.asarray(image.crop(rect).resize(size, Image.Resampling.LANCZOS), np.float32) / 255
    if flip:
        patch = patch[:, ::-1]
    light = gaussian_filter(patch.mean((1, 2)), 7)
    patch *= (.65 / light[:, None, None]) ** .87
    # Retain the staining and broken yarns, with similar mean dye across each join.
    return patch * (np.array([.693, .630, .539]) / patch.mean((0, 1)))


def tile(face, top, index):
    from scipy.ndimage import gaussian_filter, map_coordinates
    crown = cloth(top, TOPS[index % len(TOPS)], (464, 330), index >= 6)
    side = cloth(face, SIDES[index], (464, 185), False)
    back = cloth(face, SIDES[(index + 5) % len(SIDES)], (464, 185), True)[::-1]
    # Blend the two studies on the roll of the shoulder, away from the broad faces.
    strip = np.concatenate((back[:-28], crown, side[28:]))
    fade = np.linspace(0, 1, 28)[:, None, None]
    strip[157:185] = back[-28:] * (1 - fade) + crown[:28] * fade
    strip[-185:-157] = crown[-28:] * (1 - fade) + side[:28] * fade
    rgb = np.pad(strip, ((226, 26), (LEFT, LEFT), (0, 0)), mode='reflect')

    y, x = np.mgrid[:ROW, :WIDTH].astype(np.float32)
    u, v = (x - END_X) / END_W, (y - END_Y) / END_H
    # A returned flap across the end, with two diagonal tucks pulling towards it.
    fold = v + .085 * np.sin(4 * u + index) - .08 * u
    tuck = np.abs(u) + .42 * np.abs(fold) - .85
    pleat = np.exp(-((fold + .12) / .13) ** 2) - np.exp(-(fold / .055) ** 2)
    pleat -= .83 * np.exp(-(tuck / .055) ** 2)
    end = fold[:208]
    coords = [162 + 82 * end - 12 * (end > 0), x[:208] - LEFT - 13 * u[:208] * np.abs(end)]
    for channel in range(3):
        rgb[:208, :, channel] = map_coordinates(crown[:, :, channel], coords, mode='reflect', order=1)
    # A rolled seam and two lines of stitching on the long side. Fan the wrinkles
    # out from a tucked end, keeping the broad middle under tension.
    run = (x - LEFT) / (RIGHT - LEFT)
    dist = np.abs(run if index % 2 else 1 - run)
    across = y - CROWN
    seam = across - 204 - 7 * np.sin(4 * run + index) - 4 * np.cos(9 * run)
    thread = np.cos((x + index) * 1.08) * np.exp(-((np.abs(seam) - 5) / 1.2) ** 2)
    hem = .52 * np.exp(-((seam + 3) / 4) ** 2) - .86 * np.exp(-(seam / 2) ** 2) + .36 * thread
    fan = (across + 32 * np.cos(index)) / (1 + 6 * dist)
    gather = np.exp(-9 * dist) * np.sin(.22 * fan + index) * np.cos(.083 * fan)
    pleat += (y > 208) * (hem + 1.6 * gather)
    # Tangent detail comes from the yarns and local gathers, never the study's broad shading.
    luma = rgb.mean(2)
    yarn = luma - gaussian_filter(luma, 1.5)
    creases = gaussian_filter(luma, 1.8) - gaussian_filter(luma, 11)
    height = .55 + .7 * yarn + 2.1 * creases + .26 * pleat
    rgb += (.53 * yarn + .55 * creases + .137 * pleat)[..., None]
    # The lower courses have just a bowed face. Bake the cloth turning
    # in towards the course above and below, and the pinch between sacks.
    rim = np.abs(across - 182 + 5 * np.sin(7 * run + index))
    contact = np.clip((rim - 49) / 45, 0, 1) ** 2 * np.clip((135 - rim) / 36, 0, 1)
    ends = np.clip((np.abs(2 * run - 1) - .7) / .3, 0, 1) ** 2
    recess = .17 * contact + .14 * ends * np.clip((118 - rim) / 40, 0, 1)
    height -= recess
    rgb *= (1 - .44 * recess[..., None])
    # Grime embedded in the cloth, particularly near the lower turnover.
    rgb *= (1 - .11 * np.clip((np.abs(across) - 172) / 110, 0, 1) * (y > 208))[..., None]
    return rgb, height


def main(out):
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    face, top = [Image.open(HERE / 'sources' / f'sandbag-{name}.png').convert('RGB') for name in ('face', 'top')]
    colour = np.empty((SIZE, SIZE, 3), np.float32)
    height = np.full((SIZE, SIZE), .55, np.float32)
    for i in range(8):
        x, y = origin(i)
        colour[y:y + ROW, x:x + WIDTH], height[y:y + ROW, x:x + WIDTH] = tile(face, top, i)

    # At the switches one sack covers very few pixels. Keep the paired rows
    # and recessed joints in the filtered colour even when the crown is flat.
    for lane in range(2):
        y = PARAPET + 56 * lane
        v, u = np.mgrid[-1:1:56j, -1:1:128j]
        contact = (1 - .42 * np.abs(u) ** 7) * (1 - .40 * np.abs(v) ** 6)
        for i in range(REPEAT):
            x = i * 128
            patch = cloth(top, TOPS[(i + lane) % len(TOPS)], (128, 56), i % 2)
            colour[y:y + 56, x:x + 128] = patch * contact[..., None]
    wall = face.crop((53, 85, 1709, 788)).resize((WIDTH, SIZE - WALL), Image.Resampling.LANCZOS)
    colour[WALL:] = np.tile(np.asarray(wall, np.float32) / 255, (1, SIZE // WIDTH, 1))
    # Bake at the weave's scale, then filter to 1024 before differentiating.
    colour = colour.reshape(SIZE // 2, 2, SIZE // 2, 2, 3).mean((1, 3))
    height = height.reshape(SIZE // 2, 2, SIZE // 2, 2).mean((1, 3))
    dy, dx = np.gradient(gaussian_filter(height, .55))
    normal = np.stack((-dx * 1.8, dy * 1.8, np.ones_like(height)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    ao = 1 - np.clip(.52 - gaussian_filter(height, 1.8), 0, .4)
    roughness = np.clip(.9 - .32 * (height - .55), .76, .98)
    orm = np.stack((ao, roughness, np.zeros_like(height)), -1)
    out.mkdir(parents=True, exist_ok=True)
    for suffix, pixels in (('albedo', colour), ('normal', .5 * normal + .5), ('orm', orm), ('heightmap', height)):
        Image.fromarray((np.clip(pixels, 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{NAME}_{suffix}.png')
    (out / f'{NAME}.tres').write_text(f'''[gd_resource type="StandardMaterial3D" load_steps=5 format=2]
[ext_resource path="{NAME}_albedo.png" type="Texture" id=1]
[ext_resource path="{NAME}_orm.png" type="Texture" id=2]
[ext_resource path="{NAME}_normal.png" type="Texture" id=3]
[ext_resource path="{NAME}_heightmap.png" type="Texture" id=4]
[resource]
albedo_color = Color(1.0, 1.0, 1.0, 1.0)
albedo_texture = ExtResource( 1 )
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource( 2 )
roughness_texture_channel = 1
normal_enabled = true
normal_scale = 1.0
normal_texture = ExtResource( 3 )
ao_enabled = true
ao_texture = ExtResource( 2 )
ao_texture_channel = 0
heightmap_enabled = true
heightmap_scale = 0.15
heightmap_texture = ExtResource( 4 )
''', encoding='utf-8')
    print('WROTE', out / f'{NAME}.tres')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[2] / 'data/models/board/textures/scenery')
