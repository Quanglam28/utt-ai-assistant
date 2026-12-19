"""Render đúng một trang trong tiến trình con có giới hạn thời gian."""

import math
import sys


def main():
    import pymupdf
    from PIL import Image, ImageOps

    path, number, dpi, limit, preprocess = sys.argv[1:]
    scale = int(dpi) / 72
    with pymupdf.open(path) as pdf:
        page = pdf[int(number) - 1]
        # rect và get_pixmap đã tính /Rotate của PDF.
        width, height = [math.ceil(v * scale) + 1 for v in (page.rect.width, page.rect.height)]
        if max(width, height) > 12000 or width * height > int(limit):
            raise ValueError("Page too large")
        space = pymupdf.csGRAY if int(preprocess) else pymupdf.csRGB
        pixels = page.get_pixmap(dpi=int(dpi), colorspace=space, alpha=False)
        image = Image.frombytes(
            "L" if int(preprocess) else "RGB", (pixels.width, pixels.height), pixels.samples
        )
        if int(preprocess):
            image = ImageOps.autocontrast(image)
        image.save(sys.stdout.buffer, "PNG", dpi=(int(dpi), int(dpi)))


if __name__ == "__main__":
    main()
