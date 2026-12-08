def get_demo_study():
    return {
        "id": "genesis-1-3-demo",
        "title": "Gênesis 1–3",
        "subtitle": "Criação, humanidade e queda",
        "passage": "Gênesis 1–3",
        "summary": (
            "Estudo demonstrativo que acompanha a narrativa da criação, a formação "
            "do ser humano, o jardim e a entrada do pecado."
        ),
        "mind_map": {
            "nodes": [
                {"id": "root", "type": "study", "position": {"x": 360, "y": 30},
                 "data": {"label": "Gênesis 1–3", "description": "A origem, a vocação humana e a ruptura."}},
                {"id": "creation", "type": "topic", "position": {"x": 40, "y": 190},
                 "data": {"label": "Criação", "description": "Deus cria e ordena todas as coisas."}},
                {"id": "human", "type": "topic", "position": {"x": 290, "y": 190},
                 "data": {"label": "Humanidade", "description": "Imagem de Deus, dignidade e responsabilidade."}},
                {"id": "garden", "type": "topic", "position": {"x": 540, "y": 190},
                 "data": {"label": "Jardim", "description": "Vocação, comunhão e mandamento."}},
                {"id": "fall", "type": "topic", "position": {"x": 790, "y": 190},
                 "data": {"label": "Queda", "description": "Desobediência, vergonha e consequências."}},
                {"id": "order", "type": "detail", "position": {"x": 40, "y": 360},
                 "data": {"label": "Ordem e bondade", "description": "A criação é apresentada como boa."}},
                {"id": "image", "type": "detail", "position": {"x": 290, "y": 360},
                 "data": {"label": "Imagem de Deus", "description": "Gênesis 1:26–28."}},
                {"id": "steward", "type": "detail", "position": {"x": 540, "y": 360},
                 "data": {"label": "Cultivar e guardar", "description": "Gênesis 2:15."}},
                {"id": "promise", "type": "detail", "position": {"x": 790, "y": 360},
                 "data": {"label": "Esperança", "description": "Gênesis 3:15 é frequentemente lido na tradição cristã como anúncio inicial de redenção."}}
            ],
            "edges": [
                {"id": "e1", "source": "root", "target": "creation"},
                {"id": "e2", "source": "root", "target": "human"},
                {"id": "e3", "source": "root", "target": "garden"},
                {"id": "e4", "source": "root", "target": "fall"},
                {"id": "e5", "source": "creation", "target": "order"},
                {"id": "e6", "source": "human", "target": "image"},
                {"id": "e7", "source": "garden", "target": "steward"},
                {"id": "e8", "source": "fall", "target": "promise"}
            ]
        },
        "timeline": [
            {"period": "Gênesis 1:1–2:3", "title": "A criação", "description": "Deus cria e ordena o mundo."},
            {"period": "Gênesis 2:4–25", "title": "O jardim e a humanidade", "description": "O ser humano recebe vocação e limites."},
            {"period": "Gênesis 3:1–7", "title": "A tentação e a queda", "description": "A confiança é rompida pela desobediência."},
            {"period": "Gênesis 3:8–24", "title": "Consequências e esperança", "description": "Julgamento, saída do jardim e expectativa de redenção."}
        ],
        "historical_context": [
            {"title": "Gênero e contexto literário", "text": "Gênesis abre a narrativa bíblica com linguagem teológica e narrativa sobre Deus, criação e humanidade. Questões de gênero literário e relação com textos do antigo Oriente Próximo são debatidas."},
            {"title": "Leituras cristãs", "text": "Tradições cristãs concordam na importância teológica da criação e da queda, mas divergem sobre cronologia, historicidade de certos detalhes e modelos de interpretação."}
        ],
        "notice": "Conteúdo demonstrativo para validar a interface. Deve ser revisado e enriquecido com fontes bíblicas e acadêmicas."
    }
