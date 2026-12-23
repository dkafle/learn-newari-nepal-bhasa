#!/usr/bin/env python3
"""Remove stained/uneven background from page images and rebuild a PDF.

Uses ImageMagick (`magick`): grayscale -> divide by a heavily blurred copy
(flattens stains and lighting) -> level to push the background to white.

Usage:
    python3 clean_pages.py                      # images/ -> clean/ + Newari-clean.pdf
    python3 clean_pages.py -i images -o clean --pdf out.pdf --blur 25 --level 55%,95%
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def clean(src: Path, dst: Path, blur: str, level: str) -> None:
    subprocess.run(
        ["magick", str(src), "-colorspace", "gray",
         "(", "+clone", "-blur", f"0x{blur}", ")",
         "-compose", "Divide_Src", "-composite",
         "-level", level, str(dst)],
        check=True, capture_output=True, text=True,
    )


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-i", "--input", default="images", help="folder of source images")
    p.add_argument("-o", "--output", default="clean", help="folder for cleaned PNGs")
    p.add_argument("--pdf", default="Newari-clean.pdf", help="output PDF ('' to skip)")
    p.add_argument("--blur", default="25", help="background blur radius (bigger = removes larger stains)")
    p.add_argument("--level", default="55%,95%", help="black,white points (raise first to remove more haze)")
    args = p.parse_args()

    if not shutil.which("magick"):
        print("ImageMagick 'magick' not found on PATH", file=sys.stderr)
        return 1

    src_dir, out_dir = Path(args.input), Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in src_dir.iterdir()
                   if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"})
    if not files:
        print(f"No images in {src_dir}", file=sys.stderr)
        return 1

    outputs, failed = [], []
    for n, f in enumerate(files, 1):
        dst = out_dir / (f.stem + ".png")
        try:
            clean(f, dst, args.blur, args.level)
            outputs.append(dst)
        except subprocess.CalledProcessError as e:
            failed.append(f.name)
            print(f"FAILED {f.name}: {e.stderr.strip()}", file=sys.stderr)
        print(f"\r{n}/{len(files)}", end="", flush=True)
    print(f"\nCleaned {len(outputs)} images into {out_dir}/" + (f", {len(failed)} failed" if failed else ""))

    if args.pdf and outputs:
        subprocess.run(["magick", *map(str, outputs), "-compress", "zip", args.pdf], check=True)
        print(f"PDF written: {args.pdf}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
