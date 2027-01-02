"""Atlas por épocas + enriquecimento do mapa do estudo (sem banco, sem IA).

Este arquivo está em PURE_UNIT_TEST_FILES no conftest.py, então roda mesmo
sem TEST_DATABASE_URL.
"""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.geography import router as geography_router
from app.services.geography.catalog import list_known_points
from app.services.geography.eras import ATLAS_ERAS_VERSION, get_atlas_era, list_atlas_eras
from app.services.studies.visualizations import (
    UNCERTAINTY_RADIUS_M,
    _haversine_km,
    build_visualizations,
)
from app.services.timeline_data import ERAS as TIMELINE_ERAS

# Época geográfica -> era da linha do tempo que ela complementa.
EXPECTED_TIMELINE_ERA = {
    "patriarcas": "patriarcas",
    "exodo-conquista": "exodo",
    "juizes": "juizes",
    "monarquia-unida": "juizes",
    "reinos-divididos": "reinos",
    "exilio": "reinos",
    "persa": "persa",
    "helenistico": "helenistico",
    "romano-nt": "romano",
    "igreja-primitiva": "igreja_antiga",
    "igreja-patristica": "igreja_antiga",
    "cristianismo-medieval": "medieval",
    "reforma-contrarreforma": "reforma",
    "ortodoxia-pietismo-avivamentos": "pos_reforma",
    "missoes-abolicao-novos-movimentos": "moderna",
    "guerras-pentecostalismo-sul-global": "contemporanea",
}


@pytest.fixture(scope="module")
def client():
    """TestClient só com o router de geografia: nenhum banco envolvido."""
    app = FastAPI()
    app.include_router(geography_router, prefix="/api/v1")
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="module")
def catalog_by_id():
    catalog = {}
    for point in list_known_points():
        catalog.setdefault(point.id, point)
    return catalog


def test_eras_cover_expected_timeline_eras():
    summary = list_atlas_eras()
    assert summary["version"] == ATLAS_ERAS_VERSION
    by_id = {era["id"]: era for era in summary["eras"]}
    assert set(by_id) == set(EXPECTED_TIMELINE_ERA)
    timeline_ids = {era["id"] for era in TIMELINE_ERAS}
    for era_id, timeline_era_id in EXPECTED_TIMELINE_ERA.items():
        assert by_id[era_id]["timeline_era_id"] == timeline_era_id
        assert timeline_era_id in timeline_ids
        assert by_id[era_id]["territory_count"] >= 1
        assert by_id[era_id]["city_count"] >= 1
        assert by_id[era_id]["label_count"] >= 1


# Períodos sem mapa próprio, de propósito: mundo primevo/genealogias e
# pós-Igreja antiga. Israel no Egito usa o atlas do êxodo (alias no
# frontend). Nenhum outro período bíblico pode ficar sem época.
SEM_MAPA_PROPRIO = {"origens", "genealogias"}
ALIAS_ATLAS = {"egito": "exodo"}


def test_todo_periodo_biblico_tem_epoca_de_atlas():
    cobertos = {era["timeline_era_id"] for era in list_atlas_eras()["eras"]}
    for era in TIMELINE_ERAS:
        if era["id"] in SEM_MAPA_PROPRIO:
            continue
        alvo = ALIAS_ATLAS.get(era["id"], era["id"])
        assert alvo in cobertos, f"período {era['id']} sem época de atlas"


def test_era_detail_shape_polygons_and_labels():
    for era_id in EXPECTED_TIMELINE_ERA:
        era = get_atlas_era(era_id)
        assert era is not None
        for field in ("id", "timeline_era_id", "title", "period_label", "summary",
                      "uncertainty_note", "sources", "territories", "labels",
                      "cities", "routes", "version"):
            assert field in era, (era_id, field)
        assert era["sources"] and all(source["label"] for source in era["sources"])
        for territory in era["territories"]:
            assert territory["kind"] in {"reino", "provincia", "regiao", "povo"}
            assert territory["confidence"] in {"high", "approximate", "disputed"}
            assert territory["color"].startswith("#")
            assert territory["note"]
            polygon = territory["polygon"]
            assert len(polygon) >= 3
            assert len({tuple(vertex) for vertex in polygon}) == len(polygon)
            for lat, lng in polygon:
                assert -90 <= lat <= 90 and -180 <= lng <= 180
        for label in era["labels"]:
            assert label["name"]
            assert label["kind"] in {"mar", "rio", "regiao", "reino", "provincia"}
            assert -90 <= label["latitude"] <= 90
            assert -180 <= label["longitude"] <= 180


