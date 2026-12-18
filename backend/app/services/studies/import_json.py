"""Validação da importação de estudo por JSON (Central Editorial).

O JSON aceito é o conteúdo de um estudo no mesmo esquema que a geração
produz (STUDY_RESPONSE_SCHEMA), podendo trazer também os campos extras que
um estudo salvo já carrega (generation_metadata, passage_label etc.).
Erros são humanos e dizem o que falta ou está errado; nada é criado quando
a validação falha.
"""
import json

from app.services.ai.client import STUDY_RESPONSE_SCHEMA

MAX_IMPORT_BYTES = 2_000_000

# Campos que um estudo salvo pode trazer além do esquema de geração.
EXTRA_KEYS = {
    "generation_metadata": dict,
    "passage_label": str,
    "translation": str,
    "audience_age_group": str,
    "audience_label": str,
    "visualizations": dict,
    "geography_map": dict,
    "key_ideas": list,
}

_TYPE_LABEL = {str: "texto", list: "lista", dict: "objeto"}
_SCHEMA_TYPE = {"string": str, "array": list, "object": dict}


class StudyImportError(ValueError):
    """Erro de importação com mensagem pronta para mostrar ao usuário."""


def parse_study_json(raw: str) -> dict:
    if not raw or not raw.strip():
        raise StudyImportError("Nenhum JSON foi enviado. Escolha um arquivo .json ou cole o conteúdo do estudo.")
    if len(raw.encode("utf-8")) > MAX_IMPORT_BYTES:
        raise StudyImportError("O JSON é grande demais para importar (limite de 2 MB). Confira se o arquivo é mesmo um estudo.")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise StudyImportError(
            f"O conteúdo não é um JSON válido: erro na linha {exc.lineno}, coluna {exc.colno} ({exc.msg}). "
            "Confira se copiou o arquivo inteiro, sem cortar o começo ou o fim."
        ) from exc
    return validate_study_content(data)


def validate_study_content(data) -> dict:
    if not isinstance(data, dict):
        raise StudyImportError(
            "O JSON precisa ser um objeto de estudo (começando com { e com campos como \"title\" e \"summary\"), "
            f"mas veio {'uma lista' if isinstance(data, list) else type(data).__name__}."
        )
    # Aceita também um envelope {"content": {...}} ou {"study": {...}}.
    if "title" not in data:
        for envelope in ("content", "study"):
            inner = data.get(envelope)
            if isinstance(inner, dict) and "title" in inner:
                data = inner
                break

    properties = STUDY_RESPONSE_SCHEMA["properties"]
    required = STUDY_RESPONSE_SCHEMA["required"]
    problems: list[str] = []

    missing = [key for key in required if key not in data]
    if missing:
        problems.append("faltam campos obrigatórios do estudo: " + ", ".join(missing))

    unknown = [key for key in data if key not in properties and key not in EXTRA_KEYS]
    if unknown:
        problems.append(
            "campos desconhecidos (não fazem parte do esquema de estudo): " + ", ".join(sorted(unknown))
        )

    for key, spec in properties.items():
        if key not in data:
            continue
        expected = _SCHEMA_TYPE.get(spec.get("type"))
        value = data[key]
        if expected and not isinstance(value, expected):
            problems.append(
                f"o campo \"{key}\" deveria ser {_TYPE_LABEL[expected]}, mas veio "
                f"{'lista' if isinstance(value, list) else 'objeto' if isinstance(value, dict) else type(value).__name__}"
            )
            continue
        if expected is list:
            item_type = _SCHEMA_TYPE.get((spec.get("items") or {}).get("type"))
            if item_type:
                bad = [i + 1 for i, item in enumerate(value) if not isinstance(item, item_type)]
                if bad:
                    problems.append(
                        f"o campo \"{key}\" tem itens que não são {_TYPE_LABEL[item_type]} "
                        f"(posição {', '.join(str(i) for i in bad[:5])})"
                    )

    for key, expected in EXTRA_KEYS.items():
        if key in data and data[key] is not None and not isinstance(data[key], expected):
            problems.append(f"o campo \"{key}\" deveria ser {_TYPE_LABEL[expected]}")

    if isinstance(data.get("title"), str) and not data["title"].strip():
        problems.append("o campo \"title\" está vazio — o estudo precisa de um título")
    if isinstance(data.get("summary"), str) and not data["summary"].strip():
        problems.append("o campo \"summary\" está vazio — o estudo precisa de um resumo")

    if problems:
        raise StudyImportError(
            "Não deu para importar este JSON: " + "; ".join(problems) + ". Nada foi criado."
        )
    return data
