"""Geocodificação contextual de lugares bíblicos por equivalência moderna.

A IA identifica o nome histórico e sugere uma equivalência moderna; este módulo
resolve somente a localidade moderna. Nunca aceita coordenadas produzidas pela IA.
Resultados são cacheados em backend/storage para evitar consultas repetidas.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

_CACHE_PATH = Path(__file__).resolve().parents[3] / "storage" / "geography_geocode_cache.json"
_LOCK = threading.Lock()
_LAST_REQUEST_AT = 0.0


def _key(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value or "").casefold())
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", normalized).strip()


def _read_cache() -> dict:
    try:
        data = json.loads(_CACHE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_cache(cache: dict) -> None:
    try:
        _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        temporary = _CACHE_PATH.with_suffix(".tmp")
        temporary.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(_CACHE_PATH)
    except OSError:
        # A indisponibilidade do cache não deve impedir a geração do estudo/mapa.
        pass


def geocode_modern_equivalent(modern_equivalent: str, modern_region: str = "") -> dict | None:
    """Resolve uma equivalência moderna informada pela IA; não geocodifica nomes antigos às cegas."""
    label = str(modern_equivalent or "").strip()
    region = str(modern_region or "").strip()
    if not label or len(label) < 3:
        return None

    query = ", ".join(part for part in (label, region) if part)
    cache_key = _key(query)
    if not cache_key:
        return None

    global _LAST_REQUEST_AT
    with _LOCK:
        cache = _read_cache()
        cached = cache.get(cache_key)
        if isinstance(cached, dict):
            return cached or None

        # Nominatim público permite no máximo uma consulta por segundo para o app.
        wait = 1.05 - (time.monotonic() - _LAST_REQUEST_AT)
        if wait > 0:
            time.sleep(wait)

        endpoint = os.getenv("BIBLE_GEOCODER_URL", "https://nominatim.openstreetmap.org/search").strip()
        params = urlencode({"q": query, "format": "jsonv2", "limit": 1, "addressdetails": 1})
        request = Request(
            f"{endpoint}?{params}",
            headers={
                "User-Agent": "Biblia-em-Profundidade/1.0 (https://github.com/lrrebello/deep-bible)",
                "Accept": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=12) as response:
                payload = json.loads(response.read().decode("utf-8"))
            _LAST_REQUEST_AT = time.monotonic()
        except Exception:
            # Falha externa não derruba o estudo. Não cacheia erros temporários.
            return None

        result = None
        if isinstance(payload, list) and payload:
            item = payload[0]
            try:
                latitude = float(item["lat"])
                longitude = float(item["lon"])
                if -90 <= latitude <= 90 and -180 <= longitude <= 180:
                    result = {
                        "latitude": latitude,
                        "longitude": longitude,
                        "display_name": str(item.get("display_name") or label)[:300],
                        "osm_type": str(item.get("osm_type") or ""),
                        "osm_id": str(item.get("osm_id") or ""),
                        "category": str(item.get("category") or ""),
                        "type": str(item.get("type") or ""),
                    }
            except (KeyError, TypeError, ValueError):
                result = None

        # Cacheia também resultados vazios para evitar repetir nomes não localizáveis.
        cache[cache_key] = result or {}
        _write_cache(cache)
        return result