def test_cities_and_routes_come_only_from_catalog(catalog_by_id):
    for era_id in EXPECTED_TIMELINE_ERA:
        era = get_atlas_era(era_id)
        for city in era["cities"]:
            if city["status"] == "unresolved":
                assert city["latitude"] is None and city["longitude"] is None
                continue
            assert city["status"] == "resolved"
            point = catalog_by_id[city["id"]]  # KeyError = cidade fora do catálogo
            assert city["latitude"] == point.latitude
            assert city["longitude"] == point.longitude
            assert city["name"] == point.name
            assert city["location_confidence"] == point.location_confidence
        for route in era["routes"]:
            assert route["confidence"] in {"high", "approximate", "disputed"}
            assert route["schematic"] is True
            assert len(route["points"]) == len(route["place_ids"]) >= 2
            for place_id, (lat, lng) in zip(route["place_ids"], route["points"]):
                point = catalog_by_id[place_id]
                assert (lat, lng) == (point.latitude, point.longitude)


def test_unresolved_places_have_no_invented_coordinates():
    era = get_atlas_era("exodo-conquista")
    sinai = next(city for city in era["cities"] if "Sinai" in city["name"])
    assert sinai["status"] == "unresolved"
    assert sinai["latitude"] is None and sinai["longitude"] is None


def test_unknown_era_returns_none():
    assert get_atlas_era("epoca-inexistente") is None


# Região plausível do atlas (mundo bíblico e, desde a Reforma, missões
# globais: Brasil, México, Índia, Japão e, desde 1800–1914, a costa
# oeste dos EUA entram de propósito): coordenada
# fora daqui é erro de dado — foi assim que cidade unresolved com null
# virou marcador em 0,0 (África Central/Congo) no frontend. Exceção
# legítima entra em COORDENADAS_FORA_DA_REGIAO com justificativa escrita.
LAT_MIN, LAT_MAX = -35.0, 60.0
LNG_MIN, LNG_MAX = -125.0, 145.0
COORDENADAS_FORA_DA_REGIAO = {}  # id/nome -> justificativa


def _fora_da_regiao(lat, lng):
    return not (LAT_MIN <= lat <= LAT_MAX and LNG_MIN <= lng <= LNG_MAX)


def test_varredura_coordenadas_dentro_da_regiao_biblica(catalog_by_id):
    """Nenhuma coordenada do catálogo/atlas fora da região plausível,
    nenhuma em 0,0 e unresolved sempre sem coordenada (nunca 0)."""
    ofensores = []

    for point in catalog_by_id.values():
        if point.latitude is None or point.longitude is None:
            ofensores.append(f"catálogo {point.id}: coordenada ausente")
        elif (point.latitude, point.longitude) == (0, 0):
            ofensores.append(f"catálogo {point.id}: 0,0")
        elif _fora_da_regiao(point.latitude, point.longitude) \
                and point.id not in COORDENADAS_FORA_DA_REGIAO:
            ofensores.append(
                f"catálogo {point.id}: {point.latitude}, {point.longitude}")

    for era_id in EXPECTED_TIMELINE_ERA:
        era = get_atlas_era(era_id)
        for territory in era["territories"]:
            for lat, lng in territory["polygon"]:
                if (lat, lng) == (0, 0) or _fora_da_regiao(lat, lng):
                    ofensores.append(
                        f"{era_id} território {territory['name']}: {lat}, {lng}")
        for label in era["labels"]:
            if _fora_da_regiao(label["latitude"], label["longitude"]):
                ofensores.append(
                    f"{era_id} rótulo {label['name']}: "
                    f"{label['latitude']}, {label['longitude']}")
        for city in era["cities"]:
            if city["status"] == "unresolved":
                if city["latitude"] is not None or city["longitude"] is not None:
                    ofensores.append(
                        f"{era_id} unresolved {city['name']} com coordenada: "
                        f"{city['latitude']}, {city['longitude']}")
            elif _fora_da_regiao(city["latitude"], city["longitude"]):
                ofensores.append(
                    f"{era_id} cidade {city['name']}: "
                    f"{city['latitude']}, {city['longitude']}")
        for route in era["routes"]:
            for lat, lng in route["points"]:
                if (lat, lng) == (0, 0) or _fora_da_regiao(lat, lng):
                    ofensores.append(
                        f"{era_id} rota {route['name']}: {lat}, {lng}")

    assert ofensores == []


