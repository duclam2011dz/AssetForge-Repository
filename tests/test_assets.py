from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from assetforge import __version__
from assetforge.__main__ import generate


class AssetGenerationTests(unittest.TestCase):
    def test_generation_is_reproducible_and_manifest_hashes_match(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            left, right = root / "left", root / "right"
            generate(left, 0xD05)
            generate(right, 0xD05)
            left_files = sorted(path.relative_to(left) for path in left.rglob("*") if path.is_file())
            right_files = sorted(path.relative_to(right) for path in right.rglob("*") if path.is_file())
            self.assertEqual(left_files, right_files)
            self.assertEqual([(p, (left / p).read_bytes()) for p in left_files],
                             [(p, (right / p).read_bytes()) for p in right_files])
            manifest = json.loads((left / "manifest.json").read_text())
            self.assertEqual(__version__, manifest["assetforge_version"])
            self.assertEqual(0xD05, manifest["seed"])
            for asset in manifest["assets"]:
                data = (left / asset["path"]).read_bytes()
                self.assertEqual(asset["sha256"], hashlib.sha256(data).hexdigest())

    def test_required_outputs_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            generate(root, 0xD05)
            for name in ("wallpaper-aero.png", "icon-explorer.png", "cursor-default.png",
                         "ui-glass-taskbar.png", "font-8x16.psf", "font-12x24.psf",
                         "font-16x32.psf", "manifest.json"):
                self.assertTrue((root / name).is_file(), name)
            font = (root / "font-8x16.psf").read_bytes()
            self.assertEqual(b"\x72\xb5\x4a\x86", font[:4])

    def test_aero_wallpaper_contains_the_four_original_glass_panes(self) -> None:
        from PIL import Image
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            generate(root, 0xD05)
            with Image.open(root / "wallpaper-aero.png") as wallpaper:
                image = wallpaper.convert("RGB")
                red, green = image.getpixel((1450, 490)), image.getpixel((1670, 490))
                blue, gold = image.getpixel((1450, 630)), image.getpixel((1670, 630))
            self.assertGreater(red[0], red[1] * 1.7)
            self.assertGreater(green[1], green[0] * 1.6)
            self.assertGreater(blue[2], blue[0] * 2.0)
            self.assertGreater(gold[0], gold[2] * 2.5)


if __name__ == "__main__":
    unittest.main()
