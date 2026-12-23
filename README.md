# Teach Yourself Newari (Nepal Bhasa)

Simply download the PDF file and start lerning. The document is designed for phone sized devices.

Turns phone photos of a scanned Newari (Nepal Bhasa) language book into a clean,
searchable PDF with one book page per PDF page.

## Pipeline

```
images/*.jpg  ──clean_pages.py──▶  clean/*.png  (+ Newari-clean.pdf)
clean/*.png   ──Teach-Yourself-Newari-Nepal-Bhasa.py──▶  split/*.png
split/*.png   ──OCRmyPDF──▶  Teach-Yourself-Newari-Nepal-Bhasa.pdf
```

1. **Clean**: `clean_pages.py` converts each photo to grayscale and divides it
   by a heavily blurred copy of itself, which flattens stains and uneven
   lighting. It then levels the result so the background goes white, and
   bundles the pages into `Newari-clean.pdf`.
2. **Split**: `Teach-Yourself-Newari-Nepal-Bhasa.py` finds two-page spreads
   (images wider than `--ratio`) and cuts each one at the book's seam, the
   darkest vertical band near the middle. `pageNN.png` becomes
   `pageNN_a.png` (left) and `pageNN_b.png` (right). Single pages are copied
   unchanged.
3. **OCR**: the split pages are joined into one PDF and run through OCRmyPDF
   (Tesseract), which adds a searchable text layer.

## Files

| Path                                    | What it is                                       |
| --------------------------------------- | ------------------------------------------------ |
| `Newari-bhasa-Newari-language-book.pdf` | Original 44-page scan                            |
| `images/`                               | Source page photos (`page01.jpg` … `page44.jpg`) |
| `clean/`                                | Cleaned grayscale pages                          |
| `Newari-clean.pdf`                      | Cleaned pages, still as spreads (44 pages)       |
| `split/`                                | Single pages after splitting (75 images)         |
| `Teach-Yourself-Newari-Nepal-Bhasa.pdf` | Final OCR'd PDF (75 pages)                       |
| `clean_pages.py`                        | Step 1: background cleanup and PDF build         |
| `Teach-Yourself-Newari-Nepal-Bhasa.py`  | Step 2: spread splitter                          |

## Requirements

- Python 3 with `numpy` and `Pillow`
- [ImageMagick 7](https://imagemagick.org) (`magick` on `PATH`)
- [OCRmyPDF](https://ocrmypdf.readthedocs.io) with the Tesseract language
  packs you need (for example `tesseract-ocr-nep`, `tesseract-ocr-hin`)

```sh
pip install numpy Pillow
sudo apt install imagemagick ocrmypdf tesseract-ocr-nep
```

## Usage

```sh
# 1. Clean photos -> clean/ and Newari-clean.pdf
python3 clean_pages.py
#    Tuning: --blur 25 (bigger removes larger stains)
#            --level 55%,95% (raise the first value to remove more haze)

# 2. Split spreads -> split/
python3 Teach-Yourself-Newari-Nepal-Bhasa.py
#    Tuning: --ratio 0.7 (width/height above which an image is a spread)
#            --band 0.2 (fraction of width searched for the seam)

# 3. Join the pages and OCR them (example command; adjust languages)
magick split/*.png -compress zip Newari-split.pdf
ocrmypdf -l nep+eng Newari-split.pdf Teach-Yourself-Newari-Nepal-Bhasa.pdf
```

Both scripts take `-i/--input` and `-o/--output` to use other folders; run
either one with `-h` to see all options.

## Notes

- The splitter's docstring still calls it `split_spreads.py`, its original name.
- Tesseract has no Newari-specific model. Devanagari models produce a rough
  text layer, so search results on Newari text will be hit-and-miss.
