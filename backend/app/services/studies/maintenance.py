"""Manutenção de estudos: estados por bloco, resumo da tela e fila.

Funções puras (sem banco e sem IA) que derivam, a partir do conteúdo da
revisão mais recente + ``generation_metadata``, o que a tela de manutenção
mostra: núcleo, blocos, complementos, checklist, política editorial e a
frase "esperando você" da fila.

Fontes de metadados aceitas (merge, da mais antiga para a mais nova):
- ``content.generation_metadata`` — onde o pipeline por blocos grava
  âncoras/blocos na geração inicial e as etapas editoriais marcam presença;
- ``study_revisions.generation_metadata["generation"]`` — cópia do bloco
  acima gravada na criação do estudo;
- ``study_revisions.generation_metadata["maintenance"]`` — estado por bloco
  gravado pela regeneração de bloco (proveniência mais recente, vence).

Estudo antigo sem metadados: blocos presentes no conteúdo aparecem como
``rascunho``/``em_revisao``/``aprovado`` conforme o status do estudo;
ausentes como ``nao_gerado``.
"""
import hashlib
import json
from copy import deepcopy
from datetime import datetime, timezone

from app.services.ai.block_pipeline import BLOCK_LABELS, BLOCK_ORDER
from app.services.studies.previous_context import derive_previous_story_context

# Campos do conteúdo que cada bloco alimenta (mapeamento de _map_blocks).
# Regenerar um bloco atualiza somente estes campos.
BLOCK_CONTENT_FIELDS = {
    "contexto_historico": ("historical_context", "geography"),
    "analise_literaria": ("text_observations", "near_context.narrative_echoes"),
    "teologia": ("theological_topics",),
    "linguas_originais": ("original_language_notes",),
    "tradicoes": ("traditions_and_evidence", "exegetical_analysis.alternative_readings"),
    "aplicacao": ("pastoral_reflections",),
}

# Infantil enxuto não tem camada acadêmica para o leitor: análise literária,
# teologia/autores, línguas e tradições/debates não são cobrados, gerados
# nem mostrados como pendência. Conteúdo antigo nesses campos continua
# guardado (editorial/exportação), só não vira obrigação da faixa.
CHILD_OPTIONAL_BLOCKS = frozenset({
    "analise_literaria", "teologia", "linguas_originais", "tradicoes"})
CHILD_OPTIONAL_FIELDS = frozenset({
    "original_language_notes", "traditions_and_evidence",
    "theological_topics", "historical_interpretations",
    "text_observations", "cross_references", "study_plan"})


def normalize_audience(value):
    key = _clean(value).casefold()
    if key in ("child", "crianca", "criança", "criancas", "crianças", "infantil"):
        return "child"
    if key in ("youth", "jovem", "jovens"):
        return "youth"
    return "adult"


def study_audience(study, content, revision_metadata=None):
    """Faixa do estudo: conteúdo, metadados da revisão ou linha do estudo."""
    content = _as_dict(content)
    revision_metadata = _as_dict(revision_metadata)
    return normalize_audience(
        content.get("audience_age_group")
        or _as_dict(content.get("generation_metadata")).get("audience_age_group")
        or revision_metadata.get("audience_age_group")
        or _as_dict(study).get("audience_age_group")
    )


_BLOCK_ITEM_FIELD = {
    "contexto_historico": "historical_context",
    "analise_literaria": "text_observations",
    "teologia": "theological_topics",
    "linguas_originais": "original_language_notes",
    "tradicoes": "traditions_and_evidence",
    "aplicacao": "pastoral_reflections",
}

# Política editorial de rigor proporcional ao alcance (proposta registrada em
# MANUTENCAO-ESTUDOS.md). Configurável por estudo via
# generation_metadata["maintenance"]["politica"] = {"nivel": ..., "descricao": ...};
# sem configuração, o nível é derivado de status/visibilidade. A política é
# informativa nesta etapa: não trava o fluxo solo atual (test_admin continua).
EDITORIAL_POLICY = {
    "pessoal": (
        "Estudo pessoal (só o autor vê): sem revisão obrigatória, com selo "
        "visível de conteúdo gerado por IA e não revisado."
    ),
    "compartilhada": (
        "Biblioteca compartilhada (grupo/igreja): uma revisão humana de "
        "alguém que não gerou, com checklist curto; seções aprovadas entram, "
        "pendentes ficam fora do ar."
    ),
    "publico": (
        "Público/oficial: duas pessoas além do gerador quando houver equipe; "
        "no projeto de uma pessoa só vale a exceção registrada — revisão do "
        "próprio autor após intervalo, checklist completo, verificação por IA "
        "e transparência de versão/proveniência."
    ),
}

