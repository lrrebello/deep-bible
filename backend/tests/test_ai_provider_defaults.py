"""O Gemini é o gerador de texto padrão; Groq segue configurável."""

from app.api.v1.ai_admin import DEFAULT_PROVIDER, PROVIDERS
from app.services.ai.client import _response_format_for


def test_gemini_is_default_provider():
    assert DEFAULT_PROVIDER == "gemini"
    assert next(iter(PROVIDERS)) == "gemini"
    assert PROVIDERS["gemini"]["default_model"] == "gemini-3.5-flash"
    assert PROVIDERS["gemini"]["base_url"].startswith("https://generativelanguage.googleapis.com/")


def test_groq_remains_configurable():
    assert PROVIDERS["groq"]["base_url"] == "https://api.groq.com/openai/v1"
    assert PROVIDERS["groq"]["default_model"] == "openai/gpt-oss-120b"


def test_gemini_uses_json_mode():
    fmt = _response_format_for(PROVIDERS["gemini"]["base_url"], "gemini-3.5-flash")
    assert fmt == {"type": "json_object"}


def test_groq_json_mode_unchanged():
    fmt = _response_format_for("https://api.groq.com/openai/v1", "openai/gpt-oss-120b")
    assert fmt == {"type": "json_object"}
    assert _response_format_for("https://api.openai.com/v1", "gpt-4.1-mini") is None
