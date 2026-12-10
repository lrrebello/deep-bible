from app.schemas.geography import BiblicalRoute, MapPoint

# Coordenadas modernas aproximadas. A linha da rota é esquemática, não uma reconstrução
# de estradas antigas. A cronologia é aproximada e pode variar entre pesquisadores.
PAUL_FIRST_JOURNEY = BiblicalRoute(
    id="paul-first-journey",
    title="Primeira viagem missionária de Paulo",
    description="Percurso associado a Atos 13–14. As cidades são localizações modernas aproximadas; a ligação entre elas é apenas didática.",
    period="Aproximadamente 46–48 d.C. (datação discutida)",
    passage_references=["Atos 13", "Atos 14"],
    route_is_schematic=True,
    points=[
        MapPoint(id="antioch-syria", name="Antioquia da Síria", latitude=36.2021, longitude=36.1600, passage="Atos 13:1–3", note="Comunidade que envia Barnabé e Saulo.", location_confidence="approximate"),
        MapPoint(id="seleucia", name="Selêucia", latitude=36.1280, longitude=35.9290, passage="Atos 13:4", note="Porto de partida.", location_confidence="approximate"),
        MapPoint(id="salamis", name="Salamina", latitude=35.1856, longitude=33.9020, passage="Atos 13:5", note="Pregaram nas sinagogas.", location_confidence="high"),
        MapPoint(id="paphos", name="Pafos", latitude=34.7754, longitude=32.4245, passage="Atos 13:6–12", note="Encontro com o procônsul Sérgio Paulo e Elimas.", location_confidence="high"),
        MapPoint(id="perga", name="Perge", latitude=36.9614, longitude=30.8520, passage="Atos 13:13; 14:25", note="João Marcos retorna a Jerusalém.", location_confidence="high"),
        MapPoint(id="pisidian-antioch", name="Antioquia da Pisídia", latitude=38.2960, longitude=31.1900, passage="Atos 13:14–52", note="Paulo anuncia na sinagoga.", location_confidence="approximate"),
        MapPoint(id="iconium", name="Icônio", latitude=37.8714, longitude=32.4846, passage="Atos 14:1–6", note="Pregação e oposição.", location_confidence="high"),
        MapPoint(id="lystra", name="Listra", latitude=37.5774, longitude=32.4430, passage="Atos 14:8–20", note="Cura de um homem e oposição posterior.", location_confidence="approximate"),
        MapPoint(id="derbe", name="Derbe", latitude=37.3650, longitude=33.0330, passage="Atos 14:20–21", note="Anúncio do evangelho e formação de discípulos.", location_confidence="approximate"),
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


def list_routes():
    return [PAUL_FIRST_JOURNEY, UNITED_MONARCHY_CONTEXT]


def get_route(route_id: str):
    return next((route for route in list_routes() if route.id == route_id), None)


# Catálogo compartilhado de localidades bíblicas com equivalências modernas.
# Coordenadas de sítios/cidades identificáveis; regiões amplas usam marcador simbólico
# e nunca devem ser interpretadas como ponto exato de chegada ou fronteira.
BIBLICAL_PLACES = [
    MapPoint(id="ur-of-chaldeans", name="Ur dos caldeus", modern_name="Tell el-Muqayyar",
             modern_region="Sul do Iraque", latitude=30.9626, longitude=46.1031,
             passage="Gênesis 11:28,31; 15:7",
             note="Identificação tradicional amplamente utilizada; não determina o trajeto da família.",
             location_confidence="approximate"),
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
             location_confidence="disputed"),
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
             location_confidence="high"),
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
]


def list_known_points():
    """Retorna localidades com coordenadas aprovadas para uso em mapas de estudos."""
    return [point for route in list_routes() for point in route.points] + [
        point for point in BIBLICAL_PLACES if point.id != "tarshish"
    ]