def test_mamre_e_sicar_unresolved_sem_coordenada():
    """Regressão da auditoria visitante: Mamre e Sicar apareciam na
    África Central/Congo porque null virava 0,0 no frontend."""
    patriarcas = get_atlas_era("patriarcas")
    mamre = next(c for c in patriarcas["cities"] if "Mamre" in c["name"])
    romano = get_atlas_era("romano-nt")
    sicar = next(c for c in romano["cities"] if "Sicar" in c["name"])
    for city in (mamre, sicar):
        assert city["status"] == "unresolved"
        assert city["latitude"] is None and city["longitude"] is None


def test_atlas_endpoints(client):
    response = client.get("/api/v1/geography/atlas/eras")
    assert response.status_code == 200
    body = response.json()
    assert body["version"] == ATLAS_ERAS_VERSION
    assert [era["id"] for era in body["eras"]] == list(EXPECTED_TIMELINE_ERA)

    response = client.get("/api/v1/geography/atlas/eras/romano-nt")
    assert response.status_code == 200
    era = response.json()
    assert era["timeline_era_id"] == "romano"
    assert any(label["name"] == "Judéia" for label in era["labels"])
    jerusalem = next(city for city in era["cities"] if city["id"] == "jerusalem")
    assert jerusalem["status"] == "resolved"
    assert jerusalem["latitude"] == pytest.approx(31.778)

    response = client.get("/api/v1/geography/atlas/eras/nao-existe")
    assert response.status_code == 404


def _study_with_itinerary():
    return {
        "passage_label": "João 18–21",
        "title": "Da prisão à Galileia",
        "geography_map": {
            "event": "Prisão, ressurreição e aparição na Galileia",
            "map_type": "itinerary",
            "route_stages": [
                {"place": "Jerusalém", "reference": "João 18", "visit_order": 1},
                {"place": "Betânia", "reference": "João 11", "visit_order": 2},
                {"place": "Cafarnaum", "reference": "João 21", "visit_order": 3},
                {"place": "Caná da Galileia", "reference": "João 2", "visit_order": 5},
            ],
        },
        "geography": [
            {"place_name": "Egito", "reference": "Mateus 2", "geographic_role": "narrative_setting"},
        ],
    }


def test_map_points_gain_uncertainty_radius():
    geography = build_visualizations(_study_with_itinerary())["geography"]
    by_id = {point["id"]: point for point in geography["points"]}
    assert by_id["jerusalem"]["uncertainty_radius_m"] == UNCERTAINTY_RADIUS_M["high"] == 0
    # Caná é identificação debatida no catálogo -> área provável maior.
    assert by_id["canah-galilee"]["location_confidence"] == "disputed"
    assert by_id["canah-galilee"]["uncertainty_radius_m"] == 8000
    # Egito é marcador regional simbólico -> maior raio.
    egypt = next(p for p in geography["points"] if p["location_confidence"] == "symbolic")
    assert egypt["uncertainty_radius_m"] == 15000


