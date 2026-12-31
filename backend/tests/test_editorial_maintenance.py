"""Testes da manutenção de estudos (sem banco, IA mockada).

Cobre: regeneração de um bloco (sucesso, publicado não vai ao ar, bloco
inválido, sem permissão, falha isolada), derivação de estados/resumo/fila e
``regenerate_block`` do pipeline com ``chat_completion`` falso.
"""
import copy
import json

import pytest
from fastapi import HTTPException

from app.api.v1 import editorial
from app.services.ai import block_pipeline
from app.services.studies.maintenance import (
    apply_block_to_content,
    build_maintenance_summary,
    queue_parts,
)

ANCHORS = {
    "pergunta_central": "Como a restauração de Pedro responde às negações?",
    "tese": "A restauração recomissiona Pedro ao cuidado do rebanho.",
    "estrutura": [{"referencia": "Jo 21,15-17", "titulo": "Restauração",
                   "funcao_no_argumento": "Recomissiona Pedro."}],
    "entidades": [{"nome": "Pedro", "papel_no_texto": "Discípulo restaurado",
                   "nota": ""}],
    "decisoes_interpretativas": ["Ler Jo 21 como restauração."],
    "pontos_discutidos": ["Verbos de amor em Jo 21."],
}


def make_content(**overrides):
    content = {
        "title": "Restaurado para apascentar",
        "summary": "Resumo do estudo.",
        "passage_label": "João 21",
        "translation": "NVI",
        "audience_age_group": "adult",
        "biblical_text": "João 21\n15. Apascenta os meus cordeiros.",
        "exegetical_analysis": {
            "central_question": ANCHORS["pergunta_central"],
            "main_thesis": ANCHORS["tese"],
            "development": [],
            "alternative_readings": [
                {"reading": "Leitura da síntese", "arguments": "x",
                 "assessment": "y"},
            ],
        },
        "structure": [{"title": "Restauração", "reference": "Jo 21,15-17",
                       "explanation": "Recomissiona Pedro."}],
        "characters": [{"name": "Pedro", "role": "Discípulo", "notes": ""}],
        "historical_context": [{"title": "Antigo", "content": "velho",
                                "confidence": "discutido"}],
        "text_observations": [{"title": "Obs", "content": "texto",
                               "references": ["Jo 21,17"]}],
        "theological_topics": [{"topic": "Graça", "interpretations": [
            {"position": "p", "explanation": "e"}]}],
        "original_language_notes": [],
        "traditions_and_evidence": [],
        "pastoral_reflections": ["Aplicação antiga (Jo 21,15)"],
        "geography": [{"place_name": "Mar da Galileia",
                       "modern_equivalent": "Lago de Tiberíades",
                       "modern_region": "Galileia", "reference": "Jo 21,1",
                       "note": "n", "confidence": "high",
                       "identification_basis": "biblical_text",
                       "geographic_role": "narrative_setting"}],
        "near_context": {"preceding_events": [
            {"reference": "Jo 18,17-27",
             "event": "Pedro negou Jesus três vezes na noite da prisão.",
             "connection": "A restauração encontra Pedro depois da queda.",
             "evidence_level": "explicit"},
        ], "later_developments": [],
                         "character_trajectories": [], "narrative_echoes": []},
        "limitations": ["Limite editorial manual."],
        "sources_to_verify": [],
        "visual_scenes": [],
        "generation_metadata": {
            "strategy": "anchors_blocks_verification_synthesis",
            "model": "modelo-antigo",
            "anchors": copy.deepcopy(ANCHORS),
            "blocks": {
                "aplicacao": {"estado": "verificado", "itens_gerados": 1,
                              "itens_mantidos": 1,
                              "itens_removidos_verificacao": 0,
                              "itens_qualificados": 0,
                              "itens_removidos_validador": 0,
                              "discordancias_das_ancoras": [], "erro": None},
            },
        },
    }
    content.update(overrides)
    return content


