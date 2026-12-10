"""Seleção editorial de mapas históricos esquemáticos por período bíblico.

Os mapas vetoriais são ilustrações didáticas, não polígonos georreferenciados.
A seleção é conservadora: só apresenta um atlas quando a referência indica
claramente o período da monarquia unida ou dividida.
"""
import re
import unicodedata


def _normalized(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\\s+", " ", value).strip()


def select_historical_atlas(passage_label: str | None) -> dict | None:
    label = _normalized(passage_label or "")
    if not label:
        return None

    # A ruptura política e o período posterior: Reis, Crônicas, profetas do reino dividido.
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
        return {
            "key": "divided-kingdom",
            "title": "Os reinos de Israel e Judá",
            "period": "Monarquia dividida",
            "confidence": "reconstrução esquemática; fronteiras variaram ao longo do período",
        }

    united_markers = (
        "1 samuel", "2 samuel", "1 cronicas", "2 cronicas 1",
        "2 cronicas 2", "2 cronicas 3", "2 cronicas 4", "2 cronicas 5",
        "2 cronicas 6", "2 cronicas 7", "2 cronicas 8", "2 cronicas 9",
        "1 reis 1", "1 reis 2", "1 reis 3", "1 reis 4", "1 reis 5",
        "1 reis 6", "1 reis 7", "1 reis 8", "1 reis 9", "1 reis 10",
        "1 reis 11",
    )
    if any(marker in label for marker in united_markers):
        return {
            "key": "united-monarchy",
            "title": "A monarquia unida",
            "period": "Saul, Davi e Salomão",
            "confidence": "esfera de influência e limites políticos aproximados",
        }
    return None
