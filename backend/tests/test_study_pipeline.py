from app.services.ai.study_pipeline import _group_units, _merge, split_text_into_units


def test_split_text_into_chapter_units():
    passages = [{
        "reference": "João 18–19",
        "text": "João 18\n1. Texto do capítulo dezoito.\n2. Continuação.\n\nJoão 19\n1. Texto do capítulo dezenove."
    }]
    units = split_text_into_units(passages)
    assert [item["reference"] for item in units] == ["João 18", "João 19"]
    assert "Texto do capítulo dezoito" in units[0]["text"]
    assert "Texto do capítulo dezenove" in units[1]["text"]


def test_group_units_keeps_at_most_two_chapters_together():
    units = [
        {"reference": f"João {chapter}", "text": "texto " * 20}
        for chapter in range(18, 22)
    ]
    groups = _group_units(units)
    assert [len(group) for group in groups] == [2, 2]
    assert [[item["reference"] for item in group] for group in groups] == [
        ["João 18", "João 19"],
        ["João 20", "João 21"],
    ]


def test_merge_removes_exact_duplicate_items_without_losing_order():
    first = {"title": "Eco narrativo", "content": "A mesma imagem reaparece."}
    second = {"title": "Outro detalhe", "content": "Uma observação distinta."}
    merged = _merge([{"text_observations": [first, second]}, {"text_observations": [first]}], "text_observations")
    assert merged == [first, second]
