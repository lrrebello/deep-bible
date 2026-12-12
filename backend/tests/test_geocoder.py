import io
import json

from app.services.geography import geocoder


def test_geocoder_uses_modern_equivalent_and_persists_cache(tmp_path, monkeypatch):
    cache_path = tmp_path / "geography-cache.json"
    monkeypatch.setattr(geocoder, "_CACHE_PATH", cache_path)
    monkeypatch.setattr(geocoder, "_LAST_REQUEST_AT", 0.0)
    monkeypatch.setenv("BIBLE_GEOCODER_URL", "https://nominatim.openstreetmap.org/search")
    calls = []

    payload = [{
        "lat": "-6.4900",
        "lon": "14.5500",
        "display_name": "Mbanza Kongo, Angola",
        "osm_type": "relation",
        "osm_id": 123,
        "category": "boundary",
        "type": "administrative",
    }]

    def fake_urlopen(request, timeout=12):
        calls.append((request.full_url, timeout, request.headers.get("User-agent")))
        return io.BytesIO(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr(geocoder, "urlopen", fake_urlopen)

    first = geocoder.geocode_modern_equivalent("Mbanza Kongo", "Zaire Province, Angola")
    second = geocoder.geocode_modern_equivalent("Mbanza Kongo", "Zaire Province, Angola")

    assert first == second
    assert first["latitude"] == -6.49
    assert first["longitude"] == 14.55
    assert len(calls) == 1
    assert "nominatim" in calls[0][0]
    assert "Biblia-em-Profundidade" in calls[0][2]
    assert cache_path.exists()


def test_geocoder_does_not_guess_from_historical_name_without_modern_equivalent(monkeypatch):
    def unexpected_request(*args, **kwargs):
        raise AssertionError("A geocodificação não deve consultar apenas o nome antigo.")

    monkeypatch.setattr(geocoder, "urlopen", unexpected_request)

    assert geocoder.geocode_modern_equivalent("") is None
    assert geocoder.geocode_modern_equivalent("  ") is None
