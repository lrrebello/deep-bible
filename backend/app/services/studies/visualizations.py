"""Converte o estudo aprovado pela IA em dados visuais sem inventar geografia."""
import math
import re
import unicodedata
from app.services.geography.catalog import list_routes, list_known_points
from app.services.geography.atlas import select_historical_atlas
from app.services.geography.context import inherited_geography_context

# Raio editorial da "área provável" desenhada ao redor de cada ponto, conforme
# a confiança da identificação no catálogo. É um recurso visual de honestidade
# (incerteza não vira pino exato — ver MAPAS.md), NÃO uma margem de erro
# estatística nem um levantamento: "high" é pino firme (raio 0); os demais
# valores são ordens de grandeza para o leitor perceber a incerteza na escala
# do mapa. Confiança desconhecida cai no padrão "approximate".
UNCERTAINTY_RADIUS_M = {
    "high": 0,
    "approximate": 3000,
    "disputed": 8000,
    "symbolic": 15000,
}

# Velocidade média de caminhada usada só para dar noção de deslocamento entre
# etapas consecutivas. A distância é em linha reta (haversine) entre os
# marcadores: ignora relevo, estradas antigas e desvios, portanto o tempo é
# um piso esquemático, não o tempo histórico da viagem.
WALKING_SPEED_KMH = 4.0


def _haversine_km(lat1, lng1, lat2, lng2) -> float:
    """Distância em linha reta (km) entre dois pontos lat/lng."""
    radius_km = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * radius_km * math.asin(math.sqrt(a))


def _enrich_map_points(map_points: list) -> None:
    """Acrescenta raio de incerteza e distância/tempo da etapa anterior.

    Compatível com o formato atual: só adiciona campos a cada ponto.
    ``distance_from_previous_km``/``walking_hours_from_previous`` só são
    preenchidos quando há ``visit_order`` sequencial (existe o ponto com
    ``visit_order - 1``); nos demais casos ficam ``None`` — sem ordem
    narrativa não se inventa deslocamento.
    """
    by_order = {}
    for point in map_points:
        order = point.get("visit_order")
        if isinstance(order, int) and order > 0 and order not in by_order:
            by_order[order] = point
    for point in map_points:
        custom_radius = point.get("uncertainty_radius_m")
        if point.get("location_confidence") == "high":
            point["uncertainty_radius_m"] = 0
        elif isinstance(custom_radius, (int, float)) and not isinstance(custom_radius, bool) and custom_radius > 0:
            # Área possível curada maior que o padrão (ex.: Beer-Laai-Roi):
            # preserva o raio do catálogo em vez de estreitar a incerteza.
            point["uncertainty_radius_m"] = int(custom_radius)
        else:
            point["uncertainty_radius_m"] = UNCERTAINTY_RADIUS_M.get(
                point.get("location_confidence"), UNCERTAINTY_RADIUS_M["approximate"])
        point["distance_from_previous_km"] = None
        point["walking_hours_from_previous"] = None
        order = point.get("visit_order")
        previous = by_order.get(order - 1) if isinstance(order, int) and order > 1 else None
        if previous is not None and previous is not point:
            distance_km = _haversine_km(previous["latitude"], previous["longitude"],
                                        point["latitude"], point["longitude"])
            point["distance_from_previous_km"] = round(distance_km, 1)
            point["walking_hours_from_previous"] = round(distance_km / WALKING_SPEED_KMH, 2)


def _clean(value, limit=500):
    return str(value or "").strip()[:limit]


