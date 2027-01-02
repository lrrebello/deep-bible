"""Importação de estudo por JSON: validação humana, sem banco e sem IA."""
import base64
import json
from pathlib import Path

import pytest

from app.services.studies import import_json as import_module
from app.services.studies.import_json import (
    StudyImportError, build_imported_map_plan, extract_import_package,
    normalize_import_audience, parse_study_json, resolve_import_passage_label,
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


# PNG mínimo válido (1x1) para o pacote de imagens.
TINY_PNG = base64.b64encode(base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8Xw8AAwMCAO+ip1sAAAAASUVORK5CYII="
)).decode()


def package_content():
    content = valid_content()
    content["visual_scenes"] = [{
        "title": "A prisão no jardim", "description": "…",
        "reference": "João 18,1-11", "kind": "narrative", "image_brief": "…",
    }]
    content["map_proposal"] = {
        "title": "Jerusalém e o caminho da prisão",
        "event_description": "Cenários de João 18–21",
        "map_type": "regional_context",
        "uncertainty_note": "O ponto exato do Gólgota é debatido e fica sem coordenada.",
        "references": ["João 18,1"],
        "places": [
            {
                "name": "Jerusalém", "modern_equivalent": "Jerusalém",
                "modern_region": "Israel", "reference": "João 18,1",
                "note": "Cidade do julgamento.", "confidence": "high",
                "identification_basis": "academic_consensus",
                "geographic_role": "narrative_setting", "visit_order": 1,
                "latitude": 31.778, "longitude": 35.235,
                "confidence_note": "Identificação da cidade é consensual.",
            },
            {
                "name": "Gólgota", "modern_equivalent": "", "modern_region": "Jerusalém",
                "reference": "João 19,17", "note": "Local exato debatido.",
                "confidence": "disputed",
                "identification_basis": "religious_tradition",
                "geographic_role": "narrative_setting", "visit_order": 2,
            },
        ],
    }
    content["image_proposals"] = [{
        "scene_index": 0, "caption": "A prisão no jardim",
        "alt_text": "Jardim à noite", "brief": "Aquarela, sem texto na imagem",
        "mime_type": "image/png", "data_base64": TINY_PNG,
    }, {
        "scene_index": -1, "caption": "Cena central do infográfico",
        "data_base64": f"data:image/png;base64,{TINY_PNG}",
    }]
    return content


def test_import_package_map_and_images():
    content = parse_study_json(json.dumps(package_content(), ensure_ascii=False))
    map_proposal, images = extract_import_package(content)
    # O base64 não fica no conteúdo que será salvo na revisão.
    assert "map_proposal" not in content and "image_proposals" not in content
    assert [img["scene_index"] for img in images] == [0, -1]
    assert all(img["mime_type"] == "image/png" and img["sha256"] for img in images)
    plan = build_imported_map_plan(map_proposal)
    assert plan["imported_proposal"] is True
    assert plan["coordinate_status"] == "partially_resolved_from_editorial_catalog"
    # Só o lugar consensual vira ponto; o debatido fica listado sem coordenada.
    assert [loc["name"] for loc in plan["verified_locations"]] == ["Jerusalém"]
    # A note visível ao leitor não carrega frase de bastidor editorial;
    # a proveniência fica só em coordinate_origin/coordinate_status.
    location = plan["verified_locations"][0]
    assert location["note"] == "Cidade do julgamento. Identificação da cidade é consensual."
    assert "aguardando aprovação" not in location["note"]
    assert location["coordinate_origin"] == "imported_proposal"
    assert [place["name"] for place in plan["context_places"]] == ["Jerusalém", "Gólgota"]


def test_import_without_package_still_works():
    content = parse_study_json(json.dumps(valid_content(), ensure_ascii=False))
    assert extract_import_package(content) == (None, [])


