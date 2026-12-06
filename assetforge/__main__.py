from __future__ import annotations

import argparse
import hashlib
import json
import random
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import __version__

FONT_PATTERNS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00110", "00100"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    ";": ("00000", "00110", "00110", "00000", "00110", "00110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "11111", "00000", "11111", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def rgba_texture(image: Image.Image) -> bytes:
    rgba = image.convert("RGBA")
    width, height = rgba.size
    return b"AFRG" + struct.pack("<II", width, height) + bytes((4, 0, 0, 0)) + rgba.tobytes()


def save_image(out: Path, name: str, image: Image.Image) -> list[dict[str, object]]:
    image = image.convert("RGBA")
    png = out / f"{name}.png"
    image.save(png, format="PNG", optimize=False, compress_level=9)
    raw = out / f"{name}.rgba"
    raw.write_bytes(rgba_texture(image))
    records = []
    for path, fmt in ((png, "PNG"), (raw, "AFRG-RGBA8888")):
        records.append({"path": path.name, "format": fmt, "width": image.width,
                        "height": image.height, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    return records


def make_wallpaper(seed: int) -> Image.Image:
    rng = random.Random(seed)
    width, height = 1920, 1080
    ramp = Image.linear_gradient("L").resize((width, height))
    image = Image.new("RGBA", (width, height))
    pix = image.load()
    for y in range(height):
        gy = y / (height - 1)
        for x in range(width):
            t = ramp.getpixel((x, y)) / 255.0
            glow = max(0.0, 1.0 - (((x / width - .72) ** 2 + (y / height - .42) ** 2) ** .5) * 1.55)
            pix[x, y] = (int(8 + 12 * t + 38 * glow), int(23 + 44 * t + 102 * glow),
                         int(58 + 70 * t + 155 * glow), 255)

    # Keep the classic Windows 7 composition: deep blue field, bright orb,
    # sweeping light ribbons, and a four pane emblem. Artwork remains original.
    shift_x = rng.randint(-18, 18)
    shift_y = rng.randint(-12, 12)
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    orb = (1010 + shift_x, 155 + shift_y, 1880 + shift_x, 1020 + shift_y)
    glow_draw.ellipse(orb, fill=(48, 148, 255, 105))
    glow_draw.ellipse((1160 + shift_x, 290 + shift_y, 1720 + shift_x, 850 + shift_y),
                      fill=(140, 214, 255, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    image = Image.alpha_composite(image, glow)

    glass = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(glass, "RGBA")
    draw.ellipse(orb, fill=(9, 51, 115, 28), outline=(185, 229, 255, 112), width=4)
    draw.arc((930 + shift_x, 115 + shift_y, 1930 + shift_x, 1110 + shift_y),
             148, 295, fill=(210, 241, 255, 92), width=5)
    draw.arc((1015 + shift_x, 190 + shift_y, 1835 + shift_x, 1010 + shift_y),
             205, 25, fill=(97, 191, 255, 115), width=3)

    # Four luminous, slightly bowed panes echo the era's desktop mark without
    # using Microsoft's exact logo or wallpaper asset.
    cx, cy = 1580 + shift_x, 565 + shift_y
    panes = [
        ([(cx - 205, cy - 139), (cx - 18, cy - 116), (cx - 30, cy - 12),
          (cx - 224, cy - 25)], (238, 89, 62, 235)),
        ([(cx + 2, cy - 116), (cx + 198, cy - 158), (cx + 183, cy - 26),
          (cx - 8, cy - 11)], (106, 196, 94, 235)),
        ([(cx - 222, cy - 8), (cx - 30, cy + 6), (cx - 43, cy + 128),
          (cx - 207, cy + 101)], (50, 158, 237, 245)),
        ([(cx - 8, cy + 7), (cx + 181, cy - 9), (cx + 165, cy + 116),
          (cx - 24, cy + 132)], (246, 190, 64, 238)),
    ]
    for points, color in panes:
        draw.polygon(points, fill=color)
        draw.line(points[:2], fill=(255, 255, 255, 150), width=3)
    draw.line((cx - 18, cy - 116, cx - 8, cy + 7), fill=(238, 249, 255, 190), width=7)
    draw.line((cx - 224, cy - 10, cx + 181, cy - 10), fill=(238, 249, 255, 175), width=7)
    draw.arc((cx - 235, cy - 165, cx + 215, cy + 150), 190, 345,
             fill=(255, 255, 255, 95), width=3)
    image = Image.alpha_composite(image, glass)
    return image


def make_icon(name: str, color: tuple[int, int, int]) -> Image.Image:
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((3, 3, 60, 60), radius=14, fill=(*color, 255), outline=(255, 255, 255, 220), width=2)
    ink = (245, 250, 255, 255)
    if name == "explorer":
        d.rounded_rectangle((15, 19, 49, 46), radius=3, fill=ink)
        d.rectangle((18, 15, 31, 21), fill=ink)
        d.line((17, 29, 47, 29), fill=color, width=3)
    elif name == "terminal":
        d.line((15, 21, 25, 31, 15, 41), fill=ink, width=4)
        d.line((29, 42, 47, 42), fill=ink, width=4)
    elif name == "settings":
        d.ellipse((16, 16, 48, 48), outline=ink, width=6)
        d.ellipse((26, 26, 38, 38), fill=ink)
        for x, y in ((32, 10), (32, 54), (10, 32), (54, 32)):
            d.ellipse((x-4, y-4, x+4, y+4), fill=ink)
    elif name == "info":
        d.ellipse((14, 14, 50, 50), outline=ink, width=4)
        d.ellipse((29, 21, 35, 27), fill=ink)
        d.rounded_rectangle((29, 30, 35, 44), radius=2, fill=ink)
    else:
        d.rounded_rectangle((14, 17, 50, 47), radius=5, outline=ink, width=4)
        d.line((21, 25, 43, 25), fill=ink, width=3)
        d.line((21, 32, 43, 32), fill=ink, width=3)
        d.line((21, 39, 37, 39), fill=ink, width=3)
    return image


def make_cursor() -> Image.Image:
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.polygon([(3, 2), (3, 26), (9, 20), (14, 30), (19, 27), (14, 17), (23, 17)],
              fill=(248, 251, 255, 255), outline=(12, 24, 42, 255))
    return image


def make_ui(name: str) -> Image.Image:
    image = Image.new("RGBA", (256, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    if name == "glass-taskbar":
        d.rounded_rectangle((1, 1, 254, 46), radius=12, fill=(180, 215, 248, 150), outline=(255, 255, 255, 215), width=2)
        d.line((14, 5, 242, 5), fill=(255, 255, 255, 190), width=2)
    elif name == "window-title":
        d.rounded_rectangle((1, 1, 254, 46), radius=10, fill=(42, 93, 150, 205), outline=(200, 230, 255, 220), width=2)
        d.line((12, 5, 244, 5), fill=(245, 252, 255, 150), width=2)
    else:
        d.rounded_rectangle((2, 2, 253, 45), radius=9, fill=(255, 255, 255, 190), outline=(255, 255, 255, 245), width=2)
    return image


def glyph_pixels(character: str) -> tuple[str, ...]:
    import unicodedata
    decomposed = unicodedata.normalize("NFD", character)
    base = decomposed[0].upper()
    pattern = FONT_PATTERNS.get(base, FONT_PATTERNS["?"])
    if len(decomposed) > 1:
        rows = [list(row) for row in pattern]
        marks = decomposed[1:]
        if any(unicodedata.combining(mark) in (230, 232, 234, 240) for mark in marks):
            rows[0][2] = rows[0][3] = "1"
        if any(unicodedata.combining(mark) == 220 for mark in marks):
            rows[-1][2] = rows[-1][3] = "1"
        pattern = tuple("".join(row) for row in rows)
    return pattern


def make_psf2(width: int, height: int) -> bytes:
    glyphs = [chr(code) for code in range(0x20, 0x100)] + [chr(code) for code in range(0x100, 0x250)]
    bytes_per_line = (width + 7) // 8
    cell = bytearray()
    for character in glyphs:
        pattern = glyph_pixels(character)
        top = max(0, (height - 7 * max(1, height // 10)) // 2)
        scale_y = max(1, height // 10)
        scale_x = max(1, width // 7)
        bitmap = [[0] * width for _ in range(height)]
        for py, row in enumerate(pattern):
            for px, value in enumerate(row):
                if value != "1":
                    continue
                for sy in range(scale_y):
                    for sx in range(scale_x):
                        x, y = 1 + px * scale_x + sx, top + py * scale_y + sy
                        if 0 <= x < width and 0 <= y < height:
                            bitmap[y][x] = 1
        for row in bitmap:
            for byte_index in range(bytes_per_line):
                value = 0
                for bit in range(8):
                    x = byte_index * 8 + bit
                    if x < width and row[x]:
                        value |= 0x80 >> bit
                cell.append(value)
    header = struct.pack("<8I", 0x864AB572, 0, 32, 1, len(glyphs), height * bytes_per_line,
                         height, width)
    unicode_table = b"".join(character.encode("utf-8") + b"\xff" for character in glyphs)
    return header + cell + unicode_table


def generate(output: Path, seed: int) -> None:
    output.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, object]] = []
    records += save_image(output, "wallpaper-aero", make_wallpaper(seed))
    colors = {"explorer": (35, 135, 230), "terminal": (27, 39, 55),
              "settings": (106, 91, 180), "about": (20, 145, 155), "system-info": (60, 135, 95)}
    for name, color in colors.items():
        records += save_image(output, f"icon-{name}", make_icon(name, color))
    records += save_image(output, "cursor-default", make_cursor())
    for name in ("glass-taskbar", "window-title", "glass-panel"):
        records += save_image(output, f"ui-{name}", make_ui(name))
    for width, height in ((8, 16), (12, 24), (16, 32)):
        path = output / f"font-{width}x{height}.psf"
        path.write_bytes(make_psf2(width, height))
        records.append({"path": path.name, "format": "PSF2", "width": width,
                        "height": height, "glyphs": 560,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest = {"assetforge_version": __version__, "seed": seed, "assets": records}
    (output / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic DesktopOS artwork")
    parser.add_argument("build", choices=("build",))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=lambda value: int(value, 0), default=0xD05)
    args = parser.parse_args()
    generate(args.output, args.seed)


if __name__ == "__main__":
    main()
