"""Regras editoriais de contexto geográfico herdado da narrativa.

O trecho selecionado nem sempre repete a localização estabelecida nos capítulos
anteriores. Estas regras acrescentam contexto regional com referências explícitas,
sem transformar inferências narrativas em afirmações literais do trecho.
"""
import re
import unicodedata


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.replace("–", "-").replace("—", "-")
    return re.sub(r"[^a-z0-9:-]+", " ", value).strip()


def _book_range(passage_label: str):
    label = _normalize(passage_label)
    match = re.search(
        r"\\b(josue|joshua)\\s+(\\d+)(?::(\\d+))?(?:\\s*(?:-|a)\\s*(\\d+)(?::(\\d+))?)?",
        label,
    )
    if not match:
        return None
    start = int(match.group(2))
    # "Josué 1:1–18" é intervalo de versículos do mesmo capítulo;
    # "Josué 1:1–3:17" é intervalo que atravessa capítulos.
    has_cross_chapter_end = match.group(5) is not None
    has_chapter_range = match.group(3) is None and match.group(4) is not None
    end = int(match.group(4)) if has_cross_chapter_end or has_chapter_range else start
    return ("josue", min(start, end), max(start, end))


def inherited_geography_context(passage_label: str) -> dict | None:
    """Retorna contexto espacial conhecido para passagens que começam no meio da narrativa."""
    parsed = _book_range(passage_label)
    if not parsed:
        return None
    book, start, end = parsed
    if book != "josue" or start > 3 or end < 1:
        return None

    # Josué 1 herda o cenário de Números 22; 25; 33 e Deuteronômio 34.
    # Sitim é acrescentado quando o recorte alcança Josué 2–3, onde o nome aparece.
    stages = [
        {
            "place": "Planícies de Moabe",
            "modern_equivalent": "Vale do Jordão, margem oriental (região ampla)",
            "modern_region": "Região de Balqa, Jordânia",
            "reference": "Números 22:1; 33:48–49; Deuteronômio 34:1; Josué 1:2",
            "confidence": "biblical",
            "note": "Cenário herdado do fim de Deuteronômio: Israel está acampado a leste do Jordão, diante de Jericó. O marcador representa uma região, não o ponto exato do acampamento.",
        },
        {
            "place": "Monte Nebo",
            "modern_equivalent": "Jebel Neba / Ras Siyagha (identificação tradicional)",
            "modern_region": "Região de Madaba, Jordânia",
            "reference": "Deuteronômio 34:1–5",
            "confidence": "traditional",
            "note": "Local tradicionalmente associado ao episódio da morte de Moisés. É um ponto de contexto imediatamente anterior a Josué, não o local do acampamento de Israel; a identificação do cume exato tem nuances topográficas.",
        },
        {
            "place": "Rio Jordão (trecho diante de Jericó)",
            "modern_equivalent": "Rio Jordão",
            "modern_region": "Vale do Jordão, entre a atual Jordânia e a Cisjordânia",
            "reference": "Josué 1:2; 3:1–17",
            "confidence": "biblical",
            "note": "O rio é a barreira geográfica a atravessar. O ponto marca apenas o trecho regional diante de Jericó; o local exato da travessia não deve ser afirmado como certo.",
        },
        {
            "place": "Jericó",
            "modern_equivalent": "Tell es-Sultan / Jericho",
            "modern_region": "Cisjordânia",
            "reference": "Deuteronômio 34:1; Josué 2–6",
            "confidence": "historical",
            "note": "Cidade de referência do outro lado do Jordão, diante das campinas de Moabe. O mapa a usa como referência regional da narrativa.",
        },
    ]
    if end >= 2:
        stages.insert(
            2,
            {
                "place": "Sitim / Abel-Sitim (região)",
                "modern_equivalent": "Área das propostas Tell el-Hammam / Tell el-Kefrein",
                "modern_region": "Vale do Jordão oriental, Jordânia",
                "reference": "Números 25:1; 33:49; Josué 2:1; 3:1",
                "confidence": "disputed",
                "note": "Sitim é o ponto de partida mencionado em Josué 2:1 e 3:1. Sua identificação moderna não é definitiva: Tell el-Hammam e Tell el-Kefrein são propostas concorrentes. O marcador é regional e não fixa o acampamento em um sítio específico.",
            },
        )

    return {
        "event": "Acampamento de Israel nas planícies de Moabe e preparação para atravessar o Jordão",
        "map_type": "regional_context",
        "route_stages": stages,
        "uncertainty_note": (
            "O cenário regional é sustentado pela sequência de Números, Deuteronômio e Josué. "
            "A posição exata do acampamento, a identificação de Sitim e o ponto da travessia "
            "não são precisos; o mapa mostra contexto regional, sem traçar uma rota."
        ),
        "visual_brief": (
            "Mapa regional do vale do Jordão: planícies de Moabe a leste, rio Jordão ao centro "
            "e Jericó a oeste. Quando Josué 2–3 estiver incluído, indicar Sitim como região "
            "de partida com identificação debatida. Marcadores sem linha de rota."
        ),
        "context_origin": "inherited_narrative_context",
    }