def test_import_map_without_coordinates_is_accepted():
    content = package_content()
    place = content["map_proposal"]["places"][0]
    del place["latitude"], place["longitude"], place["confidence_note"]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    plan = build_imported_map_plan(imported["map_proposal"])
    # Sem coordenada no JSON, lugar conhecido resolve no catálogo curado.
    assert [loc["name"] for loc in plan["verified_locations"]] == ["Jerusalém"]
    assert plan["verified_locations"][0]["coordinate_origin"] == "editorial_catalog"
    assert len(plan["context_places"]) == 2


def test_import_beer_lahai_roi_resolves_as_possible_area():
    plan = build_imported_map_plan({
        "title": "Agar no caminho de Sur",
        "map_type": "regional",
        "places": [{
            "name": "Beer-Laai-Roi",
            "reference": "Gn 16,14",
            "confidence": "disputed",
            "identification_basis": "scholarly_hypothesis",
            "geographic_role": "narrative_setting",
            "note": "Poço entre Cades e Berede; local exato discutido.",
        }],
        "references": ["Gn 16,7", "Gn 16,14"],
        "uncertainty_note": "Área possível, sem ponto exato.",
    })
    assert plan["unresolved_places"] == []
    location = plan["verified_locations"][0]
    assert location["catalog_place_id"] == "beer-lahai-roi-area"
    assert location["confidence"] == "disputed"
    assert location["uncertainty_radius_m"] == 35000
    assert location["coordinate_origin"] == "editorial_catalog"


def test_import_map_coordinate_without_consensus_is_rejected():
    content = package_content()
    content["map_proposal"]["places"][1].update(
        {"latitude": 31.78, "longitude": 35.23,
         "confidence_note": "Tradição local."})
    with pytest.raises(StudyImportError) as exc:
        parse_study_json(json.dumps(content, ensure_ascii=False))
    assert "coordenada só é aceita com identificação consensual" in str(exc.value)


def test_import_map_coordinate_without_confidence_note_is_rejected():
    content = package_content()
    del content["map_proposal"]["places"][0]["confidence_note"]
    with pytest.raises(StudyImportError, match="confidence_note"):
        parse_study_json(json.dumps(content, ensure_ascii=False))


def test_import_rejects_invalid_image_and_url():
    content = package_content()
    content["image_proposals"] = [{
        "scene_index": 0, "caption": "Foto",
        "data_base64": base64.b64encode(b"isto nao e uma imagem").decode(),
    }]
    with pytest.raises(StudyImportError, match="não é um PNG, JPEG ou WebP válido"):
        parse_study_json(json.dumps(content, ensure_ascii=False))

    content = package_content()
    content["image_proposals"] = [{
        "scene_index": 0, "caption": "Foto", "url": "https://exemplo.invalid/foto.png",
        "data_base64": TINY_PNG,
    }]
    with pytest.raises(StudyImportError, match="imagem por URL não é aceita"):
        parse_study_json(json.dumps(content, ensure_ascii=False))


def test_import_rejects_image_mime_mismatch_and_unknown_scene():
    content = package_content()
    content["image_proposals"][0]["mime_type"] = "image/jpeg"
    with pytest.raises(StudyImportError, match="não confere com o arquivo"):
        parse_study_json(json.dumps(content, ensure_ascii=False))

    content = package_content()
    content["image_proposals"][0]["scene_index"] = 7
    with pytest.raises(StudyImportError, match="scene_index 7 não existe"):
        parse_study_json(json.dumps(content, ensure_ascii=False))


def test_import_rejects_oversize_image(monkeypatch):
    monkeypatch.setattr(import_module, "MAX_IMPORTED_IMAGE_BYTES", 10)
    with pytest.raises(StudyImportError, match="imagem grande demais"):
        parse_study_json(json.dumps(package_content(), ensure_ascii=False))


