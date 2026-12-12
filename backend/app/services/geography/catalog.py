from app.schemas.geography import BiblicalRoute, MapPoint, MapSource

def _ordered_point(point: MapPoint, order: int) -> MapPoint:
    """Anota a ordem narrativa sem afirmar um traçado físico entre os pontos."""
    return point.model_copy(update={"visit_order": order})


# Coordenadas modernas aproximadas. A linha da rota é esquemática, não uma reconstrução
# de estradas antigas. A cronologia é aproximada e pode variar entre pesquisadores.
PAUL_FIRST_JOURNEY = BiblicalRoute(
    id="paul-first-journey",
    title="Primeira viagem missionária de Paulo",
    description="Primeiras visitas narradas na primeira viagem missionária (Atos 13–14). A numeração segue a ordem do relato; o retorno por cidades já visitadas não é repetido. Os pontos não são ligados por uma linha de rota.",
    period="Aproximadamente 46–48 d.C. (datação discutida)",
    passage_references=["Atos 13", "Atos 14"],
    route_is_schematic=False,
    points=[
        _ordered_point(MapPoint(id="antioch-syria", name="Antioquia da Síria", modern_name="Antakya", modern_region="Província de Hatay, sul da Turquia", latitude=36.2021, longitude=36.1600, passage="Atos 11:19–26; 13:1–3; 14:26–28; 15:22–41", note="Centro importante da comunidade cristã primitiva e capital do reino selêucida em parte do período helenístico. A identificação com Antakya é bem estabelecida; não confundir com Antioquia da Pisídia nem com outras cidades homônimas.", location_confidence="high", sources=[{"label":"Oxford University Press – Antioch on the Orontes","url":"https://academic.oup.com/book/41960/chapter-abstract/355227856","note":"Identifica a cidade antiga com Antakya e descreve sua fundação por Seleuco I e seu papel como capital selêucida."},{"label":"Cambridge University Press – Antioch and the Seleucid Kingdom","url":"https://assets.cambridge.org/97811089/40375/excerpt/9781108940375_excerpt.pdf","note":"Estudo acadêmico sobre a fundação em 300 a.C. e a evolução do papel político da cidade."}]), 1),
        _ordered_point(MapPoint(id="seleucia", name="Selêucia", modern_name="Çevlik, perto de Samandağ", modern_region="Província de Hatay, sul da Turquia", latitude=36.1280, longitude=35.9290, passage="Atos 13:4", note="Porto de Antioquia da Síria, de onde Paulo e Barnabé navegaram para Chipre. Trata-se de Selêucia Pieria, não de Selêucia no Tigre ou de outras cidades homônimas.", location_confidence="high", sources=[{"label":"Oxford University Press – Seleucia Pieria","url":"https://academic.oup.com/book/41960/chapter-abstract/355229147","note":"Identifica o porto antigo na região de Çevlik, perto de Samandağ, e seu vínculo com Antioquia."},{"label":"Pleiades – Seleucia Pieria","url":"https://pleiades.stoa.org/places/658483","note":"Gazetteer acadêmico com identificação e coordenadas do sítio."}]), 2),
        _ordered_point(MapPoint(id="salamis", name="Salamina", latitude=35.1856, longitude=33.9020, passage="Atos 13:5", note="Pregaram nas sinagogas.", location_confidence="high"), 3),
        _ordered_point(MapPoint(id="paphos", name="Pafos", latitude=34.7754, longitude=32.4245, passage="Atos 13:6–12", note="Encontro com o procônsul Sérgio Paulo e Elimas.", location_confidence="high"), 4),
        _ordered_point(MapPoint(id="perga", name="Perge", latitude=36.9614, longitude=30.8520, passage="Atos 13:13; 14:25", note="João Marcos retorna a Jerusalém.", location_confidence="high"), 5),
        _ordered_point(MapPoint(id="pisidian-antioch", name="Antioquia da Pisídia", latitude=38.2960, longitude=31.1900, passage="Atos 13:14–52", note="Paulo anuncia na sinagoga.", location_confidence="approximate"), 6),
        _ordered_point(MapPoint(id="iconium", name="Icônio", latitude=37.8714, longitude=32.4846, passage="Atos 14:1–6", note="Pregação e oposição.", location_confidence="high"), 7),
        _ordered_point(MapPoint(id="lystra", name="Listra", latitude=37.5774, longitude=32.4430, passage="Atos 14:8–20", note="Cura de um homem e oposição posterior.", location_confidence="approximate"), 8),
        _ordered_point(MapPoint(id="derbe", name="Derbe", latitude=37.3650, longitude=33.0330, passage="Atos 14:20–21", note="Anúncio do evangelho e formação de discípulos.", location_confidence="approximate"), 9),
    ],
)



# Centros históricos associados à monarquia unida. São pontos de referência,
# não polígonos de fronteira nem prova de administração direta.
UNITED_MONARCHY_CONTEXT = BiblicalRoute(
    id="united-monarchy-context",
    title="Centros e regiões da monarquia unida",
    description="Mapa contextual de localidades associadas aos reinados de Davi e Salomão. Os marcadores indicam centros e regiões de referência; não representam fronteiras políticas exatas nem domínio administrativo uniforme.",
    period="Monarquia unida — cronologia aproximada e debatida",
    passage_references=["2 Samuel 5–10", "1 Crônicas 18–20", "1 Reis 4", "1 Reis 9–10"],
    route_is_schematic=False,
    points=[
        MapPoint(id="jerusalem", name="Jerusalém", latitude=31.7780, longitude=35.2354, passage="2 Samuel 5; 1 Reis 2–3", note="Capital política e religiosa da monarquia.", location_confidence="high"),
        MapPoint(id="hebron", name="Hebrom", latitude=31.5326, longitude=35.0998, passage="2 Samuel 2:1–4; 5:1–5", note="Centro do governo inicial de Davi sobre Judá.", location_confidence="high"),
        MapPoint(id="gath", name="Gate", latitude=31.7043, longitude=34.8456, passage="2 Samuel 8:1; 1 Crônicas 18:1", note="Cidade filisteia associada aos conflitos com Davi; identificação arqueológica geralmente relacionada a Tell es-Safi.", location_confidence="approximate"),
        MapPoint(id="rabbah", name="Rabá dos amonitas", latitude=31.9516, longitude=35.9239, passage="2 Samuel 10–12; 1 Crônicas 19–20", note="Capital amonita, correspondente à região da atual Amã.", location_confidence="high"),
        MapPoint(id="damascus", name="Damasco", latitude=33.5138, longitude=36.2765, passage="2 Samuel 8:5–6; 1 Crônicas 18:5–6", note="Centro arameu relacionado às campanhas de Davi.", location_confidence="high"),
        MapPoint(id="hamath", name="Hamate", latitude=35.1318, longitude=36.7578, passage="2 Samuel 8:9–10; 1 Reis 8:65", note="Reino ao norte, relacionado às fronteiras e relações diplomáticas da monarquia.", location_confidence="approximate"),
        MapPoint(id="ezion-geber", name="Eziom-Geber", latitude=29.5461, longitude=34.9708, passage="1 Reis 9:26; 2 Crônicas 8:17", note="Porto associado às expedições marítimas no reinado de Salomão; identificação arqueológica e localização exata são debatidas.", location_confidence="disputed"),
        MapPoint(id="gaza", name="Gaza", latitude=31.5017, longitude=34.4668, passage="1 Reis 4:24", note="Referência ao limite ocidental da esfera de influência descrita no reinado de Salomão.", location_confidence="high"),
        MapPoint(id="tiphsah", name="Tifsa", latitude=35.1150, longitude=38.0000, passage="1 Reis 4:24", note="Limite setentrional/oriental da esfera descrita; a identificação exata da Tifsa mencionada é debatida.", location_confidence="disputed"),
    ],
)



# Base editorial para classificar a origem da identificação de cada ponto.
# A classificação descreve a base da identificação moderna, não a historicidade
# de todos os episódios bíblicos associados ao lugar.
IDENTIFICATION_BASIS_BY_POINT = {
    "antioch-syria": "archaeological_identification", "seleucia": "archaeological_identification",
    "salamis": "archaeological_identification", "paphos": "archaeological_identification",
    "perga": "archaeological_identification", "pisidian-antioch": "archaeological_identification",
    "iconium": "academic_consensus", "lystra": "scholarly_hypothesis", "derbe": "scholarly_hypothesis",
    "jerusalem": "archaeological_identification", "hebron": "archaeological_identification",
    "gath": "archaeological_identification", "rabbah": "archaeological_identification",
    "damascus": "academic_consensus", "hamath": "archaeological_identification",
    "ezion-geber": "scholarly_hypothesis", "gaza": "archaeological_identification",
    "tiphsah": "scholarly_hypothesis",
    "ur-of-chaldeans": "academic_consensus", "haran": "academic_consensus",
    "shechem": "archaeological_identification", "bethel": "scholarly_hypothesis",
    "pi-ramesses": "archaeological_identification", "kadesh-barnea": "scholarly_hypothesis",
    "bethlehem": "archaeological_identification", "nazareth": "archaeological_identification",
    "jericho": "archaeological_identification", "capernaum": "archaeological_identification",
    "canah-galilee": "local_tradition", "bethany": "ancient_historical_source",
    "nineveh": "archaeological_identification", "mosul": "regional_marker",
    "egypt-delta": "regional_marker", "negev": "regional_marker",
    "joppa": "archaeological_identification", "beersheba": "archaeological_identification",
    "gerar": "scholarly_hypothesis", "mahanaim": "scholarly_hypothesis",
    "penuel": "scholarly_hypothesis", "dothan": "archaeological_identification",
    "mount-nebo": "religious_tradition", "plains-of-moab": "regional_marker",
    "shittim-region": "scholarly_hypothesis", "jordan-jericho": "regional_marker",
    "hazor": "archaeological_identification", "lachish": "archaeological_identification",
    "shiloh": "archaeological_identification", "gibeon": "archaeological_identification",
    "ramah-benjamin": "scholarly_hypothesis", "mizpah-benjamin": "scholarly_hypothesis",
    "gibeah-saul": "scholarly_hypothesis", "zorah": "archaeological_identification",
    "eshtaol": "scholarly_hypothesis", "beth-shemesh": "archaeological_identification",
    "debir": "scholarly_hypothesis", "mount-tabor": "academic_consensus",
    "taanach": "archaeological_identification", "megiddo": "archaeological_identification",
    "jezreel": "archaeological_identification", "harod-spring": "scholarly_hypothesis",
    "en-gedi": "archaeological_identification", "azekah": "archaeological_identification",
    "socoh-shefelah": "scholarly_hypothesis", "gilead-region": "regional_marker",
    "jabesh-gilead": "scholarly_hypothesis", "keilah": "scholarly_hypothesis",
    "gezer": "archaeological_identification", "samaria": "archaeological_identification",
    "dan": "archaeological_identification", "babylon": "archaeological_identification",
    "tirzah": "scholarly_hypothesis", "mount-carmel": "regional_marker",
    "zarephath": "archaeological_identification", "susa": "archaeological_identification",
    "ecbatana": "archaeological_identification", "mount-gerizim": "archaeological_identification",
    "daniel-tomb-susa-tradition": "local_tradition",
    "alexandria-egypt": "archaeological_identification", "ptolemais-acre": "archaeological_identification",
    "caesarea-maritima": "archaeological_identification", "qumran": "archaeological_identification",
    "masada": "archaeological_identification", "herodium": "archaeological_identification",
    "machaerus": "ancient_historical_source",
    "neapolis-macedonia": "archaeological_identification", "philippi": "archaeological_identification",
    "amphipolis": "archaeological_identification", "apollonia-macedonia": "archaeological_identification",
    "thessalonica": "archaeological_identification", "berea": "academic_consensus",
    "athens": "archaeological_identification", "corinth": "archaeological_identification",
    "cenchreae": "archaeological_identification", "ephesus": "archaeological_identification",
    "samothrace": "academic_consensus", "alexandria-troas": "archaeological_identification",
    "miletus": "archaeological_identification", "assos": "archaeological_identification",
    "mitylene": "academic_consensus", "chios": "academic_consensus", "samos": "academic_consensus",
    "cos": "academic_consensus", "rhodes": "academic_consensus", "patara": "archaeological_identification",
    "tyre": "archaeological_identification", "sidon": "archaeological_identification",
    "myra": "archaeological_identification", "cnidus": "archaeological_identification",
    "salmone": "scholarly_hypothesis", "fair-havens": "scholarly_hypothesis",
    "cauda": "scholarly_hypothesis", "malta": "regional_marker",
    "syracuse": "archaeological_identification", "rhegium": "archaeological_identification",
    "puteoli": "archaeological_identification", "appii-forum": "scholarly_hypothesis",
    "three-taverns": "scholarly_hypothesis", "rome": "archaeological_identification",
    "smyrna": "archaeological_identification", "pergamon": "archaeological_identification",
    "thyatira": "archaeological_identification", "sardis": "archaeological_identification",
    "philadelphia-asia": "archaeological_identification", "laodicea": "archaeological_identification",
    "patmos": "academic_consensus",
}

