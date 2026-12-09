"""Swap a person's name inside screenshots (paint the old text out, draw the new one), for sharing a guide or video.

    python scripts/rename_in_shots.py <folder>      reads S1.png... in the folder, writes the changed copies to <folder>/renamed/
The places are listed in EDITS below (screenshot, search box, old text, new text, font). It is a convenience for these screenshots only.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path("C:/Windows/Fonts")
SANS, SERIF = FONTS / "segoeui.ttf", FONTS / "georgia.ttf"

EDITS = [  # (shot, (x0, y0, x1, y1) box that holds only the old text, new text, font)
    ("S1", (46, 950, 112, 978), "Krish", SANS),
    ("S2", (42, 957, 112, 990), "Krish", SANS),
    ("S6", (250, 645, 380, 672), "Krish_Resume", SANS),
    ("S7", (840, 215, 960, 256), "Krish", SERIF),
    ("S7", (858, 76, 1190, 104), "Krish - Data Engineer II - DRAFT.docx", SANS),
    ("S8", (96, 68, 390, 98), "Krish Data Engineer II DRAFT", SANS),
    ("S8", (843, 68, 1178, 96), "Krish - Data Engineer II - DRAFT.docx", SANS),
    ("S8", (826, 208, 945, 250), "Krish", SERIF),
    ("S9", (95, 735, 390, 765), "Krish Data Engineer II DRAFT", SANS),
    ("S9", (843, 78, 1178, 106), "Krish - Data Engineer II - DRAFT.docx", SANS),
    ("S9", (826, 218, 945, 262), "Krish", SERIF),
]
CROPS = {"S3": 955}
AVATARS = [("S1", (16, 953, 30, 971)), ("S2", (16, 964, 29, 981))]  # the round "S": repainted as "K"


def dist(a, b) -> int:
    return sum(abs(x - y) for x, y in zip(a, b))


def ink(im: Image.Image, box):
    region = im.crop(box)
    px = region.load()
    w, h = region.size
    edge = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    bg = Counter(edge).most_common(1)[0][0]
    pts = [(x, y) for x in range(w) for y in range(h) if dist(px[x, y], bg) > 90]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    far = max(pts, key=lambda p: dist(px[p[0], p[1]], bg))
    return bg, (min(xs), min(ys), max(xs) + 1, max(ys) + 1), px[far[0], far[1]]


def swap(im: Image.Image, box, new: str, font_path: Path) -> None:
    found = ink(im, box)
    if not found:
        print("  nothing found in", box)
        return
    bg, (ix0, iy0, ix1, iy1), color = found
    x0, y0 = box[0] + ix0, box[1] + iy0
    x1, y1 = box[0] + ix1, box[1] + iy1
    draw = ImageDraw.Draw(im)
    old_width = x1 - x0
    draw.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=bg)
    # size: the old text's ink height is its tallest letter; match the new text's height to it
    best = None
    for size in range(8, 60):
        font = ImageFont.truetype(str(font_path), size)
        left, top, right, bottom = font.getbbox(new)
        if bottom - top >= (y1 - y0):
            best = (font, top)
            break
    font, top = best or (ImageFont.truetype(str(font_path), 12), 0)
    draw.text((x0, y0 - top), new, font=font, fill=color)


def main(folder: Path) -> None:
    out = folder / "renamed"
    out.mkdir(exist_ok=True)
    images = {i: Image.open(folder / f"{i}.png").convert("RGB") for i in {e[0] for e in EDITS} | {a[0] for a in AVATARS}}
    for shot, box, new, font in EDITS:
        swap(images[shot], box, new, font)
    for shot, box in AVATARS:
        im = images[shot]
        found = ink(im, box)
        if found:
            bg, (ix0, iy0, ix1, iy1), _ = found
            x0, y0, x1, y1 = box[0] + ix0, box[1] + iy0, box[0] + ix1, box[1] + iy1
            ImageDraw.Draw(im).rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=bg)
            font = ImageFont.truetype(str(SANS), max(10, (y1 - y0) + 1))
            ImageDraw.Draw(im).text((x0, y0 - font.getbbox("K")[1]), "K", font=font, fill=(255, 255, 255))
    for name in ("S3", "S4", "S5"):
        if (folder / f"{name}.png").exists():
            images.setdefault(name, Image.open(folder / f"{name}.png").convert("RGB"))
    for name, height in CROPS.items():  # a cut-off line of the old name at the bottom edge
        im = images.setdefault(name, Image.open(folder / f"{name}.png").convert("RGB"))
        images[name] = im.crop((0, 0, im.width, height))
    for name, im in images.items():
        im.save(out / f"{name}.png")
    for i in range(1, 10):
        if not (out / f"S{i}.png").exists():
            Image.open(folder / f"S{i}.png").save(out / f"S{i}.png")
    print("wrote", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