def test_beer_lahai_roi_is_possible_area_not_exact_point():
    geography = build_visualizations({
        "passage_label": "Gênesis 16",
        "title": "O Deus que vê Agar no deserto",
        "geography": [{
            "place_name": "Beer-Laai-Roi",
            "reference": "Gn 16,14",
            "geographic_role": "narrative_setting",
            "note": "Poço entre Cades e Berede; local exato discutido.",
        }],
    })["geography"]
    point = next(p for p in geography["points"] if p["id"] == "beer-lahai-roi-area")
    assert point["name"] == "Beer-Laai-Roi (área possível)"
    assert point["location_confidence"] == "disputed"
    assert point["identification_basis"] == "regional_marker"
    # Raio curado amplo preservado: não estreita para o padrão de 8 km.
    assert point["uncertainty_radius_m"] == 35000
    assert point["visit_order"] is None
    assert point["sources"]


def test_map_points_gain_distance_and_walking_hours():
    geography = build_visualizations(_study_with_itinerary())["geography"]
    by_id = {point["id"]: point for point in geography["points"]}

    first = by_id["jerusalem"]
    assert first["distance_from_previous_km"] is None
    assert first["walking_hours_from_previous"] is None

    bethany = by_id["bethany"]
    expected_km = _haversine_km(first["latitude"], first["longitude"],
                                bethany["latitude"], bethany["longitude"])
    assert bethany["distance_from_previous_km"] == pytest.approx(expected_km, abs=0.1)
    assert 0 < bethany["distance_from_previous_km"] < 10  # Jerusalém–Betânia é perto
    assert bethany["walking_hours_from_previous"] == pytest.approx(expected_km / 4.0, abs=0.01)

    capernaum = by_id["capernaum"]
    # Salto Betânia -> Cafarnaum: mais de 100 km em linha reta.
    assert capernaum["distance_from_previous_km"] > 100
    assert capernaum["walking_hours_from_previous"] > 25

    # visit_order 5 sem o 4: sem sequência, sem distância inventada.
    assert by_id["canah-galilee"]["distance_from_previous_km"] is None
    assert by_id["canah-galilee"]["walking_hours_from_previous"] is None
    # Ponto sem visit_order também não ganha distância.
    egypt = next(p for p in geography["points"] if p["location_confidence"] == "symbolic")
    assert egypt["distance_from_previous_km"] is None

    assert geography["walking_speed_kmh"] == 4.0
    assert "linha reta" in geography["distance_notice"]


def test_haversine_known_distance():
    # Jerusalém -> Cafarnaum: ~125 km em linha reta.
    distance = _haversine_km(31.7780, 35.2354, 32.8803, 35.5753)
    assert 115 < distance < 135
    assert _haversine_km(31.7780, 35.2354, 31.7780, 35.2354) == 0


def test_viagens_de_paulo_ligadas_aos_eventos_da_linha_do_tempo():
    """Seletor de viagem reaproveita os eventos existentes: rota aponta
    para o evento, paradas têm ordem e referência, sem coordenada nova."""
    era = get_atlas_era("igreja-primitiva")
    journeys = {route["id"]: route for route in era["routes"]
                if route.get("id", "").startswith("paulo-")
                and route["id"] != "paulo-damasco"}
    expected_events = {
        "paulo-1": "paul-first-journey",
        "paulo-2": "paul-second-journey",
        "paulo-3": "paul-third-journey",
        "paulo-roma": "paul-voyage-malta",
    }
    for route_id, route in journeys.items():
        assert route["timeline_event"]["id"] == expected_events[route_id]
        assert route["timeline_event"]["title"]
        assert route["timeline_event"]["references"]
        stops = route["stops"]
        assert [stop["order"] for stop in stops] == list(range(1, len(stops) + 1))
        assert all(stop["reference"] for stop in stops)
        assert all(stop["latitude"] and stop["longitude"] for stop in stops)
    first = journeys["paulo-1"]["stops"]
    assert [stop["name"] for stop in first] == [
        "Antioquia da Síria", "Selêucia", "Salamina", "Pafos", "Perge",
        "Antioquia da Pisídia", "Icônio", "Listra", "Derbe",
    ]