def make_study_row(**overrides):
    row = {
        "id": 7,
        "created_by": 1,
        "passage_label": "João 21",
        "status": "draft",
        "title": "Restaurado para apascentar",
        "visibility": "private",
        "published_revision_id": None,
        "version_name": "NVI",
        "revision_id": 10,
        "version_number": 3,
        "content": make_content(),
        "generation_metadata": {
            "provider": "gemini",
            "model": "modelo-antigo",
            "generation": {
                "model": "modelo-antigo",
                "anchors": copy.deepcopy(ANCHORS),
                "blocks": {},
            },
        },
    }
    row.update(overrides)
    return row


class FakeResult:
    def __init__(self, rows=None, scalar=None):
        self._rows = rows or []
        self._scalar = scalar

    def mappings(self):
        return self

    def first(self):
        return self._rows[0] if self._rows else None

    def all(self):
        return list(self._rows)

    def scalar_one(self):
        return self._scalar

    def scalar(self):
        return self._scalar


class FakeDB:
    """Banco falso: despacha pelo trecho do SQL e registra as escritas."""

    def __init__(self, study_row=None, queue_rows=None):
        self.study_row = study_row
        self.queue_rows = queue_rows or []
        self.calls = []  # (sql, params)
        self.committed = False

    def execute(self, statement, params=None):
        sql = str(statement)
        params = params or {}
        self.calls.append((sql, params))
        if "image_counts" in sql:  # fila editorial
            return FakeResult(self.queue_rows)
        if "LEFT JOIN bible_versions v ON v.id=s.version_id" in sql:
            return FakeResult([self.study_row] if self.study_row else [])
        if "study_passages sp" in sql:  # texto bíblico: cai no conteúdo
            return FakeResult([])
        if "ai_provider_configs WHERE is_active" in sql:
            return FakeResult([{
                "provider_slug": "gemini", "display_name": "Gemini",
                "base_url": "https://example.invalid/v1",
                "model_name": "modelo-teste",
                "encrypted_api_key": "cifrada",
            }])
        if "COALESCE(MAX(version_number)" in sql:
            return FakeResult(scalar=(self.study_row["version_number"] + 1))
        if "INSERT INTO study_revisions" in sql:
            return FakeResult(scalar=99)
        if "FROM study_images" in sql and "GROUP BY status" in sql:
            return FakeResult([{"status": "pending", "cnt": 1}])
        if "FROM study_maps" in sql and "GROUP BY status" in sql:
            return FakeResult([{"status": "approved", "cnt": 1}])
        if "study_reviews" in sql and "EXISTS" in sql:
            return FakeResult(scalar=False)
        if "FROM audit_logs" in sql:
            return FakeResult([{
                "action": "study.block_regenerated",
                "details": {"block": "aplicacao", "version": 3,
                            "published_unchanged": True},
                "created_at": "2026-12-15T10:00:00+00:00",
                "actor": "Lucas",
            }])
        return FakeResult([])

    def commit(self):
        self.committed = True

    def find(self, fragment):
        return [(sql, params) for sql, params in self.calls if fragment in sql]


USER = {"id": 1, "email": "autor@example.com", "roles": ["user"]}


def fake_block_result(estado="verificado"):
    return {
        "block": "aplicacao",
        "estado": estado,
        "model": "modelo-teste",
        "itens_gerados": 2,
        "itens_mantidos": 2,
        "itens_removidos": 0,
        "itens_qualificados": 1,
        "itens_removidos_validador": 0,
        "discordancias": [],
        "limites": ["Não promete cargos."],
        "erro": None if estado == "verificado" else "verificação falhou: rede",
        "mapped": {"pastoral_reflections": [
            "Amor se expressa em cuidado (Jo 21,17)",
            "Restauração inclui missão (Jo 21,15)",
        ]},
        "limitations": ["Limite de aplicação pastoral: Não promete cargos."],
        "sources_to_verify": [],
        "duration_s": 12.5,
    }


@pytest.fixture
def mock_ai(monkeypatch):
    monkeypatch.setattr(editorial, "decrypt_secret", lambda value: "chave-falsa")
    calls = []

    def fake_regenerate(*args, **kwargs):
        calls.append((args, kwargs))
        return fake_block_result()

    monkeypatch.setattr(editorial, "regenerate_block", fake_regenerate)
    return calls