CURATED_MAP_SOURCES = {
    "jericho": [
        {"label": "Kennedy, The Bronze Age Destruction of Jericho, Archaeology, and the Book of Joshua (2023)",
         "url": "https://www.mdpi.com/2077-1444/14/6/796",
         "note": "Revisa a identificação de Tell es-Sultan com Jericó e distingue essa identificação do debate sobre a data e a relação entre destruição arqueológica e narrativa de Josué.",
         "source_type": "academic_research", "evidence_role": "supports_location"},
    ],
    "kadesh-barnea": [
        {"label": "Israel Antiquities Authority – Excavations at Kadesh Barnea (Tell el-Qudeirat), 1976–1982",
         "url": "https://publications.iaa.org.il/iaareports/44/",
         "note": "Relatório oficial das escavações no sítio identificado como Cades-Barneia; documenta a identificação adotada na publicação, sem eliminar propostas alternativas.",
         "source_type": "archaeology", "evidence_role": "supports_location"},
        {"label": "Biblical Archaeology Society – Tell el-Qudeirat (Kadesh Barnea)",
         "url": "https://biblical-archaeology.org/en/locations/tell-el-qudeirat-kadesh-barnea/",
         "note": "Resume a proposta de identificação e registra a existência de alternativas como Ein Qadis.",
         "source_type": "academic_research", "evidence_role": "alternative_hypothesis"},
    ],
    "mahanaim": [
        {"label": "Finkelstein e Ornan – An Israelite Residency at Mahanaim in Transjordan? (Tel Aviv, 2024)",
         "url": "https://doi.org/10.1080/03344355.2024.2385148",
         "note": "Artigo acadêmico revisado por pares que argumenta pela identificação de Tall adh-Dhahab al-Gharbi com Mahanaim; a interpretação arqueológica deve permanecer associada ao debate apresentado no estudo.",
         "source_type": "academic_research", "evidence_role": "supports_location"},
    ],
    "penuel": [
        {"label": "Finkelstein e Ornan – An Israelite Residency at Mahanaim in Transjordan? (Tel Aviv, 2024)",
         "url": "https://doi.org/10.1080/03344355.2024.2385148",
         "note": "O artigo discute os dois tells de Tulul adh-Dhahab e a identificação do tell oriental com Penuel; trata-se de proposta acadêmica, não de consenso absoluto.",
         "source_type": "academic_research", "evidence_role": "alternative_hypothesis"},
    ],
    "mount-nebo": [
        {"label": "Department of Antiquities of Jordan – Shrine of the Prophet Moses, Mount Nebo",
         "url": "https://biblical.visitjordan.com/en/BiblicalSite/80",
         "note": "Registra a tradição de veneração de Moisés no monte e testemunhos de peregrinação cristã desde o século IV; Deuteronômio, porém, afirma que o local da sepultura é desconhecido.",
         "source_type": "modern_reference", "evidence_role": "documents_tradition"},
        {"label": "Judd, Gregoricka e Foran – The monastic mosaic at Mount Nebo, Jordan (Antiquity, 2019)",
         "url": "https://www.cambridge.org/core/journals/antiquity/article/monastic-mosaic-at-mount-nebo-jordan-biogeochemical-and-epigraphical-evidence-for-diverse-origins/BDBDA76294E5D7E2A20DC8F0DCA77AAE",
         "note": "Estudo arqueológico e epigráfico que documenta o mosteiro bizantino e sua associação histórica com Moisés e a peregrinação cristã.",
         "source_type": "academic_research", "evidence_role": "documents_tradition"},
    ],
    "canah-galilee": [
        {"label": "Ariel – The Coins, in Cana of Galilee: Excavations at Karm er-Ras (IAA Reports 75, 2025)",
         "url": "https://www.academia.edu/143320706/Ariel_D_T_2025_The_Coins_In_Cana_of_Galilee_Excavations_at_Karm_er_Ras_IAA_Reports_75_",
         "note": "Registra a tradição de peregrinação que favoreceu Kafr Kanna e apresenta Khirbet Qana e Karm er-Ras como alternativas debatidas; não permite tratar Kafr Kanna como identificação indiscutível.",
         "source_type": "academic_research", "evidence_role": "documents_tradition"},
        {"label": "The Oxford Handbook of the Archaeology of the Gospels – Survey and Identification of Sites",
         "url": "https://api.pageplace.de/preview/DT0400.9780199369058_A35646659/preview-9780199369058_A35646659.pdf",
         "note": "Resume o debate histórico entre Kafr Kanna, Khirbet Qana e Ain Kanah, incluindo a associação de Kafr Kanna à tradição eclesiástica.",
         "source_type": "academic_research", "evidence_role": "alternative_hypothesis"},
    ],
    "bethany": [
        {"label": "Jerome Murphy-O'Connor – The Holy Land: An Oxford Archaeological Guide",
         "url": "https://ndl.ethernet.edu.et/bitstream/123456789/52968/1/18.Murphy-O%E2%80%99Connor.pdf",
         "note": "Guia arqueológico identifica Bethany com al-Eizariya por distância, topografia e continuidade do nome; documenta testemunhos de Eusebius e peregrinos cristãos antigos. A localização do povoado não comprova a identidade de uma tumba específica.",
         "source_type": "academic_research", "evidence_role": "supports_location"},
    ],
}

def _classify_source(source: MapSource) -> MapSource:
    """Classificação editorial inicial baseada na identidade e na descrição da fonte."""
    label = source.label.casefold()
    url = source.url.casefold()
    note = (source.note or "").casefold()
    source_type = source.source_type
    if source_type == "not_classified":
        if "chabad.org" in url:
            source_type = "local_tradition"
        elif any(token in url for token in ("biblegateway.com/passage", "bible.com", "sefaria.org")):
            source_type = "biblical_text"
        elif any(token in url for token in ("unesco.org", "iaa.org.il", "doa.gov.jo", "parks.org.il", "ngsba.org")):
            source_type = "archaeology"
        elif any(token in url for token in ("pleiades.stoa.org", "getty.edu", "imperium.ahlfeldt", "gazetteer.dainst", "openbible.info", "biblemapatlas.org", "scriptoria.digital", "chre.ashmus.ox.ac.uk")):
            source_type = "modern_reference"
        elif any(token in url for token in ("doi.org", "academic.oup.com", "cambridge.org", "mdpi.com", "jstor.org", "tandfonline.com", "peeters-leuven", "cris.tau.ac.il", "ariel.ac.il", "academia.edu", "bibelwissenschaft.de", "pmc.ncbi.nlm.nih.gov", "iranicaonline.org", "grisda.org")):
            source_type = "academic_research"
        elif any(token in url for token in ("biblia.com", "classic.biblegateway.com", "library.biblicalarchaeology.org", "jcuenod.github.io/obbd", "biblegateway.com/resources", "loc.gov", "theoldworldatlas.com", "mappingancientathens.org", "silver.kbr.be", "levantineceramics.org", "biblical-archaeology.org")):
            source_type = "modern_reference"
        elif "die-bibel.de" in url:
            source_type = "academic_research"
        elif "ascsa.edu.gr" in url:
            source_type = "academic_research"
        elif "paths-erc.eu" in url:
            source_type = "academic_research"
        elif "biblical.visitjordan.com" in url:
            source_type = "modern_reference"
        elif any(token in label for token in ("oxford", "cambridge", "journal", "university", "archaeology", "arqueológ")):
            source_type = "academic_research"
    evidence_role = source.evidence_role
    if evidence_role == "not_assessed":
        if any(token in note for token in ("tradição", "peregrina", "traditionally", "pilgrim")):
            evidence_role = "documents_tradition"
        elif any(token in note for token in ("alternativa", "alternative", "proposta", "proposed", "debate", "discut", "questiona")):
            evidence_role = "alternative_hypothesis"
        elif any(token in note for token in ("contexto histórico", "papel político", "desenvolvimento", "fundação", "historical context", "diferenças topográficas", "análise das referências", "discute a relação", "revisa o debate", "contextualiza", "importância política", "papel da cidade", "história arqueológica", "evolução do papel")):
            evidence_role = "supports_historical_context"
        elif any(token in note for token in ("identifica", "identificação", "localiza", "coordenadas", "sítio", "cidade antiga", "ancient city", "location", "referência geográfica", "resumo da identificação", "síntese arqueológica", "escavações", "registro geográfico", "descreve a fundação", "documenta a localização", "relação com a atual", "associa", "registra", "relaciona", "posição", "posição", "escala", "sequência", "porto", "mapa", "referências bíblicas", "complexo arqueológico", "site", "gazetteer")):
            evidence_role = "supports_location"
        elif any(token in label for token in ("gass,", "kennedy, the geology")):
            evidence_role = "supports_historical_context"
        elif any(token in label for token in ("israel nature and parks", "unesco", "bible map atlas", "scriptoria")):
            evidence_role = "supports_location"
    return source.model_copy(update={"source_type": source_type, "evidence_role": evidence_role})


def _enrich_point(point: MapPoint) -> MapPoint:
    basis = point.identification_basis
    if basis == "not_assessed":
        basis = IDENTIFICATION_BASIS_BY_POINT.get(point.id, "not_assessed")
    existing_sources = [_classify_source(source) for source in point.sources]
    existing_urls = {source.url for source in existing_sources}
    extra_sources = [
        _classify_source(MapSource(**source))
        for source in CURATED_MAP_SOURCES.get(point.id, [])
        if source["url"] not in existing_urls
    ]
    return point.model_copy(update={
        "identification_basis": basis,
        "sources": [*existing_sources, *extra_sources],
    })


def list_routes():
    routes = [PAUL_FIRST_JOURNEY, PAUL_MACEDONIA_ACHAIA_CONTEXT, PAUL_THIRD_JOURNEY, PAUL_VOYAGE_TO_ROME, SEVEN_CHURCHES_REVELATION, PATRIARCHS_FAMILY_CONTEXT, EXODUS_CONTEXT, JUDGES_CONTEXT, EXILE_CONTEXT, JESUS_EARLY_LIFE_CONTEXT, JESUS_MINISTRY_CONTEXT, UNITED_MONARCHY_CONTEXT, PERSIAN_RETURN_CONTEXT, HELLENISTIC_CENTERS_CONTEXT, HERODIAN_JUDEA_CONTEXT, JOSHUA_ENTRY_CONTEXT]
    return [
        route.model_copy(update={"points": [_enrich_point(point) for point in route.points]})
        for route in routes
    ]


def get_route(route_id: str):
    return next((route for route in list_routes() if route.id == route_id), None)


