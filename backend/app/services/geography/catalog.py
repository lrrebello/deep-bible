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


def list_routes():
    return [PAUL_FIRST_JOURNEY]


def get_route(route_id: str):
    return next((route for route in list_routes() if route.id == route_id), None)
