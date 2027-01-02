"""Validação da importação de estudo por JSON (Central Editorial).

O JSON aceito é o conteúdo de um estudo no mesmo esquema que a geração
produz (STUDY_RESPONSE_SCHEMA), podendo trazer também os campos extras que
um estudo salvo já carrega (generation_metadata, passage_label etc.).
Erros são humanos e dizem o que falta ou está errado; nada é criado quando
a validação falha.
"""
import base64
import binascii
import hashlib
import json
import math
import re
import unicodedata

from app.services.ai.client import STUDY_RESPONSE_SCHEMA
from app.services.geography.catalog import list_known_points

# O pacote pode trazer imagens embutidas em base64; o teto total acompanha
# os limites por imagem abaixo. O teto de imagens embutidas é limite
# técnico do pacote, não meta de quantidade por estudo.
MAX_IMPORT_BYTES = 10_000_000
MAX_IMPORTED_IMAGES = 6
MAX_IMPORTED_IMAGE_BYTES = 1_500_000
MAX_IMPORTED_IMAGES_TOTAL_BYTES = 6_000_000
MAX_MAP_PLACES = 30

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
    # Pacote opcional vindo de IA externa: proposta de mapa e imagens.
    # Entram sempre como propostas pendentes na Central Editorial; nunca
    # são publicadas direto e o base64 não fica salvo no conteúdo do estudo.
    "map_proposal": dict,
    "image_proposals": list,
}

_TYPE_LABEL = {str: "texto", list: "lista", dict: "objeto"}
_SCHEMA_TYPE = {"string": str, "array": list, "object": dict}

# IAs externas às vezes enriquecem uma lista de textos com objetos
# {title, reflection, reference, question}. Aceitamos somente campos
# textuais conhecidos e achatamos o objeto sem descartar conteúdo; qualquer
# estrutura fora disso continua sendo recusada com erro humano.
_TEXT_LIST_FIELDS = {
    "pastoral_reflections": {
        "title": ("title", "titulo", "título", "heading"),
        "body": (
            "reflection", "reflexao", "reflexão", "text", "texto", "content",
            "conteudo", "conteúdo", "description", "descricao", "descrição",
            "application", "aplicacao", "aplicação", "note", "nota",
        ),
        "question": ("question", "pergunta"),
        "reference": ("reference", "referencia", "referência", "references", "referencias", "referências"),
    },
    "limitations": {
        "title": ("title", "titulo", "título", "heading"),
        "body": (
            "limitation", "limitacao", "limitação", "text", "texto", "content",
            "conteudo", "conteúdo", "description", "descricao", "descrição",
            "note", "nota", "observation", "observacao", "observação",
        ),
        "question": (),
        "reference": ("reference", "referencia", "referência", "references", "referencias", "referências"),
    },
    "sources_to_verify": {
        "title": ("title", "titulo", "título", "heading"),
        "body": (
            "source", "fonte", "text", "texto", "content", "conteudo", "conteúdo",
            "description", "descricao", "descrição", "locator", "localizador", "url",
            "note", "nota", "observation", "observacao", "observação",
        ),
        "question": (),
        "reference": ("reference", "referencia", "referência", "references", "referencias", "referências"),
    },
}


def _clean_text(value) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def _normalize_text_list_item(field: str, item) -> str | None:
    """Achata um objeto textual conhecido; None se não for seguro normalizar."""
    if isinstance(item, str):
        return item
    if not isinstance(item, dict) or not item:
        return None

    groups = _TEXT_LIST_FIELDS[field]
    allowed = {key for keys in groups.values() for key in keys}
    if set(item) - allowed:
        return None

    values: dict[str, list[str]] = {group: [] for group in groups}
    for group, keys in groups.items():
        for key in keys:
            if key not in item:
                continue
            raw = item[key]
            if group == "reference" and isinstance(raw, list):
                cleaned = [_clean_text(part) for part in raw]
                if not cleaned or any(part is None for part in cleaned):
                    return None
                values[group].extend(cleaned)
                continue
            cleaned = _clean_text(raw)
            if cleaned is None:
                return None
            values[group].append(cleaned)

    # Título/referência sozinhos não são uma reflexão, limitação ou fonte.
    if not values["body"] and not values["question"]:
        return None

    parts: list[str] = []
    if values["title"]:
        parts.append(": ".join(values["title"]) + ":")
    parts.extend(values["body"])
    for question in values["question"]:
        if question.lower().startswith(("pergunta", "para refletir")):
            parts.append(question)
        else:
            parts.append(f"Pergunta para hoje: {question}")
    text = " ".join(parts)
    references = [ref for ref in values["reference"] if ref not in text]
    if references:
        text += f" ({'; '.join(references)})"
    return text


