"""Miniaturas dos jogos: carta não baixa a cena inteira."""
from pathlib import Path

from PIL import Image

from app.services.studies.thumbnails import thumbnail_path


def _scene(tmp_path: Path, size=(1792, 1344)) -> Path:
    root = tmp_path / "study-images"
    root.mkdir()
    path = root / "study-34-scene-0-abc.jpg"
    Image.new("RGB", size, (90, 140, 70)).save(path, "JPEG", quality=95)
    return path


def test_thumbnail_is_much_smaller_and_cached(tmp_path):
    scene = _scene(tmp_path)
    thumb = thumbnail_path(scene, 480)
    assert thumb is not None and thumb.suffix == ".webp"
    with Image.open(thumb) as image:
        assert image.width == 480
    assert thumb.stat().st_size < scene.stat().st_size
    # Segunda chamada reaproveita o cache, sem regerar.
    mtime = thumb.stat().st_mtime_ns
    assert thumbnail_path(scene, 480) == thumb
    assert thumb.stat().st_mtime_ns == mtime


def test_thumbnail_rejects_unknown_width_and_small_image(tmp_path):
    scene = _scene(tmp_path)
    assert thumbnail_path(scene, 999) is None
    root = tmp_path / "word-images"
    root.mkdir()
    tiny = root / "word-1-x.png"
    Image.new("RGB", (300, 200), (10, 20, 30)).save(tiny, "PNG")
    assert thumbnail_path(tiny, 480) is None  # original já é pequeno