def test_todas_as_rotas_ligadas_a_eventos_da_linha_do_tempo():
    """As rotas narrativas (49 originais + 3 patrísticas) estão ligadas a eventos: selecionar
    o evento mostra só os locais da rota. Sem dado novo: paradas vêm do
    catálogo e título/data/descrição do evento existente."""
    from app.services.timeline_data import EVENTS

    event_ids = {event["id"] for event in EVENTS}
    summary = {era["id"]: era for era in list_atlas_eras()["eras"]}
    total = 0
    linked_events = {}
    for era_id, era_summary in summary.items():
        era = get_atlas_era(era_id)
        links = {link["route_id"]: link["timeline_event_ids"]
                 for link in era_summary["route_links"]}
        for route in era["routes"]:
            total += 1
            assert route["id"], route["name"]
            assert route["short_label"], route["name"]
            assert route["timeline_events"], route["name"]
            assert links[route["id"]] == [e["id"] for e in route["timeline_events"]]
            for event in route["timeline_events"]:
                assert event["id"] in event_ids
                assert event["title"]
                linked_events.setdefault(event["id"], []).append(route["id"])
            stops = route["stops"]
            assert len(stops) > 1, route["name"]
            assert [stop["order"] for stop in stops] == list(range(1, len(stops) + 1))
            assert all(stop["latitude"] and stop["longitude"] for stop in stops)
    assert total == 72  # 56 até a Idade Média + 4 de cada era pós-Reforma (4 eras)
    # Guarda-chuvas abrem conjunto de rotas, nenhuma escondida.
    assert linked_events["conquest-canaan"] == ["josue-centro", "josue-norte", "josue-sul"]
    assert linked_events["paul"] == ["paulo-1", "paulo-2", "paulo-3", "paulo-roma"]
    assert len(linked_events["jesus"]) == 5
    assert len(linked_events["exodus"]) == 4  # relato + 3 hipóteses rotuladas
    assert linked_events["patriarchs"] == ["abraao-jornada", "abraao-egito"]
    # Desfecho da viagem a Roma reaproveita a mesma rota.
    assert "paulo-roma" in linked_events["paul-rome-house-arrest"]


def test_composicao_livros_lugar_principal_e_debate_nomeado():
    """Régua 2026-12-24: tradição da maioria é leitura principal no mapa;
    debate acadêmico entra nomeado como aprofundamento, sem consenso
    vendido. Sem lugar seguro, evento continua no mapa geral."""
    era = get_atlas_era("igreja-primitiva")
    links = {link["id"]: link for link in era["place_links"]}
    # 16 de composição + destino dos apóstolos (2026-12-25).
    assert len(links) == 17
    covered = {event["id"] for link in links.values()
               for event in link["timeline_events"]}
    assert covered == {
        "nt-james", "nt-1thess", "nt-2thess", "nt-1cor", "nt-romans",
        "nt-philippians", "nt-philemon", "nt-colossians", "nt-ephesians",
        "nt-mark", "nt-1peter", "nt-john", "nt-1john", "nt-2john",
        "nt-3john", "nt-revelation", "nt-2timothy", "nt-2peter",
        "apostles-destiny",
    }
    # Sem maioria/lugar seguro: nenhum pino forçado.
    assert not covered & {
        "nt-galatians", "nt-2cor", "nt-matthew", "nt-luke", "nt-acts",
        "nt-hebrews", "nt-jude", "nt-1timothy", "nt-titus",
        "nt-composition-overview",
    }
    for link in links.values():
        assert link["kind"] == "places"  # lugar, não rota: sem linha/setas
        assert link["stops"][0]["role"] == "principal"
        assert "principal" in link["stops"][0]["basis"].lower()
        assert all(stop["latitude"] and stop["longitude"]
                   for stop in link["stops"])
    # Apocalipse: Patmos explícito, um lugar só; sete igrejas são a
    # outra vista do mesmo evento (destinatárias), não paradas de rota.
    patmos = links["composicao-apocalipse-patmos"]
    assert [(s["name"], s["role"], s["reference"]) for s in patmos["stops"]] == [
        ("Patmos", "principal", "Apocalipse 1:9")]
    # Cartas da prisão: Roma principal, Éfeso/Cesareia só como debate.
    for link_id in ("composicao-filipenses", "composicao-filemom",
                    "composicao-colossenses", "composicao-efesios"):
        stops = links[link_id]["stops"]
        assert [(s["name"], s["role"]) for s in stops] == [
            ("Roma", "principal"),
            ("Éfeso", "alternativa_debatida"),
            ("Cesareia Marítima", "alternativa_debatida"),
        ]
        assert all("debatida" in s["basis"].lower() for s in stops[1:])
    # Resumo expõe place_links para a linha do tempo achar a época.
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["igreja-primitiva"]["place_links"]} == set(links)
    assert all(not e["place_links"] for era_id, e in summary.items()
               if era_id not in ("igreja-primitiva", "igreja-patristica", "cristianismo-medieval", "reforma-contrarreforma", "ortodoxia-pietismo-avivamentos", "missoes-abolicao-novos-movimentos", "guerras-pentecostalismo-sul-global"))


