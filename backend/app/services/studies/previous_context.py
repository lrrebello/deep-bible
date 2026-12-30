"""Contexto anterior do pôster ("Onde estamos na história?").

A fonte canônica já existe no estudo: ``near_context.preceding_events``
("O que veio antes", no estudo completo). A caixa do infográfico deriva
dela, sem duplicar um campo novo nem gerar texto novo. Só quando essa
fonte está ausente ou inadequada (trecho bruto de versículos da geração
interna antiga, por exemplo) a derivação procura frases de contexto
anterior já revisadas em ``book_context``/``literary_context`` ou o
histórico anterior de um personagem. Geografia nunca é reetiquetada
como contexto anterior: sem fonte adequada, o estado é "pendente" e a
caixa some do pôster (a geografia continua no mapa e no estudo
completo), com a pendência visível na manutenção editorial.
"""

from __future__ import annotations

import re
import unicodedata

# Alvo da caixa do pôster: frases inteiras, sem reticências.
POSTER_LIMIT = 320

_ABSENCE = re.compile(
    r"^(não informado|nao informado|não incluído|sem informação|"
    r"não identificado|desconhecido|não se aplica)",
    re.IGNORECASE,
)
# Trecho bruto da geração interna antiga: versículos numerados colados
# ("1. ... 2. ...") com a conexão genérica do pipeline. Não é resumo
# revisado do que aconteceu antes e não vai para o pôster.
_RAW_EXCERPT = re.compile(r"^\d{1,3}\.\s")
_VERSE_MARKERS = re.compile(r"(?:^|\s)\d{1,3}\.\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]")
_GENERIC_CONNECTIONS = {
    "contexto imediato da passagem estudada",
    "contexto imediato da passagem estudada.",
}

# Frases de book_context/literary_context que realmente situam o leitor
# no que veio antes (ou no começo do livro). Sem marcador, o campo é
# relação com o livro inteiro e não vira "onde estamos" por decreto.
_PREVIOUS_MARKERS = re.compile(
    r"(depois d|após |antes d|até aqui|já tinha|já havia|já tinha sido|"
    r"vem depois|fica entre|logo antes|capítulo anterior|"
    r"capítulos anteriores|história iniciada|continua a história|"
    r"retoma |abertura d|abre a bíblia|começo d|primeiro livro|"
    r"porta de entrada|antes das histórias|antes de famílias|"
    r"no começo|epílogo depois|depois dos|depois das|depois do|"
    r"depois da|antes que|precede|anteriormente)",
    re.IGNORECASE,
)
# "Logo depois" descreve o que vem depois da passagem, não antes dela.
_FUTURE_MARKERS = re.compile(
    r"(logo depois|capítulo seguinte|depois, em|em seguida, o capítulo|"
    r"vai contar|contará|prepara o capítulo seguinte)",
    re.IGNORECASE,
)


def _clean(value) -> str:
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip()
    if isinstance(value, (int, float)):
        return str(value)
    return ""


def _known(value) -> str:
    text = _clean(value)
    return "" if not text or _ABSENCE.match(text) else text


def _sentences(text: str) -> list[str]:
    parts = re.findall(r"[^.!?…]+[.!?…]+[\"”)]?|[^.!?…]+$", text)
    return [part.strip() for part in parts if part.strip()]


def _fit_sentences(sentences: list[str], limit: int = POSTER_LIMIT) -> str:
    chosen: list[str] = []
    total = 0
    for sentence in sentences:
        extra = len(sentence) + (1 if chosen else 0)
        if chosen and total + extra > limit:
            break
        chosen.append(sentence)
        total += extra
        if total >= limit:
            break
    return " ".join(chosen).strip()


def _is_raw_excerpt(event: str, connection: str) -> bool:
    if connection.casefold() in _GENERIC_CONNECTIONS:
        return True
    return bool(_RAW_EXCERPT.match(event) and len(_VERSE_MARKERS.findall(event)) >= 2)


def _preceding_events(content: dict) -> list[dict]:
    near = content.get("near_context")
    if not isinstance(near, dict):
        return []
    events = []
    seen: set[str] = set()
    for item in near.get("preceding_events") or []:
        if not isinstance(item, dict):
            continue
        event = _known(item.get("event"))
        connection = _known(item.get("connection"))
        if len(event) < 20 or len(event) > 420:
            continue
        if _is_raw_excerpt(event, connection):
            continue
        key = unicodedata.normalize("NFKD", event.casefold())
        if key in seen:
            continue
        seen.add(key)
        events.append({
            "reference": _clean(item.get("reference")),
            "event": event,
            "connection": connection,
        })
    return events


