from app.services.ai.client import STUDY_RESPONSE_SCHEMA
from app.services.ai.study_prompt import SYSTEM_PROMPT
from app.services.studies.visualizations import build_visualizations


def test_original_language_notes_are_a_compact_structured_study_section():
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "original_language_notes" in required
    section = STUDY_RESPONSE_SCHEMA["properties"]["original_language_notes"]
    fields = set(section["items"]["required"])
    assert {
        "language", "kind", "original_text", "transliteration", "grammatical_form",
        "contextual_meaning", "translation_note", "interpretive_significance",
        "references", "confidence",
    }.issubset(fields)
    assert section["items"]["properties"]["language"]["enum"] == ["greek", "hebrew", "aramaic"]
    assert section["items"]["properties"]["kind"]["enum"] == [
        "lexical", "grammatical", "literary", "textual_variant"
    ]


def test_original_language_guidance_limits_output_and_requires_caution():
    assert "no máximo 5 observações" in SYSTEM_PROMPT
    assert "Não deduza doutrina apenas da raiz" in SYSTEM_PROMPT
    assert "agapáō/philéō" in SYSTEM_PROMPT
    assert "Esta seção pertence ao estudo completo, não ao resumo gráfico" in SYSTEM_PROMPT


def test_original_language_notes_do_not_leak_into_infographic_data():
    study = {
        "title": "Teste",
        "summary": "Resumo",
        "structure": [{"title": "Unidade", "reference": "João 21", "explanation": "Explicação"}],
        "original_language_notes": [{
            "language": "greek", "kind": "lexical", "original_text": "ἀγαπάω",
            "transliteration": "agapaō", "grammatical_form": "Verbo",
            "contextual_meaning": "Amar", "translation_note": "Nuance lexical",
            "interpretive_significance": "Ajuda a ler o diálogo", "references": ["João 21:15"],
            "confidence": "probable",
        }],
    }
    visualizations = build_visualizations(study)
    assert "original_language_notes" not in visualizations
    assert all("agapaō" not in str(item) for item in visualizations["infographic"])