def test_epoca_patristica_liga_eventos_e_autores():
    """c. 100–590: os 29 eventos e as 21 vidas de autores abrem mapa
    filtrado na época patrística; perseguição imperial por exemplos
    nomeados e origem debatida sem lugar principal."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS

    era = get_atlas_era("igreja-patristica")
    assert era["timeline_era_id"] == "igreja_antiga"
    assert "100" in era["period_label"] and "590" in era["period_label"]
    covered = {}
    for view in era["routes"] + era["place_links"]:
        for event in view["timeline_events"]:
            covered.setdefault(event["id"], []).append(view["id"])
    events = {e["id"] for e in EVENTS if e["era_id"] == "igreja_antiga"}
    spans = {s["id"] for s in TIMELINE_SPANS if s["era_id"] == "igreja_antiga"}
    assert len(events) == 29 and events <= set(covered)
    assert len(spans) == 21 and spans <= set(covered)
    links = {link["id"]: link for link in era["place_links"]}
    # Concílio: cidade única, lugar principal.
    niceia = links["patristica-niceia"]["stops"]
    assert [(s["name"], s["role"]) for s in niceia] == [("Niceia", "principal")]
    # Perseguição imperial: exemplos nomeados, nenhum pino único fingido.
    decio = links["patristica-decio"]["stops"]
    assert len(decio) >= 3
    assert all(s["role"] == "exemplo" for s in decio)
    assert all("alcance regional" in s["basis"] for s in decio)
    # Origem debatida: só alternativas nomeadas, sem leitura principal.
    for link_id in ("patristica-didaque", "patristica-muratoriano"):
        stops = links[link_id]["stops"]
        assert stops and all(s["role"] == "alternativa_debatida" for s in stops)
    # Rotas patrísticas ligadas aos eventos certos.
    routes = {r["id"]: r for r in era["routes"]}
    assert routes["inacio-roma"]["timeline_event"]["id"] == "ignatius-letters-martyrdom"
    assert routes["clemente-corinto"]["timeline_event"]["id"] == "clement-corinth-letter"
    assert routes["jeronimo-belem"]["timeline_event"]["id"] == "jerome-vulgate"
    # Autor: sede conhecida abre mapa (vida é registro de duração).
    agostinho = links["autor-agostinho"]
    assert agostinho["timeline_events"][0]["title"] == "Agostinho de Hipona"
    assert agostinho["stops"][0]["name"] == "Hipona"
    # Resumo expõe os links para a linha do tempo achar a época.
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["igreja-patristica"]["place_links"]} == set(links)
    # Cidades patrísticas resolvidas pelo catálogo; debatidas sem coordenada.
    cities = {c["name"]: c for c in era["cities"]}
    for name in ("Niceia", "Constantinopla", "Calcedônia", "Milão (Mediolano)",
                 "Lião (Lugduno)", "Cartago", "Nicomédia", "Hipona"):
        assert cities[name]["status"] == "resolved", name
        assert cities[name]["latitude"] and cities[name]["longitude"]


def test_epoca_medieval_liga_eventos_e_pessoas():
    """c. 590–1516: todos os eventos medievais e as pessoas da época abrem
    mapa filtrado só com lugares envolvidos; expansão islâmica por exemplos
    nomeados e rotas esquemáticas rotuladas."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS

    era = get_atlas_era("cristianismo-medieval")
    assert era["timeline_era_id"] == "medieval"
    assert "590" in era["period_label"] and "1516" in era["period_label"]
    covered = {}
    for view in era["routes"] + era["place_links"]:
        for event in view["timeline_events"]:
            covered.setdefault(event["id"], []).append(view["id"])
    events = {e["id"] for e in EVENTS if e["era_id"] == "medieval"}
    spans = {s["id"] for s in TIMELINE_SPANS if s["era_id"] == "medieval"}
    assert len(events) == 33 and events <= set(covered)
    assert len(spans) == 13 and spans <= set(covered)
    links = {link["id"]: link for link in era["place_links"]}
    islam = links["medieval-islam-emergence"]["stops"]
    assert [s["name"] for s in islam[:2]] == ["Meca", "Medina (Yathrib)"]
    assert len(islam) >= 5
    schism = links["medieval-schism"]["stops"]
    assert [s["name"] for s in schism] == ["Constantinopla", "Roma"]
    routes = {r["id"]: r for r in era["routes"]}
    assert routes["medieval-primeira-cruzada"]["stops"][-1]["name"] == "Jerusalém"
    assert routes["medieval-quarta-cruzada"]["stops"][-1]["name"] == "Constantinopla"
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["cristianismo-medieval"]["place_links"]} == set(links)
    assert all(c["status"] == "resolved" and c["latitude"] and c["longitude"]
               for c in era["cities"])


