"""\"Onde estamos na história?\": contexto anterior derivado da fonte revisada.

A caixa do pôster reaproveita near_context.preceding_events ("O que veio
antes") em todos os estudos; geografia antiga nunca é reetiquetada como
contexto anterior, e sem fonte adequada o estado é pendente honesto.
"""
from pathlib import Path

import pytest

from app.api.v1 import editorial
from app.services.ai import block_pipeline, study_pipeline, study_planner
from app.services.ai.study_prompt import SYSTEM_PROMPT
from app.services.studies.import_json import StudyImportError, validate_study_content
from app.services.studies.maintenance import build_maintenance_summary, queue_parts
from app.services.studies.previous_context import (
    derive_previous_story_context,
    with_previous_story_context,
)
from app.services.studies.public_access import public_study_content

ROOT = Path(__file__).resolve().parents[2]

GENESIS_15_ADULT = {
    "title": "Conta as estrelas e confia em Deus",
    "interpretive_context": {
        "geographical_context": "O capítulo não nomeia o lugar da visão.",
        "book_context": "Depois da vitória e da recusa do despojo em Gn 14, Abrão segue sem filho.",
    },
    "editorial_infographics": {"illustrated": {"where": "Lugar não nomeado."}},
    "near_context": {"preceding_events": [
        {"reference": "Gn 12,1-3",
         "event": "O chamado de Abrão, com promessas de terra, grande nação e bênção.",
         "connection": "Gn 15 retoma as promessas.", "evidence_level": "explicit"},
        {"reference": "Gn 14,17-24",
         "event": "Abrão vence os reis, é abençoado por Melquisedeque e recusa o despojo do rei de Sodoma.",
         "connection": "Abrão volta ainda sem filho e sem herdeiro: a promessa segue por cumprir.",
         "evidence_level": "explicit"},
    ]},
}


def test_genesis_15_usa_preceding_events_e_nao_geografia():
    result = derive_previous_story_context(GENESIS_15_ADULT)
    assert result["status"] == "pronto"
    assert result["source"] == "near_context.preceding_events"
    assert "Melquisedeque" in result["text"]
    assert "sem filho" in result["text"]
    assert "não nomeia o lugar" not in result["text"]
    assert "Lugar não nomeado" not in result["text"]
    assert "…" not in result["text"] and "..." not in result["text"]


def test_so_geografia_fica_pendente_sem_reetiquetar():
    content = {
        "interpretive_context": {
            "geographical_context": "O capítulo não nomeia o lugar da visão.",
            "book_context": "Gênesis conta a história de Abrão.",
        },
        "editorial_infographics": {"illustrated": {"where": "Perto de Hebrom."}},
        "near_context": {"preceding_events": []},
    }
    result = derive_previous_story_context(content)
    assert result["status"] == "pendente"
    assert result["text"] == ""
    assert "geografia não foi reetiquetada" in result["detail"]


def test_trecho_bruto_de_versiculos_nao_e_contexto_anterior():
    content = {"near_context": {"preceding_events": [
        {"reference": "Gn 14",
         "event": "18. Melquisedeque trouxe pão e vinho. 19. E abençoou Abrão.",
         "connection": "Contexto imediato da passagem estudada.",
         "evidence_level": "explicit"},
    ]}}
    assert derive_previous_story_context(content)["status"] == "pendente"


def test_genesis_1_deriva_do_comeco_no_book_context():
    content = {
        "interpretive_context": {
            "book_context": "Gênesis abre a Bíblia: é o primeiro livro e o começo de tudo.",
        },
        "near_context": {"preceding_events": []},
    }
    result = derive_previous_story_context(content)
    assert result["status"] == "derivado"
    assert "abre a Bíblia" in result["text"]


def test_fallback_trajetoria_e_frases_inteiras():
    content = {"near_context": {
        "preceding_events": [],
        "character_trajectories": [{
            "character": "Pedro",
            "prior_history": "Pedro negou Jesus três vezes na noite da prisão.",
        }],
    }}
    result = derive_previous_story_context(content)
    assert result["status"] == "derivado"
    assert result["text"].endswith(".")


