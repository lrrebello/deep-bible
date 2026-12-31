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


def test_deborah_and_barak_map_preserves_topographic_uncertainty_and_sources():
    study = {
        "title": "Débora e Baraque", "passage_label": "Juízes 4–5",
        "geography_map": {"event": "Contexto regional do ciclo de Débora e Baraque",
            "map_type": "regional_context", "route_stages": [
                {"place": "Monte Tabor", "reference": "Juízes 4:6"},
                {"place": "Taanaque", "reference": "Juízes 5:19"},
                {"place": "Megido", "reference": "Juízes 5:19"},
                {"place": "Harosete-Hagoim", "reference": "Juízes 4:16"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == ["Monte Tabor", "Taanaque", "Megido"]
    assert geography["route_is_schematic"] is False
    assert all(p["sources"] for p in geography["points"])
    assert any(p["name"] == "Harosete-Hagoim" for p in geography["unresolved_places"])


def test_gideon_map_marks_harod_spring_as_disputed_and_does_not_pin_ophrah():
    study = {
        "title": "Gideão e os midianitas", "passage_label": "Juízes 6–8",
        "geography_map": {"event": "Contexto regional do ciclo de Gideão",
            "map_type": "regional_context", "route_stages": [
                {"place": "Jezreel", "reference": "Juízes 6:33"},
                {"place": "Fonte de Harode", "reference": "Juízes 7:1"},
                {"place": "Ofra", "reference": "Juízes 6:11"},
                {"place": "Monte More", "reference": "Juízes 7:1"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == ["Jezreel", "Fonte de Harode"]
    harod = next(p for p in geography["points"] if p["id"] == "harod-spring")
    assert harod["location_confidence"] == "disputed" and harod["sources"]
    assert geography["route_is_schematic"] is False
    assert {p["name"] for p in geography["unresolved_places"]} == {"Ofra", "Monte More"}


def test_david_map_uses_en_gedi_and_azekah_but_no_specific_cave_or_ziklag():
    study = {
        "title": "Davi em fuga", "passage_label": "1 Samuel 17–24",
        "geography_map": {"event": "Contexto geográfico de episódios da vida de Davi",
            "map_type": "regional_context", "route_stages": [
                {"place": "Belém", "reference": "1 Samuel 17:12"},
                {"place": "Azeqa", "reference": "1 Samuel 17:1"},
                {"place": "Socó da Sefelá", "reference": "1 Samuel 17:1"},
                {"place": "En-Gedi", "reference": "1 Samuel 24:1"},
                {"place": "Caverna de Adulão", "reference": "1 Samuel 22:1"},
                {"place": "Ziclague", "reference": "1 Samuel 27:6"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [p["name"] for p in geography["points"]]
    assert "En-Gedi" in names and "Azeqa" in names and "Socó da Sefelá" in names
    assert geography["route_is_schematic"] is False
    assert any(p["name"] == "Caverna de Adulão" for p in geography["unresolved_places"])
    assert any(p["name"] == "Ziclague" for p in geography["unresolved_places"])
    assert all(p["sources"] for p in geography["points"] if p["id"] in {"en-gedi", "azekah", "socoh-shefelah"})


def test_geography_coverage_includes_deborah_gideon_and_david_sites():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    judges = next(p for p in periods if p["id"] == "judges")
    monarchy = next(p for p in periods if p["id"] == "united-monarchy")
    assert {"mount-tabor", "taanach", "megiddo", "jezreel", "harod-spring"}.issubset(set(judges["mapped_places"]))
    assert {"en-gedi", "azekah"}.issubset(set(monarchy["mapped_places"]))


def test_jephthah_map_uses_gilead_region_without_inventing_mizpah():
    study = {
        "title": "Jefté e os amonitas", "passage_label": "Juízes 10–12",
        "geography_map": {"event": "Contexto regional do ciclo de Jefté",
            "map_type": "regional_context", "route_stages": [
                {"place": "Gileade", "reference": "Juízes 10:8"},
                {"place": "Mispa de Gileade", "reference": "Juízes 11:11, 29, 34"},
                {"place": "Amom", "reference": "Juízes 11:12–33"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == ["Gileade (região)"]
    assert geography["points"][0]["location_confidence"] == "symbolic"
    assert any(p["name"] == "Mispa de Gileade" for p in geography["unresolved_places"])
    assert geography["route_is_schematic"] is False


def test_jabesh_gilead_is_marked_as_disputed_and_not_confused_with_mizpah():
    study = {
        "title": "Saul resgata Jabes-Gileade", "passage_label": "1 Samuel 11",
        "geography_map": {"event": "Contexto regional do resgate de Jabes-Gileade",
            "map_type": "regional_context", "route_stages": [
                {"place": "Jabes-Gileade", "reference": "1 Samuel 11:1–11"},
                {"place": "Mispa de Benjamim", "reference": "1 Samuel 10:17"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    jabesh = next(p for p in geography["points"] if p["id"] == "jabesh-gilead")
    assert jabesh["location_confidence"] == "disputed"
    assert jabesh["sources"]
    assert any(p["id"] == "mizpah-benjamin" for p in geography["points"])
    assert geography["route_is_schematic"] is False


def test_david_keilah_and_solomon_gezer_have_sources_and_historical_caveats():
    study = {
        "title": "Davi em Queila e o reino de Salomão", "passage_label": "1 Samuel 23; 1 Reis 9",
        "geography_map": {"event": "Centros relacionados a Davi e Salomão",
            "map_type": "regional_context", "route_stages": [
                {"place": "Queila", "reference": "1 Samuel 23:1–13"},
                {"place": "Gezer", "reference": "1 Reis 9:15–17"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == ["Queila", "Gezer"]
    assert all(p["sources"] for p in geography["points"])
    gezer = next(p for p in geography["points"] if p["id"] == "gezer")
    assert "cronologia" in gezer["note"].lower()
    assert geography["route_is_schematic"] is False


def test_coverage_includes_jephthah_david_and_solomon_geography():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    judges = next(p for p in periods if p["id"] == "judges")
    monarchy = next(p for p in periods if p["id"] == "united-monarchy")
    divided = next(p for p in periods if p["id"] == "divided-kingdom")
    assert {"gilead-region", "jabesh-gilead"}.issubset(set(judges["mapped_places"]))
    assert {"keilah", "gezer", "jabesh-gilead"}.issubset(set(monarchy["mapped_places"]))
    assert "gezer" in divided["mapped_places"]


def test_divided_kingdom_and_exile_places_have_sources_and_distinct_context():
    study = {
        "title": "Samaria, Dã e o exílio babilônico", "passage_label": "1 Reis 12; 2 Reis 17; 25",
        "geography_map": {"event": "Centros do reino do Norte e contexto do exílio",
            "map_type": "regional_context", "route_stages": [
                {"place": "Samaria", "reference": "1 Reis 16:24"},
                {"place": "Tel Dan", "reference": "1 Reis 12:29"},
                {"place": "Babilônia", "reference": "2 Reis 25:8–12"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == [
        "Samaria (capital do reino do Norte)", "Dã (antiga Laís)", "Babilônia"
    ]
    assert all(p["sources"] for p in geography["points"])
    assert geography["route_is_schematic"] is False


def test_exile_coverage_marks_babylon_and_assyrian_context_as_partial():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    divided = next(p for p in periods if p["id"] == "divided-kingdom")
    exile = next(p for p in periods if p["id"] == "exile")
    assert {"samaria", "dan"}.issubset(set(divided["mapped_places"]))
    assert {"babylon", "nineveh", "jerusalem", "samaria"}.issubset(set(exile["mapped_places"]))
    assert exile["status"] == "partial"


def test_elijah_map_uses_regional_carmel_and_secure_zarephath_without_exact_altar():
    study = {
        "title": "Elias e a viúva de Sarepta", "passage_label": "1 Reis 17–18",
        "geography_map": {"event": "Contexto regional do ministério de Elias",
            "map_type": "regional_context", "route_stages": [
                {"place": "Monte Carmelo", "reference": "1 Reis 18:19–46"},
                {"place": "Sarepta", "reference": "1 Reis 17:8–24"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [p["name"] for p in geography["points"]] == ["Monte Carmelo (região)", "Sarepta / Zarefate"]
    carmel = geography["points"][0]
    assert carmel["location_confidence"] == "approximate"
    assert "local exato" in carmel["note"].lower()
    assert geography["points"][1]["location_confidence"] == "high"
    assert all(p["sources"] for p in geography["points"])
    assert geography["route_is_schematic"] is False


def test_tirzah_is_mapped_as_predominant_but_not_absolute_identification():
    study = {
        "title": "Os primeiros reis do Norte", "passage_label": "1 Reis 14–16",
        "geography_map": {"event": "Capitais iniciais do reino do Norte",
            "map_type": "regional_context", "route_stages": [
                {"place": "Tirza", "reference": "1 Reis 14:17"},
                {"place": "Samaria", "reference": "1 Reis 16:24"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    tirzah = next(p for p in geography["points"] if p["id"] == "tirzah")
    assert tirzah["location_confidence"] == "approximate"
    assert tirzah["sources"]
    assert any(p["id"] == "samaria" for p in geography["points"])


def test_divided_kingdom_coverage_includes_elijah_and_early_capital_sites():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    divided = next(p for p in periods if p["id"] == "divided-kingdom")
    assert {"samaria", "dan", "tirzah", "mount-carmel", "zarephath"}.issubset(set(divided["mapped_places"]))


def test_persian_period_map_includes_susa_ecbatana_and_samaritan_tradition():
    study = {
        "title": "Exílio, Susã e retorno", "passage_label": "Esdras 1–6; Neemias 1; Ester 1; Daniel 8",
        "geography_map": {"event": "Centros do exílio e do período persa", "map_type": "regional_context",
            "route_stages": [
                {"place": "Babilônia", "reference": "Esdras 1:1"},
                {"place": "Susã", "reference": "Neemias 1:1; Ester 1:2"},
                {"place": "Acmeta", "reference": "Esdras 6:2"},
                {"place": "Jerusalém", "reference": "Esdras 1:3"},
                {"place": "Monte Gerizim", "reference": "Contexto samaritano posterior"},
                {"place": "Túmulo de Daniel", "reference": "Tradição local posterior"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [p["name"] for p in geography["points"]]
    assert names == ["Babilônia", "Susã / Shushan", "Acmeta / Ecbatana", "Jerusalém", "Monte Gerizim", "Túmulo de Daniel em Susã (tradição local)"]
    assert geography["route_is_schematic"] is False
    tomb = geography["points"][-1]
    assert tomb["location_confidence"] == "disputed"
    assert "tradição local" in tomb["note"].lower()
    assert all(point["sources"] for point in geography["points"][-2:])


def test_persian_return_coverage_is_partial_and_does_not_claim_a_route():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    exile = next(p for p in periods if p["id"] == "exile")
    returned = next(p for p in periods if p["id"] == "return")
    second_temple = next(p for p in periods if p["id"] == "second-temple")
    assert {"susa", "daniel-tomb-susa-tradition"}.issubset(set(exile["mapped_places"]))
    assert {"babylon", "susa", "ecbatana", "jerusalem", "mount-gerizim"}.issubset(set(returned["mapped_places"]))
    assert "persian-return-context" in returned["available_maps"]
    assert returned["status"] == "partial"
    assert second_temple["status"] == "partial"


def test_hellenistic_context_resolves_alexandria_antioch_seleucia_and_ptolemais_without_route():
    study = {
        "title": "Cidades do mundo helenístico", "passage_label": "Atos 13; 18; 21; 27",
        "geography_map": {"event": "Centros helenísticos e do Mediterrâneo oriental", "map_type": "regional_context",
            "route_stages": [
                {"place": "Alexandria do Egito", "reference": "Atos 18:24; 27:6"},
                {"place": "Antioquia da Síria", "reference": "Atos 11:26; 13:1"},
                {"place": "Selêucia Pieria", "reference": "Atos 13:4"},
                {"place": "Ptolemaida", "reference": "Atos 21:7"},
                {"place": "Jerusalém", "reference": "Atos 21:15"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [p["name"] for p in geography["points"]]
    assert names == ["Alexandria do Egito", "Antioquia da Síria", "Selêucia", "Ptolemaida (Acre / Akko)", "Jerusalém"]
    assert geography["route_is_schematic"] is False
    assert all(point["sources"] for point in geography["points"][:4])
    ptolemais = geography["points"][3]
    assert "Tell" in ptolemais["note"] or "tell" in ptolemais["note"]


def test_hellenistic_and_early_church_coverage_has_contextual_map_not_a_journey():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    second_temple = next(p for p in periods if p["id"] == "second-temple")
    early_church = next(p for p in periods if p["id"] == "early-church")
    expected = {"alexandria-egypt", "antioch-syria", "seleucia", "ptolemais-acre"}
    assert expected.issubset(set(second_temple["mapped_places"]))
    assert expected.issubset(set(early_church["mapped_places"]))
    assert "hellenistic-centers-context" in second_temple["available_maps"]
    assert "hellenistic-centers-context" in early_church["available_maps"]


def test_herodian_and_dead_sea_context_preserves_historical_uncertainties():
    study = {
        "title": "Judeia herodiana e região do Mar Morto",
        "passage_label": "Mateus 14; Marcos 6; Atos 10; Atos 23–26",
        "geography_map": {"event": "Contexto herodiano e romano", "map_type": "regional_context",
            "route_stages": [
                {"place": "Cesareia Marítima", "reference": "Atos 10"},
                {"place": "Qumran", "reference": "Contexto dos Manuscritos do Mar Morto"},
                {"place": "Massada", "reference": "Contexto da revolta judaica"},
                {"place": "Herodium", "reference": "Contexto do reinado de Herodes"},
                {"place": "Machaerus", "reference": "Josefo; Mateus 14; Marcos 6"},
                {"place": "Jerusalém", "reference": "Evangelhos e Atos"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [p["name"] for p in geography["points"]]
    assert names == ["Cesareia Marítima", "Qumran (Khirbet Qumran)", "Massada", "Heródio / Herodium", "Maquero / Machaerus", "Jerusalém"]
    assert geography["route_is_schematic"] is False
    assert all(point["sources"] for point in geography["points"][:5])
    qumran = geography["points"][1]
    assert "debat" in qumran["note"].lower()
    machaerus = geography["points"][4]
    assert "Josefo" in machaerus["note"]


def test_second_temple_and_early_church_coverage_includes_herodian_sites():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    second_temple = next(p for p in periods if p["id"] == "second-temple")
    jesus = next(p for p in periods if p["id"] == "jesus-ministry")
    church = next(p for p in periods if p["id"] == "early-church")
    expected = {"caesarea-maritima", "qumran", "masada", "herodium", "machaerus"}
    assert expected.issubset(set(second_temple["mapped_places"]))
    assert {"herodium", "machaerus"}.issubset(set(jesus["mapped_places"]))
    assert "caesarea-maritima" in church["mapped_places"]
    assert "herodian-judea-context" in second_temple["available_maps"]
    assert "herodian-judea-context" in jesus["available_maps"]


def test_joshua_one_inherits_moab_jordan_and_jericho_context_without_shittim_pin():
    study = {
        "title": "A comissão de Josué", "passage_label": "Josué 1:1–18",
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert names == ["Planícies de Moabe", "Monte Nebo", "Rio Jordão (trecho diante de Jericó)", "Jericó"]
    assert geography["route_is_schematic"] is False
    plan = geography["map_plan"]
    assert plan["event"]
    assert plan["map_type"] == "regional_context"
    assert "Deuteronômio 34:1" in plan["route_stages"][0]["reference"]
    assert "local exato da travessia" in plan["route_stages"][2]["note"]


def test_joshua_two_and_three_adds_shittim_as_disputed_regional_identification():
    study = {
        "title": "Os espias e a travessia do Jordão", "passage_label": "Josué 1–3",
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    names = [point["name"] for point in geography["points"]]
    assert names == [
        "Planícies de Moabe", "Monte Nebo", "Sitim / Abel-Sitim (região)",
        "Rio Jordão (trecho diante de Jericó)", "Jericó",
    ]
    shittim = geography["points"][2]
    assert shittim["location_confidence"] == "disputed"
    assert "Tell el-Hammam" in shittim["note"] and "Tell el-Kefrein" in shittim["note"]
    assert geography["route_is_schematic"] is False


def test_conquest_coverage_tracks_contextual_joshua_entry_map():
    from app.services.geography.coverage import get_geography_coverage
    conquest = next(
        period for period in get_geography_coverage()
        if period["id"] == "conquest"
    )
    assert {
        "plains-of-moab", "shittim-region", "jordan-jericho", "jericho"
    }.issubset(set(conquest["mapped_places"]))
    assert "joshua-entry-context" in conquest["available_maps"]


def test_paul_macedonia_achaia_context_maps_cities_without_inventing_a_route():
    study = {
        "title": "Paulo na Macedônia e na Acaia",
        "passage_label": "Atos 16–18",
        "geography_map": {
            "event": "Cidades da missão de Paulo no Egeu, Macedônia e Acaia",
            "map_type": "regional_context",
            "route_stages": [
                {"place": "Trôade", "reference": "Atos 16:8–11", "visit_order": 1},
                {"place": "Samotrácia", "reference": "Atos 16:11", "visit_order": 2},
                {"place": "Neápolis", "reference": "Atos 16:11", "visit_order": 3},
                {"place": "Filipos", "reference": "Atos 16:12–40", "visit_order": 4},
                {"place": "Anfípolis", "reference": "Atos 17:1", "visit_order": 5},
                {"place": "Apollônia", "reference": "Atos 17:1", "visit_order": 6},
                {"place": "Tessalônica", "reference": "Atos 17:1–9", "visit_order": 7},
                {"place": "Bereia", "reference": "Atos 17:10–15", "visit_order": 8},
                {"place": "Atenas", "reference": "Atos 17:16–34", "visit_order": 9},
                {"place": "Corinto", "reference": "Atos 18:1–18", "visit_order": 10},
                {"place": "Cencreia", "reference": "Atos 18:18", "visit_order": 11},
                {"place": "Éfeso", "reference": "Atos 18:19–21", "visit_order": 12},
            ],
        },
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    ids = {point["id"] for point in geography["points"]}
    assert {
        "alexandria-troas", "samothrace", "neapolis-macedonia", "philippi", "amphipolis",
        "apollonia-macedonia", "thessalonica", "berea", "athens",
        "corinth", "cenchreae", "ephesus",
    }.issubset(ids)
    assert geography["route_is_schematic"] is False
    assert [point["visit_order"] for point in geography["points"]] == list(range(1, 13))
    assert all(point["sources"] for point in geography["points"])


def test_paul_macedonia_achaia_coverage_has_verified_contextual_places():
    from app.services.geography.coverage import get_geography_coverage
    early_church = next(
        period for period in get_geography_coverage()
        if period["id"] == "early-church"
    )
    expected = {
        "alexandria-troas", "neapolis-macedonia", "philippi", "amphipolis",
        "apollonia-macedonia", "thessalonica", "berea", "athens",
        "corinth", "cenchreae", "ephesus", "miletus", "assos",
    }
    assert expected.issubset(set(early_church["mapped_places"]))
    assert "paul-macedonia-achaia-context" in early_church["available_maps"]
    assert early_church["status"] == "partial"


def test_regional_context_can_show_explicit_visit_order_without_route_line():
    study = {
        "title": "Deslocamento de Paulo", "passage_label": "Atos 16",
        "geography_map": {
            "event": "Sequência de visitas", "map_type": "regional_context",
            "route_stages": [
                {"place": "Trôade", "reference": "Atos 16:8–11", "visit_order": 1},
                {"place": "Neápolis", "reference": "Atos 16:11", "visit_order": 2},
                {"place": "Filipos", "reference": "Atos 16:12", "visit_order": 3},
            ],
        },
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert [point["visit_order"] for point in geography["points"]] == [1, 2, 3]
    assert geography["route_is_schematic"] is False


def test_regional_context_points_are_not_numbered_when_no_visit_sequence_is_known():
    study = {
        "title": "Centros do período persa", "passage_label": "Esdras 1–6",
        "geography_map": {
            "event": "Centros do período persa", "map_type": "regional_context",
            "route_stages": [
                {"place": "Babilônia", "reference": "Esdras 1:1"},
                {"place": "Susã", "reference": "Ester 1:2"},
                {"place": "Acmeta", "reference": "Esdras 6:2"},
            ],
        },
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    assert all(point["visit_order"] is None for point in geography["points"])


def test_paul_third_journey_has_narrative_order_without_claiming_route():
    from app.services.geography.catalog import get_route
    route = get_route("paul-third-journey")
    assert route is not None
    assert route.route_is_schematic is False
    assert [point.visit_order for point in route.points] == list(range(1, 18))
    assert next(point for point in route.points if point.id == "chios").note.lower().find("não afirma") >= 0
    assert all(point.sources for point in route.points)


def test_paul_voyage_to_rome_preserves_passages_and_uncertain_locations():
    from app.services.geography.catalog import get_route
    route = get_route("paul-voyage-to-rome")
    assert route is not None
    assert route.route_is_schematic is False
    assert [point.visit_order for point in route.points] == list(range(1, 15))
    assert next(point for point in route.points if point.id == "malta").location_confidence == "symbolic"
    assert next(point for point in route.points if point.id == "cauda").location_confidence == "approximate"
    assert next(point for point in route.points if point.id == "appii-forum").location_confidence == "approximate"


def test_seven_churches_map_numbers_textual_order_not_a_route():
    from app.services.geography.catalog import get_route
    route = get_route("seven-churches-revelation")
    assert route is not None
    assert route.route_is_schematic is False
    ordered = [point for point in route.points if point.visit_order]
    assert [point.name for point in ordered] == [
        "Éfeso", "Esmirna", "Pérgamo", "Tiatira", "Sardes",
        "Filadélfia (Ásia)", "Laodiceia do Lico"
    ]
    assert next(point for point in route.points if point.id == "patmos").visit_order is None


def test_apostolic_geography_coverage_includes_pauls_final_journeys_and_revelation():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    early = next(period for period in periods if period["id"] == "early-church")
    later = next(period for period in periods if period["id"] == "later-apostolic")
    assert {"paul-third-journey", "paul-voyage-to-rome"}.issubset(set(early["available_maps"]))
    assert {"sidon", "myra", "malta", "puteoli", "rome"}.issubset(set(early["mapped_places"]))
    assert "seven-churches-revelation" in later["available_maps"]
    assert {"smyrna", "pergamon", "thyatira", "sardis", "philadelphia-asia", "laodicea", "patmos"}.issubset(set(later["mapped_places"]))


def test_chronological_context_maps_exist_without_invented_routes():
    from app.services.geography.catalog import get_route
    expected = ["patriarchs-family-context", "exodus-context", "judges-context", "exile-context", "jesus-early-life-context", "jesus-ministry-context"]
    for route_id in expected:
        route = get_route(route_id)
        assert route is not None
        assert route.route_is_schematic is False
        assert len(route.points) >= 3
        assert all(point.visit_order is None for point in route.points)


def test_chronological_coverage_has_context_maps_for_all_mappable_periods():
    from app.services.geography.coverage import get_geography_coverage
    periods = {period["id"]: period for period in get_geography_coverage()}
    expected = {
        "patriarchs": "patriarchs-family-context", "exodus": "exodus-context",
        "judges": "judges-context", "exile": "exile-context",
        "jesus-early-life": "jesus-early-life-context", "jesus-ministry": "jesus-ministry-context",
    }
    for period_id, map_id in expected.items():
        assert map_id in periods[period_id]["available_maps"]



def test_geography_source_audit_is_explicit_and_deduplicates_shared_places():
    from app.services.geography.coverage import get_geography_source_audit
    audit = get_geography_source_audit()
    assert audit["total_unique_places"] == (
        audit["places_with_sources"] + audit["places_without_sources"]
    )
    from app.services.geography.catalog import list_known_points
    expected_ids = {point.id for point in list_known_points()}
    assert audit["total_unique_places"] == len(expected_ids)
    assert "jerusalem" not in {item["id"] for item in audit["unreferenced_places"]}
    assert audit["places_without_sources"] > 0
    assert 0 < audit["source_coverage_percent"] < 100
    assert all(item["id"] and item["name"] for item in audit["unreferenced_places"])


def test_period_coverage_distinguishes_catalog_presence_from_source_validation():
    from app.services.geography.coverage import get_geography_coverage
    periods = get_geography_coverage()
    assert len(periods) == 14
    for period in periods:
        assert period["mapped_places_count"] == (
            len(period["mapped_places_with_sources"])
            + len(period["mapped_places_without_sources"])
        )
        assert "não representa validação histórica" in period["coverage_basis"]
        assert 0 <= period["source_coverage_percent"] <= 100



def test_geography_identification_basis_separates_tradition_from_proof():
    from app.services.geography.catalog import list_known_points
    points = {point.id: point for point in list_known_points()}
    assert points["mount-nebo"].identification_basis == "religious_tradition"
    assert points["daniel-tomb-susa-tradition"].identification_basis == "local_tradition"
    assert points["daniel-tomb-susa-tradition"].location_confidence == "disputed"
    assert all(source.evidence_role == "documents_tradition"
               for source in points["daniel-tomb-susa-tradition"].sources)
    assert points["machaerus"].identification_basis == "ancient_historical_source"
    assert points["qumran"].identification_basis == "archaeological_identification"


def test_map_visualization_exposes_identification_basis_and_source_roles():
    study = {
        "title": "Daniel em Susã",
        "passage_label": "Daniel 8:2",
        "geography_map": {"event": "Contexto de Susã", "map_type": "regional_context",
                          "route_stages": [{"place": "Túmulo de Daniel em Susã (tradição local)",
                                            "reference": "Tradição local"}]},
        "geography": [], "structure": [], "theological_topics": [], "characters": [],
    }
    geography = build_visualizations(study)["geography"]
    point = next(point for point in geography["points"]
                 if point["id"] == "daniel-tomb-susa-tradition")
    assert point["identification_basis"] == "local_tradition"
    assert all(source["evidence_role"] == "documents_tradition" for source in point["sources"])



def test_catalog_classifies_every_unique_map_location_and_keeps_basis_distinct_from_confidence():
    from app.services.geography.catalog import list_known_points
    from app.services.geography.coverage import get_geography_source_audit
    points = {point.id: point for point in list_known_points()}
    audit = get_geography_source_audit()
    # O catálogo cresceu com os lotes de história da igreja; a contagem
    # antiga (125) ficou para trás e este teste só rodava com banco, então
    # ninguém viu. Trava o estado atual: total coerente com a auditoria e
    # dívida de classificação explícita, sem crescer em silêncio.
    assert len(points) == 294
    assert audit["total_unique_places"] == len(points)
    assert audit["identification_basis_counts"].get("not_assessed", 0) == 142
    assert sum(audit["identification_basis_counts"].values()) == len(points)
    assert points["beer-lahai-roi-area"].identification_basis == "regional_marker"
    assert points["beer-lahai-roi-area"].uncertainty_radius_m == 35000
    assert points["egypt-delta"].identification_basis == "regional_marker"
    assert points["egypt-delta"].location_confidence == "symbolic"
    assert points["kadesh-barnea"].identification_basis == "scholarly_hypothesis"
    assert points["kadesh-barnea"].location_confidence == "disputed"
    assert points["canah-galilee"].identification_basis == "local_tradition"
    assert points["mount-nebo"].identification_basis == "religious_tradition"


def test_curated_geography_sources_explain_what_they_support():
    from app.services.geography.catalog import list_known_points
    points = {point.id: point for point in list_known_points()}
    for place_id in ("jericho", "kadesh-barnea", "mahanaim", "penuel"):
        assert points[place_id].sources
        assert all(source.source_type != "not_classified" for source in points[place_id].sources)
        assert all(source.evidence_role != "not_assessed" for source in points[place_id].sources)
    assert any(source.evidence_role == "alternative_hypothesis"
               for source in points["kadesh-barnea"].sources)
    assert any(source.evidence_role == "alternative_hypothesis"
               for source in points["penuel"].sources)



def test_religious_and_local_traditions_have_explicit_documentary_sources():
    from app.services.geography.catalog import list_known_points
    points = {point.id: point for point in list_known_points()}
    assert any(source.evidence_role == "documents_tradition"
               for source in points["mount-nebo"].sources)
    assert any(source.evidence_role == "documents_tradition"
               for source in points["canah-galilee"].sources)
    assert any(source.evidence_role == "supports_location"
               for source in points["bethany"].sources)
    assert all(source.source_type != "not_classified"
               for place_id in ("mount-nebo", "canah-galilee", "bethany")
               for source in points[place_id].sources)


def test_existing_map_sources_receive_provisional_source_type_and_evidence_role():
    from app.services.geography.catalog import list_known_points
    points = {point.id: point for point in list_known_points()}
    assert points["antioch-syria"].sources[0].source_type == "academic_research"
    assert points["antioch-syria"].sources[1].source_type == "academic_research"
    assert points["seleucia"].sources[-1].source_type == "modern_reference"
    assert all(source.source_type != "not_classified"
               and source.evidence_role != "not_assessed"
               for source in points["antioch-syria"].sources + points["seleucia"].sources)



def test_geography_source_audit_requires_all_current_sources_to_be_classified():
    from app.services.geography.coverage import get_geography_source_audit
    audit = get_geography_source_audit()
    assert audit["total_source_entries"] > 0
    assert audit["classified_source_entries"] == audit["total_source_entries"]
    assert audit["source_classification_percent"] == 100
    assert audit["unclassified_source_entries"] == 0
    assert "requer revisão editorial" in audit["source_classification_method"]
