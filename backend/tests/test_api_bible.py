"""API.Bible com cliente mockado: sem chave real, sem rede."""
import io
import json
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError

import pytest

from app.services.bible import api_bible
from app.services.bible.api_bible import ApiBibleError, parse_verse_content


class FakeResult:
    def __init__(self, row=None):
        self._row = row

    def mappings(self):
        return self

    def first(self):
        return self._row


class FakeDB:
    """Banco mínimo: cache, config e external_id em memória."""

    def __init__(self, cache=None, config=None, external_id="nvt-id-01"):
        self.cache = cache
        self.config = config
        self.external_id = external_id
        self.committed = 0
        self.saved_cache = None

    def execute(self, statement, params=None):
        sql = str(statement)
        if "bible_text_cache" in sql and sql.strip().upper().startswith("SELECT"):
            return FakeResult(self.cache)
        if "bible_api_configs" in sql:
            return FakeResult(self.config)
        if "external_id FROM bible_versions" in sql:
            return FakeResult({"external_id": self.external_id})
        if "INSERT INTO bible_text_cache" in sql:
            self.saved_cache = params
        return FakeResult(None)

    def commit(self):
        self.committed += 1


def fake_opener(payload):
    def opener(request, timeout=20):
        assert request.headers.get("Api-key")
        return io.BytesIO(json.dumps(payload).encode())
    return opener


CHAPTER_PAYLOAD = {"data": {"copyright": "© Tyndale", "content": [
    {"name": "para", "items": [
        {"name": "verse", "attrs": {"verseId": "JHN.18.1"}},
        {"type": "text", "text": "Tendo dito isso, Jesus saiu."},
        {"name": "verse", "attrs": {"verseId": "JHN.18.2"}},
        {"type": "text", "text": "Judas conhecia o lugar."},
    ]},
]}}


def test_parse_verse_content_json_and_text():
    verses = parse_verse_content(CHAPTER_PAYLOAD["data"]["content"])
    assert verses == [
        {"number": 1, "text": "Tendo dito isso, Jesus saiu."},
        {"number": 2, "text": "Judas conhecia o lugar."},
    ]
    assert parse_verse_content("[1] No princípio [2] A terra era sem forma") == [
        {"number": 1, "text": "No princípio"},
        {"number": 2, "text": "A terra era sem forma"},
    ]


def test_sem_chave_erro_humano():
    db = FakeDB(config=None)
    with pytest.raises(ApiBibleError) as exc:
        api_bible.fetch_chapter(db, "NVT", "Jo", 18, opener=fake_opener(CHAPTER_PAYLOAD))
    assert exc.value.status_code == 409
    assert "chave ainda não foi cadastrada" in str(exc.value)


def test_cache_valido_nao_chama_api():
    db = FakeDB(cache={"verses": [{"number": 1, "text": "Do cache"}],
                       "copyright": "© Tyndale",
                       "fetched_at": datetime.now(timezone.utc) - timedelta(days=3)})
    def opener(request, timeout=20):
        raise AssertionError("não deveria chamar a API")
    result = api_bible.fetch_chapter(db, "NVT", "Jo", 18, opener=opener)
    assert result["cached"] is True
    assert result["verses"][0]["text"] == "Do cache"


def test_cache_vencido_renova_e_grava(monkeypatch):
    monkeypatch.setattr(api_bible, "decrypt_secret", lambda value: "chave-falsa")
    db = FakeDB(
        cache={"verses": [{"number": 1, "text": "Velho"}], "copyright": "©",
               "fetched_at": datetime.now(timezone.utc) - timedelta(days=20)},
        config={"encrypted_api_key": "cifrada", "is_active": True},
    )
    result = api_bible.fetch_chapter(db, "NVT", "Jo", 18, opener=fake_opener(CHAPTER_PAYLOAD))
    assert result["cached"] is False
    assert result["verses"][1]["number"] == 2
    assert db.saved_cache is not None


def test_cota_estourada_erro_humano(monkeypatch):
    monkeypatch.setattr(api_bible, "decrypt_secret", lambda value: "chave-falsa")
    db = FakeDB(config={"encrypted_api_key": "cifrada", "is_active": True})
    def opener(request, timeout=20):
        raise HTTPError(request.full_url, 429, "Too Many", {}, None)
    with pytest.raises(ApiBibleError) as exc:
        api_bible.fetch_chapter(db, "NVT", "Jo", 18, opener=opener)
    assert exc.value.status_code == 429
    assert "cota mensal gratuita" in str(exc.value)
