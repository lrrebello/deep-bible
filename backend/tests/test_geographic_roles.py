from app.services.studies.visualizations import build_visualizations


def test_historical_genealogy_reference_does_not_become_narrative_map_marker():
    study = {
        "title": "Mateus 1 – Genealogia e Nascimento de Jesus Cristo",
        "passage_label": "Mateus 1",
        "geography": [{
            "place_name": "Babilônia",
            "modern_equivalent": "Sítio arqueológico de Babylon",
            "modern_region": "Governadoria de Babil, Iraque",
            "reference": "Mateus 1:11–12",
            "note": "Referência à deportação durante a genealogia.",
            "confidence": "high",
            "identification_basis": "archaeological_identification",
            "geographic_role": "historical_reference",
        }],
        "geography_map": {
            "event": "Genealogia de Jesus",
            "map_type": "regional_context",
            "route_stages": [{
                "place": "Babilônia",
                "modern_equivalent": "Sítio arqueológico de Babylon",
                "modern_region": "Governadoria de Babil, Iraque",
                "reference": "Mateus 1:11–12",
                "visit_order": None,
                "confidence": "high",
                "identification_basis": "archaeological_identification",
                "geographic_role": "historical_reference",
                "note": "Referência ao exílio.",
            }],
        },
    }

    geography = build_visualizations(study)["geography"]

    assert geography["points"] == []
    assert geography["contextual_references"][0]["name"] == "Babilônia"
    assert geography["contextual_references"][0]["geographic_role"] == "historical_reference"


def test_daniel_2_babylon_is_a_narrative_setting_and_remains_mappable():
    study = {
        "title": "Daniel 2",
        "passage_label": "Daniel 2",
        "geography": [{
            "place_name": "Babilônia",
            "modern_equivalent": "Sítio arqueológico de Babylon",
            "modern_region": "Governadoria de Babil, Iraque",
            "reference": "Daniel 2:1–49",
            "note": "A corte real está situada em Babilônia.",
            "confidence": "high",
            "identification_basis": "archaeological_identification",
            "geographic_role": "narrative_setting",
        }],
        "geography_map": {"event": "Daniel interpreta o sonho do rei", "map_type": "regional_context", "route_stages": []},
    }

    geography = build_visualizations(study)["geography"]

    assert any(point["id"] == "babylon" for point in geography["points"])
