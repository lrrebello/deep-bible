"""Prompt padrão para gerar estudo do Bereia em IA externa.

Texto canônico em ``external_study_prompt.txt``: devocional primeiro,
teologia/história como aprofundamento, locator obrigatório, fronteira
da passagem nas cenas, cena central declarada, cenas pelos movimentos
reais, adaptação real por faixa e arte por público. Este módulo só
preenche passagem/público/tradução e acrescenta a orientação da faixa;
um prompt por faixa, nunca três num JSON só.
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
        "Estudo completo para adultos: texto e edificação no centro; "
        "aprofundamento depois, em camada completa — exegese, contexto, "
        "tradições, línguas, observações e divergências reais. Autores "
        "pertinentes até 4, sem mínimo nem cota: só contribuição distinta "
        "e verificável, com obra e locator obrigatórios (sem locator não "
        "entra; repetir a tese como selo não basta). Ligações temáticas "
        "marcadas como leitura temática e, em evangelho, paralelos "
        "sinóticos. Adulto não é o estudo jovem com palavras difíceis: "
        "reescrita própria, em profundidade, sem cara de tese e sem volume: "
        "completo não é encher campo. Arte: "
        "realista cinematográfico/fotográfico contemporâneo, textura "
        "de pele/tecido, luz natural dramática, cores atuais, rostos "
        "maduros; nada de pintura/aquarela/ilustração/gravura antiga/"
        "sépia, infantil, cartoon, chibi, livro infantil ou 3D/CGI. Nenhum texto, letra ou número dentro da imagem.\n"
    ),
    "youth": (
        "### Público deste estudo: jovens\n\n"
        "Adaptação real para jovens — reescrita própria, ainda mais enxuta "
        "que o adulto e não o estudo adulto resumido — "
        "em linguagem contemporânea e direta, ligada à vida real deles sem "
        "perder rigor. Aprofundamento em linguagem simples: contexto, "
        "autores só por contribuição distinta e verificável (sem cota nem "
        "selo de escola/identidade), menos itens e aprofundamento curto, "
        "sem debate de formação/autoria, ligações temáticas marcadas como "
        "leitura temática e, em "
        "evangelho, paralelos sinóticos úteis. "
        "Arte jovem: **anime japonês shounen épico** contemporâneo, "
        "cinematográfico, personagens expressivos, cores vivas, reverência "
        "pelo texto; sem violência gráfica, sexualização ou visual retrô. "
        "Nenhum texto, letra ou número dentro da imagem.\n"
    ),
    "child": (
        "### Público deste estudo: crianças — INFANTIL ENXUTO\n\n"
        "Adaptação real, nunca adulto resumido: "
        "história curta e fiel, não estudo em miniatura: infográfico só "
        "(onde estamos, personagens, etapas, verdade prática), desfecho, "
        "p/ jogos, sem violência gráfica nem moralismo. "
        "Temas tensos sem omissão: fato central sensível não se apaga nem vira eufemismo que muda o sentido; nomeie com palavra simples e verdadeira, sem detalhe gráfico, terror ou espetáculo, arco completo até o desfecho do texto e centro no que Deus faz. Aplicação nunca manda imitar ato perigoso, guardar segredo de adulto ou obedecer ordem de machucar alguém. Imagem: verdade sem cena gráfica, pânico ou violência como espetáculo. Se não der para nomear com verdade e segurança para a faixa, não force adaptação nem versão sanitizada; registre editorialmente que a faixa fica sem estudo daquela passagem.\n\n"
        "Sem autores, debates, línguas originais ou tradições: `historical_interpretations`, `traditions_and_evidence`, "
        "`original_language_notes`, `theological_topics`, `text_observations`, `cross_references`: `[]`. "
        "Exegese: pergunta/tese simples; contexto: "
        "livro/lugar/sentido/aplicação; `historical_context` até 2; "
        "`near_context`: só `preceding_events`. Capriche em `summary`, `structure`, cenas "
        "p/ criança, personagens, reflexões, mapa simples. "
        "Arte: livro infantil de alta qualidade contemporâneo. Nenhum texto, letra ou número dentro da imagem.\n"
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