def test_gerar_bloco_sucesso_cria_revisao_e_preserva_resto(mock_ai):
    db = FakeDB(make_study_row())
    result = editorial.generate_study_block(7, "aplicacao", user=USER, db=db)

    assert result["estado"] == "rascunho"
    assert result["version_number"] == 4
    assert result["revision_id"] == 99
    assert result["status"] == "draft"
    assert result["published_unchanged"] is False

    # Âncoras salvas foram reutilizadas.
    args, kwargs = mock_ai[0]
    assert args[3] == "aplicacao"
    assert args[7]["pergunta_central"] == ANCHORS["pergunta_central"]

    insert = db.find("INSERT INTO study_revisions")[0][1]
    content = json.loads(insert["content"])
    assert content["pastoral_reflections"][0].startswith("Amor se expressa")
    # Só o bloco mudou: demais campos preservados.
    assert content["historical_context"][0]["title"] == "Antigo"
    assert content["theological_topics"][0]["topic"] == "Graça"
    assert "Limite editorial manual." in content["limitations"]

    metadata = json.loads(insert["metadata"])
    # Merge: metadados anteriores não foram apagados.
    assert metadata["provider"] == "gemini"
    assert metadata["generation"]["anchors"]["tese"] == ANCHORS["tese"]
    entry = metadata["maintenance"]["blocks"]["aplicacao"]
    assert entry["estado"] == "verificado"
    assert entry["anchors_source"] == "salvas"
    assert entry["version_number"] == 4
    assert metadata["generation"]["blocks"]["aplicacao"]["estado"] == "verificado"

    audit = db.find("INSERT INTO audit_logs")
    assert audit and "study.block_regenerated" not in audit[0][0]  # ação vai no parâmetro
    assert audit[0][1]["action"] == "study.block_regenerated"
    assert db.committed


def test_gerar_bloco_publicado_nao_vai_ao_ar(mock_ai):
    row = make_study_row(status="published", visibility="shared",
                         published_revision_id=10)
    db = FakeDB(row)
    result = editorial.generate_study_block(7, "aplicacao", user=USER, db=db)

    assert result["published_unchanged"] is True
    assert result["status"] == "published"
    assert result["estado"] == "rascunho"
    assert "fora do ar" in result["message"]
    assert "continua no ar sem alterações" in result["message"]

    # Nenhuma escrita troca status para draft nem a revisão publicada.
    updates = db.find("UPDATE shared_studies")
    assert updates
    for sql, _params in updates:
        assert "status='draft'" not in sql
        assert "published_revision_id=COALESCE" in sql


def test_gerar_bloco_publicado_legado_fixa_revisao_anterior(mock_ai):
    # Publicado antes da migration 009 (published_revision_id nulo): a revisão
    # anterior é fixada como a que está no ar antes da nova entrar.
    row = make_study_row(status="published", visibility="shared",
                         published_revision_id=None)
    db = FakeDB(row)
    result = editorial.generate_study_block(7, "aplicacao", user=USER, db=db)
    assert result["published_unchanged"] is True
    update = db.find("UPDATE shared_studies")[0]
    assert update[1]["previous_revision"] == 10


def test_gerar_bloco_invalido(mock_ai):
    db = FakeDB(make_study_row())
    with pytest.raises(HTTPException) as exc:
        editorial.generate_study_block(7, "resumo", user=USER, db=db)
    assert exc.value.status_code == 422
    assert "Seção inválida" in exc.value.detail
    assert not mock_ai  # IA nem é chamada


def test_gerar_bloco_sem_permissao(mock_ai):
    row = make_study_row(created_by=999)
    db = FakeDB(row)
    intruso = {"id": 2, "email": "outro@example.com", "roles": ["user"]}
    with pytest.raises(HTTPException) as exc:
        editorial.generate_study_block(7, "aplicacao", user=intruso, db=db)
    assert exc.value.status_code == 403
    assert not mock_ai