_ACTION_LABELS = {
    "study.ai_generated": "Estudo gerado por IA",
    "study.draft_created": "Rascunho criado",
    "study.revision_saved": "Revisão salva manualmente",
    "study.submitted_for_review": "Enviado para revisão",
    "study.review_approved": "Parecer: aprovado",
    "study.review_changes_requested": "Parecer: correções solicitadas",
    "study.review_rejected": "Parecer: rejeitado",
    "study.review_comment": "Comentário de revisão",
    "study.published": "Publicado",
    "study.unpublished": "Retirado da biblioteca",
    "study.deleted": "Excluído (recuperável)",
    "study.restored": "Restaurado",
    "study.test_admin_review_bypass": "Aprovação administrativa de teste",
    "study.block_regenerated": "Seção regenerada",
    "study.block_generation_failed": "Falha ao gerar seção",
    "study.image_generated": "Imagem gerada",
    "study.image_uploaded_manual": "Imagem enviada manualmente",
    "study.image_imported_json": "Imagem importada por JSON",
    "study.image_approved": "Imagem aprovada",
    "study.image_rejected": "Imagem rejeitada",
    "study.map_generated": "Mapa gerado",
    "study.map_approved": "Mapa aprovado",
    "study.map_rejected": "Mapa rejeitado",
}


def _clean(value):
    return str(value or "").strip()


def _as_dict(value):
    return value if isinstance(value, dict) else {}


def _as_list(value):
    return value if isinstance(value, list) else []


