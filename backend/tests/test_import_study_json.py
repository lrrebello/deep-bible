"""Importação de estudo por JSON: validação humana, sem banco e sem IA."""
import json
from pathlib import Path

import pytest

from app.services.studies.import_json import (
    StudyImportError, normalize_import_audience, parse_study_json,
    resolve_import_passage_label,
)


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


def test_import_normalizes_pastoral_reflection_objects_without_losing_content():
    content = valid_content()
    content["pastoral_reflections"] = [{
        "title": "Guarde a espada",
        "reflection": "Nem toda defesa da fé é fidelidade.",
        "question": "Onde você tem tentado vencer pela força?",
        "reference": "João 18,10-11",
    }]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    assert imported["pastoral_reflections"] == [
        "Guarde a espada: Nem toda defesa da fé é fidelidade. "
        "Pergunta para hoje: Onde você tem tentado vencer pela força? (João 18,10-11)"
    ]


def test_import_normalizes_other_text_list_objects():
    content = valid_content()
    content["limitations"] = [{
        "title": "Cronologia",
        "limitation": "A relação com os sinóticos é discutida.",
        "references": ["Jo 18,28", "Jo 19,14"],
    }]
    content["sources_to_verify"] = [{
        "source": "Comentário verificável",
        "locator": "capítulo 18",
        "note": "Conferir a atribuição.",
    }]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    assert imported["limitations"] == [
        "Cronologia: A relação com os sinóticos é discutida. (Jo 18,28; Jo 19,14)"
    ]
    assert imported["sources_to_verify"] == [
        "Comentário verificável capítulo 18 Conferir a atribuição."
    ]


def test_import_rejects_text_list_object_it_cannot_normalize():
    content = valid_content()
    content["pastoral_reflections"] = [{"reflection": "Texto", "score": 10}]
    with pytest.raises(StudyImportError) as exc:
        parse_study_json(json.dumps(content, ensure_ascii=False))
    message = str(exc.value)
    assert '"pastoral_reflections"' in message
    assert "objetos só com campos textuais conhecidos" in message


def test_import_real_isolated_study_json():
    path = Path(__file__).resolve().parents[3] / "prototipo-devocional" / "joao-18-21-isolado.json"
    if not path.exists():
        pytest.skip("JSON isolado de referência não está nesta cópia")
    imported = parse_study_json(path.read_text(encoding="utf-8"))
    assert len(imported["pastoral_reflections"]) == 10
    assert all(isinstance(item, str) for item in imported["pastoral_reflections"])
    assert imported["pastoral_reflections"][0].startswith("Guarde a espada:")
    assert "João 18,10-11" in imported["pastoral_reflections"][0]
    # Tudo vem do arquivo; a tela não precisa preencher título nem passagem.
    assert imported["title"] == "João 18–21: o Rei que se entrega e restaura"
    assert imported["subtitle"].startswith("Da prisão no jardim")
    assert resolve_import_passage_label(imported, "Passagem digitada na tela") == "João 18–21"
    assert normalize_import_audience(imported) == "adult"


def test_import_passage_from_file_beats_screen_and_screen_is_only_fallback():
    content = valid_content()
    assert resolve_import_passage_label(content, "Mateus 3") == "João 18–21"
    content["generation_metadata"] = {}
    assert resolve_import_passage_label(content, "Mateus 3") == "Mateus 3"
    content["passage_label"] = "Lucas 15"
    assert resolve_import_passage_label(content, "Mateus 3") == "Lucas 15"
