from app.services.studies.visualizations import _safe_map_plan


def test_safe_map_plan_preserves_valid_event_and_visual_direction():
    plan = _safe_map_plan({
        "event": "A jornada de Abraão",
        "map_type": "itinerary",
        "suggested_atlas": "abraham-journey",
        "visual_brief": "Mostrar a relação regional entre Mesopotâmia, Harã, Canaã e Egito.",
        "route_stages": [
            {"place": "Ur", "reference": "Gênesis 11:31", "confidence": "traditional", "note": "Identificação tradicional."},
            {"place": "Harã", "reference": "Gênesis 12:4", "confidence": "biblical", "note": "Localidade citada."},
        ],
        "alternative_routes": [{"name": "Identificação alternativa", "description": "Possibilidade discutida.", "confidence": "disputed"}],
        "uncertainty_note": "O traçado é aproximado.",
    })
    assert plan["event"] == "A jornada de Abraão"
    assert plan["visual_brief"].startswith("Mostrar")
    assert [stage["place"] for stage in plan["route_stages"]] == ["Ur", "Harã"]
    assert plan["alternative_routes"][0]["confidence"] == "disputed"


def test_safe_map_plan_rejects_unknown_atlas_key_and_malformed_items():
    plan = _safe_map_plan({
        "event": "Travessia do mar",
        "suggested_atlas": ["unhashable", "bad"],
        "route_stages": ["not an object", {"place": "Gosém" * 1000}],
        "alternative_routes": None,
        "visual_brief": "x" * 2000,
    })
    assert plan["suggested_atlas"] is None
    assert len(plan["route_stages"]) == 1
    assert len(plan["route_stages"][0]["place"]) <= 120
    assert len(plan["visual_brief"]) == 800
    assert plan["alternative_routes"] == []