def anchors_hash(anchors):
    """Impressão digital do núcleo; bloco gerado com outra = desatualizado."""
    if not anchors:
        return None
    canonical = json.dumps(anchors, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def derive_anchors_from_content(content):
    """Reconstrói âncoras de estudo antigo (sem metadados) a partir do conteúdo."""
    content = _as_dict(content)
    exegetical = _as_dict(content.get("exegetical_analysis"))
    anchors = {
        "pergunta_central": _clean(exegetical.get("central_question")),
        "tese": _clean(exegetical.get("main_thesis")) or _clean(content.get("summary")),
        "estrutura": [
            {
                "referencia": _clean(item.get("reference")),
                "titulo": _clean(item.get("title")),
                "funcao_no_argumento": _clean(item.get("explanation")),
            }
            for item in _as_list(content.get("structure")) if isinstance(item, dict)
        ],
        "entidades": [
            {
                "nome": _clean(item.get("name")),
                "papel_no_texto": _clean(item.get("role")),
                "nota": _clean(item.get("notes")),
            }
            for item in _as_list(content.get("characters")) if isinstance(item, dict)
        ],
        "decisoes_interpretativas": [],
        "pontos_discutidos": [
            _clean(item.get("reading"))
            for item in _as_list(exegetical.get("alternative_readings"))
            if isinstance(item, dict) and _clean(item.get("reading"))
        ],
    }
    return anchors


def extract_generation_metadata(revision_metadata, content):
    """Normaliza âncoras/blocos/modelo/política das fontes de metadados.

    Retorna dict com ``anchors`` (ou None), ``anchors_source``
    (``salvas``/``derivadas_do_conteudo``/None), ``blocks`` (proveniência
    normalizada por bloco), ``model`` e ``politica_raw``.
    """
    revision_metadata = _as_dict(revision_metadata)
    content = _as_dict(content)
    generation = _as_dict(revision_metadata.get("generation"))
    content_meta = _as_dict(content.get("generation_metadata"))
    maintenance = _as_dict(revision_metadata.get("maintenance"))
    if not maintenance:
        maintenance = _as_dict(content_meta.get("maintenance"))

    anchors = None
    for source in (generation, content_meta, maintenance):
        candidate = _as_dict(source.get("anchors"))
        if _clean(candidate.get("pergunta_central")) or _clean(candidate.get("tese")):
            anchors = candidate
            break
    anchors_source = "salvas" if anchors else None
    if not anchors:
        derived = derive_anchors_from_content(content)
        if _clean(derived.get("pergunta_central")) or _clean(derived.get("tese")):
            anchors = derived
            anchors_source = "derivadas_do_conteudo"

    model = (
        _clean(generation.get("model"))
        or _clean(content_meta.get("model"))
        or _clean(revision_metadata.get("model"))
        or None
    )
    stages = _as_list(generation.get("stages")) or _as_list(content_meta.get("stages"))

    blocks = {}
    # Legado do pipeline (generation.blocks / content blocks).
    for source in (content_meta, generation):
        for name, raw in _as_dict(source.get("blocks")).items():
            if name not in BLOCK_ORDER or not isinstance(raw, dict):
                continue
            duration = sum(
                float(stage.get("duration_s") or 0)
                for stage in stages
                if isinstance(stage, dict)
                and stage.get("stage") in (f"bloco:{name}", f"verificacao:{name}")
                and stage.get("status") == "ok"
            )
            blocks[name] = {
                "estado_meta": _clean(raw.get("estado")) or None,
                "modelo": model,
                "gerado_em": raw.get("gerado_em"),
                "duracao_s": round(duration, 3) if duration else raw.get("duracao_s"),
                "itens_removidos": (
                    int(raw.get("itens_removidos_verificacao") or 0)
                    + int(raw.get("itens_removidos_validador") or 0)
                    + int(raw.get("itens_removidos") or 0)
                ),
                "itens_qualificados": int(raw.get("itens_qualificados") or 0),
                "discordancias": _as_list(
                    raw.get("discordancias_das_ancoras") or raw.get("discordancias")
                ),
                "erro": raw.get("erro"),
                "anchors_hash": raw.get("anchors_hash"),
                "version_number": raw.get("version_number"),
            }
    # Manutenção (regeneração de bloco): proveniência mais recente, vence.
    for name, raw in _as_dict(maintenance.get("blocks")).items():
        if name not in BLOCK_ORDER or not isinstance(raw, dict):
            continue
        previous = blocks.get(name, {})
        blocks[name] = {
            "estado_meta": _clean(raw.get("estado")) or previous.get("estado_meta"),
            "modelo": _clean(raw.get("modelo")) or previous.get("modelo") or model,
            "gerado_em": raw.get("gerado_em") or previous.get("gerado_em"),
            "duracao_s": raw.get("duracao_s", previous.get("duracao_s")),
            "itens_removidos": int(
                raw.get("itens_removidos", previous.get("itens_removidos") or 0)
            ),
            "itens_qualificados": int(
                raw.get("itens_qualificados", previous.get("itens_qualificados") or 0)
            ),
            "discordancias": _as_list(raw.get("discordancias")) or previous.get("discordancias") or [],
            "erro": raw.get("erro"),
            "anchors_hash": raw.get("anchors_hash") or previous.get("anchors_hash"),
            "version_number": raw.get("version_number", previous.get("version_number")),
        }

    return {
        "anchors": anchors,
        "anchors_source": anchors_source,
        "blocks": blocks,
        "model": model,
        "politica_raw": _as_dict(maintenance.get("politica")),
    }


def block_item_count(block, content):
    field = _BLOCK_ITEM_FIELD.get(block)
    value = _as_dict(content).get(field) if field else None
    return len(value) if isinstance(value, list) else 0


def derive_block_states(study, content, extracted, audience=None):
    """Estado de cada bloco: nao_gerado|rascunho|em_revisao|aprovado|
    desatualizado|nao_verificado|falhou|nao_aplicavel (infantil sem a
    seção acadêmica opcional)."""
    status = _clean(_as_dict(study).get("status")) or "draft"
    latest_revision_id = _as_dict(study).get("revision_id")
    published_revision_id = _as_dict(study).get("published_revision_id")
    version_number = _as_dict(study).get("version_number")
    # Publicado com revisão mais nova fora do ar aguardando revisão/republicação.
    pending_revision = (
        status == "published"
        and published_revision_id is not None
        and latest_revision_id is not None
        and int(latest_revision_id) != int(published_revision_id)
    )
    current_hash = anchors_hash(extracted.get("anchors"))
    states = []
    for block in BLOCK_ORDER:
        prov = extracted["blocks"].get(block, {})
        itens = block_item_count(block, content)
        estado_meta = prov.get("estado_meta")
        if audience == "child" and block in CHILD_OPTIONAL_BLOCKS:
            # Não se aplica à faixa, tenha o estudo antigo conteúdo
            # guardado ou não: não cobra, não bloqueia, não pede gerar.
            estado = "nao_aplicavel"
        elif estado_meta == "falhou":
            estado = "falhou"
        elif estado_meta == "desatualizado" or (
            prov.get("anchors_hash")
            and current_hash
            and prov["anchors_hash"] != current_hash
            and itens > 0
        ):
            estado = "desatualizado"
        elif estado_meta == "nao_verificado" and itens > 0:
            estado = "nao_verificado"
        elif itens == 0 and not estado_meta:
            estado = "nao_gerado"
        elif itens == 0:
            # Gerado mas vazio (ex.: línguas sem termos conferíveis).
            estado = "rascunho"
        elif status == "published" and not pending_revision:
            estado = "aprovado"
        elif pending_revision:
            regenerated_in_pending = (
                prov.get("version_number") is not None
                and version_number is not None
                and int(prov["version_number"]) == int(version_number)
            )
            estado = "rascunho" if regenerated_in_pending else "aprovado"
        elif status == "in_review":
            estado = "em_revisao"
        else:  # draft, changes_requested, archived, generating
            estado = "rascunho"
        states.append({
            "block": block,
            "label": BLOCK_LABELS[block],
            "estado": estado,
            "itens": itens,
            "proveniencia": {
                "modelo": prov.get("modelo"),
                "gerado_em": prov.get("gerado_em"),
                "duracao_s": prov.get("duracao_s"),
                "itens_removidos": int(prov.get("itens_removidos") or 0),
                "itens_qualificados": int(prov.get("itens_qualificados") or 0),
                "discordancias": prov.get("discordancias") or [],
                "erro": prov.get("erro"),
            },
        })
    return states


def derive_complementos(content, images=None, maps=None, audience=None):
    """Complementos no mesmo padrão visual dos blocos.

    ``images``/``maps``: dicts de contagem por status vindos do banco
    (``{"approved": n, "pending": n, "rejected": n}``) ou None.
    """
    content = _as_dict(content)
    visualizations = _as_dict(content.get("visualizations"))
    infographics = _as_dict(content.get("editorial_infographics"))
    complementos = []

    def add(tipo, label, estado, detalhe):
        complementos.append(
            {"tipo": tipo, "label": label, "estado": estado, "detalhe": detalhe}
        )

    images = _as_dict(images)
    approved = int(images.get("approved") or 0)
    pending = int(images.get("pending") or 0)
    rejected = int(images.get("rejected") or 0)
    scenes = len(_as_list(content.get("visual_scenes")))
    if pending:
        add("imagens", "Imagens", "em_revisao",
            f"{pending} aguardando aprovação, {approved} aprovada(s).")
    elif approved:
        add("imagens", "Imagens", "aprovado", f"{approved} imagem(ns) aprovada(s).")
    elif rejected:
        add("imagens", "Imagens", "falhou",
            f"{rejected} imagem(ns) rejeitada(s); gere novas propostas.")
    elif scenes:
        add("imagens", "Imagens", "nao_gerado",
            f"{scenes} cena(s) preparada(s), nenhuma imagem gerada.")
    else:
        add("imagens", "Imagens", "nao_gerado", "Nenhuma cena ou imagem preparada.")

    maps = _as_dict(maps)
    map_approved = int(maps.get("approved") or 0)
    map_pending = int(maps.get("pending") or 0)
    map_rejected = int(maps.get("rejected") or 0)
    if map_pending:
        add("mapa", "Mapa", "em_revisao", "Proposta de mapa aguardando aprovação.")
    elif map_approved:
        add("mapa", "Mapa", "aprovado", "Mapa aprovado para a versão atual.")
    elif map_rejected:
        add("mapa", "Mapa", "falhou", "Mapa rejeitado; gere uma nova proposta.")
    elif audience == "child":
        add("mapa", "Mapa simples (opcional)", "nao_aplicavel",
            "Sem mapa aprovado: no infantil ele só aparece quando ajuda a história.")
    elif _as_dict(content.get("geography_map")).get("event") or content.get("geography"):
        add("mapa", "Mapa", "nao_gerado", "Lugares identificados; mapa ainda não gerado.")
    else:
        add("mapa", "Mapa", "nao_gerado", "Nenhum lugar identificado para mapear.")

    if scenes:
        add("cenas_visuais", "Cenas visuais", "rascunho",
            f"{scenes} cena(s) preparada(s) para ilustração.")
    else:
        add("cenas_visuais", "Cenas visuais", "nao_gerado", "Nenhuma cena preparada.")

    summary_info = _as_dict(infographics.get("summary"))
    if audience == "child":
        add("infografico_resumo", "Infográfico de visão geral",
            "nao_aplicavel",
            "O pôster infantil já é a visão completa; sem segundo infográfico.")
    else:
        add(
            "infografico_resumo", "Infográfico de visão geral",
            "rascunho" if summary_info.get("summary") else "nao_gerado",
            "Gerado." if summary_info.get("summary") else "Ainda não gerado.",
        )
    illustrated = _as_dict(infographics.get("illustrated"))
    add(
        "infografico_ilustrado", "Infográfico ilustrado",
        "rascunho" if illustrated.get("summary") else "nao_gerado",
        "Gerado." if illustrated.get("summary") else "Ainda não gerado.",
    )
    timeline = _as_list(visualizations.get("timeline")) or _as_list(content.get("structure"))
    add(
        "linha_do_tempo",
        "Etapas da história" if audience == "child" else "Linha do tempo",
        "rascunho" if timeline else "nao_gerado",
        f"{len(timeline)} etapa(s) da história."
        if timeline and audience == "child" else
        f"{len(timeline)} etapa(s) a partir da estrutura do estudo."
        if timeline else "Sem estrutura para montar as etapas.",
    )
    return complementos


def resolve_policy(study, extracted):
    raw = _as_dict(extracted.get("politica_raw"))
    nivel = _clean(raw.get("nivel")).casefold()
    if nivel not in EDITORIAL_POLICY:
        status = _clean(_as_dict(study).get("status"))
        visibility = _clean(_as_dict(study).get("visibility"))
        if status == "published" and visibility == "shared":
            nivel = "publico"
        elif visibility == "shared":
            nivel = "compartilhada"
        else:
            nivel = "pessoal"
    descricao = _clean(raw.get("descricao")) or EDITORIAL_POLICY[nivel]
    return {"nivel": nivel, "descricao": descricao}


def build_checklist(study, extracted, blocos, complementos, approved_current=False,
                    content=None, audience=None):
    status = _clean(_as_dict(study).get("status")) or "draft"
    latest_revision_id = _as_dict(study).get("revision_id")
    published_revision_id = _as_dict(study).get("published_revision_id")
    pending_revision = (
        status == "published"
        and published_revision_id is not None
        and latest_revision_id is not None
        and int(latest_revision_id) != int(published_revision_id)
    )
    content = _as_dict(content)
    if audience == "child":
        structure = _as_list(content.get("structure"))
        scenes = [x for x in _as_list(content.get("visual_scenes"))
                  if isinstance(x, dict) and _clean(x.get("description"))]
        characters = [x for x in _as_list(content.get("characters"))
                      if isinstance(x, dict) and _clean(x.get("name"))]
        reflections = [x for x in _as_list(content.get("pastoral_reflections"))
                       if _clean(x if isinstance(x, str) else _as_dict(x).get("reflection") or _as_dict(x).get("text"))]
        previous_context = derive_previous_story_context(content)
        pending_complements = [c for c in complementos if c["estado"] == "em_revisao"]
        approved_ok = bool(approved_current) or (status == "published" and not pending_revision)
        checklist = [
            {"item": "História fiel e completa (começo, tensão e desfecho)",
             "ok": bool(_clean(content.get("summary")) and len(structure) >= 2 and scenes),
             "detalhe": f"{len(structure)} etapa(s), {len(scenes)} cena(s) contando a história."},
            {"item": "Onde estamos na história (contexto anterior)",
             "ok": previous_context["status"] != "pendente",
             "detalhe": previous_context["detail"]},
            {"item": "Etapas e imagens da história",
             "ok": bool(structure and scenes) and not any(
                 c["tipo"] == "imagens" and c["estado"] == "em_revisao" for c in complementos),
             "detalhe": "Etapas/cenas prontas e nenhuma imagem aguardando aprovação."
             if structure and scenes else "Faltam etapas ou cenas da história."},
            {"item": "Personagens e palavras para os jogos",
             "ok": bool(characters),
             "detalhe": f"{len(characters)} personagem(ns) nomeado(s) para jogos e PDF."
             if characters else "Nomeie os personagens da passagem para os jogos."},
            {"item": "Verdade prática sem moralismo",
             "ok": bool(reflections),
             "detalhe": f"{len(reflections)} verdade(s) prática(s) ligada(s) ao centro da passagem."
             if reflections else "Falta a verdade prática da história."},
            {"item": "Segurança e linguagem revisadas",
             "ok": approved_ok,
             "detalhe": "Parecer editorial cobre medo/violência, linguagem e centro da passagem."
             if approved_ok else "Revisar medo/violência, linguagem simples e centro da passagem no parecer."},
            {"item": "Parecer de aprovação da versão atual",
             "ok": approved_ok,
             "detalhe": "Versão atual aprovada." if approved_ok else "Ainda sem parecer de aprovação."},
            {"item": "Complementos sem aprovação pendente",
             "ok": not pending_complements,
             "detalhe": "Nenhum complemento aguardando aprovação." if not pending_complements
             else "Aguardando aprovação: " + ", ".join(c["label"].lower() for c in pending_complements) + "."},
        ]
        if status == "published":
            checklist.append({
                "item": "Versão no ar é a mais recente",
                "ok": not pending_revision,
                "detalhe": "Há revisão nova fora do ar aguardando republicação."
                if pending_revision else "Nada aguardando republicação."})
        return checklist
    anchors = extracted.get("anchors") or {}
    nucleo_ok = bool(_clean(anchors.get("pergunta_central")) and _clean(anchors.get("tese")))
    required = [b for b in blocos if b["estado"] != "nao_aplicavel"]
    generated = sum(1 for b in required if b["estado"] != "nao_gerado")
    failed = [b for b in blocos if b["estado"] in ("falhou", "desatualizado")]
    unverified = [b for b in blocos if b["estado"] == "nao_verificado"]
    checklist = [
        {
            "item": "Núcleo com pergunta central e tese",
            "ok": nucleo_ok,
            "detalhe": (
                "Âncoras salvas da geração."
                if extracted.get("anchors_source") == "salvas"
                else "Reconstruído do conteúdo do estudo (sem âncoras salvas)."
                if nucleo_ok else "Pergunta central ou tese ausente."
            ),
        },
        {
            "item": "Seções geradas",
            "ok": generated == len(required),
            "detalhe": f"{generated} de {len(required)} seções geradas.",
        },
        {
            "item": "Nenhuma seção falhou ou ficou desatualizada",
            "ok": not failed,
            "detalhe": (
                "Tudo em dia com o núcleo atual."
                if not failed
                else "Aguardando regeneração: "
                + ", ".join(b["label"] for b in failed) + "."
            ),
        },
        {
            "item": "Seções verificadas contra o texto",
            "ok": not unverified,
            "detalhe": (
                "Verificação adversarial concluída nas seções geradas."
                if not unverified
                else "Sem verificação concluída: "
                + ", ".join(b["label"] for b in unverified) + "."
            ),
        },
        {
            "item": "Parecer de aprovação da versão atual",
            "ok": bool(approved_current) or (status == "published" and not pending_revision),
            "detalhe": (
                "Versão atual aprovada."
                if approved_current
                else "A versão no ar é a aprovada."
                if status == "published" and not pending_revision
                else "Ainda sem parecer de aprovação para a versão atual."
            ),
        },
    ]
    if status == "published":
        checklist.append({
            "item": "Versão no ar é a mais recente",
            "ok": not pending_revision,
            "detalhe": (
                "Há uma revisão nova fora do ar aguardando revisão e "
                "republicação; o que está publicado não mudou."
                if pending_revision
                else "Nada aguardando republicação."
            ),
        })
    previous_context = derive_previous_story_context(content)
    checklist.append({
        "item": "Onde estamos na história (contexto anterior)",
        "ok": previous_context["status"] != "pendente",
        "detalhe": (
            previous_context["detail"] + " Caixa: “"
            + previous_context["text"] + "”"
            if previous_context["text"] else previous_context["detail"]
        ),
    })
    pending_complements = [c for c in complementos if c["estado"] == "em_revisao"]
    checklist.append({
        "item": "Complementos sem aprovação pendente",
        "ok": not pending_complements,
        "detalhe": (
            "Nenhum complemento aguardando aprovação."
            if not pending_complements
            else "Aguardando aprovação: "
            + ", ".join(c["label"].lower() for c in pending_complements) + "."
        ),
    })
    return checklist


def format_historico(rows):
    historico = []
    for row in rows or []:
        row = _as_dict(row)
        action = _clean(row.get("action"))
        details = _as_dict(row.get("details"))
        label = _ACTION_LABELS.get(action)
        if not label and action.startswith("study.editorial_"):
            label = "Complemento editorial gerado"
        detalhe_parts = []
        if details.get("block"):
            detalhe_parts.append(
                f"seção de {BLOCK_LABELS.get(details['block'], details['block'])}"
            )
        if details.get("version") or details.get("version_number"):
            detalhe_parts.append(
                f"versão {details.get('version') or details.get('version_number')}"
            )
        if details.get("published_unchanged"):
            detalhe_parts.append("publicado não alterado")
        if details.get("erro"):
            detalhe_parts.append(_clean(details["erro"])[:200])
        quando = row.get("created_at")
        if isinstance(quando, datetime):
            quando = quando.isoformat()
        historico.append({
            "quando": quando,
            "acao": label or action or "Evento registrado",
            "ator": row.get("actor") or row.get("display_name"),
            "detalhe": "; ".join(detalhe_parts) or None,
        })
    return historico


def build_maintenance_summary(study, content, revision_metadata, images=None,
                              maps=None, historico_rows=None,
                              approved_current=False):
    """Resumo completo da tela de manutenção (contrato com o frontend)."""
    study = _as_dict(study)
    content = _as_dict(content)
    extracted = extract_generation_metadata(revision_metadata, content)
    audience = study_audience(study, content, revision_metadata)
    blocos = derive_block_states(study, content, extracted, audience=audience)
    complementos = derive_complementos(
        content, images=images, maps=maps, audience=audience)
    anchors = extracted.get("anchors")
    nucleo = None
    if anchors and (_clean(anchors.get("pergunta_central")) or _clean(anchors.get("tese"))):
        nucleo = {
            "pergunta_central": _clean(anchors.get("pergunta_central")),
            "tese": _clean(anchors.get("tese")),
            "estrutura": _as_list(anchors.get("estrutura")),
            "entidades": _as_list(anchors.get("entidades")),
            "decisoes_interpretativas": _as_list(anchors.get("decisoes_interpretativas")),
            "pontos_discutidos": _as_list(anchors.get("pontos_discutidos")),
        }
    return {
        "study_id": study.get("id"),
        "status": study.get("status"),
        "visibility": study.get("visibility"),
        "nucleo": nucleo,
        "blocos": blocos,
        "complementos": complementos,
        "previous_context": derive_previous_story_context(content),
        "audience": audience,
        "audience_format": "child_slim" if audience == "child" else "full",
        "checklist": build_checklist(
            study, extracted, blocos, complementos,
            approved_current=approved_current, content=content,
            audience=audience,
        ),
        "historico": format_historico(historico_rows),
        "politica": resolve_policy(study, extracted),
    }


def queue_parts(study, content, revision_metadata, images=None, maps=None):
    """(partes_aprovadas, partes_total, esperando_voce) para a fila editorial.

    Partes = blocos aplicáveis à faixa + complementos. ``esperando_voce`` é frase em linguagem
    humana ou None quando nada espera ação editorial.
    """
    study = _as_dict(study)
    content = _as_dict(content)
    extracted = extract_generation_metadata(revision_metadata, content)
    audience = study_audience(study, content, revision_metadata)
    blocos = derive_block_states(study, content, extracted, audience=audience)
    complementos = derive_complementos(
        content, images=images, maps=maps, audience=audience)
    # Seção/complemento que não se aplica à faixa não entra no total.
    partes_total = (
        sum(1 for b in blocos if b["estado"] != "nao_aplicavel")
        + sum(1 for c in complementos if c["estado"] != "nao_aplicavel"))
    partes_aprovadas = sum(1 for b in blocos if b["estado"] == "aprovado") + sum(
        1 for c in complementos if c["estado"] == "aprovado"
    )

    status = _clean(study.get("status"))
    latest_revision_id = study.get("revision_id")
    published_revision_id = study.get("published_revision_id")
    pending_revision = (
        status == "published"
        and published_revision_id is not None
        and latest_revision_id is not None
        and int(latest_revision_id) != int(published_revision_id)
    )
    reasons = []
    if status == "in_review":
        reasons.append("aguardando seu parecer")
    if status == "changes_requested":
        reasons.append("correções solicitadas aguardando ajuste")
    if pending_revision:
        reasons.append("revisão nova fora do ar aguardando revisão e republicação")
    for estado, singular, plural in (
        ("desatualizado", "seção desatualizada", "seções desatualizadas"),
        ("falhou", "seção que falhou ao gerar", "seções que falharam ao gerar"),
        ("nao_verificado", "seção sem verificação concluída",
         "seções sem verificação concluída"),
    ):
        count = sum(1 for b in blocos if b["estado"] == estado)
        if count:
            reasons.append(f"{count} {singular if count == 1 else plural}")
    if derive_previous_story_context(content)["status"] == "pendente":
        reasons.append("contexto anterior (“Onde estamos na história?”) pendente")
    pending_complements = sum(1 for c in complementos if c["estado"] == "em_revisao")
    if pending_complements:
        reasons.append(
            f"{pending_complements} complemento(s) aguardando aprovação"
        )
    esperando = None
    if reasons:
        esperando = "Esperando você: " + " e ".join(
            [", ".join(reasons[:-1]), reasons[-1]] if len(reasons) > 1 else reasons
        ) + "."
    return partes_aprovadas, partes_total, esperando


def apply_block_to_content(content, block, mapped, limitations, sources):
    """Atualiza somente os campos do bloco no conteúdo (cópia nova).

    Preserva enriquecimentos editoriais fora do bloco: lugares já
    identificados mantêm equivalência moderna/coordenadas, ecos novos
    substituem só ``near_context.narrative_echoes`` e leituras alternativas
    da síntese que não vieram do bloco de tradições são mantidas.
    """
    updated = deepcopy(_as_dict(content))
    mapped = _as_dict(mapped)
    label = BLOCK_LABELS[block]

    if block == "contexto_historico":
        updated["historical_context"] = mapped.get("historical_context") or []
        existing_places = {
            _clean(place.get("place_name")).casefold(): place
            for place in _as_list(updated.get("geography"))
            if isinstance(place, dict) and _clean(place.get("place_name"))
        }
        geography = []
        for place in mapped.get("geography") or []:
            previous = existing_places.get(_clean(place.get("place_name")).casefold())
            geography.append(previous if previous else place)
        # Lugares editoriais que o bloco novo não citou continuam existindo.
        cited = {_clean(p.get("place_name")).casefold() for p in geography}
        geography.extend(
            place for key, place in existing_places.items() if key not in cited
        )
        updated["geography"] = geography
    elif block == "analise_literaria":
        updated["text_observations"] = mapped.get("text_observations") or []
        near_context = _as_dict(updated.get("near_context"))
        near_context["narrative_echoes"] = mapped.get("narrative_echoes") or []
        updated["near_context"] = near_context
    elif block == "teologia":
        updated["theological_topics"] = mapped.get("theological_topics") or []
    elif block == "linguas_originais":
        updated["original_language_notes"] = mapped.get("original_language_notes") or []
    elif block == "tradicoes":
        old_points = {
            _clean(item.get("tradition_or_claim")).casefold()
            for item in _as_list(updated.get("traditions_and_evidence"))
            if isinstance(item, dict)
        }
        updated["traditions_and_evidence"] = mapped.get("traditions_and_evidence") or []
        exegetical = _as_dict(updated.get("exegetical_analysis"))
        kept_readings = [
            item for item in _as_list(exegetical.get("alternative_readings"))
            if isinstance(item, dict)
            and _clean(item.get("reading")).casefold() not in old_points
        ]
        known = {_clean(item.get("reading")).casefold() for item in kept_readings}
        for item in mapped.get("alternative_from_traditions") or []:
            if _clean(item.get("reading")).casefold() not in known:
                kept_readings.append(item)
        exegetical["alternative_readings"] = kept_readings
        updated["exegetical_analysis"] = exegetical
    elif block == "aplicacao":
        updated["pastoral_reflections"] = mapped.get("pastoral_reflections") or []

    # Limitações geradas pelo pipeline para este bloco são substituídas;
    # limitações editoriais/manais permanecem.
    stale_prefixes = (f"Limite de {label}:", f"Ponto de leitura em aberto ({label}):")
    kept_limitations = [
        item for item in _as_list(updated.get("limitations"))
        if not _clean(item).startswith(stale_prefixes)
    ]
    for item in limitations or []:
        if item not in kept_limitations:
            kept_limitations.append(item)
    updated["limitations"] = kept_limitations

    kept_sources = list(_as_list(updated.get("sources_to_verify")))
    for item in sources or []:
        if item not in kept_sources:
            kept_sources.append(item)
    updated["sources_to_verify"] = kept_sources
    return updated


def merge_block_metadata(revision_metadata, content, block, block_result,
                         anchors, anchors_source, model_label, version_number,
                         estado_registrado=None):
    """Merge da proveniência do bloco nos metadados (sem apagar o resto).

    Devolve ``(revision_metadata, content)`` atualizados (cópias). Grava em
    ``maintenance.blocks[block]`` e, quando já existia a estrutura legada,
    sincroniza ``generation.blocks[block]``/``content.generation_metadata``.
    """
    metadata = deepcopy(_as_dict(revision_metadata))
    updated_content = deepcopy(_as_dict(content))
    now = datetime.now(timezone.utc).isoformat()
    estado = estado_registrado or block_result.get("estado")
    entry = {
        "estado": estado,
        "modelo": model_label or block_result.get("model"),
        "gerado_em": now,
        "duracao_s": block_result.get("duration_s"),
        "itens_gerados": block_result.get("itens_gerados"),
        "itens_mantidos": block_result.get("itens_mantidos"),
        "itens_removidos": (
            int(block_result.get("itens_removidos") or 0)
            + int(block_result.get("itens_removidos_validador") or 0)
        ),
        "itens_qualificados": int(block_result.get("itens_qualificados") or 0),
        "discordancias": block_result.get("discordancias") or [],
        "erro": block_result.get("erro"),
        "anchors_source": anchors_source,
        "anchors_hash": anchors_hash(anchors),
        "version_number": version_number,
    }
    maintenance = _as_dict(metadata.get("maintenance"))
    maintenance_blocks = _as_dict(maintenance.get("blocks"))
    maintenance_blocks[block] = entry
    maintenance["blocks"] = maintenance_blocks
    maintenance.setdefault("politica", {})
    if anchors and not _as_dict(maintenance.get("anchors")):
        maintenance["anchors"] = anchors
    metadata["maintenance"] = maintenance
    metadata["last_editorial_stage"] = f"block:{block}"
    metadata["last_editorial_fields"] = list(BLOCK_CONTENT_FIELDS[block])

    legacy_entry = {
        "estado": estado,
        "itens_gerados": entry["itens_gerados"],
        "itens_mantidos": entry["itens_mantidos"],
        "itens_removidos_verificacao": int(block_result.get("itens_removidos") or 0),
        "itens_qualificados": entry["itens_qualificados"],
        "itens_removidos_validador": int(
            block_result.get("itens_removidos_validador") or 0
        ),
        "discordancias_das_ancoras": entry["discordancias"],
        "erro": entry["erro"],
        "gerado_em": now,
        "duracao_s": entry["duracao_s"],
        "anchors_hash": entry["anchors_hash"],
        "version_number": version_number,
    }
    generation = _as_dict(metadata.get("generation"))
    if generation:
        generation_blocks = _as_dict(generation.get("blocks"))
        generation_blocks[block] = legacy_entry
        generation["blocks"] = generation_blocks
        if anchors and not _as_dict(generation.get("anchors")):
            generation["anchors"] = anchors
        metadata["generation"] = generation

    content_meta = _as_dict(updated_content.get("generation_metadata"))
    if content_meta or anchors:
        content_blocks = _as_dict(content_meta.get("blocks"))
        content_blocks[block] = legacy_entry
        content_meta["blocks"] = content_blocks
        if anchors and not _as_dict(content_meta.get("anchors")):
            content_meta["anchors"] = anchors
        updated_content["generation_metadata"] = content_meta
    return metadata, updated_content