def test_epoca_pos_reforma_liga_eventos_e_pessoas():
    """1648–1800: todos os eventos e pessoas da era abrem mapa filtrado só
    com lugares envolvidos; Brasil, Congo e Ásia entram por exemplos
    nomeados e rotas esquemáticas rotuladas."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS

    era = get_atlas_era("ortodoxia-pietismo-avivamentos")
    assert era["timeline_era_id"] == "pos_reforma"
    assert "1648" in era["period_label"] and "1800" in era["period_label"]
    covered = {}
    for view in era["routes"] + era["place_links"]:
        for event in view["timeline_events"]:
            covered.setdefault(event["id"], []).append(view["id"])
    events = {e["id"] for e in EVENTS if e["era_id"] == "pos_reforma"}
    spans = {s["id"] for s in TIMELINE_SPANS if s["era_id"] == "pos_reforma"}
    assert len(events) == 36 and events <= set(covered)
    assert len(spans) == 23 and spans <= set(covered)
    links = {link["id"]: link for link in era["place_links"]}
    brasil = links["pos-reforma-dutch-brazil-end"]["stops"]
    assert brasil[0]["name"] == "Recife"
    palmares = links["pos-reforma-palmares-zumbi"]["stops"]
    assert palmares[0]["name"] == "Palmares (região)"
    routes = {r["id"]: r for r in era["routes"]}
    assert routes["pos-reforma-carey-india"]["stops"][-1]["name"] == "Serampore"
    assert routes["pos-reforma-exodo-huguenote"]["timeline_event"]["id"] == "revocation-edict-nantes"
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["ortodoxia-pietismo-avivamentos"]["place_links"]} == set(links)
    assert all(c["status"] == "resolved" and c["latitude"] and c["longitude"]
               for c in era["cities"])


def test_epoca_moderna_liga_eventos_e_pessoas():
    """1800–1914: todos os eventos e pessoas da era abrem mapa filtrado só
    com lugares envolvidos; Brasil, África, Ásia e pentecostalismo entram
    por exemplos nomeados e rotas esquemáticas rotuladas."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS

    era = get_atlas_era("missoes-abolicao-novos-movimentos")
    assert era["timeline_era_id"] == "moderna"
    assert "1800" in era["period_label"] and "1914" in era["period_label"]
    covered = {}
    for view in era["routes"] + era["place_links"]:
        for event in view["timeline_events"]:
            covered.setdefault(event["id"], []).append(view["id"])
    events = {e["id"] for e in EVENTS if e["era_id"] == "moderna"}
    spans = {s["id"] for s in TIMELINE_SPANS if s["era_id"] == "moderna"}
    assert len(events) == 36 and events <= set(covered)
    assert len(spans) == 26 and spans <= set(covered)
    links = {link["id"]: link for link in era["place_links"]}
    assert links["moderna-brazil-abolition-1888"]["stops"][0]["name"] == "Rio de Janeiro"
    assert links["moderna-azusa"]["stops"][0]["name"] == "Los Angeles"
    assert links["moderna-edinburgh"]["stops"][0]["name"] == "Edimburgo"
    routes = {r["id"]: r for r in era["routes"]}
    assert routes["moderna-judson-birmania"]["stops"][-1]["name"] == "Rangoon"
    assert routes["moderna-azusa-expansao"]["timeline_event"]["id"] == "azusa"
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["missoes-abolicao-novos-movimentos"]["place_links"]} == set(links)
    assert all(c["status"] == "resolved" and c["latitude"] and c["longitude"]
               for c in era["cities"])


