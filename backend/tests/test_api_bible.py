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


# Payload fiel ao formato real documentado da API.Bible
# (GET /bibles/{id}/chapters/JHN.18?content-type=json): tags "para"
# aninhadas via "items" e cada fragmento de texto carregando
# attrs.verseId/verseOrgIds — sem tag "verse" separada.
def _chapter_payload(chapter, verses):
    items = []
    for number, fragments in verses:
        for fragment in fragments:
            items.append({
                "text": fragment, "type": "text",
                "attrs": {"verseId": f"JHN.{chapter}.{number}",
                          "verseOrgIds": [f"JHN.{chapter}.{number}"]},
            })
    return {"data": {
        "id": f"JHN.{chapter}", "bibleId": "ara-id-01", "number": str(chapter),
        "bookId": "JHN", "reference": f"João {chapter}",
        "copyright": "© Sociedade Bíblica do Brasil",
        "content": [{"name": "para", "type": "tag",
                     "attrs": {"style": "p"}, "items": items}],
    }}


CHAPTER_PAYLOAD = _chapter_payload(18, [
    (1, ["Tendo dito isso, Jesus saiu ", "com os seus discípulos."]),
    (2, ["Judas conhecia o lugar."]),
])


def test_parse_verse_content_json_and_text():
    verses = parse_verse_content(CHAPTER_PAYLOAD["data"]["content"])
    assert verses == [
        {"number": 1, "text": "Tendo dito isso, Jesus saiu com os seus discípulos."},
        {"number": 2, "text": "Judas conhecia o lugar."},
    ]
    assert parse_verse_content("[1] No princípio [2] A terra era sem forma") == [
        {"number": 1, "text": "No princípio"},
        {"number": 2, "text": "A terra era sem forma"},
    ]
    # content-type=text em linhas numeradas
    assert parse_verse_content("1 No princípio\n2 A terra era sem forma") == [
        {"number": 1, "text": "No princípio"},
        {"number": 2, "text": "A terra era sem forma"},
    ]
    # Reserva HTML (formato padrão da API.Bible)
    html = ('<p class="p"><span data-number="1" data-sid="JHN 18:1" class="v">1</span>'
            'Tendo dito isso, Jesus saiu. '
            '<span data-number="2" data-sid="JHN 18:2" class="v">2</span>'
            'Judas conhecia o lugar.</p>')
    assert parse_verse_content(html) == [
        {"number": 1, "text": "Tendo dito isso, Jesus saiu."},
        {"number": 2, "text": "Judas conhecia o lugar."},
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


def test_parse_com_spans_e_numeros_de_versiculo():
    """Variante com include-verse-spans/numbers: o número vem em span
    style "v" e não pode entrar no texto nem duplicar o versículo."""
    content = [{"name": "para", "type": "tag", "attrs": {"style": "p"}, "items": [
        {"name": "span", "type": "tag",
         "attrs": {"style": "v", "number": "1", "sid": "JHN 18:1"},
         "items": [{"text": "1", "type": "text",
                    "attrs": {"verseId": "JHN.18.1"}}]},
        {"name": "span", "type": "tag", "attrs": {"style": "verse-span"},
         "items": [{"text": "Tendo dito isso, Jesus saiu.", "type": "text",
                    "attrs": {"verseId": "JHN.18.1",
                              "verseOrgIds": ["JHN.18.1"]}}]},
        {"name": "span", "type": "tag",
         "attrs": {"style": "v", "number": "2", "sid": "JHN 18:2"},
         "items": [{"text": "2", "type": "text",
                    "attrs": {"verseId": "JHN.18.2"}}]},
        {"text": "Judas conhecia o lugar.", "type": "text",
         "attrs": {"verseId": "JHN.18.2", "verseOrgIds": ["JHN.18.2"]}},
    ]}]
    assert parse_verse_content(content) == [
        {"number": 1, "text": "Tendo dito isso, Jesus saiu."},
        {"number": 2, "text": "Judas conhecia o lugar."},
    ]


def test_intervalo_multi_capitulo_joao_18_a_21(monkeypatch):
    """O fluxo da tela busca capítulo a capítulo (18, 19, 20, 21);
    cada um tem de voltar com versículos no formato real."""
    monkeypatch.setattr(api_bible, "decrypt_secret", lambda value: "chave-falsa")
    payloads = {
        18: _chapter_payload(18, [(1, ["Jesus saiu."]), (40, ["Barrabás era salteador."])]),
        19: _chapter_payload(19, [(1, ["Pilatos mandou açoitar Jesus."])]),
        20: _chapter_payload(20, [(1, ["Maria Madalena foi ao sepulcro."])]),
        21: _chapter_payload(21, [(1, ["Jesus se manifestou junto ao mar."]),
                                   (25, ["Há ainda muitas outras coisas."])]),
    }
    requested = []

    def opener(request, timeout=20):
        url = request.full_url
        requested.append(url)
        assert "content-type=json" in url
        for chapter, payload in payloads.items():
            if f"/chapters/JHN.{chapter}?" in url:
                return io.BytesIO(json.dumps(payload).encode())
        raise AssertionError(f"URL inesperada: {url}")

    db = FakeDB(config={"encrypted_api_key": "cifrada", "is_active": True})
    chapters = {}
    for chapter in (18, 19, 20, 21):
        result = api_bible.fetch_chapter(db, "ARA", "Jo", chapter, opener=opener)
        chapters[chapter] = result["verses"]
    assert len(requested) == 4
    assert chapters[18][0] == {"number": 1, "text": "Jesus saiu."}
    assert chapters[18][-1]["number"] == 40
    assert chapters[21][-1] == {"number": 25, "text": "Há ainda muitas outras coisas."}
    assert all(verses for verses in chapters.values())