# Catálogo compartilhado de localidades bíblicas com equivalências modernas.
# Coordenadas de sítios/cidades identificáveis; regiões amplas usam marcador simbólico
# e nunca devem ser interpretadas como ponto exato de chegada ou fronteira.
BIBLICAL_PLACES = [
    MapPoint(id="ur-of-chaldeans", name="Ur dos caldeus", modern_name="Tell el-Muqayyar",
             modern_region="Sul do Iraque", latitude=30.9626, longitude=46.1031,
             passage="Gênesis 11:28,31; 15:7",
             note="Identificação tradicional amplamente utilizada de Ur dos caldeus com o sítio de Tell el-Muqayyar. A identificação do sítio antigo não comprova, por si só, todos os detalhes biográficos da narrativa patriarcal.",
             location_confidence="approximate", identification_basis="religious_tradition"),
    MapPoint(id="haran", name="Harã", modern_name="Harran",
             modern_region="Província de Şanlıurfa, Turquia", latitude=36.8641, longitude=39.0318,
             passage="Gênesis 11:31–32; 12:4–5",
             note="Identificação geográfica bem estabelecida na região de Harran.",
             location_confidence="high"),
    MapPoint(id="shechem", name="Siquém", modern_name="Tell Balata / região de Nablus",
             modern_region="Cisjordânia", latitude=32.2132, longitude=35.2820,
             passage="Gênesis 12:6–7; Josué 24:1",
             note="Identificação associada ao sítio de Tell Balata, junto à atual Nablus.",
             location_confidence="high"),
    MapPoint(id="bethel", name="Betel", modern_name="Beitin (identificação proposta)",
             modern_region="Cisjordânia", latitude=31.9300, longitude=35.2300,
             passage="Gênesis 12:8; 13:3",
             note="Identificação arqueológica e relação com Ai são debatidas; marcador regional aproximado.",
             location_confidence="disputed", identification_basis="scholarly_hypothesis"),
    MapPoint(id="pi-ramesses", name="Ramessés / Pi-Ramessés", modern_name="Qantir",
             modern_region="Delta oriental do Nilo, província de Sharqia, Egito", latitude=30.7980, longitude=31.8350,
             passage="Gênesis 47:11; Êxodo 1:11; 12:37; Números 33:3–5",
             note="Qantir é a identificação arqueológica amplamente aceita para Pi-Ramessés, embora a identificação do topônimo bíblico em cada passagem e a cronologia do Êxodo sejam questões distintas. Coordenadas do Getty Thesaurus of Geographic Names (TGN 7033028).",
             location_confidence="approximate"),
    MapPoint(id="kadesh-barnea", name="Cades-Barneia", modern_name="Tell el-Qudeirat (identificação proposta)",
             modern_region="Nordeste da península do Sinai, Egito", latitude=30.6540, longitude=34.4376,
             passage="Números 13:26; 20:1; Deuteronômio 1:2",
             note="Tell el-Qudeirat é uma identificação arqueológica proposta para Cades-Barneia. O ponto representa o sítio candidato, não certeza absoluta sobre todos os relatos bíblicos.",
             location_confidence="disputed"),
    MapPoint(id="jerusalem", name="Jerusalém", modern_name="Jerusalém",
             modern_region="Israel / Jerusalém", latitude=31.7780, longitude=35.2354,
             passage="Lucas 2:22–38, 41–50; Mateus 21",
             note="Cidade identificada de forma segura; o marcador não representa limites políticos antigos.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Referência geográfica para Jerusalém no contexto das viagens e da comunidade cristã primitiva."}]),
    MapPoint(id="bethlehem", name="Belém", modern_name="Belém (Bethlehem)",
             modern_region="Cisjordânia", latitude=31.7054, longitude=35.2024,
             passage="Miqueias 5:2; Mateus 2:1; Lucas 2:4–7",
             note="Identificação tradicional e histórica da cidade associada ao nascimento de Jesus.",
             location_confidence="high"),
    MapPoint(id="nazareth", name="Nazaré", modern_name="Nazareth",
             modern_region="Distrito Norte, Israel", latitude=32.6996, longitude=35.3035,
             passage="Mateus 2:23; Lucas 1:26; 2:39–51",
             note="Localidade associada à infância e criação de Jesus.",
             location_confidence="high"),
    MapPoint(id="jericho", name="Jericó", modern_name="Tell es-Sultan / Jericho",
             modern_region="Cisjordânia", latitude=31.8715, longitude=35.4444,
             passage="Josué 6; Lucas 19:1",
             note="Tell es-Sultan é um dos principais sítios arqueológicos associados à antiga Jericó.",
             location_confidence="high"),
    MapPoint(id="capernaum", name="Cafarnaum", modern_name="Kfar Nahum (Capernaum)",
             modern_region="Margem noroeste do mar da Galileia, Israel", latitude=32.8803, longitude=35.5753,
             passage="Mateus 4:13; Marcos 1:21; João 6:24",
             note="Sítio arqueológico identificado na margem do mar da Galileia.",
             location_confidence="high"),
    MapPoint(id="canah-galilee", name="Caná da Galileia", modern_name="Kafr Kanna (identificação tradicional)",
             modern_region="Galileia, Israel", latitude=32.7460, longitude=35.3420,
             passage="João 2:1–11; 4:46",
             note="Kafr Kanna é identificação tradicional; outras propostas para Caná existem.",
             location_confidence="disputed"),
    MapPoint(id="bethany", name="Betânia", modern_name="Al-Eizariya (identificação tradicional)",
             modern_region="Arredores de Jerusalém, Cisjordânia", latitude=31.7717, longitude=35.2632,
             passage="João 11:1; 12:1",
             note="Identificação tradicional a leste de Jerusalém, perto do monte das Oliveiras.",
             location_confidence="high"),
    MapPoint(id="nineveh", name="Nínive", modern_name="Kuyunjik e Nebi Yunus",
             modern_region="Mossul, norte do Iraque", latitude=36.3590, longitude=43.1520,
             passage="Jonas 1:2; 3:3; Naum 1–3",
             note="Antiga cidade assíria na margem oriental do Tigre, junto à atual Mossul.",
             location_confidence="high"),
    MapPoint(id="mosul", name="Região de Mossul", modern_name="Mosul",
             modern_region="Norte do Iraque", latitude=36.3350, longitude=43.1189,
             passage="Contexto geográfico de Nínive",
             note="Cidade moderna vizinha ao sítio arqueológico de Nínive; não deve ser confundida com a cidade antiga.",
             location_confidence="high"),
    MapPoint(id="egypt-delta", name="Egito (região de destino)", modern_name="Delta oriental do Nilo",
             modern_region="Norte do Egito", latitude=30.9000, longitude=31.2000,
             passage="Gênesis 12:10–20; Mateus 2:13–15",
             note="Região ampla e ilustrativa. Os relatos não identificam a cidade ou o ponto exato de chegada.",
             location_confidence="symbolic"),
    MapPoint(id="negev", name="Neguebe", modern_name="Deserto do Negev",
             modern_region="Sul de Israel", latitude=30.8500, longitude=34.8000,
             passage="Gênesis 12:9; 13:1",
             note="Região geográfica ampla ao sul da serra central.",
             location_confidence="approximate"),
    MapPoint(id="joppa", name="Jope", modern_name="Jaffa, Tel Aviv",
             modern_region="Costa mediterrânea de Israel", latitude=32.0530, longitude=34.7500,
             passage="Jonas 1:3; Atos 9:36",
             note="Antigo porto associado à atual Jaffa.",
             location_confidence="high"),
    MapPoint(id="beersheba", name="Berseba", modern_name="Tel Be'er Sheva (sítio antigo)",
             modern_region="Distrito Sul, Israel", latitude=31.2445, longitude=34.8408,
             passage="Gênesis 21:31–33; 22:19; 26:23–33; 28:10",
             note="Tel Be'er Sheva é o sítio arqueológico associado à antiga Berseba; a cidade moderna se expandiu em área próxima.",
             location_confidence="high"),
    MapPoint(id="gerar", name="Gerar", modern_name="Tell Haror (identificação proposta)",
             modern_region="Noroeste do Neguebe, Israel", latitude=31.3670, longitude=34.5900,
             passage="Gênesis 10:19; 20:1–2; 26:1, 6",
             note="Tell Haror é uma identificação arqueológica proposta para Gerar; o marcador representa o sítio candidato, não certeza absoluta.",
             location_confidence="disputed"),
    MapPoint(id="mahanaim", name="Mahanaim", modern_name="Tulul adh-Dhahab (tell ocidental; identificação proposta)",
             modern_region="Vale do Jaboque, Jordânia", latitude=32.1050, longitude=35.6800,
             passage="Gênesis 32:2–3; Josué 13:26, 30; 2 Samuel 2:8",
             note="A identificação com o tell ocidental de Tulul adh-Dhahab é uma proposta acadêmica; localização permanece discutida.",
             location_confidence="disputed"),
    MapPoint(id="penuel", name="Peniel / Penuel", modern_name="Tulul adh-Dhahab (tell oriental; identificação proposta)",
             modern_region="Vale do Jaboque, Jordânia", latitude=32.1020, longitude=35.6860,
             passage="Gênesis 32:30–31; Juízes 8:8–17; 1 Reis 12:25",
             note="Tell edh-Dhahab esh-Sharqi é frequentemente proposto como Penuel; trata-se de identificação debatida, não definitiva.",
             location_confidence="disputed"),
    MapPoint(id="dothan", name="Dotã", modern_name="Tell Dothan",
             modern_region="Norte da Cisjordânia, próximo a Jenin", latitude=32.4128, longitude=35.2386,
             passage="Gênesis 37:17; 2 Reis 6:13",
             note="Tell Dothan é amplamente identificado com a cidade bíblica; sítio arqueológico escavado.",
             location_confidence="high"),
    MapPoint(id="mount-nebo", name="Monte Nebo", modern_name="Jebel Neba / Ras Siyagha (tradição local)",
             modern_region="Governadoria de Madaba, Jordânia", latitude=31.7683, longitude=35.7253,
             passage="Números 27:12; Deuteronômio 32:49; 34:1",
             note="Monte associado à tradição da visão de Moisés sobre a terra. A identificação tradicional é antiga; a relação exata entre Nebo, Pisga e os cumes vizinhos tem discussão acadêmica.",
             location_confidence="approximate", identification_basis="religious_tradition"),
    MapPoint(id="plains-of-moab", name="Planícies de Moabe", modern_name="Vale do Jordão, margem oriental (região ampla)",
             modern_region="Região de Balqa, Jordânia", latitude=31.7700, longitude=35.5500,
             passage="Números 22:1; 33:48–50; Deuteronômio 34:1",
             note="Região de acampamento indicada pelo texto como situada junto ao Jordão, em frente a Jericó. O marcador é regional e não representa um acampamento ou limite exato.",
             location_confidence="symbolic"),
    MapPoint(id="shittim-region", name="Sitim / Abel-Sitim (região)",
             modern_name="Área das propostas Tell el-Hammam / Tell el-Kefrein",
             modern_region="Vale do Jordão oriental, Jordânia", latitude=31.8500, longitude=35.6600,
             passage="Números 25:1; 33:49; Josué 2:1; 3:1",
             note="Sitim é o ponto de partida de Israel antes da travessia. A identificação moderna não é definitiva: Tell el-Hammam e Tell el-Kefrein são propostas concorrentes. O marcador representa a região das propostas, não um sítio confirmado.",
             location_confidence="disputed",
             sources=[{"label":"Cambridge University Press – The Transjordanian Vanguard","url":"https://www.cambridge.org/core/services/aop-cambridge-core/content/view/70D1A555DBC3B5EF509EE67F72279259/9781108480895c4_62-78.pdf","note":"Discute a relação narrativa entre as planícies de Moabe, Sitim e a conquista, destacando questões de reconstrução."},
                      {"label":"WiBiLex – Schittim / Abel-Schittim","url":"https://www.odb.bibelwissenschaft.de/ortsnamen/ortsname.php?n=1110","note":"Registra propostas concorrentes para a localização e ressalta que a identificação não pode ser considerada definitiva."}]),
    MapPoint(id="jordan-jericho", name="Rio Jordão (trecho diante de Jericó)",
             modern_name="Rio Jordão", modern_region="Vale do Jordão, entre Jordânia e Cisjordânia",
             latitude=31.8700, longitude=35.5500,
             passage="Josué 1:2; 3:1–17; 4:1–24",
             note="O rio é a barreira geográfica da travessia. O marcador é apenas regional, diante de Jericó; o ponto exato da travessia não é fixado aqui.",
             location_confidence="approximate",
             sources=[{"label":"Números 33:48–49; Josué 3–4","url":"https://www.biblegateway.com/passage/?search=Numbers%2033%3A48-49%3B%20Joshua%203-4&version=KJV","note":"Referências bíblicas que situam o acampamento nas planícies de Moabe e narram a aproximação e travessia do Jordão."}]),
    MapPoint(id="hazor", name="Hazor", modern_name="Tel Hazor",
             modern_region="Alta Galileia, norte de Israel", latitude=33.0170, longitude=35.5690,
             passage="Josué 11:1–13; 12:19; Juízes 4:2",
             note="Tel Hazor é identificado com a antiga Hazor; importante centro cananeu da Idade do Bronze e sítio arqueológico extensamente escavado.",
             location_confidence="high"),
    MapPoint(id="lachish", name="Laquis", modern_name="Tel Lachish / Tell ed-Duweir",
             modern_region="Sefelá, sul de Israel", latitude=31.5652, longitude=34.8486,
             passage="Josué 10:3–5, 31–32; 12:11; 2 Reis 18:14",
             note="Identificação de Tell ed-Duweir com Laquis é amplamente aceita. A cidade teve fases cananeias e judaítas; sua inclusão em Josué não resolve, por si só, a cronologia da conquista.",
             location_confidence="high"),
    MapPoint(id="shiloh", name="Siló", modern_name="Khirbet Seilun / Tel Shiloh",
             modern_region="Região montanhosa central, Cisjordânia", latitude=32.0550, longitude=35.2900,
             passage="Josué 18:1; 1 Samuel 1–4; Juízes 21:19",
             note="Identificação de Khirbet Seilun com Siló é amplamente utilizada; centro cultual associado ao período pré-monárquico.",
             location_confidence="high"),
    MapPoint(id="gibeon", name="Gibeão", modern_name="Al-Jib (identificação tradicional)",
             modern_region="Noroeste de Jerusalém, Cisjordânia", latitude=31.8470, longitude=35.1830,
             passage="Josué 9–10; 2 Samuel 2:12–17",
             note="Al-Jib é geralmente identificado com Gibeão, apoiado por achados epigráficos e arqueológicos.",
             location_confidence="high"),
    MapPoint(id="ramah-benjamin", name="Ramá de Benjamim", modern_name="Er-Ram / Al-Ram",
             modern_region="Norte de Jerusalém, Cisjordânia", latitude=31.85434, longitude=35.23161,
             passage="Juízes 4:5; 19:13; 1 Samuel 1:1, 19; 7:17; 8:4; 9:5–10:2",
             note="Er-Ram é amplamente identificado com Ramá de Benjamim. A associação de Ramathaim-Zofim, lar de Samuel, com esta mesma localidade é comum, mas não elimina debates sobre a identificação exata da cidade natal de Samuel e sobre a existência de várias localidades chamadas Ramá.",
             location_confidence="approximate"),
    MapPoint(id="mizpah-benjamin", name="Mispa de Benjamim", modern_name="Tell en-Nasbeh (candidata principal)",
             modern_region="Norte de Ramallah, Cisjordânia", latitude=31.885287, longitude=35.216656,
             passage="Juízes 20–21; 1 Samuel 7:5–12; 10:17–24",
             note="Tell en-Nasbeh é a identificação mais aceita por muitos pesquisadores, apoiada por vestígios da Idade do Ferro I e do período babilônico. Nebi Samwil é uma proposta alternativa; a identificação não deve ser tratada como absolutamente certa nem generalizada para todas as Mispa bíblicas.",
             location_confidence="disputed"),
    MapPoint(id="gibeah-saul", name="Gibeá / Gibeá de Saul", modern_name="Tell el-Ful (candidata principal)",
             modern_region="Norte de Jerusalém, Cisjordânia", latitude=31.8228, longitude=35.2314,
             passage="Juízes 19–20; 1 Samuel 10:26; 11:4; 15:34; 22:6",
             note="Tell el-Ful é a identificação tradicional e amplamente adotada para Gibeá de Saul, mas a relação entre Gibeá e Geba e a interpretação das fases arqueológicas são debatidas. Não afirmar que uma fortaleza específica foi comprovadamente construída por Saul.",
             location_confidence="disputed", identification_basis="scholarly_hypothesis"),
    MapPoint(id="zorah", name="Zorá", modern_name="Tel Tzora",
             modern_region="Sefelá, oeste de Jerusalém", latitude=31.7751, longitude=34.9854,
             passage="Josué 15:33; Juízes 13:2, 25; 16:31",
             note="Tel Tzora é amplamente identificado com Zorá, cidade associada à origem de Sansão. A identificação é aceita, embora a pesquisa arqueológica sistemática do tell seja limitada.",
             location_confidence="high"),
    MapPoint(id="eshtaol", name="Estaol", modern_name="Khirbet Deir Shubeib (proposta)",
             modern_region="Sefelá, região de Zorá", latitude=31.7977, longitude=34.9860,
             passage="Josué 15:33; Juízes 13:25; 16:31; 18:2",
             note="A localização de Estaol é debatida. Khirbet Deir Shubeib é uma das propostas acadêmicas; Ishwa, Khirbet Deir Abu Qabus e outros locais também foram sugeridos. O ponto é apenas um candidato cartográfico.",
             location_confidence="disputed"),
    MapPoint(id="beth-shemesh", name="Bete-Semes", modern_name="Tel Beth Shemesh",
             modern_region="Vale de Soreque, Sefelá", latitude=31.7503, longitude=34.9755,
             passage="Josué 15:10; Juízes 1:35; 1 Samuel 6:9–15",
             note="Tel Beth Shemesh é identificado com segurança com a antiga Bete-Semes. Sua posição ajuda a contextualizar a região entre Zorá, Estaol e a planície costeira.",
             location_confidence="high"),
    MapPoint(id="debir", name="Debir / Quiriate-Sefer", modern_name="Khirbet Rabud (identificação preferida, debatida)",
             modern_region="Região montanhosa ao sul de Hebrom, Cisjordânia", latitude=31.4260, longitude=34.9670,
             passage="Josué 10:38–39; 15:15–17; Juízes 1:11–13",
             note="Khirbet Rabud é a identificação preferida por muitos pesquisadores, mas não há inscrição que confirme definitivamente o nome antigo. Tell Beit Mirsim foi uma proposta anterior.",
             location_confidence="disputed"),

    MapPoint(id="mount-tabor", name="Monte Tabor", modern_name="Mount Tabor / Jebel et-Tur", modern_region="Baixa Galileia, Israel", latitude=32.6833, longitude=35.4000, passage="Juízes 4:6, 12, 14", note="Monte Tabor é a identificação geográfica amplamente aceita para o monte citado no relato de Débora e Baraque. O local da batalha não deve ser reduzido a um único ponto: Juízes 4 e 5 apresentam indicações topográficas que não coincidem perfeitamente.", location_confidence="high", sources=[{"label":"Getty Research – Thesaurus of Geographic Names: Mount Tabor","url":"https://www.getty.edu/vow/TGNFullDisplay?english=Y&find=&nation=&place=&subjectid=1106681","note":"Registro geográfico e coordenadas do monte."},{"label":"Gass, The Deborah-Barak Composition (2017)","url":"https://doi.org/10.1080/00310328.2017.1386439","note":"Discussão acadêmica das diferenças topográficas entre Juízes 4 e 5."}]),
    MapPoint(id="taanach", name="Taanaque", modern_name="Tell Ta'annek", modern_region="Margem sul do vale de Jezreel, Israel", latitude=32.5215, longitude=35.2191, passage="Juízes 5:19; Josué 12:21", note="Tell Ta'annek preserva o nome antigo e é identificado com Taanaque. A referência em Juízes 5:19 situa a cena poética nas proximidades de Taanaque e das águas de Megido; não define um ponto exato do combate.", location_confidence="high", sources=[{"label":"Getty Research – Thesaurus of Geographic Names: Tell Ta'annek","url":"https://www.getty.edu/vow/TGNFullDisplay?english=Y&find=&nation=&place=&subjectid=7031235","note":"Identificação e coordenadas do sítio."},{"label":"Gass, The Deborah-Barak Composition (2017)","url":"https://doi.org/10.1080/00310328.2017.1386439","note":"Análise das referências a Taanaque, Megido e ao Quisom."}]),
    MapPoint(id="megiddo", name="Megido", modern_name="Tel Megiddo", modern_region="Vale de Jezreel, norte de Israel", latitude=32.5846, longitude=35.1848, passage="Juízes 5:19; Josué 12:21", note="Tel Megiddo é identificado com a antiga Megido. Em Juízes 5:19, aparece como referência regional para a batalha; o texto não permite marcar o local exato do confronto.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Megiddo","url":"https://biblical-archaeology.org/en/locations/megiddo/","note":"Identificação arqueológica e contexto do sítio."},{"label":"Gass, The Deborah-Barak Composition (2017)","url":"https://doi.org/10.1080/00310328.2017.1386439","note":"Discussão do cenário da batalha em Juízes 4–5."}]),
    MapPoint(id="jezreel", name="Jezreel", modern_name="Tel Jezreel", modern_region="Vale de Jezreel, norte de Israel", latitude=32.5570, longitude=35.3289, passage="Juízes 6:33; 7:1", note="Tel Jezreel é identificado com a antiga cidade de Jezreel. O nome também designa o vale/região mais ampla; o marcador representa o sítio arqueológico, não toda a área da campanha de Gideão.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Jezreel","url":"https://biblical-archaeology.org/en/locations/jezreel/","note":"Identificação do sítio e síntese das escavações."}]),
    MapPoint(id="harod-spring", name="Fonte de Harode", modern_name="Ein Harod (identificação tradicional)", modern_region="Pé do monte Gilboa, vale de Jezreel, Israel", latitude=32.5506, longitude=35.3567, passage="Juízes 7:1", note="Ein Harod é a identificação tradicional da fonte. A identificação e a leitura da geografia do antigo relato são discutidas; estudos de Finkelstein e Lipschits questionam a localização convencional e propõem outra leitura topográfica. Exibir como hipótese, não como certeza.", location_confidence="disputed", sources=[{"label":"Finkelstein & Lipschits, Geographical and Historical Observations on the Old North Israelite Gideon Tale (2017)","url":"https://doi.org/10.1515/zaw-2017-0005","note":"Reavalia a topografia da narrativa de Gideão e questiona a identificação convencional da fonte."},{"label":"The Bible on Location – Gideon at En Harod","url":"https://www.jstor.org/stable/j.ctt1d98bsv.13","note":"Apresenta a identificação tradicional com Ein Harod."}]),
    MapPoint(id="en-gedi", name="En-Gedi", modern_name="Tel Goren / Ein Gedi", modern_region="Margem ocidental do mar Morto, Israel", latitude=31.4665, longitude=35.3879, passage="1 Samuel 23:29; 24:1–2; 2 Crônicas 20:2", note="O oásis de En-Gedi e o sítio de Tel Goren são identificados na margem ocidental do mar Morto. A narrativa situa Davi nas cavernas e na região acidentada; o marcador não identifica uma caverna específica.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Ein Gedi","url":"https://biblical-archaeology.org/en/locations/ein-gedi/","note":"Localização, identificação e referências arqueológicas do oásis e de Tel Goren."}]),
    MapPoint(id="azekah", name="Azeqa", modern_name="Tel Azekah / Tell Zakariya", modern_region="Sefelá, sul de Israel", latitude=31.7000, longitude=34.9360, passage="1 Samuel 17:1; Josué 10:10–11", note="Tel Azekah é amplamente identificado com Azeqa. Em 1 Samuel 17:1, Azeqa e Socó delimitam o cenário regional do confronto entre Israel e os filisteus; o vale de Elá não deve ser representado como um ponto exato de batalha.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Azekah","url":"https://biblical-archaeology.org/en/locations/azekah/","note":"Identificação de Tel Azekah e contexto arqueológico."}]),

    MapPoint(id="socoh-shefelah", name="Socó da Sefelá", modern_name="Tel Socho / Khirbet Abbad (identificação predominante)", modern_region="Vale de Elá, Sefelá, sul de Israel", latitude=31.6822, longitude=34.9749, passage="1 Samuel 17:1; Josué 15:35", note="O sítio de Khirbet Abbad/Tel Socho é a identificação predominante para Socó da Sefelá, mas a relação entre Khirbet Abbad e Khirbet Shuweikeh e a identificação precisa do antigo núcleo são discutidas. Não confundir com outras localidades bíblicas chamadas Socó. O ponto contextualiza a região entre Socó e Azeqa, não o local exato do combate.", location_confidence="disputed", sources=[{"label":"Israel Antiquities Authority – Horevot Sokho (North), 2020","url":"https://hadashot.iaa.org.il/Report_Detail_Eng.aspx?id=25697","note":"Relatório de escavação e discussão da identificação do sítio."},{"label":"Hasel, Garfinkel & Weiss, Socoh of the Judean Shephelah: The 2010 Survey (2017)","url":"https://www.academia.edu/56786382/M_G_Hasel_Y_Garfinkel_and_S_Weiss_2017_Socoh_of_the_Judean_Shephelah_The_2010_Survey_Winona_Lake_IN_Eisenbrauns","note":"Estudo arqueológico dedicado ao sítio e à identificação de Socó."}]),

    MapPoint(id="gilead-region", name="Gileade (região)", modern_name="Terras altas a leste do Jordão (referência regional)", modern_region="Noroeste da Jordânia, a leste do vale do Jordão", latitude=32.2500, longitude=35.7500, passage="Juízes 10:6–18; 11:1–33", note="Marcador simbólico para orientar o leitor na região de Gileade, não um sítio arqueológico nem o centro exato do território. As fronteiras e a extensão de Gileade variaram conforme o período e a fonte. A Mispa de Gileade associada a Jefté não tem localização consensual; não confundir com Mispa de Benjamim.", location_confidence="symbolic", sources=[{"label":"Finkelstein, Koch & Lipschits, The Biblical Gilead: Observations on Identifications, Geographic Divisions and Territorial History (2012)","url":"https://www.academia.edu/4062216/Finkelstein_I_Koch_I_and_Lipschits_O_2012_The_Biblical_Gilead_Observations_on_Identifications_Geographic_Divisions_and_Territorial_History_Ugarit_Forschungen_43","note":"Estudo acadêmico sobre os limites variáveis e as identificações discutidas das localidades de Gileade."}]),
    MapPoint(id="jabesh-gilead", name="Jabes-Gileade", modern_name="Tell el-Maqlub (proposta) / Tell Abu al-Kharaz (alternativa)", modern_region="Wadi Yabis, norte da Jordânia", latitude=32.3990, longitude=35.6801, passage="Juízes 21:8–14; 1 Samuel 11; 31:11–13", note="A identificação com Tell el-Maqlub é defendida por parte dos pesquisadores; Tell Abu al-Kharaz é uma alternativa importante. O marcador representa a proposta de Tell el-Maqlub e deve permanecer com confiança debatida.", location_confidence="disputed", sources=[{"label":"Biblical Archaeology – Jabesh-Gilead","url":"https://biblical-archaeology.org/en/locations/jabesh-gilead/","note":"Apresenta Tell el-Maqlub e Tell Abu al-Kharaz como propostas concorrentes."},{"label":"Die Bibel – Jabesch","url":"https://www.die-bibel.de/stichwort/21995","note":"Discute os argumentos arqueológicos e a identificação proposta com Tell el-Maqlub."}]),
    MapPoint(id="keilah", name="Queila", modern_name="Khirbet Qila / Khirbet Qeila", modern_region="Sefelá da Judeia, sul de Israel", latitude=31.6137, longitude=35.0036, passage="Josué 15:44; 1 Samuel 23:1–13", note="A identificação com Khirbet Qila é amplamente aceita, apoiada pela continuidade do nome e por fontes antigas. O sítio não foi objeto de escavação sistemática publicada; a informação arqueológica disponível é principalmente de levantamento de superfície.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Keilah","url":"https://biblical-archaeology.org/en/?focused_location=28124","note":"Resumo da identificação, referências antigas e estado da pesquisa arqueológica."},{"label":"OpenBible.info – Khirbet Qila","url":"https://www.openbible.info/geo/modern/mb65966","note":"Coordenadas e referências de atlas bíblicos para a identificação de Queila."}]),
    MapPoint(id="gezer", name="Gezer", modern_name="Tel Gezer / Tell Jezer", modern_region="Sefelá, centro-sul de Israel", latitude=31.8667, longitude=34.9167, passage="1 Reis 9:15–17; Josué 10:33; 1 Crônicas 20:4", note="Tel Gezer é seguramente identificado com a antiga cidade. A atribuição das grandes construções e do portão de seis câmaras ao reinado de Salomão, porém, depende de debates sobre a cronologia da Idade do Ferro; não apresentar o portão como prova arqueológica conclusiva de uma obra pessoal de Salomão.", location_confidence="high", sources=[{"label":"PLOS ONE – The chronology of Gezer from the end of the Late Bronze Age to Iron Age II (2023)","url":"https://doi.org/10.1371/journal.pone.0293119","note":"Estudo revisado por pares sobre a cronologia de Gezer e o debate em torno das construções tradicionalmente associadas a Salomão."},{"label":"PMC – Full text of the Gezer chronology study","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC10651010/","note":"Texto integral com discussão das diferentes propostas cronológicas."}]),


    MapPoint(id="samaria", name="Samaria (capital do reino do Norte)", modern_name="Sebastia / Samaria-Sebastia", modern_region="Região montanhosa de Samaria, Cisjordânia", latitude=32.2740, longitude=35.2040, passage="1 Reis 16:24; 2 Reis 17:5–6; Amós 3:9–15", note="A identificação da antiga capital com o sítio de Samaria-Sebastia é segura. Não confundir a cidade/capital com a região histórica mais ampla de Samaria. O sítio reúne camadas da cidade israelita e da posterior Sebaste herodiana e romana.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Samaria-Sebastia","url":"https://biblical-archaeology.org/en/locations/samaria-sebastia/","note":"Identificação, localização e história arqueológica do sítio."},{"label":"Norma Franklin, The Water Systems of Samaria-Sebaste (2023)","url":"https://www.ariel.ac.il/wp/ihd/wp-content/uploads/sites/140/2023/12/HsD-13-2-ENG10-Franklin.pdf","note":"Estudo acadêmico sobre a cidade, sua fundação e seu desenvolvimento."}]),
    MapPoint(id="dan", name="Dã (antiga Laís)", modern_name="Tel Dan / Tell el-Qadi", modern_region="Alta Galileia, norte de Israel", latitude=33.2485, longitude=35.6513, passage="Juízes 18:29; 1 Reis 12:28–30; 2 Reis 10:29", note="Tel Dan é identificado com segurança com a antiga Laís/Dã. Foi importante centro religioso do reino do Norte; o marcador representa o sítio arqueológico, não todo o limite setentrional de Israel.", location_confidence="high", sources=[{"label":"Nelson Glueck School of Biblical Archaeology – Tel Dan","url":"https://ngsba.org/excavations/tel-dan/","note":"Histórico das escavações e principais achados, incluindo o complexo cultual e a inscrição aramaica."},{"label":"Biblical Archaeology – Dan","url":"https://biblical-archaeology.org/en/locations/dan/","note":"Identificação do sítio com Laís/Dã e contexto do reino do Norte."}]),
    MapPoint(id="babylon", name="Babilônia", modern_name="Sítio arqueológico de Babylon", modern_region="Governadoria de Babil, Iraque", latitude=32.541969, longitude=44.420833, passage="2 Reis 24–25; Salmo 137; Daniel 1–2; Jeremias 29", note="A identificação da antiga Babilônia é segura e o sítio é patrimônio mundial. O marcador localiza a cidade antiga; não representa o ponto exato de residência de cada grupo deportado nem os canais e assentamentos mencionados nos textos do exílio.", location_confidence="high", sources=[{"label":"UNESCO World Heritage Centre – Babylon","url":"https://whc.unesco.org/en/list/278","note":"Descrição oficial do sítio, localização e importância como capital do Império Neobabilônico."},{"label":"UNESCO – Babylon nomination dossier, coordinates","url":"https://whc.unesco.org/document/168481","note":"Dossiê de inscrição com coordenadas centrais do sítio arqueológico."}]),


    MapPoint(id="tirzah", name="Tirza", modern_name="Tell el-Far'ah Norte (identificação predominante)", modern_region="Região montanhosa de Samaria, Cisjordânia", latitude=32.2861, longitude=35.3378, passage="1 Reis 14:17; 15:21, 33; 16:6–23", note="Tell el-Far'ah Norte é a identificação predominante para Tirza e é aceita por muitos pesquisadores, mas continua sendo uma identificação arqueológica discutida, não uma certeza epigráfica. Não confundir com Tell el-Far'ah Sul, outro sítio.", location_confidence="approximate", sources=[{"label":"Finkelstein, Tell el-Far'ah (Tirzah) and the Early Days of the Northern Kingdom (2012)","url":"https://cris.tau.ac.il/en/publications/tell-el-far-supesupah-tirzah-and-the-early-days-of-the-northern-k-2/","note":"Estudo revisado por pares que associa Tell el-Far'ah Norte à antiga Tirza."},{"label":"Biblical Archaeology – Tirzah","url":"https://biblical-archaeology.org/en/locations/tirzah/","note":"Resume a identificação predominante e as propostas históricas."}]),
    MapPoint(id="mount-carmel", name="Monte Carmelo (região)", modern_name="Cordilheira do Carmelo", modern_region="Norte de Israel, entre a costa mediterrânea e o vale de Jezreel", latitude=32.6730, longitude=35.0230, passage="1 Reis 18:19–46; 2 Reis 2:25; 4:25", note="O Carmelo é uma cordilheira, não um único pico. O marcador é regional; o local exato do confronto de Elias com os profetas de Baal não foi identificado com segurança. A tradição de el-Muhraqa não deve ser apresentada como localização comprovada do altar.", location_confidence="approximate", sources=[{"label":"Kennedy, The Geology of Mount Carmel, Israel (2002)","url":"https://www.grisda.org/assets/public/publications/georeports/33.pdf","note":"Explica que o Carmelo é uma cadeia de colinas e que o ponto exato do episódio de Elias não pode ser fixado."},{"label":"Bible Gateway – Encyclopedia of the Bible: Carmel","url":"https://classic.biblegateway.com/resources/encyclopedia-of-the-bible/Carmel","note":"Contextualiza o Carmelo como cordilheira e registra a incerteza sobre o local exato do confronto."}]),
    MapPoint(id="zarephath", name="Sarepta / Zarefate", modern_name="Ras el-Qantara, perto de Sarafand", modern_region="Costa sul do Líbano, entre Sidom e Tiro", latitude=33.4575, longitude=35.2958, passage="1 Reis 17:8–24; Obadias 20; Lucas 4:26", note="A identificação de Sarepta/Zarefate com o sítio costeiro próximo a Sarafand é segura, apoiada pela continuidade do nome e por inscrições encontradas no local. Não confundir com a cidade moderna de Sarafand como se toda a extensão urbana fosse o sítio antigo.", location_confidence="high", sources=[{"label":"Biblical Archaeology – Zarephath (Sarepta)","url":"https://biblical-archaeology.org/en/locations/zarephath-sarepta/","note":"Identificação, escavações e referências bíblicas do sítio."},{"label":"OpenBible.info – Sarepta","url":"https://www.openbible.info/geo/modern/m5d9754/sarepta","note":"Coordenadas e referências de atlas bíblicos."} ]),

    MapPoint(id="susa", name="Susã / Shushan", modern_name="Sítio arqueológico de Susa (Shush)", modern_region="Província do Khuzistão, sudoeste do Irã", latitude=32.18946, longitude=48.25637, passage="Ester 1:2; Neemias 1:1; Daniel 8:2; Esdras 4:9", note="A identificação de Susã bíblica com Susa é amplamente aceita e o complexo arqueológico é patrimônio mundial. Foi um dos centros reais do Império Aquemênida; não deve ser confundida com uma capital única e permanente de todo o império.", location_confidence="high", sources=[{"label":"UNESCO World Heritage Centre – Susa","url":"https://whc.unesco.org/en/list/1455","note":"Descrição oficial do complexo arqueológico e sua importância política e administrativa."},{"label":"The Lexham Bible Dictionary – Susa: Biblical Relevance","url":"https://biblia.com/books/lbd/article/SUSA.BIBLICAL%245FRELEVANCE","note":"Relaciona Susã a Ester, Neemias, Esdras e Daniel."}]),
    MapPoint(id="ecbatana", name="Acmeta / Ecbatana", modern_name="Hamadan (Hagmatana)", modern_region="Província de Hamadã, oeste do Irã", latitude=34.8000, longitude=48.5167, passage="Esdras 6:2", note="A identificação de Acmeta/Ecbatana com a atual Hamadan é considerada segura. Esdras situa ali o registro do decreto de Ciro; a cidade também funcionou como residência sazonal dos reis aquemênidas. O texto não afirma que fosse a capital exclusiva do império.", location_confidence="high", sources=[{"label":"Encyclopaedia Iranica – Ecbatana","url":"https://www.iranicaonline.org/articles/ecbatana/","note":"Identificação histórica e arqueológica com Hamadan; discute o papel da cidade no período aquemênida."}]),
    MapPoint(id="mount-gerizim", name="Monte Gerizim", modern_name="Jebel et-Tor / Mount Gerizim", modern_region="Região de Nablus, Cisjordânia", latitude=32.21222, longitude=35.26889, passage="Deuteronômio 11:29; 27:12; Josué 8:33; contexto de Esdras–Neemias", note="Localização geográfica segura e centro sagrado da tradição samaritana. A tradição samaritana associa o monte ao lugar escolhido por Deus e a episódios patriarcais; o santuário arqueológico teve fases desde o período persa. Não projetar automaticamente as tradições samaritanas sobre a comunidade judaíta de Jerusalém.", location_confidence="high", sources=[{"label":"UNESCO Tentative List – Mount Gerizim and the Samaritans","url":"https://whc.unesco.org/en/tentativelists/5706/","note":"Documenta a centralidade religiosa contínua do monte para os samaritanos e registra suas tradições."},{"label":"Israel Nature and Parks Authority – Mount Gerizim","url":"https://en.parks.org.il/reserve-park/mount-gerizim/","note":"Resumo arqueológico do recinto sagrado, com fases persa e helenística."},{"label":"Biblical Archaeology Library – Mount Gerizim","url":"https://library.biblicalarchaeology.org/book/the-new-encyclopedia-of-archaeological-excavations-in-the-holy-land/gerizim-mount/","note":"Síntese arqueológica do recinto e do templo."}]),
    MapPoint(id="daniel-tomb-susa-tradition", name="Túmulo de Daniel em Susã (tradição local)", modern_name="Santuário atribuído a Daniel, Shush", modern_region="Shush, província do Khuzistão, Irã", latitude=32.19060, longitude=48.25780, passage="Daniel 8:2 (contexto de Susã; não identifica o túmulo)", note="Tradição local posterior associa a Susã o túmulo de Daniel. A Bíblia situa uma visão de Daniel em Susã, mas não informa onde ele morreu ou foi sepultado. Este marcador representa a tradição religiosa local, não uma identificação arqueológica do túmulo.", location_confidence="disputed", identification_basis="local_tradition", sources=[{"label":"The Lexham Bible Dictionary – Susa: Biblical Relevance","url":"https://biblia.com/books/lbd/article/SUSA.BIBLICAL%245FRELEVANCE","note":"Registra que diferentes locais na região de Susã são tradicionalmente identificados como túmulo de Daniel.","source_type":"academic_research","evidence_role":"documents_tradition"},{"label":"Chabad – Where Is Shushan?","url":"https://www.chabad.org/holidays/purim/article_cdo/aid/6797613/jewish/Where-Is-Shushan.htm","note":"Registra a tradição local que associa Daniel a um túmulo próximo ao antigo palácio.","source_type":"local_tradition","evidence_role":"documents_tradition"} ]),

    MapPoint(id="alexandria-egypt", name="Alexandria do Egito", modern_name="Alexandria (al-Iskandariyya)", modern_region="Costa mediterrânea, oeste do Delta do Nilo, Egito", latitude=31.2000, longitude=29.9167, passage="Atos 18:24; 27:6", note="Fundada por Alexandre em 331 a.C. e transformada em grande centro político, portuário e intelectual do mundo helenístico. No Novo Testamento, Apolo é apresentado como natural de Alexandria e um navio alexandrino transporta Paulo. A cidade antiga está em grande parte sob a malha urbana moderna; o marcador é regional, não um monumento específico.", location_confidence="high", sources=[{"label":"UNESCO World Heritage Centre – Alexandria, ancient remains and the new library","url":"https://whc.unesco.org/en/tentativelists/1822","note":"Localiza a cidade antiga na costa mediterrânea do Egito e descreve sua fundação e desenvolvimento."},{"label":"PAThs – Alexandria","url":"https://paths-erc.eu/sacri-lapides-aegypti/alexandria/","note":"Base acadêmica de sítios do Egito tardo-antigo; identifica a fundação em 332–331 a.C. e a localização no Delta ocidental."}]),
    MapPoint(id="ptolemais-acre", name="Ptolemaida (Acre / Akko)", modern_name="Cidade Velha de Acre (Akko)", modern_region="Costa da Galileia ocidental, norte de Israel", latitude=32.9260, longitude=35.0820, passage="Juízes 1:31 (Acco); Atos 21:7 (Ptolemaida)", note="Acco é conhecida desde a Bíblia Hebraica; no período helenístico, a cidade portuária da península passou a ser chamada Ptolemaida. Distinguir o antigo tell de Acco, a leste, da cidade portuária helenística na área da atual Cidade Velha. Atos 21:7 registra a parada de Paulo. Não confundir com Ptolemaida da Cirenaica, na atual Líbia.", location_confidence="high", sources=[{"label":"UNESCO – Old City of Acre nomination dossier","url":"https://whc.unesco.org/uploads/nominations/1042.pdf","note":"Distingue o antigo tell de Acco da cidade na península fundada no período helenístico e chamada Ptolemaida."},{"label":"Under the Mediterranean I – Akko/Ptolemais maritime archaeology","url":"https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/Levant/Akko-Sharvit2021.pdf","note":"Estudo arqueológico sobre o porto de Ptolemaida-Akko e seu papel no período helenístico."},{"label":"Biblical Archaeology – Acre/Akko","url":"https://biblical-archaeology.org/en/locations/acre-akko/","note":"Coordenadas e distinção entre Tell el-Fukhar e a cidade costeira posterior."}]),

    MapPoint(id="caesarea-maritima", name="Cesareia Marítima", modern_name="Parque Nacional de Cesareia", modern_region="Planície de Sharon, costa mediterrânea de Israel", latitude=32.5011, longitude=34.8923, passage="Atos 8:40; 10:1–48; 12:19–23; 21:8–14; 23:23–35; 25–26", note="Cidade portuária construída por Herodes, o Grande, sobre a antiga Torre de Estrato, e nomeada em honra de César Augusto. Importante centro administrativo romano da Judeia e cenário de episódios envolvendo Filipe, Cornélio, Herodes Agripa I e Paulo. Não confundir com Cesareia de Filipe.", location_confidence="high", sources=[{"label":"UNESCO World Heritage Centre – Caesarea","url":"https://whc.unesco.org/en/tentativelists/1480","note":"Descreve a fundação herodiana, o porto e o desenvolvimento da cidade."},{"label":"Cornell University – Caesarea Maritima Archaeology Program","url":"https://archaeology.cornell.edu/caesarea-maritima","note":"Pesquisa arqueológica sobre o palácio, o porto e a cidade construída por Herodes."},{"label":"Oxford Biblical and Ancient Near East Database – Caesarea Maritima","url":"https://jcuenod.github.io/obbd/entry/caesarea-maritima.html","note":"Relaciona o sítio aos episódios de Atos e fornece coordenadas."}]),
    MapPoint(id="qumran", name="Qumran (Khirbet Qumran)", modern_name="Khirbet Qumran", modern_region="Margem noroeste do Mar Morto, deserto da Judeia", latitude=31.7411, longitude=35.4588, passage="Contexto histórico do judaísmo do Segundo Templo; não é nomeado no Novo Testamento", note="Sítio arqueológico associado às cavernas onde foram encontrados os Manuscritos do Mar Morto. A identificação da comunidade do assentamento com os essênios e a relação direta entre os habitantes e a produção ou depósito de todos os manuscritos continuam debatidas; não afirmar que João Batista ou Jesus pertenceram à comunidade.", location_confidence="high", identification_basis="archaeological_identification", sources=[{"label":"Getty Research – Thesaurus of Geographic Names: Qumran","url":"https://www.getty.edu/vow/TGNFullDisplay?english=Y&find=1047875&nation=&place=&subjectid=1100631","note":"Gazetteer com coordenadas e identificação do sítio histórico."},{"label":"Israel Antiquities Authority – Back to Qumran: Final Report","url":"https://www.jstor.org/stable/j.ctv1t8cdq","note":"Relatório de escavações e interpretação arqueológica; registra hipóteses alternativas sobre a função do assentamento."},{"label":"Library of Congress – The Qumran Community","url":"https://www.loc.gov/exhibits/scrolls/late.html","note":"Resume a interpretação essênia e a existência de debate acadêmico sobre o sítio."}]),
    MapPoint(id="masada", name="Massada", modern_name="Parque Nacional de Massada", modern_region="Deserto da Judeia, margem ocidental do Mar Morto, Israel", latitude=31.3140, longitude=35.3530, passage="Contexto da revolta judaica contra Roma (66–73/74 d.C.); não é nomeada no cânon bíblico", note="Fortaleza natural transformada por Herodes, o Grande, em complexo palaciano. Tornou-se um dos últimos focos da revolta judaica contra Roma. É contexto histórico posterior à maior parte dos acontecimentos do Novo Testamento, não um local de ministério de Jesus ou dos apóstolos.", location_confidence="high", sources=[{"label":"UNESCO World Heritage Centre – Masada Periodic Reporting","url":"https://whc.unesco.org/document/164226","note":"Fornece coordenadas oficiais e caracteriza o sítio e o complexo herodiano."},{"label":"UNESCO – Masada nomination dossier","url":"https://whc.unesco.org/uploads/nominations/1040.pdf","note":"Descreve a fortaleza, o palácio de Herodes e o contexto da revolta judaica."}]),
    MapPoint(id="herodium", name="Heródio / Herodium", modern_name="Jabal al-Fureidis / Herodium", modern_region="A sudeste de Belém, região de Belém", latitude=31.6308, longitude=35.2786, passage="Contexto histórico do reinado de Herodes, o Grande; não é nomeado nos Evangelhos", note="Palácio-fortaleza construído por Herodes, o Grande, próximo de Belém. O sítio é tradicionalmente associado ao sepultamento de Herodes, após a interpretação de Ehud Netzer, mas a identificação exata do túmulo e sua atribuição permanecem discutidas; o marcador representa o complexo arqueológico, não uma sepultura comprovada.", location_confidence="high", identification_basis="archaeological_identification", sources=[{"label":"UNESCO World Heritage Centre – Jabal al-Fureidis/Herodium","url":"https://whc.unesco.org/en/tentativelists/6951","note":"Localiza o sítio e descreve sua posição na região de Belém."},{"label":"Israel Nature and Parks Authority – Herodium National Park","url":"https://www.parks.org.il/en/reserve-park/herodium-national-park/","note":"Informações oficiais sobre o complexo arqueológico e sua história."}]),
    MapPoint(id="machaerus", name="Maquero / Machaerus", modern_name="Mukawir", modern_region="Planície de Moabe, Jordânia, a leste do Mar Morto", latitude=31.5672, longitude=35.6242, passage="Mateus 14:3–12; Marcos 6:17–29; Lucas 3:19–20 (local identificado por Josefo)", note="Fortaleza hasmoneia transformada em palácio por Herodes, o Grande, e controlada por Herodes Antipas. Josefo identifica Machaerus como o local da prisão e execução de João Batista; os Evangelhos narram o episódio, mas não nomeiam a fortaleza. A associação é histórica, apoiada por Josefo e pela tradição cristã antiga, não uma indicação explícita do texto evangélico.", location_confidence="high", identification_basis="ancient_historical_source", sources=[{"label":"Department of Antiquities of Jordan – Machaerus Project, 2016–2017","url":"https://publication.doa.gov.jo/uploads/publications/43/ADAJ_2018_59-435-454.pdf","note":"Relatório arqueológico do palácio herodiano e da identificação histórica com o episódio de João Batista."},{"label":"Revue Biblique – Machaerus: The Golgotha of Saint John the Baptist","url":"https://poj.peeters-leuven.be/content.php?id=3203572&url=article","note":"Estudo acadêmico que relaciona Josefo, os Evangelhos e as escavações."},{"label":"Bible Gateway Encyclopedia – Machaerus","url":"https://classic.biblegateway.com/resources/encyclopedia-of-the-bible/Machaerus","note":"Síntese de localização, contexto herodiano e testemunho de Josefo."}]),


    MapPoint(id="neapolis-macedonia", name="Neápolis da Macedônia", modern_name="Kavala",
             modern_region="Macedônia Oriental e Trácia, Grécia", latitude=40.93504, longitude=24.415015,
             passage="Atos 16:11",
             note="Porto de desembarque de Paulo e seus companheiros antes de seguirem para Filipos. Não confundir com outras cidades antigas chamadas Neápolis.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Neapolis, Kavala","url":"https://imperium.ahlfeldt.se/places/21896.html","note":"Registra o nome antigo, a localização moderna em Kavala e coordenadas WGS84."},
                      {"label":"iDAI.gazetteer – Neapolis","url":"https://gazetteer.dainst.org/doc/2362140","note":"Gazetteer do Instituto Arqueológico Alemão; identifica Neapolis junto à atual Kavala e relaciona o registro Pleiades 501523."}]),
    MapPoint(id="philippi", name="Filipos", modern_name="Sítio arqueológico de Filipos",
             modern_region="Macedônia Oriental e Trácia, Grécia", latitude=41.01486, longitude=24.28530,
             passage="Atos 16:12–40; 20:6; Filipenses",
             note="Colônia romana na Via Egnatia. O sítio arqueológico é identificado e protegido; cenário da comunidade à qual Paulo escreveu aos filipenses.",
             location_confidence="high",
             sources=[{"label":"UNESCO World Heritage Centre – Archaeological Site of Philippi","url":"https://whc.unesco.org/en/list/1517/","note":"Descreve o sítio, sua localização no nordeste da Grécia e a visita de Paulo por volta de 49–50 d.C."},
                      {"label":"UNESCO – Philippi geographical data","url":"https://whc.unesco.org/en/list/1517/maps/","note":"Fornece coordenadas oficiais do sítio inscrito."}]),
    MapPoint(id="amphipolis", name="Anfípolis", modern_name="Amfipoli",
             modern_region="Macedônia Central, Grécia", latitude=40.818876, longitude=23.840418,
             passage="Atos 17:1",
             note="Cidade na Via Egnatia, mencionada como passagem entre Filipos e Tessalônica. O texto não descreve uma permanência missionária ali.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Amphipolis","url":"https://imperium.ahlfeldt.se/places/21889.html","note":"Gazetteer acadêmico com localização moderna, coordenadas e referências Pleiades."}]),
    MapPoint(id="apollonia-macedonia", name="Apollônia da Macedônia", modern_name="Região de Nea Apollonia",
             modern_region="Macedônia Central, Grécia", latitude=40.623703, longitude=23.469685,
             passage="Atos 17:1",
             note="Estação mencionada entre Anfípolis e Tessalônica. A identificação moderna foi apoiada por inscrição latina e pesquisas arqueológicas; não confundir com outras cidades chamadas Apollônia.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Apollonia","url":"https://imperium.ahlfeldt.se/places/21883.html","note":"Registra coordenadas, localização moderna e identificação Pleiades."},
                      {"label":"The Old World Atlas – Apollonia","url":"https://theoldworldatlas.com/roads/en/places/apollonia/","note":"Resume a identificação arqueológica e a relação da cidade com a Via Egnatia."}]),
    MapPoint(id="thessalonica", name="Tessalônica", modern_name="Thessaloniki",
             modern_region="Macedônia Central, Grécia", latitude=40.630282, longitude=22.949569,
             passage="Atos 17:1–9; 1–2 Tessalonicenses",
             note="Importante centro urbano e portuário da Macedônia, associado à comunidade destinatária das cartas aos Tessalonicenses.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Thessalonica","url":"https://imperium.ahlfeldt.se/places/17068.html","note":"Identifica a cidade antiga com a atual Thessaloniki e fornece coordenadas WGS84."}]),
    MapPoint(id="berea", name="Bereia", modern_name="Veria",
             modern_region="Macedônia Central, Grécia", latitude=40.524528, longitude=22.204993,
             passage="Atos 17:10–15",
             note="Cidade visitada após a saída de Tessalônica. O relato destaca a recepção da mensagem e o exame das Escrituras por seus ouvintes.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Berroia/Beroia","url":"https://imperium.ahlfeldt.se/places/22742.html","note":"Identifica a cidade antiga com a atual Veria e fornece coordenadas WGS84."},
                      {"label":"Oxford – Classical Heritage and Research Environment, Ancient Place Berroia","url":"https://chre.ashmus.ox.ac.uk/admin/ancientplace/410","note":"Registro acadêmico com coordenadas e ligação ao gazetteer Pleiades."}]),
    MapPoint(id="athens", name="Atenas", modern_name="Atenas",
             modern_region="Ática, Grécia", latitude=37.9715, longitude=23.7257,
             passage="Atos 17:15–34; 1 Tessalonicenses 3:1",
             note="Centro político e cultural da Ática. Atos situa aqui o discurso de Paulo no Areópago; o mapa indica a cidade antiga em sua área urbana moderna, não um ponto único do discurso.",
             location_confidence="high",
             sources=[{"label":"Mapping Ancient Athens – Dipylon","url":"https://map.mappingancientathens.org/","note":"Projeto arqueológico digital com camadas de sítios, escavações e usos do espaço em diferentes períodos."}]),
    MapPoint(id="corinth", name="Corinto", modern_name="Antiga Corinto (Archaia Korinthos)",
             modern_region="Peloponeso, Grécia", latitude=37.906045, longitude=22.878721,
             passage="Atos 18:1–18; 1–2 Coríntios",
             note="Centro urbano da Acaia onde Paulo permaneceu e trabalhou com Priscila e Áquila. A cidade antiga fica próxima, mas não no mesmo núcleo da moderna cidade de Corinto.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Corinthus/Korinthos","url":"https://imperium.ahlfeldt.se/places/17070.html","note":"Identifica o sítio antigo e fornece coordenadas WGS84, além de referências Pleiades."},
                      {"label":"American School of Classical Studies at Athens – Digital Corinth GIS","url":"https://ascsa.edu.gr/excavations/ancient-corinth/digital-corinth/maps-gis-data-and-archaeological-data-for-corinth-and-greece","note":"Disponibiliza dados geográficos e arqueológicos de Corinto produzidos pela instituição responsável pelas escavações."}]),
    MapPoint(id="cenchreae", name="Cencreia", modern_name="Kechries",
             modern_region="Costa do golfo Sarônico, Coríntia, Grécia", latitude=37.8829328, longitude=22.9908282,
             passage="Atos 18:18; Romanos 16:1",
             note="Porto oriental de Corinto. Paulo embarca dali em Atos 18:18; Febe é associada à comunidade de Cencreia em Romanos 16:1.",
             location_confidence="high",
             sources=[{"label":"Levantine Ceramics Project – Kenchreai","url":"https://www.levantineceramics.org/sites/3051-kenchreai","note":"Registro arqueológico com coordenadas, variantes do nome e descrição do porto antigo."}]),
    MapPoint(id="ephesus", name="Éfeso", modern_name="Ruínas de Efes, perto de Selçuk",
             modern_region="Província de İzmir, Turquia", latitude=37.941944, longitude=27.339722,
             passage="Atos 18:19–21; 19:1–41; 20:16–38; Efésios",
             note="Grande cidade portuária da Ásia romana e centro do culto de Ártemis. O traçado costeiro antigo diferia do atual devido ao assoreamento e à mudança da linha de costa.",
             location_confidence="high",
             sources=[{"label":"UNESCO World Heritage Centre – Ephesus","url":"https://whc.unesco.org/en/list/1018/","note":"Descreve a sequência de assentamentos, o porto antigo e o papel da cidade no mundo romano."},
                      {"label":"Digital Atlas of the Roman Empire – Ephesus","url":"https://imperium.ahlfeldt.se/places/21155.html","note":"Identifica o sítio perto de Selçuk, fornece coordenadas e referência Pleiades."}]),
    MapPoint(id="samothrace", name="Samotrácia (escala)", modern_name="Samothraki",
             modern_region="Mar Egeu setentrional, Grécia", latitude=40.5009431, longitude=25.5302283,
             passage="Atos 16:11",
             note="Escala marítima mencionada entre Trôade e Neápolis; o texto não relata pregação ou permanência missionária na ilha.",
             location_confidence="high",
             sources=[{"label":"Pleiades – Samothrace (settlement)", "url":"https://pleiades.stoa.org/places/501596", "note":"Gazetteer acadêmico para a localidade antiga e seu ponto representativo."},
                      {"label":"Deutsches Archäologisches Institut – iDAI.gazetteer, Samothrake", "url":"https://gazetteer.dainst.org/doc/2070376.html", "note":"Identifica Samothrake/Samothrace como a ilha atualmente chamada Samothraki, na Grécia."}]),
    MapPoint(id="alexandria-troas", name="Trôade (Alexandria Troas)", modern_name="Ruínas de Alexandria Troas, perto de Dalyan",
             modern_region="Província de Çanakkale, noroeste da Turquia", latitude=39.76128, longitude=26.152555,
             passage="Atos 16:8–11; 20:5–12; 2 Coríntios 2:12",
             note="Porto na região da Trôade. Atos situa aqui a visão que antecede a passagem para a Macedônia; não confundir com a região genérica da Trôade ou com a antiga Troia.",
             location_confidence="high",
             sources=[{"label":"Oxford – Classical Heritage and Research Environment, Alexandria Troas","url":"https://chre.ashmus.ox.ac.uk/admin/ancientplace/369","note":"Registro de lugar antigo com coordenadas e referência Pleiades."},
                      {"label":"KBR – Alexandria Troas","url":"https://silver.kbr.be/Alexandria_Troas","note":"Identificação do sítio, coordenadas e bibliografia acadêmica associada."}]),
    MapPoint(id="miletus", name="Mileto", modern_name="Balat, perto de Didim",
             modern_region="Província de Aydın, costa egeia da Turquia", latitude=37.5292362, longitude=27.2774885,
             passage="Atos 20:15–38; 2 Timóteo 4:20",
             note="Porto onde Paulo se encontra com os presbíteros de Éfeso, chamados a partir de lá. A antiga cidade ficava junto a um golfo que posteriormente sofreu assoreamento.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Miletus","url":"https://imperium.ahlfeldt.se/places/21166.html","note":"Identifica o sítio em Balat/Didim, fornece coordenadas e referência Pleiades."}]),
    MapPoint(id="assos", name="Assos", modern_name="Behramkale",
             modern_region="Província de Çanakkale, Turquia", latitude=39.490601, longitude=26.337061,
             passage="Atos 20:13–14",
             note="Local onde Paulo e parte dos companheiros se reencontram durante o retorno pela costa do Egeu. A narrativa não permite reconstruir todos os detalhes do trajeto terrestre e marítimo.",
             location_confidence="high",
             sources=[{"label":"Digital Atlas of the Roman Empire – Assos","url":"https://imperium.ahlfeldt.se/places/21199.html","note":"Registra o sítio junto a Behramkale, coordenadas e referência Pleiades."}]),

    MapPoint(id="mitylene", name="Mitilene (Lesbos)", modern_name="Mytilene",
             modern_region="Ilha de Lesbos, Grécia", latitude=39.1062, longitude=26.5550,
             passage="Atos 20:14",
             note="Porto em Lesbos onde o navio aportou após a partida de Assos.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Relaciona Mitilene a Lesbos e à escala descrita em Atos 20:14."}]),
    MapPoint(id="chios", name="Quios (ilha)", modern_name="Chios",
             modern_region="Mar Egeu oriental, Grécia", latitude=38.3670, longitude=26.1350,
             passage="Atos 20:15",
             note="Atos diz que o navio chegou diante de Quios; o texto não afirma que Paulo desembarcou ou permaneceu na ilha.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Identifica Quios como referência geográfica na sequência marítima de Atos 20:15."}]),
    MapPoint(id="samos", name="Samos", modern_name="Samos",
             modern_region="Mar Egeu oriental, Grécia", latitude=37.7500, longitude=26.9800,
             passage="Atos 20:15",
             note="Ilha alcançada na sequência da navegação; a referência textual não detalha uma permanência missionária.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Registra Samos na sequência de Atos 20:15."}]),
    MapPoint(id="cos", name="Cós", modern_name="Kos",
             modern_region="Dodecaneso, Grécia", latitude=36.8440, longitude=27.1700,
             passage="Atos 21:1",
             note="Ilha alcançada após a partida de Mileto, antes de Rodes.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Identifica Cós na sequência de Atos 21:1."}]),
    MapPoint(id="rhodes", name="Rodes", modern_name="Rhodes",
             modern_region="Dodecaneso, Grécia", latitude=36.4500, longitude=28.2200,
             passage="Atos 21:1",
             note="Ilha e cidade portuária alcançada na navegação em direção a Patara.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Identifica Rodes na sequência de Atos 21:1."}]),
    MapPoint(id="patara", name="Patara", modern_name="Ruínas de Patara, perto de Gelemiş",
             modern_region="Província de Antalya, Turquia", latitude=36.2610, longitude=29.3180,
             passage="Atos 21:1–2",
             note="Porto da Lícia onde os viajantes encontraram um navio que seguia para a Fenícia.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Identifica Patara como o porto lício e sua localização moderna perto de Gelemiş."}]),
    MapPoint(id="tyre", name="Tiro", modern_name="Sur / Tyre",
             modern_region="Governadoria do Sul, Líbano", latitude=33.2700, longitude=35.2000,
             passage="Atos 21:3–6",
             note="Comunidade cristã visitada durante sete dias; Paulo e seus companheiros seguem depois para Ptolemaida.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Atos, cidades e viagens","url":"https://biblemapatlas.org/books/acts?view=map","note":"Localiza Tiro na sequência da viagem de Paulo a Jerusalém."}]),
    MapPoint(id="sidon", name="Sidom", modern_name="Saida",
             modern_region="Governadoria do Sul, Líbano", latitude=33.5631, longitude=35.3714,
             passage="Atos 27:3",
             note="Primeira escala mencionada após a partida de Cesareia; Júlio permitiu que Paulo visitasse amigos.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Sidom com a área da cidade moderna de Saida e a escala de Atos 27:3."}]),
    MapPoint(id="myra", name="Mira (Myra)", modern_name="Ruínas de Myra, Demre",
             modern_region="Província de Antalya, Turquia", latitude=36.2583, longitude=29.9844,
             passage="Atos 27:5–6",
             note="Porto da Lícia onde o centurião transferiu os prisioneiros para um navio alexandrino com destino à Itália.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Myra com as ruínas próximas de Demre e a transferência de navio em Atos 27:5–6."}]),
    MapPoint(id="cnidus", name="Cnido", modern_name="Datça / sítio de Cnido",
             modern_region="Península de Datça, província de Muğla, Turquia", latitude=36.6850, longitude=27.3750,
             passage="Atos 27:7",
             note="O navio chegou diante de Cnido, mas o texto não descreve uma escala em terra; o marcador é referência costeira.",
             location_confidence="approximate",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Inclui Cnido como referência na navegação descrita em Atos 27:7."}]),
    MapPoint(id="salmone", name="Salmona (costa oriental de Creta)", modern_name="Cabo Sidero (identificação regional)",
             modern_region="Extremo nordeste de Creta, Grécia", latitude=35.3100, longitude=26.3000,
             passage="Atos 27:7",
             note="Referência costeira pela qual passaram ao navegar sob o abrigo de Creta; a identificação do ponto costeiro exato é aproximada.",
             location_confidence="approximate",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Registra Salmona na navegação junto à costa de Creta."}]),
    MapPoint(id="fair-havens", name="Bons Portos", modern_name="Kaloi Limenes",
             modern_region="Costa sul de Creta, Grécia", latitude=34.9310, longitude=24.8060,
             passage="Atos 27:8–12",
             note="Ancoradouro onde o navio permaneceu; a identificação moderna com Kaloi Limenes é amplamente utilizada. Laseia é mencionada como localidade próxima, não como porto alternativo alcançado.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Fair Havens com Kaloi Limenes na costa sul de Creta."}]),
    MapPoint(id="cauda", name="Cauda (identificação com Gavdos proposta)", modern_name="Ilha de Gavdos",
             modern_region="Sul de Creta, Grécia", latitude=34.8300, longitude=24.0800,
             passage="Atos 27:16",
             note="Pequena ilha sob cuja proteção o navio passou durante a tempestade. A identificação com a atual Gavdos é proposta geográfica, não certeza absoluta.",
             location_confidence="approximate",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Registra Cauda na sequência da tempestade de Atos 27."}]),
    MapPoint(id="malta", name="Malta (Melite)", modern_name="Ilha de Malta",
             modern_region="República de Malta", latitude=35.9375, longitude=14.3754,
             passage="Atos 27:39–28:11",
             note="A ilha onde ocorreu o naufrágio e onde os viajantes permaneceram por três meses. O marcador representa a ilha, não o ponto exato do encalhe, cuja localização é debatida.",
             location_confidence="symbolic",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Malta como a ilha do naufrágio e da permanência de três meses."}]),
    MapPoint(id="syracuse", name="Siracusa", modern_name="Siracusa",
             modern_region="Sicília, Itália", latitude=37.0755, longitude=15.2866,
             passage="Atos 28:12",
             note="Porto siciliano onde o navio permaneceu três dias após deixar Malta.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Siracusa como escala de Atos 28:12."}]),
    MapPoint(id="rhegium", name="Régio (Rhegium)", modern_name="Reggio Calabria",
             modern_region="Calábria, Itália", latitude=38.1112, longitude=15.6473,
             passage="Atos 28:13",
             note="Porto no extremo sul da península Itálica, diante da Sicília.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Rhegium com a atual Reggio Calabria."}]),
    MapPoint(id="puteoli", name="Puteoli", modern_name="Pozzuoli",
             modern_region="Campânia, Itália", latitude=40.8230, longitude=14.1210,
             passage="Atos 28:13–14",
             note="Porto na baía de Nápoles onde Paulo encontrou irmãos e permaneceu sete dias antes de seguir para Roma.",
             location_confidence="high",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Identifica Puteoli com Pozzuoli, perto de Nápoles."}]),
    MapPoint(id="appii-forum", name="Fórum de Ápio", modern_name="Região de Foro Appio (identificação aproximada)",
             modern_region="Lácio, Itália", latitude=41.4500, longitude=13.0500,
             passage="Atos 28:15",
             note="Ponto da Via Ápia onde um grupo de irmãos de Roma encontrou Paulo. A localização exata do antigo fórum é aproximada.",
             location_confidence="approximate",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Apresenta a localização candidata perto do atual Foro Appio e assinala a precisão aproximada."}]),
    MapPoint(id="three-taverns", name="Três Vendas", modern_name="Região de Cisterna di Latina (identificação aproximada)",
             modern_region="Lácio, Itália", latitude=41.5500, longitude=13.0000,
             passage="Atos 28:15",
             note="Segundo ponto onde irmãos de Roma encontraram Paulo na Via Ápia. A localização exata é aproximada e não deve ser tratada como sítio arqueológico confirmado.",
             location_confidence="approximate",
             sources=[{"label":"Bible Map Atlas – Viagem de Paulo a Roma","url":"https://biblemapatlas.org/journeys/pauls-journey-to-rome","note":"Apresenta a localização candidata perto de Cisterna di Latina e assinala a precisão aproximada."}]),
    MapPoint(id="rome", name="Roma", modern_name="Centro histórico de Roma",
             modern_region="Lácio, Itália", latitude=41.8917, longitude=12.4862,
             passage="Atos 28:14–31; Romanos",
             note="Destino da viagem como prisioneiro e centro da comunidade destinatária da carta aos Romanos. O marcador indica a cidade antiga em termos gerais.",
             location_confidence="high",
             sources=[{"label":"Pleiades – Roma","url":"https://pleiades.stoa.org/places/423025","note":"Gazetteer acadêmico para a cidade antiga de Roma."}]),
    MapPoint(id="smyrna", name="Esmirna", modern_name="İzmir",
             modern_region="Província de İzmir, Turquia", latitude=38.4189, longitude=27.1287,
             passage="Apocalipse 1:11; 2:8–11",
             note="Uma das sete comunidades às quais o Apocalipse dirige mensagens. A cidade antiga está parcialmente incorporada à moderna İzmir.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa acadêmico-editorial com posição da cidade e sequência das cartas."}]),
    MapPoint(id="pergamon", name="Pérgamo", modern_name="Bergama",
             modern_region="Província de İzmir, Turquia", latitude=39.1320, longitude=27.1840,
             passage="Apocalipse 1:11; 2:12–17",
             note="Cidade da província romana da Ásia mencionada entre as sete igrejas.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa com posição de Pérgamo na sequência de Apocalipse 1:11."}]),
    MapPoint(id="thyatira", name="Tiatira", modern_name="Akhisar",
             modern_region="Província de Manisa, Turquia", latitude=38.9190, longitude=27.8400,
             passage="Apocalipse 1:11; 2:18–29",
             note="Cidade da província romana da Ásia mencionada entre as sete igrejas.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa com posição de Tiatira na sequência de Apocalipse 1:11."}]),
    MapPoint(id="sardis", name="Sardes", modern_name="Sart",
             modern_region="Província de Manisa, Turquia", latitude=38.4880, longitude=28.0400,
             passage="Apocalipse 1:11; 3:1–6",
             note="Antiga capital da Lídia e cidade da província romana da Ásia mencionada entre as sete igrejas.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa com posição de Sardes na sequência de Apocalipse 1:11."}]),
    MapPoint(id="philadelphia-asia", name="Filadélfia (Ásia)", modern_name="Alaşehir",
             modern_region="Província de Manisa, Turquia", latitude=38.3490, longitude=28.5160,
             passage="Apocalipse 1:11; 3:7–13",
             note="Cidade da província romana da Ásia; não confundir com a Filadélfia da região da Judeia ou com a cidade moderna nos Estados Unidos.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa com posição de Filadélfia na sequência de Apocalipse 1:11."}]),
    MapPoint(id="laodicea", name="Laodiceia do Lico", modern_name="Ruínas de Laodiceia, perto de Denizli",
             modern_region="Província de Denizli, Turquia", latitude=37.8360, longitude=29.1080,
             passage="Apocalipse 1:11; 3:14–22; Colossenses 2:1; 4:13–16",
             note="Cidade do vale do Lico mencionada no Apocalipse e relacionada à rede de comunidades da região. Não confundir com outras cidades chamadas Laodiceia.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Mapa com posição de Laodiceia na sequência de Apocalipse 1:11."}]),
    MapPoint(id="patmos", name="Patmos", modern_name="Ilha de Patmos",
             modern_region="Dodecaneso, Grécia", latitude=37.3089, longitude=26.5503,
             passage="Apocalipse 1:9",
             note="Ilha onde João afirma estar quando recebe a visão. É o contexto de origem da mensagem, não uma das sete cidades destinatárias.",
             location_confidence="high",
             sources=[{"label":"Scriptoria – Atlas das sete igrejas","url":"https://scriptoria.digital/en/atlas/plates/sete-igrejas.pdf","note":"Inclui Patmos como cenário geográfico da visão e as sete cidades destinatárias."}]),

]




