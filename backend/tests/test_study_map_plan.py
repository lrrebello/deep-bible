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


def test_map_plan_is_built_afterward_from_study_geography():
    from app.services.studies.visualizations import build_visualizations

    study = {
        "passage_label": "Mateus 8:5–13",
        "title": "A cura do servo do centurião",
        "geography": [{
            "place_name": "Cafarnaum",
            "modern_equivalent": "Kfar Nahum (Capernaum)",
            "modern_region": "Margem noroeste do mar da Galileia, Israel",
            "reference": "Mateus 8:5",
            "note": "Local da narrativa.",
            "confidence": "high",
            "identification_basis": "archaeological_identification",
            "geographic_role": "narrative_setting",
        }],
    }
    result = build_visualizations(study)
    assert any(point["id"] == "capernaum" for point in result["geography"]["points"])
