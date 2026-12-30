"""Miniaturas WebP em cache para imagens públicas grandes.

As cenas aprovadas chegam a ~1 MB e 2000 px; numa carta de memória
de ~150 px isso faz o primeiro toque baixar e decodificar a imagem
inteira (o "enrosco" ao abrir a carta). A miniatura nasce uma vez,
fica em ``storage/thumbs`` e é servida com cache longo; o original
continua intacto para ampliar, baixar e imprimir.
"""
import hashlib
import os
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

ALLOWED_WIDTHS = (320, 480, 768, 1024)
CACHE_HEADERS = {"Cache-Control": "public, max-age=31536000, immutable"}


def thumbnail_path(image_path: Path, width: int) -> Path | None:
    """Miniatura em cache da imagem, ou None se não der para gerar.

    A chave inclui tamanho e mtime da origem: trocar o arquivo por
    outro com o mesmo nome gera miniatura nova, nunca serve a velha.
    """
    if width not in ALLOWED_WIDTHS or not image_path.is_file():
        return None
    stat = image_path.stat()
    key = hashlib.sha256(
        f"{image_path.name}:{stat.st_size}:{stat.st_mtime_ns}:{width}".encode()
    ).hexdigest()[:24]
    cache_dir = image_path.parent.parent / "thumbs"
    target = cache_dir / f"{image_path.stem}-{width}-{key}.webp"
    if target.is_file() and target.stat().st_size > 0:
        return target
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with Image.open(image_path) as source:
            image = ImageOps.exif_transpose(source)
            if image.width <= width:
                return None  # já é pequena: serve o original
            image.thumbnail((width, width * 4), Image.LANCZOS)
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            fd, tmp_name = tempfile.mkstemp(dir=cache_dir, suffix=".webp")
            try:
                with os.fdopen(fd, "wb") as handle:
                    image.save(handle, "WEBP", quality=82, method=6)
                os.replace(tmp_name, target)
            except BaseException:
                Path(tmp_name).unlink(missing_ok=True)
                raise
    except Exception:
        return None  # miniatura é otimização: falhou, serve o original
    return target
