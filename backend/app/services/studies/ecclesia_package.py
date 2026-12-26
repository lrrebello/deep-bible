"""Pacote de integração Bereia -> Ecclesia (sem PDF manual).

O Ecclesia roda no mesmo servidor e puxa o estudo PUBLICADO por este
manifesto: conteúdo de leitor por faixa (allowlist — nunca bastidor:
``visual_purpose``, ``image_brief``, ``generation_metadata`` e prompts
ficam fora), etapas já casadas com as cenas aprovadas e imagens
aprovadas com hash, para o Ecclesia guardar cópia própria (o Kids
precisa funcionar offline e o filename muda a cada aprovação).

Criança recebe a historinha (etapas + "Para pensar"); jovem e adulto
recebem o estudo em camadas para virar lição com exercícios de reforço
opcionais no Ecclesia. Nada aqui publica nada no Ecclesia: lá entra
sempre como rascunho aguardando revisão.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from app.services.studies.kids_pdf import (
    _field, _questions, _stages, _text, match_stages_to_scenes,
    normalize_audience,
)

SCHEMA = "bereia.ecclesia-package/v1"

# Camadas de leitor por faixa. Criança não carrega camada acadêmica;
# jovem recebe aprofundamento explicado; adulto, o estudo completo
# menos internos. ``sources_to_verify`` é bastidor editorial e fica
# fora de todas.
_CONTENT_KEYS = {
    "child": ("structure", "characters", "pastoral_reflections"),
    "youth": (
        "structure", "characters", "text_observations",
        "theological_topics", "cross_references", "historical_context",
        "near_context", "pastoral_reflections", "limitations",
    ),
    "adult": (
        "structure", "characters", "text_observations",
        "theological_topics", "cross_references", "historical_context",
        "near_context", "historical_interpretations",
        "traditions_and_evidence", "original_language_notes",
        "exegetical_analysis", "interpretive_context", "geography",
        "pastoral_reflections", "limitations",
    ),
}

# Chaves de bastidor que nunca atravessam, mesmo dentro de itens.
_BACKSTAGE_KEYS = {
    "image_brief", "brief", "visual_purpose", "research_note",
    "verification_status", "prompt", "data_base64",
}


def _clean(value):
    """Remove bastidor recursivamente de listas/dicionários de leitor."""
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()
                if k not in _BACKSTAGE_KEYS}
    if isinstance(value, list):
        return [_clean(item) for item in value]
    return value


def content_hash(content: dict) -> str:
    canonical = json.dumps(content or {}, ensure_ascii=False,
                           sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_ecclesia_package(*, study_id: int, title: str, passage_label: str,
                           version_number, published_at, content: dict,
                           approved_images: dict[int, Path],
                           image_titles: dict[int, str] | None = None,
                           public_base_url: str = "https://bereia.hopto.org") -> dict:
    content = content or {}
    audience = normalize_audience(content)
    scenes = [s for s in (content.get("visual_scenes") or [])
              if isinstance(s, dict)]
    stages = _stages(content)
    match_stages_to_scenes(stages, scenes)
    base = (public_base_url or "https://bereia.hopto.org").rstrip("/")

    images = []
    for scene_index in sorted(approved_images):
        path = Path(approved_images[scene_index])
        if not path.is_file():
            continue
        data = path.read_bytes()
        scene = (scenes[scene_index]
                 if 0 <= scene_index < len(scenes) else {})
        images.append({
            "scene_index": scene_index,
            "role": "cover" if scene_index == -1 else "scene",
            "title": (image_titles or {}).get(scene_index)
                     or _field(scene, "title", "titulo"),
            "caption": _field(scene, "caption", "legenda"),
            "reference": _field(scene, "reference", "referencia"),
            "filename": path.name,
            "url": f"{base}/api/v1/library/images/{path.name}",
            "sha256": hashlib.sha256(data).hexdigest(),
            "size_bytes": len(data),
        })
    approved_indexes = {item["scene_index"] for item in images}
    missing = [
        {"scene_index": index,
         "title": _field(scene, "title", "titulo") or f"Cena {index + 1}"}
        for index, scene in enumerate(scenes)
        if index not in approved_indexes
    ]
    reader_content = {
        key: _clean(content.get(key))
        for key in _CONTENT_KEYS[audience]
        if content.get(key) not in (None, [], {})
    }
    return {
        "schema": SCHEMA,
        "study_id": study_id,
        "audience_age_group": audience,
        "title": _text(content.get("title")) or title,
        "subtitle": _text(content.get("subtitle")),
        "summary": _text(content.get("summary")),
        "passage_label": (passage_label
                          or _text(content.get("passage_label"))).strip(),
        "translation": _text(content.get("translation")),
        "version_number": version_number,
        "published_at": (published_at.isoformat()
                         if hasattr(published_at, "isoformat")
                         else published_at),
        "content_hash": content_hash(content),
        "source_url": f"{base}/estudo/{study_id}",
        "thesis": _text((content.get("exegetical_analysis") or {})
                        .get("main_thesis")),
        "central_question": _text((content.get("exegetical_analysis") or {})
                                  .get("central_question")),
        "stages": [{
            "title": stage.title,
            "reference": stage.reference,
            "body": stage.body,
            "scene_index": stage.scene_index,
        } for stage in stages],
        "questions": _questions(content),
        "images": images,
        "cover_missing": -1 not in approved_indexes,
        "missing_scenes": missing,
        "content": reader_content,
    }