PAUL_MACEDONIA_ACHAIA_CONTEXT = BiblicalRoute(
    id="paul-macedonia-achaia-context",
    title="Da Trôade à Acaia: visitas de Paulo",
    description="Seleção dos principais pontos da sequência narrada em Atos 16–18, incluindo a escala em Samotrácia. Os números indicam a ordem das visitas e escalas descritas, sem desenhar uma linha nem reconstruir estradas ou trajetos marítimos.",
    period="Meados do século I d.C. — sequência narrativa de Atos 16:8–18:22; datas absolutas discutidas",
    passage_references=["Atos 16:8–18:22", "1–2 Tessalonicenses", "1–2 Coríntios", "Filipenses"],
    route_is_schematic=False,
    points=[
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "alexandria-troas"), 1),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "samothrace"), 2),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "neapolis-macedonia"), 3),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "philippi"), 4),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "amphipolis"), 5),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "apollonia-macedonia"), 6),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "thessalonica"), 7),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "berea"), 8),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "athens"), 9),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "corinth"), 10),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "cenchreae"), 11),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "ephesus"), 12),
    ],
)



PATRIARCHS_FAMILY_CONTEXT = BiblicalRoute(
    id="patriarchs-family-context", title="Patriarcas: famílias de Isaque, Jacó e José",
    description="Mapa contextual de localidades ligadas às narrativas patriarcais. Os pontos reúnem episódios de gerações e momentos distintos; não formam uma única viagem nem uma cronologia contínua.",
    period="Narrativas patriarcais — cronologia e datação debatidas", passage_references=["Gênesis 25–50"], route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "beersheba"), next(p for p in BIBLICAL_PLACES if p.id == "gerar"),
        next(p for p in UNITED_MONARCHY_CONTEXT.points if p.id == "hebron"), next(p for p in BIBLICAL_PLACES if p.id == "bethel"),
        next(p for p in BIBLICAL_PLACES if p.id == "shechem"), next(p for p in BIBLICAL_PLACES if p.id == "haran"),
        next(p for p in BIBLICAL_PLACES if p.id == "mahanaim"), next(p for p in BIBLICAL_PLACES if p.id == "penuel"),
        next(p for p in BIBLICAL_PLACES if p.id == "dothan"), next(p for p in BIBLICAL_PLACES if p.id == "egypt-delta"),
    ],
)

