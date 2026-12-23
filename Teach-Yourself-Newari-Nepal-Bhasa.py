#!/usr/bin/env python3
"""Split two-page spread images into separate left/right pages.

An image wider than --ratio (width/height) is treated as a spread. The cut is
made at the darkest vertical band (the book's seam) within the middle
--band fraction of the width. Single pages are copied unchanged.

Output names: pageNN.png -> pageNN_a.png (left), pageNN_b.png (right).

Usage:
    python3 split_spreads.py                       # clean/ -> split/
    python3 split_spreads.py -i clean -o split --ratio 0.7 --band 0.2
"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def find_seam(gray: np.ndarray, band: float) -> int:
    h, w = gray.shape
    lo, hi = int(w * (0.5 - band / 2)), int(w * (0.5 + band / 2))
    # Ignore top/bottom 5% (torn edges, shadows); darkness per column.
    darkness = 255 - gray[int(h * 0.05):int(h * 0.95), lo:hi].mean(axis=0)
    k = max(3, w // 150)  # smooth so one dark letter doesn't win
    smooth = np.convolve(darkness, np.ones(k) / k, mode="same")
    return lo + int(np.argmax(smooth))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-i", "--input", default="clean")
    p.add_argument("-o", "--output", default="split")
    p.add_argument("--ratio", type=float, default=0.7, help="width/height above which an image is a spread")
    p.add_argument("--band", type=float, default=0.2, help="fraction of width around the centre searched for the seam")
    args = p.parse_args()

    src, out = Path(args.input), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob("*.png"))
    if not files:
        print(f"No PNGs in {src}", file=sys.stderr)
        return 1

    for f in files:
        im = Image.open(f)
        w, h = im.size
        if w / h <= args.ratio:
            shutil.copy2(f, out / f.name)
            continue
        x = find_seam(np.asarray(im.convert("L"), dtype=np.float32), args.band)
        im.crop((0, 0, x, h)).save(out / f"{f.stem}_a.png")
        im.crop((x, 0, w, h)).save(out / f"{f.stem}_b.png")
        print(f"{f.name}: split at x={x} ({x / w:.0%})")
    print(f"Done: {len(list(out.glob('*.png')))} page images in {out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
