"""Retry de rede do cliente de IA (urlopen mockado, sem rede)."""
import http.client
import io
import json
from urllib.error import HTTPError, URLError

import pytest

from app.services.ai import client


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _ok_payload():
    return FakeResponse(json.dumps({
        "choices": [{"message": {"content": '{"ok": true}'}}],
    }).encode())


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(client.time, "sleep", lambda seconds: None)


def _call(monkeypatch, outcomes):
    calls = {"n": 0}

    def fake_urlopen(request, timeout=None):
        outcome = outcomes[min(calls["n"], len(outcomes) - 1)]
        calls["n"] += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(client, "urlopen", fake_urlopen)
    result = client.chat_completion(
        "https://example.invalid/v1", "chave-falsa", "modelo",
        [{"role": "user", "content": "oi"}],
    )
    return result, calls["n"]


def test_desconexao_remota_tenta_de_novo_e_recupera(monkeypatch):
    result, calls = _call(monkeypatch, [
        http.client.RemoteDisconnected(
            "Remote end closed connection without response"),
        http.client.RemoteDisconnected(
            "Remote end closed connection without response"),
        _ok_payload(),
    ])
    assert result == '{"ok": true}'
    assert calls == 3


def test_conexao_resetada_e_urlerror_tentam_de_novo(monkeypatch):
    result, calls = _call(monkeypatch, [
        ConnectionResetError("connection reset by peer"),
        URLError("connection closed"),
        TimeoutError("read timed out"),
        _ok_payload(),
    ])
    assert result == '{"ok": true}'
    assert calls == 4


def test_desconexao_persistente_falha_apos_4_tentativas(monkeypatch):
    calls = {"n": 0}

    def fake_urlopen(request, timeout=None):
        calls["n"] += 1
        raise http.client.RemoteDisconnected("closed")

    monkeypatch.setattr(client, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="Não foi possível conectar"):
        client.chat_completion(
            "https://example.invalid/v1", "chave-falsa", "modelo",
            [{"role": "user", "content": "oi"}],
        )
    assert calls["n"] == 4


def _http_error(code, body):
    return HTTPError(
        "https://example.invalid/v1/chat/completions", code, "erro",
        hdrs=None, fp=io.BytesIO(body),
    )


def test_http_400_com_html_e_transitorio_e_recupera(monkeypatch):
    # Evidência real: Gemini devolveu 400 com página HTML (proxy/CDN) na
    # síntese, após ~60 min de geração. Não é o JSON de erro da API.
    html = b"<!DOCTYPE html><html><head><title>400</title></head><body>Bad Request</body></html>"
    result, calls = _call(monkeypatch, [
        _http_error(400, html),
        _http_error(400, html),
        _ok_payload(),
    ])
    assert result == '{"ok": true}'
    assert calls == 3


def test_http_400_com_json_da_api_e_erro_imediato(monkeypatch):
    body = json.dumps({
        "error": {"code": 400, "message": "Invalid argument", "status": "INVALID_ARGUMENT"},
    }).encode()
    with pytest.raises(RuntimeError, match="HTTP 400"):
        _call(monkeypatch, [_http_error(400, body), _ok_payload()])


def test_http_400_com_lista_json_da_api_e_erro_imediato(monkeypatch):
    # O Gemini também devolve erro como lista: [{"error": {...}}].
    body = json.dumps([{
        "error": {"code": 400, "message": "Invalid argument"},
    }]).encode()
    calls = {"n": 0}

    def fake_urlopen(request, timeout=None):
        calls["n"] += 1
        raise _http_error(400, body)

    monkeypatch.setattr(client, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="HTTP 400"):
        client.chat_completion(
            "https://example.invalid/v1", "chave-falsa", "modelo",
            [{"role": "user", "content": "oi"}],
        )
    assert calls["n"] == 1