EXODUS_CONTEXT = BiblicalRoute(
    id="exodus-context", title="Êxodo e travessia do deserto: referências geográficas",
    description="Mapa de referências regionais e sítios candidatos associados ao Êxodo. Não reconstrói uma rota contínua: a localização do Sinai, o ponto da travessia do mar e várias estações permanecem debatidos ou sem identificação segura.",
    period="Narrativa do Êxodo e peregrinação — cronologia discutida",
    passage_references=["Êxodo 1–19", "Números 10–14; 20–21; 33", "Deuteronômio 1–4; 34"], route_is_schematic=False,
    points=[next(p for p in BIBLICAL_PLACES if p.id == "pi-ramesses"), next(p for p in BIBLICAL_PLACES if p.id == "kadesh-barnea"),
            next(p for p in BIBLICAL_PLACES if p.id == "mount-nebo"), next(p for p in BIBLICAL_PLACES if p.id == "plains-of-moab")],
)

JUDGES_CONTEXT = BiblicalRoute(
    id="judges-context", title="Israel no período dos Juízes",
    description="Mapa regional de localidades associadas a diferentes ciclos dos Juízes e à transição para a monarquia. Os pontos pertencem a episódios distintos e não devem ser lidos como uma rota ou como fronteiras tribais.",
    period="Período dos Juízes — cronologia e duração debatidas",
    passage_references=["Josué 18", "Juízes 4–8; 13–21", "1 Samuel 1–12", "Rute"], route_is_schematic=False,
    points=[next(p for p in BIBLICAL_PLACES if p.id == pid) for pid in [
        "shiloh","bethel","gibeon","zorah","eshtaol","beth-shemesh","ramah-benjamin","mizpah-benjamin",
        "gibeah-saul","mount-tabor","taanach","megiddo","jezreel","harod-spring","gilead-region","jabesh-gilead"]],
)