def _key(value):
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def _safe_map_plan(value) -> dict:
    if not isinstance(value, dict):
        value = {}
    suggested_atlas = value.get("suggested_atlas")
    if not isinstance(suggested_atlas, str) or suggested_atlas not in {
        "abraham-journey", "exodus", "united-monarchy", "divided-kingdom", "paul-first-journey"
    }:
        suggested_atlas = None
    stages = value.get("route_stages") if isinstance(value.get("route_stages"), list) else []
    alternatives = value.get("alternative_routes") if isinstance(value.get("alternative_routes"), list) else []
    return {
        "event": _clean(value.get("event"), 240),
        "map_type": _clean(value.get("map_type"), 40),
        "suggested_atlas": suggested_atlas,
        "route_stages": [
            {"place": _clean(item.get("place"), 120), "modern_equivalent": _clean(item.get("modern_equivalent"), 160),
             "modern_region": _clean(item.get("modern_region"), 160), "reference": _clean(item.get("reference"), 100),
             "visit_order": item.get("visit_order") if isinstance(item.get("visit_order"), int) and not isinstance(item.get("visit_order"), bool) and item.get("visit_order") > 0 else None,
             "confidence": _clean(item.get("confidence"), 30), "identification_basis": _clean(item.get("identification_basis"), 40), "geographic_role": _clean(item.get("geographic_role"), 40), "note": _clean(item.get("note"), 300)}
            for item in stages[:30] if isinstance(item, dict) and item.get("place")
        ],
        "alternative_routes": [
            {"name": _clean(item.get("name"), 100), "description": _clean(item.get("description"), 400),
             "confidence": _clean(item.get("confidence"), 30)}
            for item in alternatives[:5] if isinstance(item, dict) and item.get("name")
        ],
        "uncertainty_note": _clean(value.get("uncertainty_note"), 600),
        "visual_brief": _clean(value.get("visual_brief"), 800),
    }