def _from_preceding_events(content: dict) -> str:
    events = _preceding_events(content)
    if not events:
        return ""
    # O acontecimento imediato anterior e a conexão dele (a tensão que a
    # passagem encontra) têm prioridade no orçamento da caixa; os
    # anteriores entram antes deles só se couberem inteiros. Sem isso, a
    # caixa cortava justamente o "ainda sem filho" de Gênesis 15.
    last = events[-1]
    last_sentences = _sentences(last["event"])
    connection = last["connection"]
    if connection and connection.casefold() not in _GENERIC_CONNECTIONS:
        for sentence in _sentences(connection):
            if sentence not in last_sentences:
                last_sentences.append(sentence)
    text = _fit_sentences(last_sentences)
    if len(" ".join(last_sentences)) <= POSTER_LIMIT:
        earlier: list[str] = []
        for item in reversed(events[:-1]):
            candidate = _sentences(item["event"]) + earlier + last_sentences
            if len(" ".join(candidate)) <= POSTER_LIMIT:
                earlier = _sentences(item["event"]) + earlier
        text = " ".join(earlier + last_sentences).strip()
    return text

def _marked_sentences(value) -> list[str]:
    text = _known(value)
    if not text:
        return []
    return [
        sentence for sentence in _sentences(text)
        if _PREVIOUS_MARKERS.search(sentence)
        and not _FUTURE_MARKERS.search(sentence)
    ]


def derive_previous_story_context(content: dict | None) -> dict:
    """Texto da caixa + fonte + estado, sem inventar contexto.

    ``status``: ``pronto`` (fonte direta revisada), ``derivado`` (frase
    de contexto anterior já revisada em outro campo) ou ``pendente``
    (sem fonte adequada; geografia não foi reetiquetada).
    """
    content = content if isinstance(content, dict) else {}

    illustrated = (
        (content.get("editorial_infographics") or {}).get("illustrated")
        if isinstance(content.get("editorial_infographics"), dict)
        else {}
    )
    if isinstance(illustrated, dict):
        story_so_far = _known(illustrated.get("story_so_far"))
        if len(story_so_far) >= 20:
            return {
                "text": _fit_sentences(_sentences(story_so_far)),
                "source": "editorial_infographics.illustrated.story_so_far",
                "status": "pronto",
                "detail": "Contexto anterior do infográfico editorial.",
            }

    text = _from_preceding_events(content)
    if text:
        return {
            "text": text,
            "source": "near_context.preceding_events",
            "status": "pronto",
            "detail": (
                "Derivado de “O que veio antes” "
                "(near_context.preceding_events), sem texto novo."
            ),
        }

    context = content.get("interpretive_context")
    context = context if isinstance(context, dict) else {}
    for field, label in (
        ("book_context", "contexto do livro"),
        ("literary_context", "contexto literário"),
    ):
        marked = _marked_sentences(context.get(field))
        if marked:
            return {
                "text": _fit_sentences(marked[:2]),
                "source": f"interpretive_context.{field}",
                "status": "derivado",
                "detail": (
                    f"Sem acontecimentos anteriores aproveitáveis; caixa "
                    f"derivada de frase de contexto anterior já revisada "
                    f"no {label}."
                ),
            }

    near = content.get("near_context")
    trajectories = (
        near.get("character_trajectories") if isinstance(near, dict) else []
    )
    for item in trajectories or []:
        if not isinstance(item, dict):
            continue
        prior = _known(item.get("prior_history"))
        if len(prior) >= 30 and not _is_raw_excerpt(prior, ""):
            return {
                "text": _fit_sentences(_sentences(prior)),
                "source": "near_context.character_trajectories.prior_history",
                "status": "derivado",
                "detail": (
                    "Sem acontecimentos anteriores aproveitáveis; caixa "
                    "derivada do histórico anterior já revisado de "
                    f"{_clean(item.get('character')) or 'personagem'}."
                ),
            }

    return {
        "text": "",
        "source": "pendente",
        "status": "pendente",
        "detail": (
            "Sem contexto anterior aproveitável: preencha “O que veio "
            "antes” (near_context.preceding_events) na edição estruturada. "
            "A geografia não foi reetiquetada como contexto anterior."
        ),
    }


def with_previous_story_context(content: dict | None) -> dict:
    """Cópia do conteúdo com a projeção da caixa para o leitor.

    A projeção não é gravada na revisão: é derivada na leitura, para o
    visitante da vitrine receber só o texto da caixa, sem o
    ``near_context`` inteiro do estudo completo.
    """
    result = dict(content or {})
    derived = derive_previous_story_context(result)
    result["previous_story_context"] = derived["text"]
    result["previous_story_context_source"] = derived["source"]
    result["previous_story_context_status"] = derived["status"]
    return result
