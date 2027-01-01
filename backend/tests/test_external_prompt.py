"""Prompt em cascata: um por faixa, já preenchido, sem placeholders."""

import pytest

from app.services.studies.external_prompt import (
    build_external_study_prompt,
    build_external_study_prompts,
)


def test_one_prompt_per_audience_in_canonical_order():
    prompts = build_external_study_prompts(
        "Apocalipse 12", ["child", "adult", "youth"], "Almeida Revista e Atualizada (ARA)", "ARA"
    )
    assert [item["audience_age_group"] for item in prompts] == ["adult", "youth", "child"]
    assert [item["audience_label"] for item in prompts] == ["Adultos", "Jovens", "Crianças"]
    assert prompts[0]["file_name"] == "prompt-bereia-apocalipse-12-adult.txt"


@pytest.mark.parametrize(
    "audience,public,art",
    [
        ("adult", "adultos", "realista cinematográfico/fotográfico contemporâneo"),
        ("youth", "jovens", "anime japonês shounen épico"),
        ("child", "crianças", "livro infantil de alta qualidade"),
    ],
)
def test_prompt_filled_with_passage_audience_and_translation(audience, public, art):
    item = build_external_study_prompt(
        "João 21,15-17", audience, "Almeida Revista e Atualizada (ARA)", "ARA"
    )
    prompt = item["prompt"]
    assert "[PASSAGEM]" not in prompt
    assert "[PÚBLICO" not in prompt
    assert "[TRADUÇÃO" not in prompt
    assert "**João 21,15-17**" in prompt
    assert f"**{public}**" in prompt
    assert "Almeida Revista e Atualizada (ARA)" in prompt
    # Metadados nascem na faixa/tradução escolhidas para a importação.
    assert f'"audience_age_group": "{audience}"' in prompt
    assert '"version_name": "ARA"' in prompt
    assert '"passage_label": "João 21,15-17"' in prompt
    # Direção de arte da faixa e regra de nenhum texto na imagem.
    assert art in prompt
    assert "Nenhum texto, letra ou número dentro da imagem" in prompt
    # Pegada do prompt padrão preservada.
    assert "igreja evangélica brasileira contemporânea" in " ".join(prompt.split())
    assert "Citação literal" in prompt
    # Calibragem tradição/academia (decisão do Lucas, 2026-12-19).
    flat = " ".join(prompt.split())
    assert "Tradição primeiro, academia como aprofundamento" in flat
    assert "não abra o assunto com “autor desconhecido”" in flat
    assert "sem vendê-la como fato nem como consenso" in flat
    # Camadas reforçadas (decisão do Lucas, 2026-12-20): sem o freio de
    # tokens, voltam ligações temáticas, sinóticos e aprofundamento rico,
    # com o infográfico como conclusão devocional e freio de qualidade.
    assert "Ligações temáticas entre textos distantes" in flat
    assert "leitura temática que ilumina, nunca como prova" in flat
    assert "Paralelos sinóticos em estudo de evangelho" in flat
    assert "incluindo omissões relevantes" in flat
    assert "conclusão devocional simples" in flat
    assert "Quem só olhar o pôster deve sair edificado" not in flat
    # Pegada devocional do infográfico (pedido do Lucas no Gênesis 13,
    # 2026-12-28): pôster edifica sozinho, resumo fecha o arco dentro do
    # orçamento (o do Gênesis 13 estourou e quase cortou a promessa) e
    # nada de moralismo transacional.
    assert "Muita gente só vai ver o pôster" in flat
    assert "precisa edificar sozinho" in flat
    assert "o que a passagem mostra, (2) a verdade central e (3) a resposta" in flat
    assert "fechando o arco (começo, tensão e desfecho/promessa" in flat
    assert "resumo que só prepara e deixa a resolução de fora falhou" in flat
    assert "Edificar sem moralismo nem troca" in flat
    assert "não transforme a promessa em fórmula" in flat
    assert "o consolo nasce do que Deus faz e diz no texto" in flat
    assert "infográfico edificando sozinho" in flat
    # Pôster sem reticências (Gênesis 12 adulto, 2026-12-27): campo curto
    # e completo na origem, com orçamento por campo.
    assert "sem reticências de continuação" in flat
    assert "`summary` até ~340 caracteres" in flat
    assert "nunca corte frase no meio" in flat
    assert "Robustez não é volume" in flat
    # Sem repetição entre campos (auditoria Gênesis 1/4, 2026-12-22):
    # visual_purpose é bastidor e aplicação vive só nas reflexões.
    assert "campo interno de produção, nunca exibido ao leitor" in flat
    assert "Cada campo, uma função" in flat
    assert "Aplicação/perguntas vivem só em `pastoral_reflections`" in flat
    assert "sem repetir a mesma frase em vários campos" in flat
    # Legenda do leitor x briefing (print Gênesis 4 jovem, 2026-12-22).
    assert "`caption` é a legenda que o LEITOR vê" in flat
    assert "Proibida linguagem de composição de imagem" in flat
    assert "`image_brief` é bastidor de produção, nunca exibido ao leitor" in flat
    assert "primeira camada" in flat
    # Quantidade de imagens desamarrada (decisão do Lucas, 2026-12-23):
    # proporcional à passagem, teto de importação é limite, não meta.
    assert "Não existe número fixo de imagens por estudo" in flat
    assert "passagem curta pode ter 2 ou 3 cenas" in flat
    assert "teto de 6 imagens embutidas é limite técnico da importação, não meta" in flat
    assert "não é obrigatório ilustrar todas as cenas" in flat
    # Mapa não nasce morto (Lucas 2, 2026-12-24): geography narrativo exige
    # map_proposal com sequência; coordenada resolve no catálogo.
    assert "com geografia narrativa, nunca `null`" in flat
    assert "o sistema resolve a coordenada no catálogo editorial curado" in flat
    assert "checklist de mapa antes de entregar" in flat
    # Nome do lugar muda de chave entre as listas (Gênesis 10/11,
    # 2026-12-26): geography usa place_name, map_proposal.places usa name.
    assert "em `places` é `name`, nunca `place_name`" in flat
    assert "`place_name` é só em `geography`" in flat
    # Medidas modernas visualizáveis (decisão do Lucas, 2026-12-24):
    # côvado não é medida principal, só nota com conversão.
    assert "Medidas sempre em unidades modernas visualizáveis" in flat
    assert "nunca são a medida principal nem aparecem sozinhas" in flat
    # Reforços do teste Gênesis 8 (decisão do Lucas, 2026-12-25): locator
    # obrigatório, fronteira da passagem, cena central declarada, sem
    # molde de três cenas e adaptação real por faixa.
    assert "Locator obrigatório" in flat
    assert "autor só entra com `work` e `locator` preenchidos" in flat
    assert "nenhum `locator` vazio" in flat
    assert "`needs_verification` não foi usado como substituto do locator" in flat
    assert "Fronteira da passagem nas cenas" in flat
    assert "Não antecipe o capítulo seguinte" in flat
    # Regra geral curta, sem exemplo ancorado num caso só (Lucas, 2026-12-25).
    assert "arco-íris" not in flat
    assert "nem importe elemento de outro relato" in flat
    assert "Cena central: instante ou síntese declarada" in flat
    assert "legenda não pode afirmar que tudo aconteceu ao mesmo tempo" in flat
    assert "Três cenas mais infográfico não é molde" in flat
    assert "quatro ou cinco movimentos pede quatro ou cinco cenas" in flat
    assert "Adaptação real por faixa e profundidade do adulto" in flat
    assert "não o mesmo texto com vocabulário trocado" in flat
    assert prompt.rstrip().endswith("Devolva somente o JSON.")
    # Prompt enxuto: regra geral curta, sem redundância (Lucas, 2026-12-25).
    assert len(prompt.encode()) < 36000