def build_visualizations(study: dict) -> dict:
    map_plan = _safe_map_plan(study.get("geography_map"))
    inherited_context = inherited_geography_context(study.get("passage_label") or study.get("passage") or "")
    if inherited_context:
        if not map_plan.get("event"):
            map_plan["event"] = inherited_context["event"]
            map_plan["map_type"] = inherited_context["map_type"]
            map_plan["uncertainty_note"] = inherited_context["uncertainty_note"]
            map_plan["visual_brief"] = inherited_context["visual_brief"]
        existing_stage_keys = {_key(item.get("place")) for item in map_plan.get("route_stages", []) if isinstance(item, dict)}
        for stage in inherited_context["route_stages"]:
            if _key(stage["place"]) not in existing_stage_keys:
                map_plan["route_stages"].append(stage)
    study = {**study, "geography_map": map_plan}
    structure = study.get("structure") or []
    topics = study.get("theological_topics") or []
    characters = study.get("characters") or []
    observations = study.get("text_observations") or []
    scenes = study.get("visual_scenes") or []

    branches = []
    for i, item in enumerate(structure[:10]):
        branches.append(("structure", item, _clean(item.get("title"), 100), _clean(item.get("explanation"), 240), _clean(item.get("reference"), 100)))
    for i, item in enumerate(topics[:8]):
        branches.append(("topic", item, _clean(item.get("topic"), 100), "; ".join(_clean(p.get("position"), 60) for p in (item.get("interpretations") or [])[:3]), "Tema teológico"))
    for i, item in enumerate(characters[:6]):
        branches.append(("character", item, _clean(item.get("name"), 100), _clean(item.get("notes"), 240), _clean(item.get("role"), 100)))
    if not branches:
        for item in observations[:8]:
            branches.append(("observation", item, _clean(item.get("title"), 100), _clean(item.get("content"), 240), ", ".join(item.get("references") or [])))

    positions = []
    for i, (kind, _item, label, description, reference) in enumerate(branches):
        positions.append({"title": label, "description": description, "reference": reference, "kind": kind})

    timeline = []
    for i, item in enumerate(structure[:12]):
        timeline.append({"period": _clean(item.get("reference"), 100) or f"Etapa {i+1}",
                         "title": _clean(item.get("title"), 150),
                         "description": _clean(item.get("explanation"), 700),
                         "sequence_only": True})

    geography_items = study.get("geography") or []
    historical_atlas = select_historical_atlas(study.get("passage_label") or study.get("passage") or "", study)
    known = {}
    for point in list_known_points():
        known[_key(point.name)] = point
        if getattr(point, "modern_name", None):
            known[_key(point.modern_name)] = point
    aliases = {
        "antioquia": "Antioquia da Síria", "antioquia da siria": "Antioquia da Síria",
        "alexandria": "Alexandria do Egito", "alexandria do egito": "Alexandria do Egito", "alexandria in egypt": "Alexandria do Egito",
        "ptolemais": "Ptolemaida (Acre / Akko)", "ptolemaida": "Ptolemaida (Acre / Akko)", "acre": "Ptolemaida (Acre / Akko)", "akko": "Ptolemaida (Acre / Akko)", "acco": "Ptolemaida (Acre / Akko)",
        "caesarea maritima": "Cesareia Marítima", "caesarea palestina": "Cesareia Marítima", "cesareia maritima": "Cesareia Marítima", "cesareia marítima": "Cesareia Marítima",
        "khirbet qumran": "Qumran (Khirbet Qumran)", "qumran": "Qumran (Khirbet Qumran)",
        "masada": "Massada", "massada": "Massada",
        "herodium": "Heródio / Herodium", "herodion": "Heródio / Herodium", "jabal al fureidis": "Heródio / Herodium",
        "machaerus": "Maquero / Machaerus", "machaeerus": "Maquero / Machaerus", "mukawir": "Maquero / Machaerus", "mukawir jordan": "Maquero / Machaerus",
        "selêucia": "Selêucia", "seleucia": "Selêucia", "seleucia pieria": "Selêucia", "selêucia pieria": "Selêucia", "salamina": "Salamina",
        "pafos": "Pafos", "perge": "Perge", "antioquia da pisidia": "Antioquia da Pisídia",
        "mitilene": "Mitilene (Lesbos)", "mitylene": "Mitilene (Lesbos)", "mytilene": "Mitilene (Lesbos)",
        "quios": "Quios (ilha)", "chios": "Quios (ilha)", "samos": "Samos", "cos": "Cós", "kos": "Cós",
        "rodes": "Rodes", "rhodes": "Rodes", "patara": "Patara", "tiro": "Tiro", "tyre": "Tiro",
        "sidom": "Sidom", "sidon": "Sidom", "mira": "Mira (Myra)", "myra": "Mira (Myra)",
        "cnido": "Cnido", "cnidus": "Cnido", "salmona": "Salmona (costa oriental de Creta)",
        "bons portos": "Bons Portos", "fair havens": "Bons Portos", "kaloi limenes": "Bons Portos",
        "cauda": "Cauda (identificação com Gavdos proposta)", "gavdos": "Cauda (identificação com Gavdos proposta)",
        "malta": "Malta (Melite)", "melite": "Malta (Melite)", "siracusa": "Siracusa", "syracuse": "Siracusa",
        "régio": "Régio (Rhegium)", "regio": "Régio (Rhegium)", "rhegium": "Régio (Rhegium)",
        "puteoli": "Puteoli", "pozzuoli": "Puteoli", "forum appii": "Fórum de Ápio", "fórum de ápio": "Fórum de Ápio",
        "three taverns": "Três Vendas", "tres vendas": "Três Vendas", "três vendas": "Três Vendas",
        "roma": "Roma", "rome": "Roma", "esmirna": "Esmirna", "smyrna": "Esmirna",
        "pergamo": "Pérgamo", "pergamon": "Pérgamo", "pergamum": "Pérgamo",
        "tiatira": "Tiatira", "thyatira": "Tiatira", "sardes": "Sardes", "sardis": "Sardes",
        "filadelfia": "Filadélfia (Ásia)", "philadelphia": "Filadélfia (Ásia)",
        "laodiceia": "Laodiceia do Lico", "laodicea": "Laodiceia do Lico", "patmos": "Patmos",
        "iconio": "Icônio", "listra": "Listra", "derbe": "Derbe",
        "raba": "Rabá dos amonitas", "raba dos amonitas": "Rabá dos amonitas",
        "rabbah": "Rabá dos amonitas",
        "jerusalem": "Jerusalém", "hebron": "Hebrom", "gate": "Gate", "gath": "Gate",
        "belem": "Belém", "bethlehem": "Belém", "nazare": "Nazaré", "nazareth": "Nazaré",
        "cafarnaum": "Cafarnaum", "capernaum": "Cafarnaum", "jerico": "Jericó", "jericho": "Jericó",
        "ninive": "Nínive", "nineveh": "Nínive", "mosul": "Região de Mossul", "egito": "Egito (região de destino)", "delta oriental do nilo": "Egito (região de destino)",
        "jope": "Jope", "joppa": "Jope", "betania": "Betânia", "bethany": "Betânia",
        "cana": "Caná da Galileia", "caná da galileia": "Caná da Galileia",
        "tell el muqayyar": "Ur dos caldeus", "harran": "Harã", "nablus": "Siquém",
        "ramesses": "Ramessés / Pi-Ramessés", "rameses": "Ramessés / Pi-Ramessés", "pi ramesses": "Ramessés / Pi-Ramessés", "qantir": "Ramessés / Pi-Ramessés",
        "cades": "Cades-Barneia", "kadesh": "Cades-Barneia",
        "cades barneia": "Cades-Barneia", "kadesh barnea": "Cades-Barneia", "tell el qudeirat": "Cades-Barneia",
        "manre": "Manre (área provável)", "mamre": "Manre (área provável)", "carvalhos de manre": "Manre (área provável)", "terebintos de manre": "Manre (área provável)", "ramat el khalil": "Manre (área provável)",
        "sodoma": "Sodoma (área possível)", "sodom": "Sodoma (área possível)",
        "canaa": "Canaã (região)", "canaã": "Canaã (região)", "terra de canaa": "Canaã (região)", "terra de canaã": "Canaã (região)", "terra prometida": "Canaã (região)", "terra prometida a abrao": "Canaã (região)", "terra prometida a abrão": "Canaã (região)",
        "rio eufrates": "Rio Eufrates (trecho de referência)", "eufrates": "Rio Eufrates (trecho de referência)", "euphrates": "Rio Eufrates (trecho de referência)",
        "rio do egito": "Rio do Egito (área possível)", "ribeiro do egito": "Rio do Egito (área possível)", "wadi el arish": "Rio do Egito (área possível)",
        "deserto de sur": "Deserto de Sur (área possível)", "caminho de sur": "Deserto de Sur (área possível)", "sur": "Deserto de Sur (área possível)",
        "berede": "Berede (área possível)", "bered": "Berede (área possível)",
        "montes de ararate": "Montes de Ararate (região)", "monte ararate": "Montes de Ararate (região)", "ararate": "Montes de Ararate (região)", "ararat": "Montes de Ararate (região)",
        "beer laai roi": "Beer-Laai-Roi (área possível)", "beer lahai roi": "Beer-Laai-Roi (área possível)",
        "beer la hai roi": "Beer-Laai-Roi (área possível)", "lahai roi": "Beer-Laai-Roi (área possível)",
        "damasco": "Damasco", "damascus": "Damasco", "hamate": "Hamate",
        "berseba": "Berseba", "beersheba": "Berseba", "tel beer sheva": "Berseba",
        "gerar": "Gerar", "tell haror": "Gerar", "tel haror": "Gerar",
        "mahanaim": "Mahanaim", "maanaim": "Mahanaim",
        "peniel": "Peniel / Penuel", "penuel": "Peniel / Penuel", "tell edh dhahab": "Peniel / Penuel",
        "dotan": "Dotã", "dothan": "Dotã", "tell dothan": "Dotã",
        "monte nebo": "Monte Nebo", "mount nebo": "Monte Nebo", "jebel neba": "Monte Nebo", "ras siyagha": "Monte Nebo",
        "planicies de moabe": "Planícies de Moabe", "plains of moab": "Planícies de Moabe", "moab": "Planícies de Moabe",
        "shittim": "Sitim / Abel-Sitim (região)", "abel shittim": "Sitim / Abel-Sitim (região)", "abel-shittim": "Sitim / Abel-Sitim (região)",
        "jordan": "Rio Jordão (trecho diante de Jericó)", "jordan river": "Rio Jordão (trecho diante de Jericó)", "rio jordao": "Rio Jordão (trecho diante de Jericó)", "rio jordao diante de jerico": "Rio Jordão (trecho diante de Jericó)",
        "hazor": "Hazor", "tel hazor": "Hazor", "hatsor": "Hazor",
        "laquis": "Laquis", "lachish": "Laquis", "tel lachish": "Laquis", "tell ed duweir": "Laquis",
        "silo": "Siló", "shiloh": "Siló", "khirbet seilun": "Siló", "tel shiloh": "Siló",
        "gibeao": "Gibeão", "gibeon": "Gibeão", "al jib": "Gibeão",
        "debir": "Debir / Quiriate-Sefer", "kiriath sepher": "Debir / Quiriate-Sefer", "quiriate sefer": "Debir / Quiriate-Sefer", "khirbet rabud": "Debir / Quiriate-Sefer",
        "rama de benjamim": "Ramá de Benjamim", "ramah of benjamin": "Ramá de Benjamim",
        "rama de samuel": "Ramá de Benjamim", "ramah of samuel": "Ramá de Benjamim",
        "er ram": "Ramá de Benjamim", "al ram": "Ramá de Benjamim",
        "mispa de benjamim": "Mispa de Benjamim", "mizpah of benjamin": "Mispa de Benjamim",
        "tell en nasbeh": "Mispa de Benjamim", "tell en nasbeh": "Mispa de Benjamim",
        "gibeah of saul": "Gibeá / Gibeá de Saul", "gibeah": "Gibeá / Gibeá de Saul", "gibeá de saul": "Gibeá / Gibeá de Saul", "gibea de saul": "Gibeá / Gibeá de Saul",
        "gibeá": "Gibeá / Gibeá de Saul", "tell el ful": "Gibeá / Gibeá de Saul",
        "zora": "Zorá", "zorah": "Zorá", "tel tzora": "Zorá", "tsora": "Zorá",
        "estaol": "Estaol", "eshtaol": "Estaol", "khirbet deir shubeib": "Estaol",
        "bete semes": "Bete-Semes", "beth shemesh": "Bete-Semes", "tel beth shemesh": "Bete-Semes",
        "ezion geber": "Eziom-Geber", "eziom geber": "Eziom-Geber",
        "tifsa": "Tifsa", "tiphsah": "Tifsa", "gaza": "Gaza",
        "monte tabor": "Monte Tabor", "mount tabor": "Monte Tabor", "tabor": "Monte Tabor",
        "taanach": "Taanaque", "taanaque": "Taanaque", "tell ta annek": "Taanaque",
        "megiddo": "Megido", "megido": "Megido", "tel megiddo": "Megido",
        "jezreel": "Jezreel", "tel jezreel": "Jezreel",
        "ein harod": "Fonte de Harode", "en harod": "Fonte de Harode", "fonte de harode": "Fonte de Harode", "spring of harod": "Fonte de Harode",
        "en gedi": "En-Gedi", "ein gedi": "En-Gedi", "engedi": "En-Gedi",
        "azekah": "Azeqa", "azeqa": "Azeqa", "tel azekah": "Azeqa",
        "socoh": "Socó da Sefelá", "soco": "Socó da Sefelá", "socó": "Socó da Sefelá", "socho": "Socó da Sefelá", "tel socho": "Socó da Sefelá", "khirbet abbad": "Socó da Sefelá",
        "gilead": "Gileade (região)", "gileade": "Gileade (região)", "land of gilead": "Gileade (região)", "terras de gileade": "Gileade (região)",
        "jabesh gilead": "Jabes-Gileade", "jabesh-gilead": "Jabes-Gileade", "jabes gileade": "Jabes-Gileade", "jabes-gileade": "Jabes-Gileade", "tell el maqlub": "Jabes-Gileade",
        "keilah": "Queila", "queila": "Queila", "khirbet qila": "Queila", "khirbet qeila": "Queila",
        "gezer": "Gezer", "tel gezer": "Gezer",
        "samaria": "Samaria (capital do reino do Norte)", "sebastia": "Samaria (capital do reino do Norte)", "samaria sebastia": "Samaria (capital do reino do Norte)", "samaria-sebastia": "Samaria (capital do reino do Norte)",
        "dan": "Dã (antiga Laís)", "tel dan": "Dã (antiga Laís)", "laish": "Dã (antiga Laís)", "laís": "Dã (antiga Laís)",
        "babylon": "Babilônia", "babilonia": "Babilônia", "babilônia": "Babilônia", "babel": "Babilônia",
        "susa": "Susã / Shushan", "shushan": "Susã / Shushan", "susã": "Susã / Shushan", "shush": "Susã / Shushan",
        "ecbatana": "Acmeta / Ecbatana", "acmeta": "Acmeta / Ecbatana", "ahmeta": "Acmeta / Ecbatana", "hamadan": "Acmeta / Ecbatana", "hamadã": "Acmeta / Ecbatana",
        "mount gerizim": "Monte Gerizim", "monte gerizim": "Monte Gerizim", "jebel et tor": "Monte Gerizim", "gerizim": "Monte Gerizim",
        "tomb of daniel": "Túmulo de Daniel em Susã (tradição local)", "túmulo de daniel": "Túmulo de Daniel em Susã (tradição local)", "daniel tomb": "Túmulo de Daniel em Susã (tradição local)",
        "tirzah": "Tirza", "tell el farah north": "Tirza", "tell el farah norte": "Tirza",
        "mount carmel": "Monte Carmelo (região)", "monte carmelo": "Monte Carmelo (região)",
        "neapolis": "Neápolis da Macedônia", "neapolis of macedonia": "Neápolis da Macedônia", "kavala": "Neápolis da Macedônia",
        "philippi": "Filipos", "filipos": "Filipos", "amphipolis": "Anfípolis", "anfipolis": "Anfípolis",
        "apollonia": "Apollônia da Macedônia", "apollonia of mygdonia": "Apollônia da Macedônia",
        "thessalonica": "Tessalônica", "thessaloniki": "Tessalônica", "tessalonica": "Tessalônica",
        "berea": "Bereia", "beroea": "Bereia", "veria": "Bereia",
        "athens": "Atenas", "atenas": "Atenas", "corinth": "Corinto", "corinto": "Corinto",
        "cenchreae": "Cencreia", "kenchreai": "Cencreia", "cencreia": "Cencreia",
        "ephesus": "Éfeso", "efeso": "Éfeso", "selcuk": "Éfeso",
        "samothrace": "Samotrácia (escala)", "samothraki": "Samotrácia (escala)", "samotracia": "Samotrácia (escala)", "samotrácia": "Samotrácia (escala)",
        "troas": "Trôade (Alexandria Troas)", "troade": "Trôade (Alexandria Troas)", "tróade": "Trôade (Alexandria Troas)", "alexandria troas": "Trôade (Alexandria Troas)", "alexandria de troas": "Trôade (Alexandria Troas)",
        "miletus": "Mileto", "mileto": "Mileto", "assos": "Assos", "behramkale": "Assos",
        "zarephath": "Sarepta / Zarefate", "zarefate": "Sarepta / Zarefate", "sarepta": "Sarepta / Zarefate", "sarafand": "Sarepta / Zarefate", "tell jezer": "Gezer",
    }
    for alias, canonical in aliases.items():
        point = known.get(_key(canonical))
        if point:
            known[_key(alias)] = point

    map_points, unresolved = [], []
    stage_items = map_plan.get("route_stages") if isinstance(map_plan.get("route_stages"), list) else []
    combined_geography = []
    for stage_index, stage in enumerate(stage_items[:30], start=1):
        if isinstance(stage, dict) and stage.get("place"):
            explicit_order = stage.get("visit_order")
            if not (isinstance(explicit_order, int) and not isinstance(explicit_order, bool) and explicit_order > 0):
                explicit_order = stage_index if map_plan.get("map_type") in {"itinerary", "migration"} else None
            combined_geography.append({"place_name": stage.get("place"), "reference": stage.get("reference"),
                                       "note": stage.get("note"), "geographic_role": stage.get("geographic_role"), "visit_order": explicit_order})
    combined_geography.extend(geography_items[:20])
    contextual_references = []
    seen_point_ids = set()
    for item in combined_geography:
        name = _clean(item.get("place_name"), 150)
        if not name:
            continue
        geographic_role = _clean(item.get("geographic_role"), 40)
        if geographic_role in {"historical_reference", "symbolic_reference"}:
            contextual_references.append({"name": name, "reference": _clean(item.get("reference"), 100),
                                          "note": _clean(item.get("note"), 300), "geographic_role": geographic_role})
            continue
        point = known.get(_key(name))
        if point:
            if point.id not in seen_point_ids:
                seen_point_ids.add(point.id)
                map_points.append({"id": point.id, "name": point.name, "latitude": point.latitude,
                                   "longitude": point.longitude, "modern_name": getattr(point, "modern_name", None), "modern_region": getattr(point, "modern_region", None), "passage": _clean(item.get("reference"), 100) or point.passage,
                                   "note": _clean(item.get("note"), 300) or point.note,
                                   "location_confidence": point.location_confidence,
                                   "identification_basis": point.identification_basis,
                                   "uncertainty_radius_m": getattr(point, "uncertainty_radius_m", None),
                                   "visit_order": (item.get("visit_order") if isinstance(item.get("visit_order"), int) and not isinstance(item.get("visit_order"), bool) and item.get("visit_order") > 0 and point.location_confidence == "high" and not getattr(point, "uncertainty_radius_m", None) else None),
                                   "sources": [source.model_dump() for source in point.sources]})
        else:
            unresolved.append({"name": name, "reference": _clean(item.get("reference"), 100),
                               "note": _clean(item.get("note"), 300),
                               "status": "not_verified", "message": "Ainda não há coordenadas verificadas na base geográfica do aplicativo."})

    _enrich_map_points(map_points)

    # Só apresenta mapa quando há coordenadas de uma base editorial conhecida.
    geography = {
        "status": "available" if map_points else ("unverified" if unresolved else "no_places_identified"),
        "title": "Lugares relacionados ao estudo",
        "description": "Os marcadores usam coordenadas de uma base geográfica editorial. Pontos territoriais não são unidos por linhas; fronteiras e áreas de influência exigem camadas históricas específicas.",
        "route_is_schematic": bool(map_points) and not unresolved and map_plan.get("map_type") in {"itinerary", "migration"},

        "points": map_points,
        "walking_speed_kmh": WALKING_SPEED_KMH,
        "distance_notice": "Distâncias entre etapas são em linha reta entre os marcadores; o tempo a pé "
                           f"(~{WALKING_SPEED_KMH:.0f} km/h) é uma noção esquemática de deslocamento, "
                           "não o tempo histórico da viagem. O raio ao redor de um ponto indica "
                           "incerteza da identificação, não uma área levantada.",
        "historical_atlas": historical_atlas,
        "event_map": historical_atlas,
        "map_plan": map_plan,
        "unresolved_places": unresolved,
        "contextual_references": contextual_references,
        "notice": ("As coordenadas são aproximadas e não representam necessariamente o traçado histórico exato." if map_points else
                   "Não há, nesta versão, coordenadas geográficas verificadas para os lugares identificados. Por isso, não exibimos pinos nem inventamos uma localização. As informações abaixo são referências textuais, não um mapa preciso.")
    }
    if len(map_points) >= 2:
        geography["period"] = "Sequência geográfica ilustrativa; não constitui reconstrução de rota histórica."
    else:
        geography["period"] = "Sem rota geográfica validada"

    # Cenas são briefings editoriais, não imagens nem evidência histórica.
    visual_scenes = []
    for item in scenes[:12]:
        title = _clean(item.get("title"), 120)
        if not title:
            continue
        visual_scenes.append({
            "title": title,
            "caption": _clean(item.get("caption"), 300),
            "description": _clean(item.get("description"), 500),
            "reference": _clean(item.get("reference"), 100),
            "kind": _clean(item.get("kind"), 30) or "narrative",
            "image_brief": _clean(item.get("image_brief"), 700),
        })

    return {"infographic": positions,
            "timeline": timeline, "geography": geography, "visual_scenes": visual_scenes}