def test_gerar_bloco_falha_isolada_preserva_conteudo(monkeypatch):
    monkeypatch.setattr(editorial, "decrypt_secret", lambda value: "chave-falsa")
    monkeypatch.setattr(
        editorial, "regenerate_block",
        lambda *a, **k: {**fake_block_result("falhou"),
                         "erro": "timeout do provedor", "mapped": {}},
    )
    row = make_study_row(status="published", visibility="shared",
                         published_revision_id=10)
    db = FakeDB(row)
    result = editorial.generate_study_block(7, "aplicacao", user=USER, db=db)

    assert result["estado"] == "falhou"
    assert result["revision_id"] == 10  # nenhuma revisão nova
    assert result["published_unchanged"] is True
    assert "preservado" in result["message"]
    assert not db.find("INSERT INTO study_revisions")
    # Erro registrado nos metadados para o cartão mostrar.
    update = db.find("UPDATE study_revisions SET generation_metadata")[0]
    metadata = json.loads(update[1]["metadata"])
    assert metadata["maintenance"]["blocks"]["aplicacao"]["estado"] == "falhou"
    assert metadata["maintenance"]["blocks"]["aplicacao"]["erro"] == "timeout do provedor"
    audit = db.find("INSERT INTO audit_logs")[0]
    assert audit[1]["action"] == "study.block_generation_failed"


def test_gerar_bloco_estudo_antigo_deriva_ancoras(mock_ai):
    content = make_content()
    content.pop("generation_metadata")
    row = make_study_row(content=content, generation_metadata={})
    db = FakeDB(row)
    result = editorial.generate_study_block(7, "aplicacao", user=USER, db=db)
    assert result["estado"] == "rascunho"
    args, _kwargs = mock_ai[0]
    assert args[7]["pergunta_central"] == ANCHORS["pergunta_central"]
    insert = db.find("INSERT INTO study_revisions")[0][1]
    metadata = json.loads(insert["metadata"])
    entry = metadata["maintenance"]["blocks"]["aplicacao"]
    assert entry["anchors_source"] == "derivadas_do_conteudo"
    assert metadata["maintenance"]["anchors"]["tese"] == ANCHORS["tese"]


def test_maintenance_resumo_completo():
    row = make_study_row(status="published", visibility="shared",
                         published_revision_id=9)  # revisão 10 fora do ar
    db = FakeDB(row)
    summary = editorial.study_maintenance(7, user=USER, db=db)

    assert summary["study_id"] == 7
    assert summary["status"] == "published"
    assert summary["nucleo"]["pergunta_central"] == ANCHORS["pergunta_central"]
    assert [b["block"] for b in summary["blocos"]] == [
        "contexto_historico", "analise_literaria", "teologia",
        "linguas_originais", "tradicoes", "aplicacao",
    ]
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    assert estados["contexto_historico"] == "aprovado"
    assert estados["linguas_originais"] == "nao_gerado"
    assert estados["tradicoes"] == "nao_gerado"
    prov = {b["block"]: b["proveniencia"] for b in summary["blocos"]}
    assert prov["aplicacao"]["modelo"] == "modelo-antigo"
    tipos = {c["tipo"]: c["estado"] for c in summary["complementos"]}
    assert tipos["imagens"] == "em_revisao"
    assert tipos["mapa"] == "aprovado"
    assert any(not item["ok"] and "fora do ar" in item["detalhe"]
               for item in summary["checklist"])
    assert summary["historico"][0]["acao"] == "Seção regenerada"
    assert summary["historico"][0]["ator"] == "Lucas"
    assert summary["politica"]["nivel"] == "publico"


def test_maintenance_estudo_antigo_sem_metadata():
    content = make_content()
    content.pop("generation_metadata")
    summary = build_maintenance_summary(
        {"id": 3, "status": "published", "visibility": "shared",
         "revision_id": 5, "published_revision_id": 5, "version_number": 1},
        content, {},
    )
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    assert estados["aplicacao"] == "aprovado"
    assert estados["linguas_originais"] == "nao_gerado"
    assert summary["nucleo"]["tese"] == ANCHORS["tese"]

    summary_draft = build_maintenance_summary(
        {"id": 3, "status": "in_review", "visibility": "private",
         "revision_id": 5, "published_revision_id": None, "version_number": 1},
        content, {},
    )
    estados = {b["block"]: b["estado"] for b in summary_draft["blocos"]}
    assert estados["aplicacao"] == "em_revisao"
    assert summary_draft["politica"]["nivel"] == "pessoal"


