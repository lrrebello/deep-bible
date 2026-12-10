from app.services.studies.visualizations import build_visualizations


def test_dynamic_map_resolves_jesus_childhood_places_from_shared_catalog():
    study = {
        "title": "Nascimento e infância de Jesus",
        "passage_label": "Mateus 1–2; Lucas 1–2",
        "geography_map": {
            "event": "Nascimento e infância de Jesus",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Belém", "reference": "Lucas 2:4–7"},
                {"place": "Jerusalém", "reference": "Lucas 2:22–38"},
                {"place": "Egito", "reference": "Mateus 2:13–15"},
                {"place": "Nazaré", "reference": "Mateus 2:23; Lucas 2:39"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert geography["status"] == "available"
    assert [point["name"] for point in geography["points"]] == [
        "Belém", "Jerusalém", "Egito (região de destino)", "Nazaré"
    ]
    assert geography["route_is_schematic"] is False
    egypt = geography["points"][2]
    assert egypt["location_confidence"] == "symbolic"
    assert "não identificam" in egypt["note"].lower()


def test_dynamic_map_resolves_nineveh_but_does_not_invent_tarshish():
    study = {
        "title": "Jonas e Nínive",
        "passage_label": "Jonas 1–3",
        "geography_map": {
            "event": "A missão de Jonas",
            "map_type": "itinerary",
            "route_stages": [
                {"place": "Jope", "reference": "Jonas 1:3"},
                {"place": "Nínive", "reference": "Jonas 3:3"},
                {"place": "Társis", "reference": "Jonas 1:3"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert "Jope" in names
    assert "Nínive" in names
    assert geography["route_is_schematic"] is False
    assert "Társis" not in names
    assert any(item["name"] == "Társis" for item in geography["unresolved_places"])