def test_child_prompt_allows_empty_academic_layer():
    prompt = build_external_study_prompt("Apocalipse 12", "child", "ARA", "ARA")["prompt"]
    assert "Público deste estudo: crianças" in prompt
    assert "`historical_interpretations`" in prompt
    assert "INFANTIL ENXUTO" in prompt
    assert "história curta e fiel" in prompt
    assert "Sem autores, debates, línguas originais ou tradições" in prompt
    assert "sem violência gráfica" in prompt


def test_prompt_requires_passage_and_audience():
    with pytest.raises(ValueError, match="passagem"):
        build_external_study_prompt("  ", "adult", "ARA")
    with pytest.raises(ValueError, match="Faixa etária"):
        build_external_study_prompt("Mateus 3", "idosos", "ARA")
    with pytest.raises(ValueError, match="pelo menos uma faixa"):
        build_external_study_prompts("Mateus 3", [], "ARA")


def test_external_prompt_endpoint_returns_one_prompt_per_audience():
    pytest.importorskip("multipart")
    from app.api.v1.editorial import ExternalPromptPayload, external_study_prompt

    result = external_study_prompt(
        ExternalPromptPayload(
            passage_label="Apocalipse 12",
            audiences=["adult", "youth", "child"],
            version_code="ARA",
            version_name="Almeida Revista e Atualizada (ARA)",
        ),
        user={"id": 1, "roles": ["superadmin"]},
    )
    assert result["passage_label"] == "Apocalipse 12"
    assert [item["audience_age_group"] for item in result["prompts"]] == ["adult", "youth", "child"]


def test_adult_prompt_requires_depth_and_locator():
    prompt = build_external_study_prompt("Gênesis 8", "adult", "ARA", "ARA")["prompt"]
    flat = " ".join(prompt.split())
    # Profundidade sem cota de autores (Gênesis 16, 2026-12-31): autor só
    # por contribuição distinta, nunca selo/enchimento para bater número.
    assert "autores pertinentes até 4, sem mínimo nem cota" in flat
    assert "contribuição distinta e verificável" in flat
    assert "repetir a tese como selo não basta" in flat
    assert "3 a 4 autores" not in flat
    assert "2 a 4 itens" not in flat
    assert "sem locator não entra" in flat
    assert "Adulto não é o estudo jovem com palavras difíceis" in flat
    assert "Adulto enxuto demais" in flat


def test_youth_and_child_prompts_require_real_adaptation():
    youth = build_external_study_prompt("Gênesis 8", "youth", "ARA", "ARA")["prompt"]
    child = build_external_study_prompt("Gênesis 8", "child", "ARA", "ARA")["prompt"]
    assert "adaptação real" in " ".join(youth.split())
    assert "não o estudo adulto resumido" in " ".join(youth.split())
    assert "adaptação real" in " ".join(child.split())
    assert "nunca adulto resumido" in " ".join(child.split())