def test_maintenance_bloco_desatualizado_e_falho():
    metadata = {"maintenance": {"blocks": {
        "teologia": {"estado": "desatualizado", "modelo": "m"},
        "aplicacao": {"estado": "falhou", "erro": "timeout"},
    }}}
    summary = build_maintenance_summary(
        {"id": 3, "status": "draft", "visibility": "private",
         "revision_id": 5, "published_revision_id": None, "version_number": 2},
        make_content(), metadata,
    )
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    assert estados["teologia"] == "desatualizado"
    assert estados["aplicacao"] == "falhou"


def test_fila_partes_e_esperando_voce():
    content = make_content()
    aprovadas, total, esperando = queue_parts(
        {"status": "in_review", "visibility": "private", "revision_id": 10,
         "published_revision_id": None, "version_number": 3},
        content, make_study_row()["generation_metadata"],
        images={"pending": 2}, maps={"approved": 1},
    )
    assert total == 12  # 6 blocos + 6 complementos
    assert aprovadas == 1  # mapa aprovado
    assert esperando.startswith("Esperando você:")
    assert "aguardando seu parecer" in esperando

    _a, _t, esperando_publicado = queue_parts(
        {"status": "published", "visibility": "shared", "revision_id": 10,
         "published_revision_id": 10, "version_number": 3},
        content, make_study_row()["generation_metadata"],
        images={"approved": 1}, maps={"approved": 1},
    )
    assert esperando_publicado is None


def test_fila_endpoint_ganha_campos_sem_quebrar():
    queue_row = {
        "id": 7, "title": "Título", "passage_label": "João 21",
        "status": "in_review", "visibility": "private",
        "created_at": None, "updated_at": None, "deleted_at": None,
        "published_revision_id": None, "author": "Lucas",
        "revision_id": 10, "version_number": 3,
        "generated_by_model": "Gemini / modelo",
        "content": make_content(),
        "generation_metadata": make_study_row()["generation_metadata"],
        "image_counts": {"pending": 1}, "map_counts": {},
    }
    db = FakeDB(queue_rows=[queue_row])
    editor = {"id": 5, "email": "ed@example.com", "roles": ["editor_admin"]}
    rows = editorial.editorial_queue(status="waiting", user=editor, db=db)
    assert rows[0]["title"] == "Título"
    assert rows[0]["audience_age_group"] == "adult"
    assert rows[0]["partes_total"] == 12  # 6 blocos + 6 complementos (sem mapa mental)
    assert "partes_aprovadas" in rows[0]
    assert rows[0]["esperando_voce"].startswith("Esperando você:")
    assert "content" not in rows[0]
    assert db.calls[0][1]["status"] == "waiting"

    with pytest.raises(HTTPException) as exc:
        editorial.editorial_queue(status="waiting", user=USER, db=db)
    assert exc.value.status_code == 403


def test_fila_traz_faixa_etaria_para_selo_e_filtro():
    """Mesma passagem em adulto/jovem/criança: a fila precisa dizer a faixa.

    Antigo sem audience_age_group conta como adulto (como na biblioteca) e
    faixa gravada só nos metadados de geração também é aproveitada.
    """
    def queue_row(study_id, content, metadata=None):
        return {
            "id": study_id, "title": f"Estudo {study_id}",
            "passage_label": "Apocalipse 12", "status": "draft",
            "visibility": "private", "created_at": None, "updated_at": None,
            "deleted_at": None, "published_revision_id": None,
            "author": "Lucas", "revision_id": study_id, "version_number": 1,
            "generated_by_model": None, "content": content,
            "generation_metadata": metadata or {},
            "image_counts": {}, "map_counts": {},
        }

    legacy = make_content()
    legacy.pop("audience_age_group", None)
    metadata_only = make_content()
    metadata_only.pop("audience_age_group", None)
    db = FakeDB(queue_rows=[
        queue_row(1, make_content(audience_age_group="adult")),
        queue_row(2, make_content(audience_age_group="youth")),
        queue_row(3, make_content(audience_age_group="criança")),
        queue_row(4, legacy),
        queue_row(5, metadata_only, {"audience_age_group": "youth"}),
    ])
    editor = {"id": 5, "email": "ed@example.com", "roles": ["editor_admin"]}
    rows = editorial.editorial_queue(status="all", user=editor, db=db)
    assert [row["audience_age_group"] for row in rows] == [
        "adult", "youth", "child", "adult", "youth",
    ]
    # A consulta pede a faixa dos metadados, para o caso 5 funcionar no banco.
    assert "audience_age_group" in db.calls[0][0]


