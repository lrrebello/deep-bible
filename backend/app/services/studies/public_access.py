"""Vitrine pública do estudo publicado.

Visitante sem conta vê o infográfico e as quatro abas (infográfico, mapa,
linha do tempo e teologia) no jovem/adulto. No infantil enxuto, visitante
e logado recebem só infográfico, história curta, personagens, etapas,
verdade prática e mapa simples quando houver: línguas, tradições, debates
e autores de estudos antigos continuam guardados para editorial/exportação,
mas não atravessam para o leitor criança. O estudo completo abaixo das
abas, o texto da passagem e os downloads são de quem está logado. A regra mora no servidor:
a resposta pública é montada por allowlist, então campo novo do conteúdo
não vaza para visitante só porque o frontend não o desenha.

Conta recém-criada, ainda aguardando aprovação, já lê o estudo completo:
aprovação continua valendo para gerar e para a área interna, não para
ler. Cadastro recusado volta a ser visitante.
"""

from __future__ import annotations

import copy

from app.services.studies.previous_context import derive_previous_story_context


def is_child_content(content: dict | None) -> bool:
    content = content or {}
    metadata = content.get("generation_metadata")
    raw = content.get("audience_age_group") or (
        metadata.get("audience_age_group") if isinstance(metadata, dict) else None)
    return str(raw or "").strip().casefold() in {
        "child", "crianca", "criança", "criancas", "crianças", "infantil"}


def can_read_full_study(user: dict | None) -> bool:
    """Logado (pendente ou aprovado) lê tudo; recusado, não."""
    return bool(user) and user.get("approval_status") != "rejected"


# Campos que o infográfico e as abas desenham. O que só aparece no estudo
# completo (exegese, antes/depois, línguas, observações, limitações) e o
# bastidor (briefings, propostas, metadados de geração) ficam fora.
_PUBLIC_SCALARS = (
    "title", "subtitle", "summary", "passage_label", "translation",
    "audience_age_group", "audience_label", "author", "author_name",
    "period", "historical_period",
    "key_verse", "key_verses", "key_verse_reference", "key_verse_text",
    "verse_key_text",
)

# Do contexto interpretativo, o pôster usa trechos curtos e a aba do mapa
# usa o contexto geográfico. As demais leituras são estudo completo.
_PUBLIC_CONTEXT = (
    "author", "speaker_and_audience", "historical_cultural_context",
    "geographical_context", "book_context", "literary_context",
    "original_meaning", "contemporary_application",
)


def _pick(item, keys):
    if not isinstance(item, dict):
        return copy.deepcopy(item)
    return {key: copy.deepcopy(item[key]) for key in keys if key in item}


def _pick_list(value, keys):
    if not isinstance(value, list):
        return []
    return [_pick(item, keys) for item in value if isinstance(item, dict)]


def public_study_content(content: dict | None) -> dict:
    """Cópia do conteúdo só com a vitrine: infográfico + abas."""
    content = content or {}
    public = {
        key: copy.deepcopy(content[key])
        for key in _PUBLIC_SCALARS if key in content
    }

    # Caixa "Onde estamos na história?": só o texto derivado da fonte
    # revisada atravessa; o near_context inteiro é estudo completo.
    derived = derive_previous_story_context(content)
    public["previous_story_context"] = derived["text"]
    public["previous_story_context_source"] = derived["source"]
    public["previous_story_context_status"] = derived["status"]

    infographics = content.get("editorial_infographics")
    if isinstance(infographics, dict) and isinstance(
            infographics.get("illustrated"), dict):
        public["editorial_infographics"] = {
            "illustrated": copy.deepcopy(infographics["illustrated"])}

    # Etapas do pôster e cenas (sem o briefing de produção da imagem).
    if isinstance(content.get("structure"), list):
        public["structure"] = copy.deepcopy(content["structure"])
    public["visual_scenes"] = [
        {key: copy.deepcopy(value) for key, value in scene.items()
         if key not in {"image_brief", "visual_purpose"}}
        for scene in content.get("visual_scenes") or []
        if isinstance(scene, dict)
    ]

    child = is_child_content(content)
    context = content.get("interpretive_context")
    if isinstance(context, dict):
        public["interpretive_context"] = _pick(
            context,
            ("book_context", "geographical_context", "original_meaning",
             "contemporary_application") if child else _PUBLIC_CONTEXT)

    # Personagens do pôster: nome e papel, sem as notas longas.
    public["characters"] = _pick_list(
        content.get("characters"), ("name", "role"))
    # Período do pôster sai do contexto histórico, sem o texto completo.
    # No infantil, um costume/lugar simples pode ajudar a história; o
    # título e a explicação curta atravessam, sem virar aula de história.
    public["historical_context"] = _pick_list(
        content.get("historical_context"),
        ("period", "date_label", "title", "content") if child
        else ("period", "date_label"))
    # Versículos-chave do pôster, sem a relação explicada no estudo completo.
    public["cross_references"] = _pick_list(
        content.get("cross_references"),
        ("reference", "text", "excerpt", "content"))
    # Só a primeira reflexão: é a conclusão devocional do infográfico.
    reflections = content.get("pastoral_reflections")
    public["pastoral_reflections"] = (
        copy.deepcopy(reflections[:1]) if isinstance(reflections, list)
        else [])

    # Aba Teologia inteira (jovem/adulto), menos a nota editorial. No
    # infantil enxuto não há aba de teologia/autores/tradições para o
    # leitor; o dado antigo segue guardado fora desta projeção.
    if child:
        public["theological_topics"] = []
        public["historical_interpretations"] = []
        public["traditions_and_evidence"] = []
        public["original_language_notes"] = []
        public["audience_format"] = "child_slim"
        # História curta nasce das cenas já revisadas; reflexões são a
        # verdade prática da faixa, não estudo completo escondido.
        reflections = content.get("pastoral_reflections")
        public["pastoral_reflections"] = (
            copy.deepcopy(reflections) if isinstance(reflections, list) else [])
    elif isinstance(content.get("theological_topics"), list):
        public["theological_topics"] = copy.deepcopy(
            content["theological_topics"])
    if not child:
        public["historical_interpretations"] = [
            {key: copy.deepcopy(value) for key, value in item.items()
             if key != "research_note"}
            for item in content.get("historical_interpretations") or []
            if isinstance(item, dict)
        ]
        if isinstance(content.get("traditions_and_evidence"), list):
            public["traditions_and_evidence"] = copy.deepcopy(
                content["traditions_and_evidence"])

    # Aba do mapa: lugares do relato e a geografia derivada.
    if isinstance(content.get("geography"), list):
        public["geography"] = copy.deepcopy(content["geography"])
    visualizations = content.get("visualizations")
    if isinstance(visualizations, dict) and isinstance(
            visualizations.get("geography"), dict):
        public["visualizations"] = {
            "geography": copy.deepcopy(visualizations["geography"])}

    # Faixa etária pode morar só nos metadados de geração (estudo antigo);
    # o resto dos metadados é bastidor e não atravessa.
    metadata = content.get("generation_metadata")
    if isinstance(metadata, dict) and metadata.get("audience_age_group"):
        public["generation_metadata"] = {
            "audience_age_group": metadata["audience_age_group"]}
    return public


def child_reader_content(content: dict | None) -> dict:
    """Leitor infantil logado: mesma história enxuta, sem camada acadêmica.

    Logar libera passagem, PDF da história e downloads da faixa; não
    transforma o infantil em estudo completo. Editorial e exportação
    continuam lendo o conteúdo guardado por suas rotas próprias.
    """
    return public_study_content(content)
