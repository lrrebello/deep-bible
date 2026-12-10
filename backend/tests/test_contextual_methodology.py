from app.services.ai.client import STUDY_RESPONSE_SCHEMA
from app.services.ai.study_prompt import SYSTEM_PROMPT


def test_contextualization_is_a_required_transversal_method():
    assert "CONTEXTUALIZAÇÃO É PRINCÍPIO OBRIGATÓRIO E TRANSVERSAL" in SYSTEM_PROMPT
    assert "Lucas 15:1–2" in SYSTEM_PROMPT
    assert "sentido que o texto comunicava em seu contexto original" in SYSTEM_PROMPT
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "interpretive_context" in required
    context_fields = set(STUDY_RESPONSE_SCHEMA["properties"]["interpretive_context"]["required"])
    assert {
        "literary_context", "book_context", "speaker_and_audience",
        "historical_cultural_context", "geographical_context",
        "biblical_canonical_context", "theological_context",
        "original_meaning", "interpretive_limits",
    }.issubset(context_fields)


def test_traditions_are_recorded_with_evidence_and_limits():
    assert "TRADIÇÕES E EVIDÊNCIAS" in SYSTEM_PROMPT
    assert "A existência antiga de uma tradição pode ser bem atestada" in SYSTEM_PROMPT
    required = set(STUDY_RESPONSE_SCHEMA["required"])
    assert "traditions_and_evidence" in required
    tradition_schema = STUDY_RESPONSE_SCHEMA["properties"]["traditions_and_evidence"]
    fields = set(tradition_schema["items"]["required"])
    assert {
        "tradition_or_claim", "earliest_attestation", "source_type",
        "evidence", "assessment", "confidence", "references",
    }.issubset(fields)
    reference_fields = set(tradition_schema["items"]["properties"]["references"]["items"]["required"])
    assert {"source", "locator", "url"}.issubset(reference_fields)