def _normalize_text_lists(data: dict) -> None:
    for field in _TEXT_LIST_FIELDS:
        value = data.get(field)
        if isinstance(value, list):
            data[field] = [
                normalized if (normalized := _normalize_text_list_item(field, item)) is not None else item
                for item in value
            ]


def _normalize_place_name_aliases(data: dict) -> None:
    """Aceita o alias que a IA externa confunde entre geography e mapa.

    Em ``geography`` o nome do lugar é ``place_name``; em
    ``map_proposal.places`` é ``name``. Como o prompt dizia "mesmos campos
    de geography", geradores reais (Gênesis 10/11, 2026-12-26) trouxeram
    ``place_name`` também nos lugares do mapa e a importação recusava o
    estudo inteiro. Normaliza para a chave canônica de cada lista antes
    de validar, sem descartar nome já presente: a chave canônica vence e
    o alias só preenche quando ela falta ou está vazia.
    """
    proposal = data.get("map_proposal")
    if isinstance(proposal, dict) and isinstance(proposal.get("places"), list):
        for place in proposal["places"]:
            if not isinstance(place, dict) or "place_name" not in place:
                continue
            alias = place.pop("place_name")
            if not _clean_text(place.get("name")) and _clean_text(alias):
                place["name"] = alias.strip()
    geography = data.get("geography")
    if isinstance(geography, list):
        for item in geography:
            if not isinstance(item, dict) or "name" not in item:
                continue
            # Só mexe se o item é de lugar (tem papel geográfico) e o
            # place_name canônico falta; "name" avulso continua recusado
            # pela validação de esquema quando não for esse caso.
            if "geographic_role" not in item or _clean_text(item.get("place_name")):
                continue
            alias = item.pop("name")
            if _clean_text(alias):
                item["place_name"] = alias.strip()


class StudyImportError(ValueError):
    """Erro de importação com mensagem pronta para mostrar ao usuário."""


def resolve_import_passage_label(content: dict, fallback: str | None = None) -> str:
    """A passagem do arquivo manda; a tela só preenche quando ela falta."""
    metadata = content.get("generation_metadata")
    metadata = metadata if isinstance(metadata, dict) else {}
    for candidate in (content.get("passage_label"), metadata.get("passage_label"), fallback):
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return ""


def normalize_import_audience(content: dict) -> str:
    metadata = content.get("generation_metadata")
    metadata = metadata if isinstance(metadata, dict) else {}
    raw = content.get("audience_age_group") or metadata.get("audience_age_group") or "adult"
    aliases = {
        "child": "child", "crianca": "child", "criança": "child", "infantil": "child",
        "youth": "youth", "jovem": "youth", "jovens": "youth",
        "adult": "adult", "adulto": "adult", "adultos": "adult",
    }
    return aliases.get(str(raw).strip().lower(), "adult")


# ---------------------------------------------------------------------------
# Pacote opcional: proposta de mapa + imagens embutidas
# ---------------------------------------------------------------------------

_MAP_CONFIDENCES = {"high", "approximate", "disputed", "symbolic"}
_MAP_BASES = {
    "biblical_text", "ancient_historical_source", "archaeological_identification",
    "religious_tradition", "local_tradition", "academic_consensus",
    "scholarly_hypothesis", "regional_marker", "not_assessed",
}
_MAP_ROLES = {
    "narrative_setting", "journey_stop", "origin", "destination",
    "political_region", "historical_reference", "symbolic_reference",
}
# Coordenada só entra com identificação consensual declarada: confiança alta,
# base forte e nota explicando o consenso. Nunca coordenada inventada.
_COORDINATE_BASES = {"academic_consensus", "archaeological_identification"}
# Mesma área plausível do mundo bíblico usada na correção manual de pontos.
_MAP_LAT_RANGE = (5.0, 55.0)
_MAP_LNG_RANGE = (-15.0, 65.0)
_MAP_PLACE_KEYS = {
    "name", "modern_equivalent", "modern_region", "reference", "note",
    "confidence", "identification_basis", "geographic_role", "visit_order",
    "latitude", "longitude", "confidence_note",
}
_IMAGE_KEYS = {"scene_index", "caption", "alt_text", "brief", "mime_type", "data_base64"}
_IMAGE_MIMES = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}


