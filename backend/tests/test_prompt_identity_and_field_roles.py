"""Identidade evangélica, função única dos campos e autor sem cota/selo.

Regressão do Gênesis 16 adulto (2026-12-31): estudo repetitivo, autor
repetindo a tese como selo e releitura canônica soando como problema.
Os prompts externo e internos precisam dizer a mesma coisa, curto.
"""

from pathlib import Path

from app.services.ai import block_pipeline, study_pipeline
from app.services.ai.study_prompt import AGE_GUIDANCE, SYSTEM_PROMPT
from app.services.studies.external_prompt import build_external_study_prompt

ROOT = Path(__file__).resolve().parents[2]


def _flat(text):
    return " ".join(str(text).split())


def _prompts():
    external = build_external_study_prompt("Gênesis 16", "adult", "ARA", "ARA")["prompt"]
    editorial = (ROOT / "backend/app/api/v1/editorial.py").read_text(encoding="utf-8")
    return {
        "externo": external,
        "study_prompt": SYSTEM_PROMPT,
        "block_pipeline": block_pipeline.BASE_SYSTEM,
        "study_pipeline_unit": study_pipeline.UNIT_SYSTEM,
        "study_pipeline_synthesis": study_pipeline.SYNTHESIS_SYSTEM,
        "editorial": editorial,
    }


def test_prompts_share_evangelical_identity_and_canonical_rereading_rule():
    for name, text in _prompts().items():
        flat = _flat(text)
        assert "Somos evangélicos" in flat, name
        assert "igreja evangélica brasileira contemporânea" in flat, name
        assert "Escritura como autoridade" in flat, name
        assert "Bíblia interpretando Bíblia" in flat, name
        assert "tradição primeiro" in flat.lower(), name
        assert "academia como aprofundamento" in flat.lower(), name
        assert "suspeita permanente" in flat, name
        assert "autores bíblicos em julgamento" in flat, name
        assert "Gálatas 4" in flat and "Gênesis 16" in flat, name
        assert "palavra bíblica" in flat, name
        for forbidden in ("problema", "desvio", "camada inferior", "erro", "apagamento"):
            assert forbidden in flat, (name, forbidden)
        # Precisão de Gálatas 4 (correção de Lucas): alegoria uma vez,
        # alvo na escravidão à lei — sem implicar desprezo pessoal por
        # Agar nem que Paulo precise ser corrigido.
        assert "faça-o uma vez, com precisão" in flat, name
        assert "Paulo narra o fato" in flat, name
        assert "Agar figura o monte Sinai, a Jerusalém presente e a escravidão sob a lei" in flat, name
        assert "filhos da serva são os que estão sob a lei" in flat, name
        assert "Sara figura a Jerusalém do alto e a liberdade" in flat, name
        assert "o alvo é a escravidão à lei dos gálatas/judaizantes" in flat, name
        assert "desprez" not in flat.lower(), name
        assert "Paulo precisa ser corrigido" not in flat, name
        assert "corrigir Paulo" not in flat, name


def test_author_only_by_distinct_verifiable_contribution_never_seal_or_quota():
    for name, text in _prompts().items():
        flat = _flat(text)
        assert "contribuição distinta e verificável" in flat, name
        assert "selo" in flat, name
        assert "cota" in flat, name
    adult = _flat(build_external_study_prompt("Gênesis 16", "adult", "ARA", "ARA")["prompt"])
    assert "autores pertinentes até 4, sem mínimo nem cota" in adult
    assert "3 a 4 autores" not in adult
    assert "2 a 4 itens" not in adult
    assert "sem mínimo nem cota" in _flat(AGE_GUIDANCE["adult"])
    assert "sem mínimo nem cota" in _flat(study_pipeline.AUDIENCE_GUIDANCE["adult"])


