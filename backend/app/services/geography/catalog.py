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
