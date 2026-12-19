"""Passagem do estudo: parser do rótulo e planejamento do texto base.

Estudo gerado dentro do sistema grava a passagem estruturada em
``study_passages``; estudo importado por JSON (hoje o caminho principal)
só trazia o rótulo em texto ("João 18–21", "João 21,15-17") e a tradução
solta no conteúdo. Este módulo lê esse rótulo com segurança — o que não
parsear devolve ``None`` e o bloco "Ler a passagem" simplesmente não
aparece, melhor sem bloco do que com texto errado — e planeja quais
capítulos buscar, com trava para livro inteiro não virar parede de
texto: intervalo longo vira lista de capítulos para ler um por vez.
"""
from __future__ import annotations

import re
import unicodedata

# Acima disto o texto base não despeja tudo de uma vez: a tela mostra
# chips de capítulo e busca um capítulo por vez.
MAX_FULL_CHAPTERS = 6
# Passagem curta nasce aberta no estudo; capítulo inteiro, fechada.
SHORT_PASSAGE_MAX_VERSES = 10

# Apelidos comuns que não são o nome nem a abreviação cadastrados.
_BOOK_ALIASES = {
    "salmo": "Sl",
    "cantares": "Ct",
    "cantico dos canticos": "Ct",
    "cantico": "Ct",
    "apocalipse de joao": "Ap",
    "atos dos apostolos": "At",
    "lamentacoes de jeremias": "Lm",
}

_RANGE_RE = re.compile(
    r"^\s*(\d{1,3})"
    r"(?:\s*[,:]\s*(\d{1,3}))?"
    r"(?:\s*[-–—]\s*(?:(\d{1,3})\s*[,:]\s*)?(\d{1,3}))?"
    r"\s*$"
)


def normalize_text(value) -> str:
    text = unicodedata.normalize("NFD", str(value or ""))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(text.lower().replace(".", " ").split())


def _book_candidates(book: dict) -> list[str]:
    candidates = [normalize_text(book.get("name")),
                  normalize_text(book.get("abbreviation"))]
    abbreviation = str(book.get("abbreviation") or "")
    candidates += [alias for alias, abbr in _BOOK_ALIASES.items()
                   if abbr == abbreviation]
    return [c for c in candidates if c]


def _match_book(label: str, books: list[dict]) -> tuple[dict, str] | None:
    """Livro cujo nome/abreviação abre o rótulo; devolve (livro, resto)."""
    normalized = normalize_text(label)
    compact = normalized.replace(" ", "")
    best: tuple[int, dict, str] | None = None
    for book in books:
        for candidate in _book_candidates(book):
            rest = None
            if normalized == candidate:
                rest = ""
            elif normalized.startswith(candidate + " "):
                rest = normalized[len(candidate):]
            else:
                # "1João 3", "Jo21,15": sem espaço entre livro e capítulo.
                compact_candidate = candidate.replace(" ", "")
                if compact.startswith(compact_candidate):
                    tail = compact[len(compact_candidate):]
                    if tail[:1].isdigit():
                        rest = tail
            if rest is not None and (best is None or len(candidate) > best[0]):
                best = (len(candidate), book, rest)
    if best is None:
        return None
    return best[1], best[2]


def _valid_range(book: dict, chapter_start, verse_start,
                 chapter_end, verse_end) -> dict | None:
    chapter_count = book.get("chapter_count")
    if chapter_start < 1 or chapter_end < chapter_start:
        return None
    if chapter_count and chapter_end > int(chapter_count):
        return None
    if verse_start is not None and verse_start < 1:
        return None
    if verse_end is not None and verse_end < 1:
        return None
    if chapter_start == chapter_end and verse_start and verse_end \
            and verse_end < verse_start:
        return None
    return {
        "book_id": book.get("id"),
        "book_name": book.get("name"),
        "book_abbreviation": book.get("abbreviation"),
        "chapter_start": chapter_start,
        "verse_start": verse_start,
        "chapter_end": chapter_end,
        "verse_end": verse_end,
    }