def test_apply_block_preserva_geografia_editorial_e_leituras():
    content = make_content()
    mapped = {
        "historical_context": [{"title": "Novo", "content": "n",
                                "confidence": "provável"}],
        "geography": [{"place_name": "Mar da Galileia",
                       "modern_equivalent": "", "modern_region": "",
                       "reference": "Jo 21,1", "note": "nova",
                       "confidence": "disputed",
                       "identification_basis": "biblical_text",
                       "geographic_role": "narrative_setting"}],
    }
    updated = apply_block_to_content(content, "contexto_historico", mapped, [], [])
    assert updated["historical_context"][0]["title"] == "Novo"
    assert updated["geography"][0]["modern_equivalent"] == "Lago de Tiberíades"
    assert content["historical_context"][0]["title"] == "Antigo"  # cópia


# --- regenerate_block (pipeline) com chat_completion falso -------------------

@pytest.fixture(autouse=True)
def _pipeline_mocks(monkeypatch):
    monkeypatch.setattr(block_pipeline, "VERIFICATION_RETRY_DELAYS", (0.0,))
    monkeypatch.setattr(block_pipeline, "validate_text_references", lambda text: [])
    monkeypatch.setattr(block_pipeline, "completeness_gate", lambda study: [])


def _fake_chat(block_payload, verification_payload=None, fail_verification=False):
    def chat(base_url, api_key, model, messages, timeout=120,
             response_schema=None, max_completion_tokens=None):
        first_user = next(m["content"] for m in messages if m["role"] == "user")
        if "ETAPA: verificacao:" in first_user:
            if fail_verification:
                raise RuntimeError("rede caiu")
            return json.dumps(verification_payload or {"vereditos": [
                {"indice": 0, "veredito": "mantem", "motivo": "ok",
                 "texto_qualificado": "", "nova_confianca": ""},
            ]}, ensure_ascii=False)
        return json.dumps(block_payload, ensure_ascii=False)
    return chat


def test_regenerate_block_verificado(monkeypatch):
    payload = {"aplicacoes": [
        {"aplicacao": "Amor se expressa em cuidado.", "base_no_texto": "Jo 21,17",
         "ancora": "Jo 21,17", "confianca": "provavel"},
    ], "discordancia_das_ancoras": [], "limites": ["Não promete cargos."]}
    monkeypatch.setattr(block_pipeline, "chat_completion", _fake_chat(payload))
    result = block_pipeline.regenerate_block(
        "https://example.invalid/v1", "chave-falsa", "modelo-teste",
        "aplicacao", "João 21", "NVI",
        "João 21\n17. Senhor, tu sabes tudo.", ANCHORS,
    )
    assert result["estado"] == "verificado"
    assert result["itens_mantidos"] == 1
    assert "Jo 21,17" in result["mapped"]["pastoral_reflections"][0]


def test_regenerate_block_verificacao_falha_marca_nao_verificado(monkeypatch):
    payload = {"aplicacoes": [
        {"aplicacao": "Amor se expressa em cuidado.", "base_no_texto": "Jo 21,17",
         "ancora": "Jo 21,17", "confianca": "provavel"},
    ], "discordancia_das_ancoras": [], "limites": []}
    monkeypatch.setattr(
        block_pipeline, "chat_completion",
        _fake_chat(payload, fail_verification=True),
    )
    result = block_pipeline.regenerate_block(
        "https://example.invalid/v1", "chave-falsa", "modelo-teste",
        "aplicacao", "João 21", "NVI", "João 21\n17. texto", ANCHORS,
    )
    assert result["estado"] == "nao_verificado"
    assert result["itens_mantidos"] == 1
    assert "verificação falhou" in result["erro"]


