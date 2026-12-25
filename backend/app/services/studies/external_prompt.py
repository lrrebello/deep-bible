"""Prompt padrão para gerar estudo do Bereia em IA externa.

O texto canônico fica em ``external_study_prompt.txt``, ao lado deste módulo.
Ele é o mesmo prompt validado manualmente com Claude/ChatGPT: pegada
devocional primeiro, teologia e história como aprofundamento, centro na
igreja evangélica brasileira contemporânea, autores pertinentes à passagem
com citação só verificável e locator obrigatório (autor só entra com obra
e trecho localizável), ligações temáticas marcadas como leitura temática,
paralelos sinóticos em estudo de evangelho, infográfico como resumo, porta
de entrada e conclusão devocional simples, cenas dentro da fronteira da
passagem sem antecipar o capítulo seguinte, cena central como instante ou
síntese declarada, quantidade de cenas pelos movimentos reais do texto sem
molde de três, adaptação real por faixa com adulto em profundidade
completa, e direção de arte por público. Robustez não é volume: a primeira
camada continua no centro.

Este módulo só preenche passagem, público e tradução e acrescenta a
orientação específica da faixa etária. Um prompt é gerado por faixa: estudo
adulto, jovem e infantil nunca são pedidos num JSON só.
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

AUDIENCES = ("adult", "youth", "child")

AUDIENCE_LABELS = {
    "adult": "Adultos",
    "youth": "Jovens",
    "child": "Crianças",
}

_AUDIENCE_PUBLIC = {
    "adult": "adultos",
    "youth": "jovens",
    "child": "crianças",
}

# Orientação que desce o prompt genérico para cada faixa. Ela entra logo
# depois do parágrafo de abertura, antes das regras gerais, para a IA
# externa não tratar criança como adulto resumido nem jovem como criança.
_AUDIENCE_GUIDANCE = {
    "adult": (
        "### Público deste estudo: adultos\n\n"
        "Escreva o estudo completo para adultos: texto e edificação no centro, "
        "com o aprofundamento histórico-teológico depois — camada completa, "
        "não versão enxuta: quando houver recepção pertinente, de 3 a 4 "
        "autores com obra e locator obrigatórios (trecho localizável; autor "
        "sem locator não entra), tradições e evidências, contexto histórico "
        "rico, línguas originais com calma, observações do texto, ligações "
        "temáticas com textos distantes marcadas como leitura temática e, em "
        "evangelho, paralelos sinóticos cruzados. Adulto não é o estudo jovem "
        "com palavras difíceis nem faixa quase gêmea de outra: é reescrita "
        "própria, em profundidade, sem cara de tese. O infográfico "
        "é resumo, porta de entrada e conclusão devocional simples do estudo. "
        "Nos briefings de imagem "
        "(`visual_scenes[].image_brief`) e em qualquer imagem embutida, siga a "
        "direção de arte adulta: aquarela rica e detalhada, tinta fina, luz "
        "dourada, atmosfera reverente, proporções adultas naturais e rostos "
        "maduros; nada de estilo infantil, cartoon, chibi, livro infantil, "
        "3D/CGI ou fotografia. Nenhum texto, letra ou número dentro da imagem.\n"
    ),
    "youth": (
        "### Público deste estudo: jovens\n\n"
        "Escreva para adolescentes e jovens como adaptação real — reescrita "
        "própria, não o estudo adulto resumido nem texto quase gêmeo com "
        "vocabulário trocado — em linguagem contemporânea e direta, "
        "ligando a passagem à vida real deles (escola, trabalho, amizades, redes, "
        "culpa, medo e esperança) sem perder rigor nem virar sermão genérico. O "
        "aprofundamento histórico-teológico continua presente e explicado em "
        "linguagem simples, sem virar tese: autores pertinentes, contexto, "
        "ligações temáticas com outros textos marcadas como leitura temática "
        "e, em evangelho, paralelos sinóticos quando ajudarem. O infográfico "
        "guarda a verdade central e a resposta que a passagem pede, em "
        "linguagem que o jovem leva consigo. Nos briefings de imagem "
        "(`visual_scenes[].image_brief`) e em qualquer imagem embutida, siga a "
        "direção de arte jovem: **anime japonês shounen épico** contemporâneo, "
        "composição cinematográfica panorâmica, iluminação dramática, personagens "
        "expressivos com emoção no rosto, cena de ação quando o texto pede, "
        "cenário detalhado e cores vivas, com reverência pelo texto bíblico; sem "
        "violência gráfica, sem sexualização e sem visual retrô de desenho "
        "antigo. Nenhum texto, letra ou número dentro da imagem.\n"
    ),
    "child": (
        "### Público deste estudo: crianças\n\n"
        "Escreva para crianças como adaptação real — reescrita própria, nunca "
        "adulto resumido — em linguagem simples, acolhedora e concreta, com "
        "frases curtas e perguntas que uma criança entende. Conte a história sem "
        "violência gráfica e sem esconder o essencial da passagem; quando houver "
        "divergência entre cristãos, diga com simplicidade que os cristãos "
        "conversam sobre isso, sem transformar a divergência no centro. "
        "Ligação com outra história da Bíblia só entra de forma simples e "
        "concreta, como quem lembra uma história conhecida, sem forçar. O "
        "infográfico guarda uma verdade central simples e a resposta do "
        "coração, para a criança sair edificada só de olhar o pôster. A camada "
        "acadêmica pode ficar vazia quando não ajudar a criança: "
        "`historical_interpretations`, `traditions_and_evidence` e "
        "`original_language_notes` podem ser `[]`, mas todas as chaves do modelo "
        "continuam presentes. Nos briefings de imagem "
        "(`visual_scenes[].image_brief`) e em qualquer imagem embutida, siga a "
        "direção de arte infantil: ilustração contemporânea de livro infantil de "
        "alta qualidade, formas limpas e arredondadas, cores vivas e harmoniosas, "
        "personagens expressivos em proporções atuais, cenário bíblico reverente, "
        "sem violência gráfica e sem visual retrô de desenho dos anos 1970/80. "
        "Nenhum texto, letra ou número dentro da imagem.\n"
    ),
}


@lru_cache(maxsize=1)
def _template() -> str:
    path = Path(__file__).with_name("external_study_prompt.txt")
    return path.read_text(encoding="utf-8")


def _slug(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return slug[:80] or "estudo"


def build_external_study_prompt(
    passage_label: str,
    audience: str,
    version_name: str,
    version_code: str | None = None,
) -> dict:
    """Monta o prompt pronto para colar numa IA externa, para uma faixa."""
    passage = " ".join(str(passage_label or "").split())
    version = " ".join(str(version_name or "").split()) or "ARA"
    metadata_version = " ".join(str(version_code or "").split()) or version
    if not passage:
        raise ValueError("Escolha a passagem antes de exportar o prompt.")
    if audience not in AUDIENCES:
        raise ValueError("Faixa etária inválida. Escolha adulto, jovem ou criança.")

    prompt = _template()
    prompt = prompt.replace("[PÚBLICO: adultos]", _AUDIENCE_PUBLIC[audience])
    prompt = prompt.replace("[TRADUÇÃO DE\nREFERÊNCIA: ARA]", version)
    prompt = prompt.replace("[TRADUÇÃO DE REFERÊNCIA: ARA]", version)
    prompt = prompt.replace("[PASSAGEM]", passage)

    # Metadados do modelo de saída precisam nascer já na faixa e na tradução
    # escolhidas: é daí que a importação preenche público e tradução.
    prompt = prompt.replace(
        '"version_name": "ARA"',
        f'"version_name": "{metadata_version}"',
    )
    prompt = prompt.replace(
        '"version_code": "ARA"',
        f'"version_code": "{metadata_version}"',
    )
    prompt = prompt.replace(
        '"audience_age_group": "adult"',
        f'"audience_age_group": "{audience}"',
    )

    # Orientação da faixa logo depois do parágrafo de abertura (que termina
    # em "referência principal de leitura.").
    marker = "referência principal de leitura.\n"
    guidance = "\n" + _AUDIENCE_GUIDANCE[audience]
    if marker in prompt:
        prompt = prompt.replace(marker, marker + guidance, 1)
    else:  # pragma: no cover - o template é versionado junto
        prompt = guidance + "\n" + prompt

    return {
        "audience_age_group": audience,
        "audience_label": AUDIENCE_LABELS[audience],
        "passage_label": passage,
        "version_name": version,
        "file_name": f"prompt-bereia-{_slug(passage)}-{audience}.txt",
        "prompt": prompt,
    }


def build_external_study_prompts(
    passage_label: str,
    audiences: list[str],
    version_name: str,
    version_code: str | None = None,
) -> list[dict]:
    """Um prompt separado por faixa marcada, na ordem adulto/jovem/criança."""
    chosen = [audience for audience in AUDIENCES if audience in (audiences or [])]
    if not chosen:
        raise ValueError("Marque pelo menos uma faixa etária: adulto, jovem ou criança.")
    return [
        build_external_study_prompt(passage_label, audience, version_name, version_code)
        for audience in chosen
    ]
