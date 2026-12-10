"""Atlas bíblico editorial: seleção por acontecimento, não apenas por livro.

As ilustrações são esquemáticas. Localizações e percursos incertos são
explicitamente rotulados; o catálogo não transforma hipóteses em fatos.
"""
import re
import unicodedata


def _normalized(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", value).strip()


def select_historical_atlas(passage_label: str | None, study: dict | None = None) -> dict | None:
    study = study or {}
    label = _normalized(passage_label or "")
    text = _normalized(" ".join([
        str(study.get("title") or ""), str(study.get("summary") or ""),
        str(study.get("subtitle") or ""),
        " ".join(str(x.get("title") or "") + " " + str(x.get("explanation") or "")
                 for x in (study.get("structure") or []) if isinstance(x, dict)),
        " ".join(str(x.get("place_name") or "") + " " + str(x.get("note") or "")
                 for x in (study.get("geography") or []) if isinstance(x, dict)),
    ]))
    combined = f"{label} {text}"
    map_plan = study.get("geography_map")
    if not isinstance(map_plan, dict):
        map_plan = {}
    suggested = map_plan.get("suggested_atlas")

    # A indicação estruturada da IA é aceita apenas para chaves do catálogo.
    if isinstance(suggested, str) and suggested in {"abraham-journey", "exodus", "united-monarchy", "divided-kingdom", "paul-first-journey"}:
        combined = f"{combined} {suggested.replace('-', ' ')}"

    if suggested == "exodus" or any(x in combined for x in ("travessia do mar", "mar vermelho", "mar dos juncos", "saida do egito")) or bool(re.search(r"exodo\s+1[2-5]", label)):
        return {
            "key": "exodus",
            "title": "O Êxodo e a travessia do mar",
            "period": "Saída do Egito e caminho pelo deserto",
            "map_type": "itinerary_with_hypotheses",
            "confidence": "Percurso geral e local exato da travessia são objeto de debate.",
            "references": ["Êxodo 12–15", "Números 33"],
        }

    if suggested == "abraham-journey" or any(x in combined for x in ("jornada de abraao", "jornadas de abraao", "ur dos caldeus", "harã", "haran", "patriarcas")) or bool(re.search(r"genesis\s+1[123]", label)):
        return {
            "key": "abraham-journey",
            "title": "As jornadas de Abraão",
            "period": "Período patriarcal · cronologia e identificações antigas debatidas",
            "map_type": "itinerary",
            "confidence": "Ur e Harã são identificações tradicionais; etapas e caminhos exatos são aproximados.",
            "references": ["Gênesis 11:27–32", "Gênesis 12:1–20", "Gênesis 13:1–18"],
        }

    if suggested == "paul-first-journey" or bool(re.search(r"atos\s+1[34]", label)):
        return {
            "key": "paul-first-journey",
            "title": "A primeira viagem missionária de Paulo",
            "period": "Viagem missionária narrada em Atos 13–14",
            "map_type": "itinerary",
            "confidence": "Localização das cidades é bem estabelecida em geral; o traçado exato entre elas é esquemático.",
            "references": ["Atos 13", "Atos 14"],
        }

    # Monarquia dividida tem precedência sobre marcadores gerais de Reis/Crônicas.
    divided_markers = (
        "1 reis 12", "2 reis", "2 cronicas 10", "2 cronicas 11",
        "2 cronicas 12", "2 cronicas 13", "2 cronicas 14", "2 cronicas 15",
        "2 cronicas 16", "2 cronicas 17", "2 cronicas 18", "2 cronicas 19",
        "2 cronicas 20", "2 cronicas 21", "2 cronicas 22", "2 cronicas 23",
        "2 cronicas 24", "2 cronicas 25", "2 cronicas 26", "2 cronicas 27",
        "2 cronicas 28", "2 cronicas 29", "2 cronicas 30", "2 cronicas 31",
        "2 cronicas 32", "2 cronicas 33", "2 cronicas 34", "2 cronicas 35",
        "2 cronicas 36", "isaias", "oseias", "amos", "miqueias", "naum",
        "sofonias", "jeremias", "ezequiel",
    )
    if any(marker in label for marker in divided_markers):
        return {"key": "divided-kingdom", "title": "Os reinos de Israel e Judá",
                "period": "Monarquia dividida", "map_type": "territory",
                "confidence": "Reconstrução esquemática; fronteiras variaram ao longo do período.",
                "references": ["1 Reis 12", "2 Reis 14–17", "2 Crônicas 10–13"]}

    united_markers = (
        "1 samuel", "2 samuel", "1 cronicas", "2 cronicas 1",
        "2 cronicas 2", "2 cronicas 3", "2 cronicas 4", "2 cronicas 5",
        "2 cronicas 6", "2 cronicas 7", "2 cronicas 8", "2 cronicas 9",
        "1 reis 1", "1 reis 2", "1 reis 3", "1 reis 4", "1 reis 5",
        "1 reis 6", "1 reis 7", "1 reis 8", "1 reis 9", "1 reis 10", "1 reis 11",
    )
    if any(marker in label for marker in united_markers):
        return {"key": "united-monarchy", "title": "A monarquia unida",
                "period": "Saul, Davi e Salomão", "map_type": "territory",
                "confidence": "Esfera de influência e limites políticos aproximados.",
                "references": ["2 Samuel 5–10", "1 Crônicas 18–20", "1 Reis 4:21–24"]}
    return None