EXILE_CONTEXT = BiblicalRoute(
    id="exile-context", title="Queda dos reinos e deslocamentos do exílio",
    description="Mapa contextual de centros relacionados à queda de Samaria, às deportações assírias e ao exílio judaíta na Babilônia. Os pontos representam processos e períodos diferentes, não uma única rota de deportação.",
    period="Séculos VIII–VI a.C.; ondas de deportação distintas",
    passage_references=["2 Reis 17", "2 Reis 24–25", "2 Crônicas 36", "Jeremias 39; 52", "Ezequiel 1"], route_is_schematic=False,
    points=[next(p for p in BIBLICAL_PLACES if p.id == pid) for pid in ["samaria","nineveh","jerusalem","babylon"]],
)

JESUS_EARLY_LIFE_CONTEXT = BiblicalRoute(
    id="jesus-early-life-context", title="Nascimento e infância de Jesus: Mateus e Lucas",
    description="Mapa de localidades mencionadas nos relatos do nascimento e da infância de Jesus. Mateus e Lucas apresentam episódios e ênfases diferentes; os pontos não devem ser ligados como uma única sequência harmonizada. O Egito é representado por região ampla, pois Mateus não nomeia a cidade.",
    period="Nascimento e infância de Jesus — sequência dos Evangelhos, sem datas absolutas impostas",
    passage_references=["Mateus 1–2", "Lucas 1–2"], route_is_schematic=False,
    points=[next(p for p in BIBLICAL_PLACES if p.id == pid) for pid in ["bethlehem","jerusalem","egypt-delta","nazareth"]],
)

