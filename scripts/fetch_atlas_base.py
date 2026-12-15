#!/usr/bin/env python3
"""Baixa a base real do atlas e gera os recortes em frontend/public/maps/.

- atlas-base-natural-earth.jpg    lng 8-50, lat 24-43
  Natural Earth II 50m (domínio público), visão larga.
- atlas-levante-natural-earth.jpg lng 32-40, lat 29-37
- atlas-judeia-natural-earth.jpg  lng 34.8-35.8, lat 31.2-32.0
  Relevo sombreado Esri World Shaded Relief (tiles z9/z12 costurados e
  reprojetados para lat/lng). O Natural Earth, mesmo na versão 10m, tem
  só 60 px/grau — no zoom fechado borra; o relevo em tiles resolve.

Uso: python3 scripts/fetch_atlas_base.py  (requer Pillow)
"""
import io
import math
import shutil
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

URL_50M = "https://naciscdn.org/naturalearth/50m/raster/NE2_50M_SR_W.zip"
TILE_URL = ("https://server.arcgisonline.com/ArcGIS/rest/services/"
            "World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}")
OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "maps"


def load_ne_tif() -> Image.Image:
    print("Baixando Natural Earth II 50m (domínio público)...")
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
        with urllib.request.urlopen(URL_50M, timeout=600) as resp:
            shutil.copyfileobj(resp, tmp, length=1024 * 1024)
        tmp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(tmp_path) as zf:
            tif = [n for n in zf.namelist() if n.lower().endswith(".tif")][0]
            im = Image.open(io.BytesIO(zf.read(tif)))
            im.load()
            return im
    finally:
        tmp_path.unlink(missing_ok=True)


def save(piece: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    piece.convert("RGB").save(OUT / name, quality=80, optimize=True)
    size_kb = (OUT / name).stat().st_size // 1024
    print(f"Gerado {OUT / name} ({piece.width}x{piece.height}, {size_kb} KB)")


def crop_equirect(im, lng0, lng1, lat0, lat1, name):
    w, h = im.size
    box = (int((lng0 + 180) / 360 * w), int((90 - lat1) / 180 * h),
           int((lng1 + 180) / 360 * w), int((90 - lat0) / 180 * h))
    save(im.crop(box), name)


def merc_y(lat: float, world_px: float) -> float:
    r = math.radians(lat)
    return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * world_px


def fetch_tile(zxy):
    z, x, y = zxy
    req = urllib.request.Request(
        TILE_URL.format(z=z, x=x, y=y), headers={"User-Agent": "deep-bible atlas base"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return x, y, Image.open(io.BytesIO(resp.read())).convert("RGB")


def shaded_relief_crop(lng0, lng1, lat0, lat1, zoom, out_w, name):
    """Costura tiles Web Mercator e reprojeta para equirretangular lat/lng,
    para o imageOverlay alinhar com os bounds declarados."""
    n = 2 ** zoom
    world = n * 256
    x0 = int((lng0 + 180) / 360 * n)
    x1 = int((lng1 + 180) / 360 * n)
    y0 = int(merc_y(lat1, world) // 256)
    y1 = int(merc_y(lat0, world) // 256)
    canvas = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    jobs = [(zoom, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    print(f"Baixando {len(jobs)} tiles de relevo z{zoom} para {name}...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        for x, y, tile in pool.map(fetch_tile, jobs):
            canvas.paste(tile, ((x - x0) * 256, (y - y0) * 256))

    out_h = round(out_w * (lat1 - lat0) / (lng1 - lng0))
    # Recorte exato em Mercator, depois cada linha de saída (lat linear)
    # amostra a linha Mercator correspondente.
    left = (lng0 + 180) / 360 * world - x0 * 256
    right = (lng1 + 180) / 360 * world - x0 * 256
    strip = canvas.crop((round(left), 0, round(right), canvas.height))
    strip = strip.resize((out_w, strip.height), Image.LANCZOS)
    out = Image.new("RGB", (out_w, out_h))
    for row in range(out_h):
        lat = lat1 - (row + 0.5) / out_h * (lat1 - lat0)
        src_y = merc_y(lat, world) - y0 * 256
        line = strip.crop((0, max(0, int(src_y)), out_w, max(0, int(src_y)) + 1))
        out.paste(line, (0, row))
    save(out, name)


def main() -> None:
    Image.MAX_IMAGE_PIXELS = None
    wide = load_ne_tif()
    crop_equirect(wide, 8, 50, 24, 43, "atlas-base-natural-earth.jpg")
    del wide
    shaded_relief_crop(32, 40, 29, 37, zoom=9, out_w=2048,
                       name="atlas-levante-natural-earth.jpg")
    shaded_relief_crop(34.8, 35.8, 31.2, 32.0, zoom=12, out_w=1800,
                       name="atlas-judeia-natural-earth.jpg")


if __name__ == "__main__":
    main()
