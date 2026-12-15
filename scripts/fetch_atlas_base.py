#!/usr/bin/env python3
"""Baixa a base real do atlas (Natural Earth II, domínio público) e recorta.

Gera frontend/public/maps/atlas-base-natural-earth.jpg (lng 8-50, lat 24-43)
e atlas-levante-natural-earth.jpg (lng 32-40, lat 29-37).
Uso: python3 scripts/fetch_atlas_base.py  (requer Pillow)
"""
import io
import urllib.request
import zipfile
from pathlib import Path

from PIL import Image

URL = "https://naciscdn.org/naturalearth/50m/raster/NE2_50M_SR_W.zip"
OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "maps"


def main() -> None:
    Image.MAX_IMAGE_PIXELS = None
    print("Baixando Natural Earth II (domínio público)...")
    data = urllib.request.urlopen(URL, timeout=300).read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        tif = [n for n in zf.namelist() if n.endswith(".tif")][0]
        im = Image.open(io.BytesIO(zf.read(tif)))
    w, h = im.size

    def crop(lng0, lng1, lat0, lat1, name):
        box = (int((lng0 + 180) / 360 * w), int((90 - lat1) / 180 * h),
               int((lng1 + 180) / 360 * w), int((90 - lat0) / 180 * h))
        OUT.mkdir(parents=True, exist_ok=True)
        im.crop(box).convert("RGB").save(OUT / name, quality=80, optimize=True)
        print("Gerado", OUT / name)

    crop(8, 50, 24, 43, "atlas-base-natural-earth.jpg")
    crop(32, 40, 29, 37, "atlas-levante-natural-earth.jpg")


if __name__ == "__main__":
    main()
