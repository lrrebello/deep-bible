"""Importação de estudo por JSON: validação humana, sem banco e sem IA."""
import json

import pytest

from app.services.studies.import_json import StudyImportError, parse_study_json


def valid_content():
    return {
        "title": "Ele se entregou por amor",
        "subtitle": "Um caminho devocional por João 18–21",
        "summary": "Resumo do estudo.",
        "visual_purpose": "Mostrar a jornada.",
        "historical_interpretations": [],
        "interpretive_context": {},
        "exegetical_analysis": {},
        "traditions_and_evidence": [],
        "visual_scenes": [],
        "original_language_notes": [],
        "text_observations": [],
        "historical_context": [],
        "structure": [{"title": "A prisão", "reference": "João 18,1-11", "explanation": "…"}],
        "characters": [],
        "theological_topics": [],
        "cross_references": [],
        "pastoral_reflections": ["Reflexão pastoral (João 21,15)."],
        "limitations": [],
        "sources_to_verify": [],
        "near_context": {},
        "geography": [],
        "generation_metadata": {"passage_label": "João 18–21", "strategy": "protótipo devocional"},
    }


def test_import_valid_study_json():
    content = parse_study_json(json.dumps(valid_content(), ensure_ascii=False))
    assert content["title"] == "Ele se entregou por amor"
    assert content["generation_metadata"]["passage_label"] == "João 18–21"


def test_import_accepts_envelope():
    raw = json.dumps({"content": valid_content()}, ensure_ascii=False)
    assert parse_study_json(raw)["title"]


def test_import_invalid_json_human_error():
    with pytest.raises(StudyImportError) as exc:
        parse_study_json('{"title": "cortado"')
    message = str(exc.value)
    assert "não é um JSON válido" in message
    assert "linha" in message


def test_import_empty_human_error():
    with pytest.raises(StudyImportError, match="Nenhum JSON"):
        parse_study_json("   ")


def test_import_incomplete_schema_lists_missing_fields():
    content = valid_content()
    del content["summary"]
    del content["structure"]
    with pytest.raises(StudyImportError) as exc:
        parse_study_json(json.dumps(content, ensure_ascii=False))
    message = str(exc.value)
    assert "faltam campos obrigatórios" in message
    assert "summary" in message and "structure" in message
    assert "Nada foi criado" in message


def test_import_wrong_types_and_unknown_fields():
    content = valid_content()
    content["structure"] = "não é lista"
    content["campo_inventado"] = 1
    with pytest.raises(StudyImportError) as exc:
        parse_study_json(json.dumps(content, ensure_ascii=False))
    message = str(exc.value)
    assert '"structure" deveria ser lista' in message
    assert "campo_inventado" in message


def test_import_rejects_non_object():
    with pytest.raises(StudyImportError, match="objeto de estudo"):
        parse_study_json("[1, 2, 3]")