def _text_field(item: dict, key: str, limit: int, problems: list[str], where: str) -> str:
    value = item.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        problems.append(f"{where}: o campo \"{key}\" deveria ser texto")
        return ""
    return value.strip()[:limit]


def _validate_map_proposal(data: dict, problems: list[str]) -> None:
    proposal = data.get("map_proposal")
    if proposal is None:
        return
    if not isinstance(proposal, dict):
        return  # o tipo errado já é reportado pela checagem de EXTRA_KEYS
    unknown = set(proposal) - {"title", "event_description", "map_type",
                               "uncertainty_note", "references", "places"}
    if unknown:
        problems.append("map_proposal tem campos desconhecidos: " + ", ".join(sorted(unknown)))
    places = proposal.get("places")
    if not isinstance(places, list) or not places:
        problems.append("map_proposal.places precisa ser uma lista com pelo menos um lugar")
        return
    if len(places) > MAX_MAP_PLACES:
        problems.append(f"map_proposal.places tem lugares demais (máximo {MAX_MAP_PLACES})")
    references = proposal.get("references")
    if references is not None and (
        not isinstance(references, list)
        or any(not isinstance(ref, str) for ref in references)
    ):
        problems.append("map_proposal.references deveria ser uma lista de textos")
    seen_names: set[str] = set()
    for index, place in enumerate(places, start=1):
        where = f"map_proposal.places[{index}]"
        if not isinstance(place, dict):
            problems.append(f"{where} deveria ser um objeto com nome, referência e confiança")
            continue
        unknown = set(place) - _MAP_PLACE_KEYS
        if unknown:
            problems.append(f"{where} tem campos desconhecidos: " + ", ".join(sorted(unknown)))
        name = _text_field(place, "name", 120, problems, where)
        if not name:
            problems.append(f"{where} está sem \"name\" (nome do lugar)")
        elif name.casefold() in seen_names:
            problems.append(f"{where}: lugar repetido na proposta de mapa: {name}")
        seen_names.add(name.casefold())
        for key, limit in (("modern_equivalent", 160), ("modern_region", 160),
                           ("reference", 100), ("note", 500), ("confidence_note", 500)):
            _text_field(place, key, limit, problems, where)
        confidence = place.get("confidence")
        if confidence not in _MAP_CONFIDENCES:
            problems.append(
                f"{where} ({name or 'sem nome'}): \"confidence\" deve ser high, "
                "approximate, disputed ou symbolic"
            )
        basis = place.get("identification_basis")
        if basis not in _MAP_BASES:
            problems.append(f"{where} ({name or 'sem nome'}): \"identification_basis\" inválida")
        role = place.get("geographic_role")
        if role not in _MAP_ROLES:
            problems.append(f"{where} ({name or 'sem nome'}): \"geographic_role\" inválida")
        order = place.get("visit_order")
        if order is not None and (not isinstance(order, int) or isinstance(order, bool) or order < 1):
            problems.append(f"{where}: \"visit_order\" deve ser um inteiro a partir de 1")
        latitude, longitude = place.get("latitude"), place.get("longitude")
        if (latitude is None) != (longitude is None):
            problems.append(
                f"{where} ({name or 'sem nome'}): latitude e longitude vêm juntas ou nenhuma das duas"
            )
            continue
        if latitude is None:
            continue
        if (not isinstance(latitude, (int, float)) or isinstance(latitude, bool)
                or not isinstance(longitude, (int, float)) or isinstance(longitude, bool)
                or not math.isfinite(latitude) or not math.isfinite(longitude)):
            problems.append(f"{where} ({name or 'sem nome'}): coordenadas devem ser números")
            continue
        if not (_MAP_LAT_RANGE[0] <= latitude <= _MAP_LAT_RANGE[1]
                and _MAP_LNG_RANGE[0] <= longitude <= _MAP_LNG_RANGE[1]):
            problems.append(
                f"{where} ({name or 'sem nome'}): coordenadas fora da área plausível "
                "do mundo bíblico; confira se latitude/longitude não foram trocadas"
            )
        if confidence != "high" or basis not in _COORDINATE_BASES:
            problems.append(
                f"{where} ({name or 'sem nome'}): coordenada só é aceita com identificação "
                "consensual (confidence \"high\" e identification_basis "
                "\"academic_consensus\" ou \"archaeological_identification\"). "
                "Sem consenso, proponha o lugar sem coordenadas"
            )
        if role in {"historical_reference", "symbolic_reference"}:
            problems.append(
                f"{where} ({name or 'sem nome'}): lugar simbólico ou só de referência "
                "histórica não recebe coordenada"
            )
        if not _clean_text(place.get("confidence_note")):
            problems.append(
                f"{where} ({name or 'sem nome'}): lugar com coordenada precisa de "
                "\"confidence_note\" explicando a identificação consensual"
            )


