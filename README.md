# AssetForge

AssetForge creates deterministic, procedural DesktopOS artwork. The 0.2 generator refreshes the blue glass-orb wallpaper with a four-pane emblem and sweeping light accents for DesktopOS's Aero-inspired shell. All artwork and glyph patterns are original generator data; the Python package is MIT licensed. Outputs include PNG and `AFRG` RGBA8888 textures, PSF2 bitmap fonts, and a SHA256 manifest.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m assetforge build --output build/assets --seed 0xD05
```

The seed, generator version, dimensions, formats, and per-file hashes are recorded in `manifest.json`. Repeated runs with the pinned Pillow version produce byte-identical output.