JESUS_MINISTRY_CONTEXT = BiblicalRoute(
    id="jesus-ministry-context", title="Regiões e localidades do ministério de Jesus",
    description="Mapa contextual de localidades ligadas a episódios do ministério nos Evangelhos. Os pontos representam episódios em regiões diferentes e não formam uma rota cronológica única.",
    period="Ministério público de Jesus — sequência e duração conforme os Evangelhos",
    passage_references=["Mateus 4–20", "Marcos 1–10", "Lucas 4–19", "João 1–12"], route_is_schematic=False,
    points=[next(p for p in BIBLICAL_PLACES if p.id == pid) for pid in ["nazareth","canah-galilee","capernaum","bethany","jericho","jerusalem","machaerus"]],
)

PAUL_THIRD_JOURNEY = BiblicalRoute(
    id="paul-third-journey",
    title="Terceira viagem missionária de Paulo e retorno a Jerusalém",
    description="Sequência de localidades e escalas narradas em Atos 18:23–21:17. Galácia, Frígia e Macedônia também aparecem como regiões percorridas, mas não são transformadas em pinos de cidade. Quios é uma referência costeira pela qual o navio passou; os marcadores numerados mostram a ordem narrativa, não uma rota física.",
    period="Meados da década de 50 d.C.; cronologia absoluta discutida",
    passage_references=["Atos 18:23–21:17", "1 Coríntios", "2 Coríntios", "Romanos"],
    route_is_schematic=False,
    points=[
        _ordered_point(next(p for p in PAUL_FIRST_JOURNEY.points if p.id == "antioch-syria"), 1),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "ephesus"), 2),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "corinth"), 3),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "philippi"), 4),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "alexandria-troas"), 5),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "assos"), 6),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "mitylene"), 7),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "chios"), 8),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "samos"), 9),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "miletus"), 10),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "cos"), 11),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "rhodes"), 12),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "patara"), 13),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "tyre"), 14),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "ptolemais-acre"), 15),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "caesarea-maritima"), 16),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "jerusalem"), 17),
    ],
)


