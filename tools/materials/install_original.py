"""Install a supplier's map for the game: python install_original.py <supplier.png> <folder/name_role.png>

The game decodes every map to 8 bits per channel, the high byte of a 16-bit one. A 16-bit file is installed as
exactly those bytes, without its unused channels. An 8-bit file is copied as it is. The target is relative to
data/models/board/textures. Record the printed hashes in originals.json.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil

from export import BAKED


def deep(file):
    """Whether a PNG stores 16 bits per channel."""
    with open(file, 'rb') as stream:
        return stream.read(25)[24] == 16


def eight_bit(file):
    """A 16-bit map's high bytes, in the smallest mode that holds them: L, RGB or RGBA."""
    import numpy as np
    from PIL import Image
    with Image.open(file) as image:
        # Pillow keeps the high byte of a 16-bit colour map, but clips a 16-bit grey one when it converts it.
        pixels = np.asarray(image)
    if pixels.ndim == 2:
        return Image.fromarray((pixels.astype(np.uint32) >> 8).astype(np.uint8))
    if pixels.shape[2] == 4 and (pixels[..., 3] == 255).all():
        pixels = pixels[..., :3]
    if pixels.shape[2] == 3 and (pixels == pixels[..., :1]).all():
        pixels = pixels[..., 0]
    return Image.fromarray(np.ascontiguousarray(pixels))


def main():
    arguments = argparse.ArgumentParser(description='Install a supplier map at the depth the game reads.')
    arguments.add_argument('supplier', type=Path)
    arguments.add_argument('target', help='path below data/models/board/textures')
    options = arguments.parse_args()
    target = BAKED / options.target
    record = {'sha256': hashlib.sha256(options.supplier.read_bytes()).hexdigest()}
    # Comparison kits hold hard links to the installed maps, so write a new file instead of changing the old one.
    target.unlink(missing_ok=True)
    if deep(options.supplier):
        eight_bit(options.supplier).save(target, optimize=True)
        record['installedSha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
    else:
        shutil.copyfile(options.supplier, target)
    print(json.dumps({options.supplier.name: record}, indent=2))


if __name__ == '__main__':
    main()
