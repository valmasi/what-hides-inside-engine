"""Pre-render helpers for the dossier look (run on the CI runner before Remotion; never on the owner's laptop).

Makes, once per render instead of once per frame:
- animation/public/grain.png: a 512 px grey noise tile for the film grain;
- <photo>-bg.jpg next to every trend photo: the dark, blurred, sepia backdrop shown behind the photo.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

PUB = Path(__file__).resolve().parents[1] / "animation" / "public"


def grain() -> None:
    import os
    out = PUB / "grain.png"
    if not out.exists():
        PUB.mkdir(parents=True, exist_ok=True)
        im = Image.frombytes("L", (512, 512), os.urandom(512 * 512)).filter(ImageFilter.GaussianBlur(0.6))
        ImageOps.autocontrast(im).save(out)


def backdrops(folder: Path) -> int:
    n = 0
    for f in sorted(folder.glob("*.jpg")):
        if f.stem.endswith("-bg"):
            continue
        bg = f.with_name(f.stem + "-bg.jpg")
        im = ImageOps.grayscale(Image.open(f).convert("RGB"))
        im.thumbnail((540, 540))
        im = im.filter(ImageFilter.GaussianBlur(14))
        im = ImageEnhance.Brightness(im).enhance(0.32)
        sep = ImageOps.colorize(im, black=(0, 0, 0), white=(255, 236, 205))  # the sepia tint the CSS used
        sep.save(bg, quality=85)
        n += 1
    return n


if __name__ == "__main__":
    grain()
    for d in sys.argv[1:] or [str(PUB / "trend")]:
        if Path(d).is_dir():
            print(f"prep_frames: {backdrops(Path(d))} backdrops in {d}")