PAUL_VOYAGE_TO_ROME = BiblicalRoute(
    id="paul-voyage-to-rome",
    title="A viagem de Paulo, prisioneiro, até Roma",
    description="Escalas, referências costeiras e pontos de encontro narrados em Atos 27–28. Cnido e Salmona são referências de passagem, Cauda tem identificação moderna aproximada e Malta é representada como ilha, não como ponto exato do naufrágio. A numeração segue o relato sem desenhar uma linha de navegação.",
    period="Por volta de 59–60 d.C.; datação aproximada",
    passage_references=["Atos 27:1–28:31"],
    route_is_schematic=False,
    points=[
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "caesarea-maritima"), 1),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "sidon"), 2),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "myra"), 3),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "cnidus"), 4),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "salmone"), 5),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "fair-havens"), 6),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "cauda"), 7),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "malta"), 8),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "syracuse"), 9),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "rhegium"), 10),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "puteoli"), 11),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "appii-forum"), 12),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "three-taverns"), 13),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "rome"), 14),
    ],
)


SEVEN_CHURCHES_REVELATION = BiblicalRoute(
    id="seven-churches-revelation",
    title="As sete igrejas do Apocalipse",
    description="Mapa contextual das sete cidades destinatárias de Apocalipse 2–3, numeradas na ordem em que aparecem na mensagem de Apocalipse 1:11. Patmos é mostrada separadamente como cenário da visão; os números não representam uma rota comprovada de mensageiro.",
    period="Final do século I d.C.; datação tradicional frequentemente situada no reinado de Domiciano, com debate acadêmico",
    passage_references=["Apocalipse 1:9–11", "Apocalipse 2–3"],
    route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "patmos"),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "ephesus"), 1),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "smyrna"), 2),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "pergamon"), 3),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "thyatira"), 4),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "sardis"), 5),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "philadelphia-asia"), 6),
        _ordered_point(next(p for p in BIBLICAL_PLACES if p.id == "laodicea"), 7),
    ],
)


PERSIAN_RETURN_CONTEXT = BiblicalRoute(
    id="persian-return-context",
    title="Centros do exílio e do período persa",
    description="Mapa contextual de centros mencionados no exílio, na diáspora e na administração persa. Os pontos não formam uma rota de retorno nem indicam fronteiras imperiais.",
    period="Exílio e período persa — séculos VI–V a.C. (cronologia geral)",
    passage_references=["Esdras 1–6", "Neemias 1–2", "Ester 1–4", "Daniel 8"],
    route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "babylon"),
        next(p for p in BIBLICAL_PLACES if p.id == "susa"),
        next(p for p in BIBLICAL_PLACES if p.id == "ecbatana"),
        next(p for p in BIBLICAL_PLACES if p.id == "jerusalem"),
        next(p for p in BIBLICAL_PLACES if p.id == "mount-gerizim"),
    ],
)

HELLENISTIC_CENTERS_CONTEXT = BiblicalRoute(
    id="hellenistic-centers-context",
    title="Centros do mundo helenístico e do Mediterrâneo oriental",
    description="Mapa contextual de cidades relevantes no período helenístico e no Novo Testamento. Os pontos não formam uma rota nem representam fronteiras políticas.",
    period="Período helenístico e transição para o domínio romano — séculos IV a.C. ao século I d.C.",
    passage_references=["Atos 11:19–26", "Atos 13:1–4", "Atos 18:24", "Atos 21:7", "Atos 27:6"],
    route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "alexandria-egypt"),
        next(p for p in PAUL_FIRST_JOURNEY.points if p.id == "antioch-syria"),
        next(p for p in PAUL_FIRST_JOURNEY.points if p.id == "seleucia"),
        next(p for p in BIBLICAL_PLACES if p.id == "ptolemais-acre"),
        next(p for p in BIBLICAL_PLACES if p.id == "jerusalem"),
        next(p for p in BIBLICAL_PLACES if p.id == "mount-gerizim"),
    ],
)




HERODIAN_JUDEA_CONTEXT = BiblicalRoute(
    id="herodian-judea-context",
    title="Judeia herodiana e região do Mar Morto",
    description="Mapa contextual de fortalezas, centros administrativos e sítios do judaísmo do Segundo Templo. Os pontos não formam uma rota e não indicam fronteiras políticas.",
    period="Período hasmoneu, herodiano e romano — século II a.C. ao século I d.C.",
    passage_references=["Mateus 14:3–12", "Marcos 6:17–29", "Atos 10", "Atos 21–26", "contexto histórico dos Manuscritos do Mar Morto"],
    route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "caesarea-maritima"),
        next(p for p in BIBLICAL_PLACES if p.id == "qumran"),
        next(p for p in BIBLICAL_PLACES if p.id == "masada"),
        next(p for p in BIBLICAL_PLACES if p.id == "herodium"),
        next(p for p in BIBLICAL_PLACES if p.id == "machaerus"),
        next(p for p in BIBLICAL_PLACES if p.id == "jerusalem"),
        next(p for p in BIBLICAL_PLACES if p.id == "jericho"),
        next(p for p in BIBLICAL_PLACES if p.id == "bethlehem"),
    ],
)



JOSHUA_ENTRY_CONTEXT = BiblicalRoute(
    id="joshua-entry-context",
    title="Contexto da entrada de Israel em Canaã",
    description="Mapa regional do acampamento nas planícies de Moabe, da região de Sitim, do Jordão e de Jericó. Os marcadores não formam uma rota exata.",
    period="Transição narrativa entre Deuteronômio e Josué",
    passage_references=["Números 33:48–49", "Deuteronômio 34:1", "Josué 1–3"],
    route_is_schematic=False,
    points=[
        next(p for p in BIBLICAL_PLACES if p.id == "plains-of-moab"),
        next(p for p in BIBLICAL_PLACES if p.id == "mount-nebo"),
        next(p for p in BIBLICAL_PLACES if p.id == "shittim-region"),
        next(p for p in BIBLICAL_PLACES if p.id == "jordan-jericho"),
        next(p for p in BIBLICAL_PLACES if p.id == "jericho"),
    ],
)

def list_known_points():
    """Retorna localidades com classificação de procedência e fontes complementares."""
    return [point for route in list_routes() for point in route.points] + [
        _enrich_point(point) for point in BIBLICAL_PLACES if point.id != "tarshish"
    ]