def test_import_lucas2_places_resolve_from_catalog_and_unknown_warns():
    content = package_content()
    content["map_proposal"]["places"] = [
        {"name": "Nazaré", "modern_equivalent": "Nazaré", "modern_region": "Galileia",
         "reference": "Lc 2,4", "note": "Origem.", "confidence": "high",
         "identification_basis": "academic_consensus", "geographic_role": "origin", "visit_order": 1},
        {"name": "Belém", "modern_equivalent": "Belém", "modern_region": "Judeia",
         "reference": "Lc 2,4-7", "note": "Destino.", "confidence": "high",
         "identification_basis": "academic_consensus", "geographic_role": "destination", "visit_order": 2},
        {"name": "Campo dos pastores", "modern_equivalent": "", "modern_region": "Arredores de Belém",
         "reference": "Lc 2,8-20", "note": "Local exato não identificado.", "confidence": "approximate",
         "identification_basis": "biblical_text", "geographic_role": "narrative_setting", "visit_order": 3},
    ]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    plan = build_imported_map_plan(imported["map_proposal"])
    assert [loc["name"] for loc in plan["verified_locations"]] == ["Nazaré", "Belém"]
    assert all(loc["coordinate_origin"] == "editorial_catalog" for loc in plan["verified_locations"])
    assert [loc["visit_order"] for loc in plan["verified_locations"]] == [1, 2]
    assert [place["name"] for place in plan["unresolved_places"]] == ["Campo dos pastores"]
    assert plan["unresolved_places"][0]["action"] == "generate_map_proposal"
    assert plan["coordinate_status"] == "partially_resolved_from_editorial_catalog"


def test_import_map_place_name_alias_is_normalized_to_name():
    # Caso real Gênesis 10/11 (2026-12-26): o prompt dizia "mesmos campos
    # de geography" e o gerador trouxe place_name nos lugares do mapa.
    content = package_content()
    for place in content["map_proposal"]["places"]:
        place["place_name"] = place.pop("name")
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    places = imported["map_proposal"]["places"]
    assert [place["name"] for place in places] == ["Jerusalém", "Gólgota"]
    assert all("place_name" not in place for place in places)
    plan = build_imported_map_plan(imported["map_proposal"])
    assert [place["name"] for place in plan["context_places"]] == ["Jerusalém", "Gólgota"]


def test_import_map_canonical_name_wins_over_alias():
    content = package_content()
    content["map_proposal"]["places"][0]["place_name"] = "Outro nome"
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    place = imported["map_proposal"]["places"][0]
    assert place["name"] == "Jerusalém"
    assert "place_name" not in place


def test_import_geography_name_alias_is_normalized_to_place_name():
    content = package_content()
    content["map_proposal"] = None
    content["geography"] = [
        {"name": "Nazaré", "modern_equivalent": "Nazaré", "modern_region": "Galileia",
         "reference": "Lc 2,4", "note": "Origem.", "confidence": "high",
         "identification_basis": "academic_consensus", "geographic_role": "origin"},
    ]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    assert imported["geography"][0]["place_name"] == "Nazaré"
    map_proposal, _images = extract_import_package(imported)
    assert map_proposal["places"][0]["name"] == "Nazaré"


def test_import_null_map_proposal_synthesizes_from_geography():
    content = package_content()
    content["map_proposal"] = None
    content["geography"] = [
        {"place_name": "Nazaré", "modern_equivalent": "Nazaré", "modern_region": "Galileia",
         "reference": "Lc 2,4", "note": "Origem.", "confidence": "high",
         "identification_basis": "academic_consensus", "geographic_role": "origin"},
        {"place_name": "Belém", "modern_equivalent": "Belém", "modern_region": "Judeia",
         "reference": "Lc 2,4-7", "note": "Destino.", "confidence": "high",
         "identification_basis": "academic_consensus", "geographic_role": "destination"},
        {"place_name": "Galileia", "modern_equivalent": "", "modern_region": "Norte",
         "reference": "Lc 2,4", "note": "Região.", "confidence": "high",
         "identification_basis": "biblical_text", "geographic_role": "political_region"},
    ]
    imported = parse_study_json(json.dumps(content, ensure_ascii=False))
    map_proposal, _images = extract_import_package(imported)
    assert map_proposal["synthesized_from_geography"] is True
    plan = build_imported_map_plan(map_proposal)
    assert [loc["name"] for loc in plan["verified_locations"]] == ["Nazaré", "Belém"]