def parse_passage_label(label, books: list[dict]) -> dict | None:
    """'João 21,15-17' / 'João 18–21' / 'Mateus 3' -> intervalo estruturado.

    Livro sem capítulo (livro inteiro ou estudo temático) devolve None:
    sem passagem única, sem bloco.
    """
    if not label or not books:
        return None
    matched = _match_book(str(label), books)
    if not matched:
        return None
    book, rest = matched
    match = _RANGE_RE.match(rest)
    if not match:
        return None
    first, verse_start, end_chapter, last = (
        int(g) if g else None for g in match.groups())
    if verse_start is None:
        # "Mateus 3" ou "João 18–21": capítulos inteiros.
        return _valid_range(book, first, None, last or first, None)
    if last is None:
        return _valid_range(book, first, verse_start, first, verse_start)
    if end_chapter is not None:
        return _valid_range(book, first, verse_start, end_chapter, last)
    return _valid_range(book, first, verse_start, first, last)


def structured_passage(content: dict, books: list[dict]) -> dict | None:
    """Passagem estruturada do JSON importado, quando a IA a preencheu.

    Formato pedido no prompt padrão, em ``generation_metadata.passage``:
    ``{"book": "João", "chapter_start": 21, "verse_start": 15,
    "chapter_end": 21, "verse_end": 17}``. Campo inválido devolve None
    e a importação cai para o parser do rótulo — nunca quebra a importação.
    """
    metadata = content.get("generation_metadata")
    raw = metadata.get("passage") if isinstance(metadata, dict) else None
    if not isinstance(raw, dict):
        return None
    book_name = raw.get("book") or raw.get("book_name") \
        or raw.get("book_abbreviation")
    if not book_name:
        return None
    matched = _match_book(str(book_name), books)
    if not matched or matched[1].strip():
        return None
    book = matched[0]

    def _int(key):
        value = raw.get(key)
        return int(value) if isinstance(value, int) and value > 0 else None

    chapter_start = _int("chapter_start")
    if chapter_start is None:
        return None
    chapter_end = _int("chapter_end") or chapter_start
    return _valid_range(book, chapter_start, _int("verse_start"),
                        chapter_end, _int("verse_end"))


def match_version(versions: list[dict], candidates) -> dict | None:
    """Resolve a tradução do estudo contra bible_versions (código ou nome)."""
    for candidate in candidates:
        if not candidate:
            continue
        wanted = normalize_text(candidate)
        for version in versions:
            if wanted in (normalize_text(version.get("code")),
                          normalize_text(version.get("name"))):
                return version
    return None


def plan_chapters(passage: dict, requested_chapter: int | None = None) -> dict:
    """Quais capítulos buscar agora.

    Intervalo curto: todos, com filtro de versículos nas pontas.
    Intervalo longo (livro inteiro): nenhum de uma vez — devolve a lista
    de capítulos para a tela oferecer um por vez; com ``requested_chapter``
    dentro do intervalo, busca só ele.
    """
    start, end = passage["chapter_start"], passage["chapter_end"]
    chapters = list(range(start, end + 1))

    def _entry(chapter: int) -> dict:
        return {
            "chapter": chapter,
            "verse_start": passage.get("verse_start") if chapter == start else None,
            "verse_end": passage.get("verse_end") if chapter == end else None,
        }

    if requested_chapter is not None:
        if requested_chapter not in chapters:
            return {"mode": "invalid", "chapters": [], "available_chapters": chapters}
        return {"mode": "single", "chapters": [_entry(requested_chapter)],
                "available_chapters": chapters}
    if len(chapters) > MAX_FULL_CHAPTERS:
        return {"mode": "long", "chapters": [], "available_chapters": chapters}
    return {"mode": "full", "chapters": [_entry(c) for c in chapters],
            "available_chapters": chapters}


def is_short_passage(passage: dict) -> bool:
    """Poucos versículos no mesmo capítulo: o bloco nasce aberto."""
    if passage["chapter_start"] != passage["chapter_end"]:
        return False
    verse_start, verse_end = passage.get("verse_start"), passage.get("verse_end")
    if not verse_start or not verse_end:
        return False
    return verse_end - verse_start + 1 <= SHORT_PASSAGE_MAX_VERSES