def test_epoca_contemporanea_liga_eventos_e_pessoas():
    """1914–hoje: todos os eventos e pessoas da era abrem mapa filtrado só
    com lugares envolvidos; Brasil pentecostal, Sul global e temas recentes
    entram por exemplos nomeados e rotas esquemáticas rotuladas."""
    from app.services.timeline_data import EVENTS, TIMELINE_SPANS

    era = get_atlas_era("guerras-pentecostalismo-sul-global")
    assert era["timeline_era_id"] == "contemporanea"
    assert "1914" in era["period_label"]
    covered = {}
    for view in era["routes"] + era["place_links"]:
        for event in view["timeline_events"]:
            covered.setdefault(event["id"], []).append(view["id"])
    events = {e["id"] for e in EVENTS if e["era_id"] == "contemporanea"}
    spans = {s["id"] for s in TIMELINE_SPANS if s["era_id"] == "contemporanea"}
    assert len(events) == 36 and events <= set(covered)
    assert len(spans) == 27 and spans <= set(covered)
    links = {link["id"]: link for link in era["place_links"]}
    assert links["contemp-brazil-pentecostal-roots"]["stops"][0]["name"] == "Belém do Pará"
    assert links["contemp-barmen"]["stops"][0]["name"] == "Barmen"
    assert links["contemp-ukraine-war-churches-2022"]["stops"][0]["name"] == "Kyiv"
    routes = {r["id"]: r for r in era["routes"]}
    assert routes["contemp-pentecostalismo-brasil"]["timeline_event"]["id"] == "brazil-pentecostal-roots"
    assert routes["contemp-missao-integral"]["stops"][-1]["name"] == "Cidade do Cabo"
    summary = {e["id"]: e for e in list_atlas_eras()["eras"]}
    assert {link["route_id"] for link in summary["guerras-pentecostalismo-sul-global"]["place_links"]} == set(links)
    assert all(c["status"] == "resolved" and c["latitude"] and c["longitude"]
               for c in era["cities"])


def test_mamre_and_sodom_are_possible_areas_not_stops():
    geography = build_visualizations({
        "passage_label": "Gênesis 18",
        "title": "Abraão intercede por Sodoma",
        "geography": [
            {"place_name": "Manre", "reference": "Gn 18,1",
             "geographic_role": "narrative_setting", "visit_order": 1},
            {"place_name": "Sodoma", "reference": "Gn 18,20-33",
             "geographic_role": "destination", "visit_order": 2},
        ],
    })["geography"]
    by_id = {point["id"]: point for point in geography["points"]}
    assert by_id["mamre-area"]["uncertainty_radius_m"] == 8000
    assert by_id["sodom-area"]["uncertainty_radius_m"] == 55000
    assert all(point["visit_order"] is None for point in by_id.values())
    assert all(point["location_confidence"] == "disputed" for point in by_id.values())
