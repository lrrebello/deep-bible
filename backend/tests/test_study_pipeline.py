from app.services.ai.study_pipeline import UNIT_SCHEMA, _group_units, _merge, _normalize_value, split_text_into_units


def test_split_text_into_chapter_units():
    passages = [{
        "reference": "João 18–19",
        "text": "João 18\n1. Texto do capítulo dezoito.\n2. Continuação.\n\nJoão 19\n1. Texto do capítulo dezenove."
    }]
    units = split_text_into_units(passages)
    assert [item["reference"] for item in units] == ["João 18", "João 19"]
    assert "Texto do capítulo dezoito" in units[0]["text"]
    assert "Texto do capítulo dezenove" in units[1]["text"]


def test_group_units_analyzes_each_chapter_separately():
    units = [
        {"reference": f"João {chapter}", "text": "texto " * 20}
        for chapter in range(18, 22)
    ]
    groups = _group_units(units)
    assert [len(group) for group in groups] == [1, 1, 1, 1]
    assert [[item["reference"] for item in group] for group in groups] == [
        ["João 18"], ["João 19"], ["João 20"], ["João 21"],
    ]


def test_merge_removes_exact_duplicate_items_without_losing_order():
    first = {"title": "Eco narrativo", "content": "A mesma imagem reaparece."}
    second = {"title": "Outro detalhe", "content": "Uma observação distinta."}
    merged = _merge([{"text_observations": [first, second]}, {"text_observations": [first]}], "text_observations")
    assert merged == [first, second]



def test_normalizer_fills_missing_near_context_lists():
    normalized = _normalize_value({"near_context": {"later_developments": []}}, UNIT_SCHEMA)
    near = normalized["near_context"]
    assert near["preceding_events"] == []
    assert near["later_developments"] == []
    assert near["character_trajectories"] == []
    assert near["narrative_echoes"] == []


def test_normalizer_converts_unknown_historical_confidence_to_cautious_value():
    normalized = _normalize_value({
        "historical_context": [{
            "title": "Contexto",
            "content": "Descrição",
            "confidence": "established",
        }]
    }, UNIT_SCHEMA)
    assert normalized["historical_context"][0]["confidence"] == "discutido"


def test_normalizer_preserves_valid_enum_values():
    normalized = _normalize_value({
        "historical_context": [{
            "title": "Contexto",
            "content": "Descrição",
            "confidence": "provável",
        }]
    }, UNIT_SCHEMA)
    assert normalized["historical_context"][0]["confidence"] == "provável"