def test_each_field_has_one_role_and_neighbor_does_not_recycle_thesis():
    external = _flat(_prompts()["externo"])
    study = _flat(SYSTEM_PROMPT)
    for flat in (external, study):
        assert "Cada campo, uma função" in flat or "FUNÇÃO ÚNICA DE CADA CAMPO" in flat
        assert "não repete tese/ideia" in flat
        assert "structure" in flat and "development" in flat
        assert "characters" in flat and ("trajetórias" in flat or "character_trajectories" in flat)
        assert "línguas" in flat and "observações" in flat
        assert "geografia" in flat.lower()
        assert "limitations" in flat and "limite real" in flat
        assert "tradições" in flat and "recepção/divergência" in flat
        assert ("tópicos" in flat or "theological_topics" in flat) and "tema/posições" in flat
        assert "referências" in flat and "relação entre textos" in flat
        assert "recicla" in flat

    # Internos por bloco/unidade/síntese: mesma trava, na dimensão de cada um.
    assert "Só acrescente a dimensão deste bloco" in _flat(block_pipeline._BLOCK_COMMON)
    assert "Geografia só identifica lugar" in _flat(
        block_pipeline.BLOCK_SPECS["contexto_historico"]["instruction"]
    )
    assert "não repita development, teologia ou línguas" in _flat(
        block_pipeline.BLOCK_SPECS["analise_literaria"]["instruction"]
    )
    assert "não recicle tradições, referências ou aplicação" in _flat(
        block_pipeline.BLOCK_SPECS["teologia"]["instruction"]
    )
    assert "não repita observações textuais nem a tese" in _flat(
        block_pipeline.BLOCK_SPECS["linguas_originais"]["instruction"]
    )
    assert "releitura canônica não é divergência/problema" in _flat(
        block_pipeline.BLOCK_SPECS["tradicoes"]["instruction"]
    )
    assert "development raciocina sem virar structure nem aplicação" in _flat(
        block_pipeline.SYNTHESIS_INSTRUCTION
    )
    assert "characters é papel aqui, não trajetórias" in _flat(study_pipeline.UNIT_SYSTEM)
    assert "structure conta etapas sem repetir development" in _flat(
        study_pipeline.SYNTHESIS_SYSTEM
    )


def test_academia_is_not_tribunal_and_alternatives_are_not_agenda():
    """Lucas 2026-12-31: estudos ficando 'muito progressista'.

    Academia não julga Escritura/autor bíblico nem entra como lado igual;
    alternative_readings não é pauta de formação/autoria nem oposição
    autor bíblico x leituras recentes; observação social só do texto.
    """
    for name, text in _prompts().items():
        flat = _flat(text)
        assert "não questionamos tudo" in flat.lower() or "sem questionar tudo" in flat.lower(), name
        assert "academia não é tribunal" in flat, name
        assert "lado igual contra" in flat, name
        assert "debate real e pertinente" in flat, name
        assert "pauta de formação" in flat, name
        assert "autor bíblico" in flat and "leituras recentes" in flat, name
        assert "releitura canônica não é leitura alternativa" in flat or "releitura canônica não entra" in flat, name
        assert "selo de escola" in flat and "identidade" in flat, name
        assert "Observação social só" in flat, name
        assert "pauta contemporânea" in flat, name
        assert "tradição primeiro" in flat.lower(), name
        assert "sem caricatura" in flat.lower(), name


def test_youth_leaner_than_adult_and_adult_complete_without_volume():
    youth_external = _flat(build_external_study_prompt("Gênesis 16", "youth", "ARA", "ARA")["prompt"])
    adult_external = _flat(build_external_study_prompt("Gênesis 16", "adult", "ARA", "ARA")["prompt"])
    assert "ainda mais enxuta" in youth_external or "ainda mais enxuto" in youth_external
    assert "sem debate de formação/autoria" in youth_external
    assert "completo não é encher campo" in adult_external
    assert "ainda mais enxuto que o adulto" in _flat(AGE_GUIDANCE["youth"])
    assert "sem volume" in _flat(AGE_GUIDANCE["adult"])
    assert "ainda mais enxuto que o adulto" in _flat(study_pipeline.AUDIENCE_GUIDANCE["youth"])
    assert "sem volume" in _flat(study_pipeline.AUDIENCE_GUIDANCE["adult"])


def test_child_prompts_sensitive_central_fact_without_omission_or_examples():
    external = build_external_study_prompt("Passagem", "child", "ARA", "ARA")["prompt"]
    texts = {
        "externo": external,
        "study_prompt": AGE_GUIDANCE["child"],
        "study_pipeline": study_pipeline.AUDIENCE_GUIDANCE["child"],
        "verificador": block_pipeline.VERIFICATION_SYSTEM,
    }
    for name, text in texts.items():
        flat = _flat(text).lower()
        assert "temas tensos sem omissão" in flat or "fato central sensível" in flat, name
        assert "eufemismo" in flat, name
        assert "detalhe gráfico" in flat or "cena gráfica" in flat, name
        assert "guardar segredo de adulto" in flat, name
        assert "obedecer ordem de machucar alguém" in flat, name
    for name in ("externo", "study_prompt", "study_pipeline"):
        flat = _flat(texts[name]).lower()
        assert "versão sanitizada" in flat, name
        assert "faixa fica sem estudo" in flat, name
    # Regra geral, sem âncora em passagem de exemplo.
    for name, text in texts.items():
        assert "circuncisão" not in text.lower(), name
        assert "isaque" not in text.lower(), name
        assert "juízes" not in text.lower(), name