def test_regenerate_block_falha_nao_levanta(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("provedor fora do ar")

    monkeypatch.setattr(block_pipeline, "chat_completion", boom)
    result = block_pipeline.regenerate_block(
        "https://example.invalid/v1", "chave-falsa", "modelo-teste",
        "teologia", "João 21", "NVI", "João 21\n17. texto", ANCHORS,
    )
    assert result["estado"] == "falhou"
    assert "provedor fora do ar" in result["erro"]
    with pytest.raises(ValueError):
        block_pipeline.regenerate_block(
            "https://example.invalid/v1", "chave-falsa", "modelo-teste",
            "resumo", "João 21", "NVI", "texto", ANCHORS,
        )


def test_checklist_infantil_sem_linguas_e_tradicoes_nao_e_pendencia():
    """Infantil enxuto: checklist só da história, sem camada acadêmica."""
    content = make_content(
        audience_age_group="child",
        structure=[
            {"title": "Começo", "reference": "Jo 21,15", "explanation": "Jesus chama Pedro."},
            {"title": "Desfecho", "reference": "Jo 21,17", "explanation": "Pedro é restaurado."},
        ],
        visual_scenes=[{"title": "Na praia", "description": "Jesus conversa com Pedro.", "reference": "Jo 21,15"}],
        theological_topics=[], text_observations=[],
    )
    summary = build_maintenance_summary(
        {"id": 74, "status": "in_review", "visibility": "shared",
         "revision_id": 10, "published_revision_id": None, "version_number": 1},
        content, {}, approved_current=True,
    )
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    for block in ("analise_literaria", "teologia", "linguas_originais", "tradicoes"):
        assert estados[block] == "nao_aplicavel"
    itens = [i["item"] for i in summary["checklist"]]
    assert "História fiel e completa (começo, tensão e desfecho)" in itens
    assert "Personagens e palavras para os jogos" in itens
    assert "Seções geradas" not in itens
    assert all(item["ok"] for item in summary["checklist"]
               if item["item"] != "Complementos sem aprovação pendente")

    aprovadas, total, esperando = queue_parts(
        {"status": "in_review", "visibility": "shared", "revision_id": 10,
         "published_revision_id": None, "version_number": 1},
        content, {}, images={"approved": 4}, maps={"approved": 1},
    )
    assert total == 7  # 2 blocos aplicáveis + 5 complementos (mapa/resumo fora)
    assert esperando == "Esperando você: aguardando seu parecer."


def test_checklist_adulto_sem_linguas_e_tradicoes_continua_pendencia():
    summary = build_maintenance_summary(
        {"id": 72, "status": "in_review", "visibility": "shared",
         "revision_id": 10, "published_revision_id": None, "version_number": 1},
        make_content(), {}, approved_current=True,
    )
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    assert estados["linguas_originais"] == "nao_gerado"
    assert estados["tradicoes"] == "nao_gerado"
    secoes = next(i for i in summary["checklist"] if i["item"] == "Seções geradas")
    assert secoes["ok"] is False
    assert secoes["detalhe"] == "4 de 6 seções geradas."


def test_infantil_com_conteudo_academico_antigo_nao_vira_cobranca():
    """Conteúdo antigo fica guardado, mas não vira obrigação da faixa."""
    content = make_content(
        audience_age_group="child",
        original_language_notes=[{"term": "x", "meaning": "y"}],
        traditions_and_evidence=[{"tradition_or_claim": "z"}],
    )
    summary = build_maintenance_summary(
        {"id": 74, "status": "published", "visibility": "shared",
         "revision_id": 10, "published_revision_id": 10, "version_number": 1},
        content, {},
    )
    estados = {b["block"]: b["estado"] for b in summary["blocos"]}
    assert estados["linguas_originais"] == "nao_aplicavel"
    assert estados["tradicoes"] == "nao_aplicavel"
    assert content["original_language_notes"]  # guardado, não apagado
    assert "Seções geradas" not in [i["item"] for i in summary["checklist"]]