def _decode_imported_image(raw: str) -> tuple[bytes, str] | None:
    """Decodifica base64 (cru ou data URI) e confere os magic bytes.

    Devolve (bytes, mime) ou None se não for PNG/JPEG/WebP de verdade.
    SVG e URL externa são recusados de propósito: SVG pode carregar script
    e URL pode expirar, mudar ou apontar para onde não deve.
    """
    text = raw.strip()
    match = re.match(r"^data:(image/[a-z0-9.+-]+);base64,(.*)$", text, re.IGNORECASE | re.DOTALL)
    declared = None
    if match:
        declared = match.group(1).lower()
        text = match.group(2)
    text = re.sub(r"\s+", "", text)
    try:
        decoded = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        return None
    if decoded[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "image/png"
    elif decoded[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    elif decoded[:4] == b"RIFF" and decoded[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        return None
    if declared and declared != mime:
        return None
    return decoded, mime


def _validate_image_proposals(data: dict, problems: list[str]) -> None:
    proposals = data.get("image_proposals")
    if proposals is None:
        return
    if not isinstance(proposals, list):
        return  # o tipo errado já é reportado pela checagem de EXTRA_KEYS
    if len(proposals) > MAX_IMPORTED_IMAGES:
        problems.append(
            f"image_proposals passou do teto técnico de imagens embutidas "
            f"(máximo {MAX_IMPORTED_IMAGES} no pacote; as demais cenas podem "
            "subir depois pelo upload manual)"
        )
    scenes = data.get("visual_scenes")
    scene_count = len(scenes) if isinstance(scenes, list) else 0
    seen_scenes: set[int] = set()
    total_bytes = 0
    for index, item in enumerate(proposals, start=1):
        where = f"image_proposals[{index}]"
        if not isinstance(item, dict):
            problems.append(f"{where} deveria ser um objeto com scene_index, caption e data_base64")
            continue
        unknown = set(item) - _IMAGE_KEYS
        if unknown:
            problems.append(
                f"{where} tem campos desconhecidos: " + ", ".join(sorted(unknown))
                + " (imagem por URL não é aceita; embuta em data_base64)"
            )
        scene_index = item.get("scene_index")
        if not isinstance(scene_index, int) or isinstance(scene_index, bool):
            problems.append(f"{where}: \"scene_index\" deve ser -1 (cena central do infográfico) ou o índice da cena em visual_scenes")
        elif scene_index < -1 or scene_index >= scene_count:
            problems.append(
                f"{where}: scene_index {scene_index} não existe — o estudo tem "
                f"{scene_count} cena(s) em visual_scenes (use -1 para a cena central do infográfico)"
            )
        elif scene_index in seen_scenes:
            problems.append(f"{where}: já há uma imagem proposta para a cena {scene_index}")
        else:
            seen_scenes.add(scene_index)
        if not _text_field(item, "caption", 250, problems, where):
            problems.append(f"{where} está sem \"caption\" (legenda da imagem)")
        _text_field(item, "alt_text", 500, problems, where)
        _text_field(item, "brief", 2000, problems, where)
        raw = item.get("data_base64")
        if not isinstance(raw, str) or not raw.strip():
            problems.append(f"{where} está sem \"data_base64\" (a imagem embutida em base64)")
            continue
        decoded = _decode_imported_image(raw)
        if decoded is None:
            problems.append(
                f"{where}: a imagem não é um PNG, JPEG ou WebP válido em base64 "
                "(confira o formato e se o conteúdo não foi cortado)"
            )
            continue
        image_bytes, mime = decoded
        declared = item.get("mime_type")
        if declared is not None and str(declared).strip().lower() != mime:
            problems.append(
                f"{where}: mime_type \"{declared}\" não confere com o arquivo, que é {mime}"
            )
        if len(image_bytes) > MAX_IMPORTED_IMAGE_BYTES:
            problems.append(
                f"{where}: imagem grande demais ({len(image_bytes) / 1_000_000:.1f} MB; "
                f"limite de {MAX_IMPORTED_IMAGE_BYTES / 1_000_000:.1f} MB por imagem). "
                "Reduza/comprima a imagem (JPEG ou WebP) e importe de novo"
            )
        total_bytes += len(image_bytes)
    if total_bytes > MAX_IMPORTED_IMAGES_TOTAL_BYTES:
        problems.append(
            f"as imagens somam {total_bytes / 1_000_000:.1f} MB "
            f"(limite de {MAX_IMPORTED_IMAGES_TOTAL_BYTES / 1_000_000:.0f} MB no pacote). "
            "Comprima as imagens ou envie menos cenas"
        )


def extract_import_package(content: dict) -> tuple[dict | None, list[dict]]:
    """Separa mapa/imagens do conteúdo que fica salvo na revisão.

    O base64 não permanece no JSON do estudo: as imagens viram arquivos com
    linha pendente em study_images e o mapa vira linha pendente em
    study_maps. Devolve (map_proposal, imagens com bytes decodificados).
    """
    map_proposal = content.pop("map_proposal", None)
    if not map_proposal:
        # IA externa às vezes preenche geography e deixa map_proposal null
        # (caso Lucas 2 jovem). Lugares narrativos já nomeados viram proposta
        # pendente; coordenadas são resolvidas depois no catálogo curado,
        # nunca inventadas aqui. Sem geografia narrativa, continua sem mapa.
        narrative_roles = {"origin", "destination", "journey_stop", "narrative_setting"}
        places = []
        for item in content.get("geography") or []:
            if not isinstance(item, dict) or item.get("geographic_role") not in narrative_roles:
                continue
            name = str(item.get("place_name") or "").strip()
            if not name:
                continue
            places.append({
                "name": name,
                "modern_equivalent": item.get("modern_equivalent") or "",
                "modern_region": item.get("modern_region") or "",
                "reference": item.get("reference") or "",
                "note": item.get("note") or "",
                "confidence": item.get("confidence") or "approximate",
                "identification_basis": item.get("identification_basis") or "not_assessed",
                "geographic_role": item.get("geographic_role"),
                "visit_order": len(places) + 1,
            })
        if places:
            map_proposal = {
                "title": str(content.get("title") or "Mapa do estudo")[:240],
                "event_description": "Lugares nomeados no estudo, na ordem em que aparecem.",
                "map_type": "itinerary" if len(places) > 1 else "regional_context",
                "uncertainty_note": "Identificações e incertezas seguem as notas de cada lugar; coordenadas vêm do catálogo editorial quando o lugar é conhecido.",
                "references": [],
                "places": places,
                "synthesized_from_geography": True,
            }
    proposals = content.pop("image_proposals", None) or []
    images = []
    seen_scene_hashes = set()
    for item in proposals:
        decoded = _decode_imported_image(str(item.get("data_base64") or ""))
        if decoded is None:  # já validado em validate_study_content
            continue
        image_bytes, mime = decoded
        # Mesma imagem repetida na mesma cena entra uma vez só; a mesma
        # imagem em cenas diferentes (central x cena) continua valendo.
        scene_hash = (item["scene_index"], hashlib.sha256(image_bytes).hexdigest())
        if scene_hash in seen_scene_hashes:
            continue
        seen_scene_hashes.add(scene_hash)
        images.append({
            "scene_index": item["scene_index"],
            "caption": str(item.get("caption") or "").strip()[:250],
            "alt_text": str(item.get("alt_text") or "").strip()[:500],
            "brief": str(item.get("brief") or "").strip()[:2000],
            "mime_type": mime,
            "extension": _IMAGE_MIMES[mime],
            "bytes": image_bytes,
            "size_bytes": len(image_bytes),
            "sha256": hashlib.sha256(image_bytes).hexdigest(),
        })
    return map_proposal, images


def _place_key(value) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _catalog_place_index() -> dict:
    """Índice nome->ponto do catálogo curado; chave ambígua é descartada."""
    index: dict[str, object] = {}
    ambiguous: set[str] = set()
    for point in list_known_points():
        names = {point.name, getattr(point, "modern_name", "") or ""}
        expanded = set(names)
        for name in names:
            expanded.update(part.strip(" )") for part in re.split(r"[/()]", name) if part.strip(" )"))
        for name in expanded:
            key = _place_key(name)
            if not key:
                continue
            existing = index.get(key)
            if existing is not None and (existing.latitude, existing.longitude) != (point.latitude, point.longitude):
                ambiguous.add(key)
            else:
                index[key] = point
    for key in ambiguous:
        index.pop(key, None)
    # Aliases editoriais: tradição/região resolve como área possível/provável
    # do catálogo, não como zero pontos (correção de Lucas, 2027-01-02).
    by_id = {point.id: point for point in list_known_points()}
    for alias, point_id in {
        "manre": "mamre-area", "mamre": "mamre-area",
        "carvalhos de manre": "mamre-area", "terebintos de manre": "mamre-area",
        "sodoma": "sodom-area", "sodom": "sodom-area",
        "canaa": "canaan-region", "terra de canaa": "canaan-region",
        "terra prometida": "canaan-region", "terra prometida a abrao": "canaan-region",
        "rio eufrates": "euphrates-region", "eufrates": "euphrates-region",
        "rio do egito": "river-of-egypt-area", "ribeiro do egito": "river-of-egypt-area",
        "deserto de sur": "shur-desert-area", "caminho de sur": "shur-desert-area",
        "berede": "bered-area", "bered": "bered-area",
        "cades": "kadesh-barnea", "kadesh": "kadesh-barnea",
        "egito": "egypt-delta",
        "montes de ararate": "ararat-region", "monte ararate": "ararat-region",
        "ararate": "ararat-region", "ararat": "ararat-region",
    }.items():
        if point_id in by_id:
            index[alias] = by_id[point_id]
    return index


def build_imported_map_plan(proposal: dict) -> dict:
    """Converte a proposta externa no map_plan que a Central Editorial exibe.

    Lugares com coordenada (só os de identificação consensual, validados na
    importação) entram em verified_locations para o mapa renderizar. A
    proveniência (proposta importada, fora do catálogo editorial) fica só
    em coordinate_origin/coordinate_status, campos de bastidor — a note
    visível ao leitor traz apenas a nota do lugar e a do consenso, sem
    frase de fluxo editorial ("aguardando aprovação"). Lugares sem
    coordenada ficam listados sem ponto.
    """
    places = [place for place in proposal.get("places") or [] if isinstance(place, dict)]
    route_stages, context_places, verified_locations, unresolved_places = [], [], [], []
    catalog = _catalog_place_index()
    for place in places:
        # Alias defensivo: proposta montada fora da validação pode trazer
        # place_name (chave de geography) em vez de name.
        name = str(place.get("name") or place.get("place_name") or "").strip()[:120]
        route_stages.append({
            "place": name,
            "modern_equivalent": str(place.get("modern_equivalent") or "")[:160],
            "modern_region": str(place.get("modern_region") or "")[:160],
            "reference": str(place.get("reference") or "")[:100],
            "visit_order": place.get("visit_order"),
            "confidence": str(place.get("confidence") or "disputed")[:30],
            "identification_basis": str(place.get("identification_basis") or "not_assessed")[:40],
            "geographic_role": str(place.get("geographic_role") or "narrative_setting")[:40],
            "note": str(place.get("note") or "")[:500],
        })
        context_places.append({
            "name": name,
            "modern_equivalent": str(place.get("modern_equivalent") or "")[:160],
            "modern_region": str(place.get("modern_region") or "")[:160],
            "reference": str(place.get("reference") or "")[:100],
            "confidence": str(place.get("confidence") or "disputed")[:30],
            "identification_basis": str(place.get("identification_basis") or "not_assessed")[:40],
            "geographic_role": str(place.get("geographic_role") or "narrative_setting")[:40],
            "note": str(place.get("note") or "")[:500],
        })
        if place.get("latitude") is not None and place.get("longitude") is not None:
            note = str(place.get("note") or "").strip()
            confidence_note = str(place.get("confidence_note") or "").strip()
            verified_locations.append({
                "name": name,
                "modern_name": str(place.get("modern_equivalent") or "")[:160],
                "modern_region": str(place.get("modern_region") or "")[:160],
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "confidence": "high",
                "identification_basis": str(place.get("identification_basis") or "")[:40],
                "passage": str(place.get("reference") or "")[:100],
                "visit_order": place.get("visit_order"),
                "note": " ".join(part for part in (note, confidence_note) if part)[:700],
                "sources": [],
                "coordinate_origin": "imported_proposal",
            })
        elif str(place.get("geographic_role") or "") not in {"historical_reference", "symbolic_reference"}:
            # JSON externo não precisa (nem deve) inventar coordenada: lugar
            # conhecido resolve no catálogo editorial curado, com a confiança,
            # base e fontes do catálogo. Desconhecido fica sem ponto, mas com
            # aviso e ação claros — nunca proposta morta silenciosa.
            point = catalog.get(_place_key(name)) or catalog.get(_place_key(place.get("modern_equivalent")))
            if point is not None:
                # Área possível/provável ou lugar disputado não vira etapa:
                # sem ordem de visita, rota ou destino inventado.
                is_area = bool(getattr(point, "uncertainty_radius_m", None)) or str(getattr(point, "location_confidence", "")) in {"disputed", "symbolic"}
                visit_order = None if is_area else place.get("visit_order")
                if is_area:
                    route_stages[-1]["visit_order"] = None
                    if route_stages[-1].get("geographic_role") == "destination":
                        route_stages[-1]["geographic_role"] = "narrative_setting"
                    if context_places[-1].get("geographic_role") == "destination":
                        context_places[-1]["geographic_role"] = "narrative_setting"
                verified_locations.append({
                    "name": name,
                    "modern_name": str(getattr(point, "modern_name", "") or place.get("modern_equivalent") or "")[:160],
                    "modern_region": str(getattr(point, "modern_region", "") or place.get("modern_region") or "")[:160],
                    "latitude": point.latitude,
                    "longitude": point.longitude,
                    "confidence": str(getattr(point, "location_confidence", "") or "approximate")[:30],
                    "uncertainty_radius_m": getattr(point, "uncertainty_radius_m", None),
                    "identification_basis": str(getattr(point, "identification_basis", "") or "not_assessed")[:40],
                    "passage": str(place.get("reference") or "")[:100],
                    "visit_order": visit_order,
                    "geographic_role": route_stages[-1].get("geographic_role"),
                    "note": " ".join(part for part in (str(place.get("note") or "").strip(), str(getattr(point, "note", "") or "").strip()) if part)[:700],
                    "sources": [dict(source) for source in (getattr(point, "sources", None) or [])[:5]],
                    "coordinate_origin": "editorial_catalog",
                    "catalog_place_id": point.id,
                })
            else:
                unresolved_places.append({
                    "name": name,
                    "reference": str(place.get("reference") or "")[:100],
                    "note": str(place.get("note") or "")[:500],
                    "warning": "Lugar não encontrado no catálogo editorial: ficou sem ponto. Gere uma nova proposta de mapa ou cadastre o lugar no catálogo antes de aprovar este ponto.",
                    "action": "generate_map_proposal",
                })
    references = proposal.get("references")
    return {
        "event": str(proposal.get("title") or proposal.get("event_description") or "")[:240],
        "map_type": str(proposal.get("map_type") or "regional_context")[:40],
        "route_stages": route_stages,
        "alternative_routes": [],
        "context_places": context_places,
        "verified_locations": verified_locations,
        "uncertainty_note": str(proposal.get("uncertainty_note") or "")[:1000],
        "references": [str(ref)[:200] for ref in references[:12]] if isinstance(references, list) else [],
        "visual_brief": "",
        "route_is_schematic": False,
        "render_mode": "modern_geographic",
        "imported_proposal": True,
        "unresolved_places": unresolved_places,
        "synthesized_from_geography": bool(proposal.get("synthesized_from_geography")),
        "coordinate_status": ("resolved_from_editorial_catalog" if verified_locations and not unresolved_places else "partially_resolved_from_editorial_catalog" if verified_locations else "unresolved_places_need_catalog_or_new_proposal"),
    }


def refresh_imported_map_plan(plan: dict) -> dict:
    """Re-resolve proposta importada pendente contra o catálogo atual.

    Propostas gravadas antes de um lugar entrar no catálogo (ex.: Manre e
    Sodoma em Gênesis 18) ganham a área possível/provável sem reimportar o
    estudo e sem aprovar nada automaticamente. Preserva título, incerteza e
    referências da proposta; só a resolução de lugares é refeita.
    """
    if not isinstance(plan, dict) or not plan.get("imported_proposal"):
        return plan
    stages = plan.get("route_stages") if isinstance(plan.get("route_stages"), list) else []
    places = []
    for stage in stages:
        if isinstance(stage, dict) and stage.get("place"):
            places.append({
                "name": stage.get("place"),
                "modern_equivalent": stage.get("modern_equivalent"),
                "modern_region": stage.get("modern_region"),
                "reference": stage.get("reference"),
                "visit_order": stage.get("visit_order"),
                "confidence": stage.get("confidence"),
                "identification_basis": stage.get("identification_basis"),
                "geographic_role": stage.get("geographic_role"),
                "note": stage.get("note"),
            })
    if not places:
        return plan
    refreshed = build_imported_map_plan({
        "title": plan.get("event"),
        "event_description": plan.get("event"),
        "map_type": plan.get("map_type") or "regional_context",
        "places": places,
        "references": plan.get("references") or [],
        "uncertainty_note": plan.get("uncertainty_note") or "",
        "synthesized_from_geography": plan.get("synthesized_from_geography"),
    })
    # Não piorar proposta que já tinha ponto resolvido fora desta reconstrução.
    if plan.get("verified_locations") and not refreshed.get("verified_locations"):
        return plan
    return refreshed


def _validate_previous_context(data: dict, problems: list[str]) -> None:
    """Tipos de near_context.preceding_events, sem bloquear pacote antigo.

    Ausência/vazio importa como rascunho e a manutenção marca a pendência
    de "Onde estamos na história?"; tipo malformado é erro humano.
    """
    near = data.get("near_context")
    if near is None:
        return
    if not isinstance(near, dict):
        problems.append('o campo "near_context" deveria ser objeto')
        return
    preceding = near.get("preceding_events")
    if preceding is None:
        return
    if not isinstance(preceding, list):
        problems.append(
            'o campo "near_context.preceding_events" deveria ser lista de '
            "acontecimentos anteriores"
        )
        return
    for index, item in enumerate(preceding, start=1):
        if not isinstance(item, dict):
            problems.append(
                f"near_context.preceding_events[{index}] deveria ser objeto "
                "com reference, event, connection e evidence_level"
            )
            continue
        for field in ("reference", "event", "connection", "evidence_level"):
            if field in item and item[field] is not None and not isinstance(item[field], str):
                problems.append(
                    f"near_context.preceding_events[{index}].{field} "
                    "deveria ser texto"
                )

def parse_study_json(raw: str) -> dict:
    if not raw or not raw.strip():
        raise StudyImportError("Nenhum JSON foi enviado. Escolha um arquivo .json ou cole o conteúdo do estudo.")
    if len(raw.encode("utf-8")) > MAX_IMPORT_BYTES:
        raise StudyImportError("O JSON é grande demais para importar (limite de 10 MB, já contando imagens embutidas). Confira se o arquivo é mesmo um estudo e comprima as imagens.")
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

    _normalize_text_lists(data)
    _normalize_place_name_aliases(data)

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
                    hint = (
                        "; use textos ou objetos só com campos textuais conhecidos "
                        "(title, reflection/text/content, question e reference)"
                        if key in _TEXT_LIST_FIELDS else ""
                    )
                    problems.append(
                        f"o campo \"{key}\" tem itens que não são {_TYPE_LABEL[item_type]} "
                        f"(posição {', '.join(str(i) for i in bad[:5])}){hint}"
                    )

    for key, expected in EXTRA_KEYS.items():
        if key in data and data[key] is not None and not isinstance(data[key], expected):
            problems.append(f"o campo \"{key}\" deveria ser {_TYPE_LABEL[expected]}")

    if isinstance(data.get("title"), str) and not data["title"].strip():
        problems.append("o campo \"title\" está vazio — o estudo precisa de um título")
    if isinstance(data.get("summary"), str) and not data["summary"].strip():
        problems.append("o campo \"summary\" está vazio — o estudo precisa de um resumo")

    _validate_previous_context(data, problems)
    _validate_map_proposal(data, problems)
    _validate_image_proposals(data, problems)

    if problems:
        raise StudyImportError(
            "Não deu para importar este JSON: " + "; ".join(problems) + ". Nada foi criado."
        )
    return data
