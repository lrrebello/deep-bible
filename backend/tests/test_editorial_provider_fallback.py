"""Fallback entre provedores na Central Editorial (sem rede, sem banco)."""
import pytest
from fastapi import HTTPException

from app.api.v1 import editorial


def _provider(slug, name, base_url, model, primary=False):
    return {"provider_slug": slug, "display_name": name, "base_url": base_url,
            "model_name": model, "encrypted_api_key": "x", "is_primary": primary}


class FakeDB:
    def __init__(self, providers):
        self.providers = providers

    def execute(self, *args, **kwargs):
        providers = self.providers

        class Result:
            def mappings(self):
                class M:
                    def all(self):
                        return providers
                return M()
        return Result()


GEMINI = _provider("gemini", "Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai",
                   "gemini-3.5-flash", primary=True)
GROQ = _provider("groq", "Groq", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b")
BIG = [{"role": "system", "content": "s" * 500},
       {"role": "user", "content": "x" * 45000}]
REDUCED = [{"role": "system", "content": "s" * 500},
           {"role": "user", "content": "x" * 6000}]
SCHEMA = {"type": "object", "properties": {"a": {"type": "string"}}, "required": ["a"]}


def test_groq_nao_e_tentado_quando_pedido_nao_cabe(monkeypatch):
    calls = []
    monkeypatch.setattr(editorial, "decrypt_secret", lambda v: "k")

    def fake_chat(base_url, *args, **kwargs):
        calls.append(base_url)
        raise RuntimeError("HTTP 429 quota exceeded per day")
    monkeypatch.setattr(editorial, "chat_completion", fake_chat)
    with pytest.raises(HTTPException) as exc:
        editorial._run_editorial_ai(FakeDB([GEMINI, GROQ]), BIG, SCHEMA, 4000)
    assert len(calls) == 1  # só o principal; Groq nem foi chamado
    assert "413" not in exc.value.detail
    assert "cota gratuita" in exc.value.detail
    assert "não foi tentado" in exc.value.detail


def test_versao_enxuta_cabe_no_groq_e_registra_tentativas(monkeypatch):
    seen = []
    monkeypatch.setattr(editorial, "decrypt_secret", lambda v: "k")

    def fake_chat(base_url, key, model, messages, **kwargs):
        seen.append((model, len(messages[1]["content"]), kwargs.get("max_completion_tokens")))
        if "gemini" in model:
            raise RuntimeError("HTTP 429 quota exceeded per day")
        return '{"a": "ok"}'
    monkeypatch.setattr(editorial, "chat_completion", fake_chat)
    parsed, provider, attempts = editorial._run_editorial_ai(
        FakeDB([GEMINI, GROQ]), BIG, SCHEMA, 4000,
        reduced_messages=REDUCED, reduced_max_tokens=3000)
    assert parsed == {"a": "ok"}
    assert seen[1] == ("openai/gpt-oss-120b", 6000, 3000)
    assert [a["resultado"] for a in attempts] == ["falhou", "sucesso"]
    assert attempts[0]["motivo"] == "cota_esgotada"
    assert attempts[1]["versao_enxuta"] is True


def test_no_maximo_um_reserva(monkeypatch):
    calls = []
    monkeypatch.setattr(editorial, "decrypt_secret", lambda v: "k")
    monkeypatch.setattr(editorial, "chat_completion",
                        lambda *a, **k: calls.append(1) or (_ for _ in ()).throw(RuntimeError("HTTP 503 unavailable")))
    third = _provider("outro", "Outro", "https://example.invalid/v1", "modelo")
    with pytest.raises(HTTPException):
        editorial._run_editorial_ai(FakeDB([GEMINI, third, third]), REDUCED, SCHEMA, 1000)
    assert len(calls) == 2


def test_compact_complete_missing_e_muito_menor():
    ai_input = {"passage": "João 18-21", "title": "t", "summary": "s" * 700,
                "biblical_text": "b" * 12000,
                "structure": [{"title": "a", "reference": "Jo 18", "explanation": "e" * 500}] * 8,
                "development": [{"reference": "Jo 18", "observation": "o" * 420}] * 8,
                "characters": [{"name": "Pedro", "role": "r" * 300, "notes": "n" * 500}] * 8}
    compact = editorial._compact_complete_missing_input(ai_input, {"limitations": []})
    import json
    assert len(json.dumps(compact)) < 9000
    assert editorial._estimate_request_tokens(
        [{"content": json.dumps(compact)}], 3000) <= 8000


def test_mensagem_de_falha_traz_motivo_e_proxima_acao():
    attempts = [
        {"provedor": "Google Gemini", "modelo": "gemini-3.5-flash",
         "resultado": "falhou", "motivo": "cota_esgotada"},
        {"provedor": "Groq", "modelo": "openai/gpt-oss-120b",
         "resultado": "nao_tentado", "motivo": "nao_tentado_limite"},
    ]
    msg = editorial._human_ai_failure(attempts)
    assert "Motivo:" in msg
    assert "cota gratuita desse provedor acabou por hoje" in msg
    assert "não foi tentado porque o pedido não cabe" in msg
    assert "Espere a cota renovar" in msg


def test_resposta_vazia_explica_quem_respondeu_e_o_que_fazer():
    attempts = [
        {"provedor": "Google Gemini", "modelo": "gemini-3.5-flash",
         "resultado": "falhou", "motivo": "cota_esgotada"},
        {"provedor": "Groq", "modelo": "openai/gpt-oss-120b",
         "resultado": "sucesso", "versao_enxuta": True},
    ]
    msg = editorial._empty_completion_message(attempts, [("limitations", []), ("near_context", [])])
    assert "sem conteúdo aproveitável" in msg
    assert "Groq" in msg and "limitations" in msg
    assert "Espere a cota renovar" in msg
