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


def test_catalog_resolves_jacob_and_joseph_places_with_uncertainty():
    study = {
        "title": "Jacó e José: encontros, deslocamentos e reconciliação",
        "passage_label": "Gênesis 25–50",
        "geography_map": {
            "event": "Contexto geográfico das narrativas de Jacó e José",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Berseba", "reference": "Gênesis 28:10"},
                {"place": "Betel", "reference": "Gênesis 28:19"},
                {"place": "Maanaim", "reference": "Gênesis 32:2"},
                {"place": "Peniel", "reference": "Gênesis 32:30"},
                {"place": "Dotã", "reference": "Gênesis 37:17"},
                {"place": "Egito", "reference": "Gênesis 46–47"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert names == ["Berseba", "Betel", "Mahanaim", "Peniel / Penuel", "Dotã", "Egito (região de destino)"]
    assert geography["route_is_schematic"] is False
    assert next(p for p in geography["points"] if p["name"] == "Mahanaim")["location_confidence"] == "disputed"
    assert next(p for p in geography["points"] if p["name"] == "Dotã")["location_confidence"] == "high"
    assert next(p for p in geography["points"] if p["name"].startswith("Egito"))["location_confidence"] == "symbolic"
