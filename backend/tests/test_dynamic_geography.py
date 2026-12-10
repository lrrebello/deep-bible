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


def test_exodus_catalog_marks_nebo_and_moab_as_context_not_route():
    study = {
        "title": "Últimas etapas do deserto e chegada às planícies de Moabe",
        "passage_label": "Números 22–36; Deuteronômio 32–34",
        "geography_map": {
            "event": "Contexto regional do fim da peregrinação",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Monte Nebo", "reference": "Deuteronômio 34:1"},
                {"place": "Planícies de Moabe", "reference": "Números 22:1"},
                {"place": "Cades-Barneia", "reference": "Números 20:1"},
                {"place": "Pi-Ramessés", "reference": "Êxodo 12:37"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert "Monte Nebo" in names
    assert "Planícies de Moabe" in names
    assert geography["route_is_schematic"] is False
    plains = next(p for p in geography["points"] if p["name"] == "Planícies de Moabe")
    assert plains["location_confidence"] == "symbolic"
    assert "regional" in plains["note"].lower()


def test_catalog_resolves_conquest_and_judges_sites_without_claiming_route():
    study = {
        "title": "Centros cananeus e santuários no período de Josué e dos Juízes",
        "passage_label": "Josué 9–18; Juízes 1–21",
        "geography_map": {
            "event": "Contexto regional das cidades e centros do período",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Jericó", "reference": "Josué 6"},
                {"place": "Hazor", "reference": "Josué 11:1–13"},
                {"place": "Laquis", "reference": "Josué 10:31–32"},
                {"place": "Gibeão", "reference": "Josué 9"},
                {"place": "Debir", "reference": "Josué 10:38–39"},
                {"place": "Siló", "reference": "Josué 18:1"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert names == ["Jericó", "Hazor", "Laquis", "Gibeão", "Debir / Quiriate-Sefer", "Siló"]
    assert geography["route_is_schematic"] is False
    debir = next(p for p in geography["points"] if p["name"].startswith("Debir"))
    assert debir["location_confidence"] == "disputed"
    assert all(point["location_confidence"] for point in geography["points"])


def test_samson_region_resolves_sites_but_keeps_eshtaol_disputed_and_no_route():
    study = {
        "title": "Sansão e a região da Sefelá",
        "passage_label": "Juízes 13–16",
        "geography_map": {
            "event": "Contexto regional das narrativas de Sansão",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Zorá", "reference": "Juízes 13:2"},
                {"place": "Estaol", "reference": "Juízes 13:25"},
                {"place": "Bete-Semes", "reference": "Juízes 16:31"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [point["name"] for point in geography["points"]] == ["Zorá", "Estaol", "Bete-Semes"]
    assert geography["route_is_schematic"] is False
    assert next(p for p in geography["points"] if p["name"] == "Estaol")["location_confidence"] == "disputed"
    assert next(p for p in geography["points"] if p["name"] == "Zorá")["location_confidence"] == "high"


def test_samuel_and_saul_places_are_resolved_with_identification_caveats():
    study = {
        "title": "Samuel, a escolha de Saul e o início da monarquia",
        "passage_label": "1 Samuel 1–11",
        "geography_map": {
            "event": "Centros de Samuel e Saul na região de Benjamim",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Ramá de Benjamim", "reference": "1 Samuel 1:1, 19; 7:17"},
                {"place": "Mispa de Benjamim", "reference": "1 Samuel 7:5–12; 10:17"},
                {"place": "Gibeá de Saul", "reference": "1 Samuel 10:26; 11:4"},
            ],
        },
        "geography": [],
        "structure": [],
        "theological_topics": [],
        "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [point["name"] for point in geography["points"]] == [
        "Ramá de Benjamim", "Mispa de Benjamim", "Gibeá / Gibeá de Saul"
    ]
    assert geography["route_is_schematic"] is False
    assert next(p for p in geography["points"] if p["name"] == "Mispa de Benjamim")["location_confidence"] == "disputed"
    assert next(p for p in geography["points"] if p["name"].startswith("Gibeá"))["location_confidence"] == "disputed"


def test_geography_coverage_reports_united_monarchy_atlas_as_available():
    from app.services.geography.coverage import get_geography_coverage

    periods = get_geography_coverage()
    monarchy = next(item for item in periods if item["id"] == "united-monarchy")
    judges = next(item for item in periods if item["id"] == "judges")
    assert "united-monarchy" in monarchy["available_maps"]
    assert {"ramah-benjamin", "mizpah-benjamin", "gibeah-saul"}.issubset(set(judges["mapped_places"]))