def test_import_package_deduplicates_same_image_same_scene():
    content = package_content()
    # Repete a cena 0 com o mesmo arquivo; central (-1) com o mesmo
    # arquivo continua, porque é outro uso.
    content["image_proposals"].append(dict(content["image_proposals"][0]))
    # A validação já recusa cena repetida no JSON; a extração também
    # deduplica por defesa, para pacote montado fora da validação.
    _, images = extract_import_package(content)
    assert [img["scene_index"] for img in images] == [0, -1]


def test_import_genesis18_mamre_sodom_resolve_as_possible_areas():
    # Correção de Lucas (2027-01-02): tradição/localização possível entra
    # como área tracejada aprovável, sem pino, rota, ordem ou destino.
    plan = build_imported_map_plan({
        "title": "Abraão intercede por Sodoma",
        "map_type": "regional",
        "places": [
            {"name": "Manre", "reference": "Gn 18,1", "confidence": "disputed",
             "identification_basis": "local_tradition",
             "geographic_role": "narrative_setting", "visit_order": 1,
             "note": "Carvalhos de Manre, junto a Hebrom."},
            {"name": "Sodoma", "reference": "Gn 18,20-33", "confidence": "disputed",
             "identification_basis": "scholarly_hypothesis",
             "geographic_role": "destination", "visit_order": 2,
             "note": "Cidade pela qual Abraão intercede; não é visitada no capítulo."},
        ],
        "references": ["Gn 18,1", "Gn 18,20-33"],
        "uncertainty_note": "Áreas possíveis, sem ponto exato.",
    })
    assert plan["unresolved_places"] == []
    by_id = {loc["catalog_place_id"]: loc for loc in plan["verified_locations"]}
    assert set(by_id) == {"mamre-area", "sodom-area"}
    assert by_id["mamre-area"]["uncertainty_radius_m"] == 8000
    assert by_id["sodom-area"]["uncertainty_radius_m"] == 55000
    assert all(loc["confidence"] == "disputed" for loc in by_id.values())
    assert all(loc["visit_order"] is None for loc in by_id.values())
    assert all(stage["visit_order"] is None for stage in plan["route_stages"])
    assert plan["route_stages"][1]["geographic_role"] == "narrative_setting"
    assert by_id["sodom-area"]["sources"]


def test_refresh_old_pending_proposal_gains_possible_areas():
    from app.services.studies.import_json import refresh_imported_map_plan
    old = {
        "event": "Abraão intercede por Sodoma", "map_type": "regional",
        "imported_proposal": True, "verified_locations": [],
        "route_stages": [
            {"place": "Manre", "reference": "Gn 18,1", "visit_order": 1,
             "confidence": "disputed", "geographic_role": "narrative_setting"},
            {"place": "Sodoma", "reference": "Gn 18,20-33", "visit_order": 2,
             "confidence": "disputed", "geographic_role": "destination"},
        ],
        "context_places": [], "unresolved_places": [{"name": "Manre"}, {"name": "Sodoma"}],
        "uncertainty_note": "Áreas possíveis.", "references": ["Gn 18"],
    }
    refreshed = refresh_imported_map_plan(old)
    assert refreshed["unresolved_places"] == []
    assert len(refreshed["verified_locations"]) == 2
    assert all(loc["visit_order"] is None for loc in refreshed["verified_locations"])


def test_import_genesis15_to_17_regions_resolve_as_areas():
    plan = build_imported_map_plan({
        "title": "Promessa da terra", "map_type": "regional",
        "places": [
            {"name": name, "reference": "Gn 15,18", "confidence": "disputed",
             "geographic_role": "narrative_setting", "visit_order": index + 1}
            for index, name in enumerate([
                "Terra de Canaã", "Rio do Egito", "Rio Eufrates", "Canaã",
                "Deserto de Sur", "Berede", "Cades", "Egito",
                "Montes de Ararate",
            ])
        ],
    })
    assert plan["unresolved_places"] == []
    assert all(loc["visit_order"] is None for loc in plan["verified_locations"])