def test_projecao_nao_muta_conteudo_salvo():
    projected = with_previous_story_context(GENESIS_15_ADULT)
    assert projected["previous_story_context_status"] == "pronto"
    assert "previous_story_context" not in GENESIS_15_ADULT


def test_vitrine_publica_projeta_sem_near_context_inteiro():
    public = public_study_content(GENESIS_15_ADULT)
    assert public["previous_story_context_status"] == "pronto"
    assert "Melquisedeque" in public["previous_story_context"]
    assert "near_context" not in public


def test_checklist_e_fila_marcam_pendencia():
    content = {"near_context": {"preceding_events": []},
               "interpretive_context": {"geographical_context": "Hebrom."}}
    summary = build_maintenance_summary(
        {"id": 1, "status": "published", "published_revision_id": 5},
        content, {}, images={}, maps={},
    )
    item = [c for c in summary["checklist"]
            if "Onde estamos na história" in c["item"]][0]
    assert item["ok"] is False
    assert summary["previous_context"]["status"] == "pendente"
    _a, _t, esperando = queue_parts(
        {"status": "published", "published_revision_id": 5, "revision_id": 5},
        content, {}, images={}, maps={},
    )
    assert esperando and "contexto anterior" in esperando


def test_prompts_externo_e_internos_tem_trava():
    external = (ROOT / "backend/app/services/studies/external_study_prompt.txt").read_text()
    for text in (external, SYSTEM_PROMPT, study_pipeline.UNIT_SYSTEM):
        assert "Onde estamos na história?" in text
        assert "preceding_events" in text
    for text in (external, SYSTEM_PROMPT, study_pipeline.SYNTHESIS_SYSTEM,
                 block_pipeline.SYNTHESIS_INSTRUCTION):
        assert "objeto" in text and "fé" in text
        assert "estrelas" in text
    assert "contexto_anterior" in block_pipeline.ANCHORS_INSTRUCTION
    assert "contexto_anterior" in block_pipeline.ANCHORS_SCHEMA["properties"]


def test_infografico_editorial_nao_gera_where_geografico():
    assert "where" not in editorial.ILLUSTRATED_INFOGRAPHIC_SCHEMA["properties"]
    assert "Onde estamos na história?" in editorial.ILLUSTRATED_INFOGRAPHIC_SYSTEM
    assert "preceding_events" in editorial.ILLUSTRATED_INFOGRAPHIC_SYSTEM


def _minimal_import(**overrides):
    content = {
        "title": "Título", "subtitle": "Sub", "summary": "Resumo.",
        "visual_purpose": "cena",
        "interpretive_context": {}, "exegetical_analysis": {},
        "structure": [], "characters": [], "historical_context": [],
        "text_observations": [], "theological_topics": [],
        "original_language_notes": [], "traditions_and_evidence": [],
        "pastoral_reflections": [], "geography": [], "near_context": {},
        "limitations": [], "sources_to_verify": [], "visual_scenes": [],
        "cross_references": [], "historical_interpretations": [],
    }
    content.update(overrides)
    return content


def test_importacao_antiga_sem_fonte_importa_e_malformada_recusa():
    # Sem preceding_events: importa (rascunho) e a manutenção marca pendência.
    assert validate_study_content(_minimal_import())["title"] == "Título"
    with pytest.raises(StudyImportError, match="preceding_events"):
        validate_study_content(_minimal_import(
            near_context={"preceding_events": "Gn 14"}))
    with pytest.raises(StudyImportError, match="preceding_events"):
        validate_study_content(_minimal_import(
            near_context={"preceding_events": [{"event": 14}]}))


def test_migracao_018_contrato():
    sql = (ROOT / "database/migrations/018_onde_estamos_contexto_anterior_genesis_15.sql").read_text()
    assert "Conta as estrelas e confia em Deus" in sql
    assert "Crê nas estrelas, dorme na aliança" in sql
    assert "Melquisedeque" in sql and "sem filho" in sql
    assert "previous_context_correction_2026_12_30" in sql
    assert "INSERT INTO study_revisions" in sql
    assert "INSERT INTO study_maps" in sql  # mapa clonado p/ nova revisão
    assert "study_images" not in sql  # imagens não são tocadas
    assert "revisão pendente" in sql  # pula sem publicar trabalho editorial
    assert "'018'" in sql
