"""Validadores em código puro para a nova geração de estudos.

Duas frentes, sem rede e sem banco:

1. Referências bíblicas — :func:`parse_references`,
   :func:`validate_reference` e :func:`validate_text_references`, apoiadas no
   catálogo de :mod:`app.services.ai.bible_catalog` (66 livros, capítulos e
   versículos por capítulo). É o que pega citações inventadas como
   "Sl 41,31" (o Salmo 41 tem 13 versículos).

2. Portão de completude do estudo — :func:`completeness_gate` (lista de
   problemas em pt-BR) e :func:`completeness_report` (separa reprovação dura
   de aviso). Reprovação dura = campo essencial vazio, tese igual ao resumo,
   pergunta central genérica/curta demais, síntese vazia ou estudo quase todo
   vazio. O restante é aviso.

Critério de versificação (referências)
---------------------------------------
Versículo dentro do teto do capítulo: ``"ok"``. Até
:data:`VERSE_TOLERANCE` (2) versículos acima do teto: ``"suspeita"``, porque
traduções/tradições dividem alguns trechos de forma diferente (títulos dos
Salmos, fronteiras em Joel/Malaquias etc. — ver o cabeçalho de
``bible_catalog``). Acima dessa margem, capítulo além do livro ou livro
desconhecido: ``"inexistente"``. Intervalo invertido (ex.: "Jo 19,30-28") é
``"suspeita"``: é erro de escrita, não prova de inexistência.

Formatos reconhecidos
---------------------
"Jo 19,30", "João 19:30", "Jo 19.30", "Sl 41,9", "Romanos 8:18-30",
"1 Co 13,4-7", "Jo 18–21" (intervalo de capítulos), "Jo 19" (capítulo),
"Sl. 41,9" (ponto após abreviatura) e intervalo entre capítulos
"Jo 19,30-20,5". Em livros de capítulo único (Obadias, Filemom, 2/3 João,
Judas), o número sozinho é lido como versículo: "Jd 5" = Judas 1,5.

Cuidados contra falso positivo: número solto sem livro nunca é referência;
abreviaturas que são palavras comuns em português ("Os", "Na", "Am", "At",
"Is", "Ex", "Sal") só casam com a inicial maiúscula, para "os 12 discípulos"
ou "na 3ª vez" não virarem citação; e capítulo sozinho seguido de unidade
("João 19 anos", "Os 12 discípulos") é descartado. Ainda assim, nome de
livro seguido de número é sempre lido como referência ("Lucas 15"): em texto
de estudo é a leitura esperada, e só referências suspeitas/inexistentes
viram problema em :func:`validate_text_references`.
"""

from dataclasses import dataclass, field
import re
import unicodedata

from app.services.ai.bible_catalog import BOOKS, BibleBook, find_book

__all__ = [
    "VERSE_TOLERANCE",
    "EMPTY_FIELDS_WARNING_RATIO",
    "EMPTY_FIELDS_HARD_RATIO",
    "GENERIC_CENTRAL_QUESTIONS",
    "Reference",
    "ValidationResult",
    "ReferenceProblem",
    "CompletenessReport",
    "parse_references",
    "parse_reference",
    "validate_reference",
    "validate_text_references",
    "completeness_gate",
    "completeness_report",
]

#: Margem de versificação: versículo até este tanto acima do teto do capítulo
#: é "suspeita", não "inexistente".
VERSE_TOLERANCE = 2

# ---------------------------------------------------------------------------
# Referências bíblicas
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Reference:
    """Uma referência bíblica encontrada em texto (ou montada à mão).

    ``chapter_end`` é o capítulo final de um intervalo de capítulos
    ("Jo 18–21": chapter=18, chapter_end=21, sem versículos) ou o capítulo do
    versículo final num intervalo entre capítulos ("Jo 19,30-20,5":
    chapter=19, verse_start=30, chapter_end=20, verse_end=5).
    ``raw`` é a referência exatamente como escrita; ``start``/``end`` são os
    deslocamentos no texto de origem (-1 quando montada à mão).
    """

    book: str  # nome canônico do livro (ex.: "João"); como escrito, se desconhecido
    chapter: int
    verse_start: int = None
    verse_end: int = None
    chapter_end: int = None
    raw: str = ""
    start: int = -1
    end: int = -1

    @property
    def book_obj(self):
        """O :class:`BibleBook` correspondente, ou ``None`` se desconhecido."""
        return find_book(self.book)

    @property
    def abbreviation(self):
        book = self.book_obj
        return book.abbreviation if book else None

    def __str__(self) -> str:
        if self.raw:
            return self.raw
        text = f"{self.book} {self.chapter}"
        if self.verse_start is not None:
            text += f",{self.verse_start}"
            if self.verse_end is not None:
                if self.chapter_end is not None and self.chapter_end != self.chapter:
                    text += f"-{self.chapter_end},{self.verse_end}"
                else:
                    text += f"-{self.verse_end}"
        elif self.chapter_end is not None:
            text += f"–{self.chapter_end}"
        return text


@dataclass(frozen=True)
class ValidationResult:
    """Resultado de :func:`validate_reference`.

    ``status`` é ``"ok"``, ``"suspeita"`` ou ``"inexistente"``; ``reason`` é o
    motivo em pt-BR (preenchido também quando está tudo certo). Permite
    desempacotar: ``status, motivo = validate_reference(ref)``.
    """

    status: str
    reason: str
    reference: Reference = None

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def __iter__(self):
        yield self.status
        yield self.reason


@dataclass(frozen=True)
class ReferenceProblem:
    """Problema encontrado por :func:`validate_text_references`."""

    raw: str  # referência como escrita no texto
    status: str  # "suspeita" ou "inexistente"
    reason: str  # motivo em pt-BR
    reference: Reference = None


# Abreviaturas cuja forma minúscula é palavra comum (português/inglês):
# só casam com inicial maiúscula, como numa citação de verdade.
_CASE_SENSITIVE_ALIASES = {"os", "na", "am", "at", "is", "ex", "sal"}

# Unidade logo após um capítulo sozinho indica que o número não é capítulo
# ("Os 12 discípulos", "João 19 anos", "Sal 41 gramas").
_UNIT_AFTER_CHAPTER = re.compile(
    r"\s*(?:anos|meses|dias|horas|minutos|segundos|pessoas|disc[íi]pulos|"
    r"ap[óo]stolos|moedas|reais|gramas|quilos|litros|metros|cap[íi]tulos|"
    r"vers[íi]culos|vezes|%)\b",
    re.IGNORECASE,
)


def _alias_pattern(alias: str, book: BibleBook) -> str:
    """Regex de um alias: espaço entre numeral e nome é opcional ("1Co"/"1 Co"),
    demais espaços aceitam qualquer espaçamento, e abreviatura curta aceita
    ponto final ("Sl. 41,9")."""
    if alias[:1].isdigit():
        pattern = re.escape(alias[0]) + r"\s*" + re.escape(alias[1:]).replace(r"\ ", r"\s+")
    else:
        pattern = re.escape(alias).replace(r"\ ", r"\s+")
    letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", alias)
    if alias == book.abbreviation or (alias != book.name and len(letters) <= 4):
        pattern += r"\.?"
    if alias.casefold() in _CASE_SENSITIVE_ALIASES:
        pattern = f"(?-i:{pattern})"
    return pattern


def _build_reference_regex() -> re.Pattern:
    alternatives = []
    for book in BOOKS:
        for alias in book.aliases:
            alternatives.append((len(alias), _alias_pattern(alias, book)))
    # Mais longos primeiro: "Cântico dos Cânticos" antes de "Cântico",
    # "Salmos" antes de "Salmo"/"Sal", "1 João" antes de "João".
    alternatives.sort(key=lambda item: -item[0])
    book_pattern = "|".join(pattern for _length, pattern in alternatives)
    return re.compile(
        r"(?<![\wÀ-ÿ])"
        r"(?P<book>" + book_pattern + r")"
        r"\s+(?P<chapter>\d{1,3})(?!\d)"
        r"(?:\s*[,.:]\s*(?P<verse>\d{1,3})(?!\d))?"
        r"(?:\s*[-–—]\s*"
        r"(?:(?P<range_chapter>\d{1,3})(?!\d)\s*[,.:]\s*)?"
        r"(?P<range_end>\d{1,3})(?!\d))?",
        re.IGNORECASE,
    )


_REFERENCE_RE = _build_reference_regex()


def parse_references(text) -> list:
    """Encontra as referências bíblicas de um texto, na ordem em que aparecem.

    Retorna lista de :class:`Reference`. Número sem livro não é referência, e
    os cuidados contra falso positivo estão descritos no cabeçalho do módulo.
    """
    if not text:
        return []
    text = str(text)
    references = []
    for match in _REFERENCE_RE.finditer(text):
        book = find_book(match.group("book"))
        if book is None:  # não deve acontecer: o regex só casa aliases do catálogo
            continue
        chapter = int(match.group("chapter"))
        verse = match.group("verse")
        verse_start = int(verse) if verse else None
        range_end = match.group("range_end")
        range_chapter = match.group("range_chapter")
        chapter_end = None
        verse_end = None
        if range_end is not None:
            if verse_start is not None:
                verse_end = int(range_end)
                if range_chapter is not None:
                    chapter_end = int(range_chapter)
            else:
                chapter_end = int(range_end)
        if verse_start is None and chapter_end is None:
            # Capítulo sozinho: descarta se o número é quantidade ("João 19 anos").
            if _UNIT_AFTER_CHAPTER.match(text, match.end()):
                continue
            if book.chapter_count == 1:
                # Livro de capítulo único: "Jd 5" é o versículo 5 do capítulo 1.
                verse_start = chapter
                chapter = 1
        references.append(
            Reference(
                book=book.name,
                chapter=chapter,
                verse_start=verse_start,
                verse_end=verse_end,
                chapter_end=chapter_end,
                raw=match.group(0),
                start=match.start(),
                end=match.end(),
            )
        )
    return references


def parse_reference(text):
    """Primeira referência de um texto, ou ``None`` se não houver nenhuma."""
    references = parse_references(text)
    return references[0] if references else None


def _coerce_reference(ref):
    """Aceita Reference, dict (chaves de Reference ou book/chapter/verse) ou
    texto com a referência escrita. Retorna Reference ou None."""
    if isinstance(ref, Reference):
        return ref
    if isinstance(ref, dict):
        book = ref.get("book") or ref.get("book_name") or ""
        chapter = ref.get("chapter")
        if chapter is None:
            return None
        return Reference(
            book=str(book),
            chapter=int(chapter),
            verse_start=ref.get("verse_start", ref.get("verse")),
            verse_end=ref.get("verse_end"),
            chapter_end=ref.get("chapter_end"),
            raw=str(ref.get("raw") or ""),
        )
    if isinstance(ref, str):
        parsed = parse_reference(ref)
        if parsed is not None:
            return parsed
        return Reference(book=ref.strip(), chapter=0, raw=ref.strip())
    return None


def _check_verse(book: BibleBook, chapter: int, verse: int, label: str):
    """(status, motivo) de um versículo, ou None se estiver dentro do teto."""
    total = book.verse_count(chapter)
    if verse < 1:
        return "inexistente", f"{label} inválido: não existe versículo {verse} em {book.name} {chapter}."
    if verse <= total:
        return None
    if verse <= total + VERSE_TOLERANCE:
        return (
            "suspeita",
            f"{label} {verse} está acima dos {total} versículos de {book.name} {chapter} "
            f"na versificação padrão, mas dentro da margem de {VERSE_TOLERANCE} de "
            "diferença entre traduções; confira a tradução citada.",
        )
    return (
        "inexistente",
        f"{label} {verse} não existe: {book.name} {chapter} tem {total} versículos.",
    )


def validate_reference(ref) -> ValidationResult:
    """Valida uma referência contra o catálogo.

    Aceita :class:`Reference`, dict ou texto ("Sl 41,31"). Retorna
    :class:`ValidationResult` com status "ok" | "suspeita" | "inexistente" e
    o motivo em pt-BR.
    """
    reference = _coerce_reference(ref)
    if reference is None:
        return ValidationResult("inexistente", "Referência ausente ou em formato não reconhecido.", None)

    book = find_book(reference.book)
    if book is None:
        shown = reference.raw or reference.book
        return ValidationResult(
            "inexistente",
            f"Livro desconhecido na referência \"{shown}\": não consta do cânon de 66 livros.",
            reference,
        )

    chapter = reference.chapter
    if chapter < 1 or chapter > book.chapter_count:
        return ValidationResult(
            "inexistente",
            f"Capítulo {chapter} não existe: {book.name} tem {book.chapter_count} "
            f"capítulo{'s' if book.chapter_count != 1 else ''}.",
            reference,
        )

    chapter_end = reference.chapter_end
    if chapter_end is not None:
        if chapter_end < chapter:
            return ValidationResult(
                "suspeita",
                f"Intervalo invertido em \"{reference}\": capítulo final {chapter_end} "
                f"antes do inicial {chapter}.",
                reference,
            )
        if chapter_end > book.chapter_count:
            return ValidationResult(
                "inexistente",
                f"Capítulo final {chapter_end} não existe: {book.name} tem "
                f"{book.chapter_count} capítulos.",
                reference,
            )

    if reference.verse_start is not None:
        problem = _check_verse(book, chapter, reference.verse_start, "Versículo")
        if problem:
            return ValidationResult(problem[0], problem[1], reference)

    if reference.verse_end is not None:
        end_chapter = chapter_end if chapter_end is not None else chapter
        if (
            reference.verse_start is not None
            and end_chapter == chapter
            and reference.verse_end < reference.verse_start
        ):
            return ValidationResult(
                "suspeita",
                f"Intervalo invertido em \"{reference}\": versículo final "
                f"{reference.verse_end} antes do inicial {reference.verse_start}.",
                reference,
            )
        problem = _check_verse(book, end_chapter, reference.verse_end, "Versículo final")
        if problem:
            return ValidationResult(problem[0], problem[1], reference)

    if reference.verse_start is not None:
        detail = f"{book.name} {chapter} tem {book.verse_count(chapter)} versículos"
    elif chapter_end is not None:
        detail = f"{book.name} tem {book.chapter_count} capítulos"
    else:
        detail = f"{book.name} {chapter} tem {book.verse_count(chapter)} versículos"
    return ValidationResult("ok", f"Referência válida: {reference} ({detail}).", reference)


def validate_text_references(text) -> list:
    """Problemas de referência de um texto: só as suspeitas e inexistentes,
    cada uma com a referência como escrita (:class:`ReferenceProblem`)."""
    problems = []
    for reference in parse_references(text):
        result = validate_reference(reference)
        if result.status != "ok":
            problems.append(
                ReferenceProblem(
                    raw=reference.raw,
                    status=result.status,
                    reason=result.reason,
                    reference=reference,
                )
            )
    return problems


# ---------------------------------------------------------------------------
# Portão de completude do estudo
# ---------------------------------------------------------------------------

#: Acima desta proporção de campos esperados vazios, o estudo gera aviso.
EMPTY_FIELDS_WARNING_RATIO = 0.5
#: Acima desta proporção, é reprovação dura (estudo é só um esqueleto).
EMPTY_FIELDS_HARD_RATIO = 0.75

#: Pergunta central curta demais (caracteres/palavras) conta como genérica.
MIN_CENTRAL_QUESTION_CHARS = 25
MIN_CENTRAL_QUESTION_WORDS = 5

#: Campos esperados do estudo final (schema de STUDY_RESPONSE_SCHEMA).
EXPECTED_STUDY_FIELDS = (
    "title", "subtitle", "summary", "visual_purpose", "historical_interpretations",
    "interpretive_context", "exegetical_analysis", "traditions_and_evidence",
    "visual_scenes", "original_language_notes", "text_observations",
    "historical_context", "structure", "characters", "theological_topics",
    "cross_references", "pastoral_reflections", "limitations",
    "sources_to_verify", "near_context", "geography",
)

#: Perguntas centrais genéricas conhecidas (comparadas normalizadas, sem
#: acento/pontuação/caixa). Inclui as que o pipeline já rejeita na síntese.
GENERIC_CENTRAL_QUESTIONS = (
    "Qual é a mensagem central do trecho em seu contexto?",
    "Qual é a mensagem central da passagem?",
    "Qual é a mensagem central do texto?",
    "Qual é a mensagem principal do trecho?",
    "Qual é o tema central da passagem?",
    "Qual é o tema principal do texto?",
    "O que o texto ensina?",
    "O que esta passagem ensina?",
    "O que podemos aprender com esta passagem?",
    "O que podemos aprender com esse texto?",
    "Qual é a lição principal do trecho?",
    "Qual é a lição dessa passagem?",
    "O que Deus quer nos ensinar com esta passagem?",
    "Qual é o significado do texto?",
)

_GENERIC_QUESTION_RE = re.compile(
    r"^qual e (a|o) (mensagem|licao|tema|ensino|significado) (central|principal) "
    r"(do|da|deste|desta|desse|dessa) (trecho|texto|passagem|capitulo|versiculo)$"
)


@dataclass
class CompletenessReport:
    """Resultado detalhado do portão de completude.

    ``hard_failures`` reprovam o estudo; ``warnings`` são avisos.
    ``is_hard_failure`` indica se há reprovação dura; ``passed``, se o estudo
    passa no portão (avisos não reprovam).
    """

    hard_failures: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def problems(self) -> list:
        return [*self.hard_failures, *self.warnings]

    @property
    def is_hard_failure(self) -> bool:
        return bool(self.hard_failures)

    @property
    def passed(self) -> bool:
        return not self.hard_failures


def _normalize_text(value) -> str:
    """Minúsculas, sem acentos nem pontuação, espaços colapsados."""
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^\w\s]", " ", text.casefold())
    return re.sub(r"\s+", " ", text).strip()


_GENERIC_NORMALIZED = {_normalize_text(question) for question in GENERIC_CENTRAL_QUESTIONS}


def _is_empty(value) -> bool:
    """Vazio de verdade: None, texto em branco, lista vazia ou só com itens
    vazios, dict ausente ou com todos os valores vazios."""
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple)):
        return all(_is_empty(item) for item in value)
    if isinstance(value, dict):
        return all(_is_empty(item) for item in value.values())
    return False


def _text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def completeness_report(study: dict) -> CompletenessReport:
    """Avalia a completude do estudo final (dict no formato do schema).

    Reprovação dura: estudo ausente/inválido; campo essencial vazio (title,
    summary, exegetical_analysis.central_question/main_thesis/development);
    síntese vazia (``synthesis`` quando presente, senão o
    ``interpretive_context`` todo vazio); tese igual ao resumo (comparação
    normalizada); pergunta central genérica ou curta demais; mais de
    :data:`EMPTY_FIELDS_HARD_RATIO` dos campos esperados vazios.

    Aviso: proporção de campos vazios acima de
    :data:`EMPTY_FIELDS_WARNING_RATIO`, resumo/tese muito curtos,
    desenvolvimento com uma etapa só, pergunta central sem "?".
    """
    report = CompletenessReport()
    if not isinstance(study, dict) or not study:
        report.hard_failures.append("Estudo ausente ou em formato inválido: nada para validar.")
        return report

    exegetical = study.get("exegetical_analysis")
    if not isinstance(exegetical, dict):
        exegetical = {}

    title = _text(study.get("title"))
    summary = _text(study.get("summary"))
    question = _text(exegetical.get("central_question"))
    thesis = _text(exegetical.get("main_thesis"))
    development = exegetical.get("development")

    # --- Campos essenciais -------------------------------------------------
    if not title:
        report.hard_failures.append("Campo essencial vazio: title (título do estudo).")
    if not summary:
        report.hard_failures.append("Campo essencial vazio: summary (resumo do estudo).")
    if not question:
        report.hard_failures.append(
            "Campo essencial vazio: exegetical_analysis.central_question (pergunta central)."
        )
    if not thesis:
        report.hard_failures.append(
            "Campo essencial vazio: exegetical_analysis.main_thesis (tese principal)."
        )
    development_items = development if isinstance(development, list) else []
    substantive = [
        item for item in development_items
        if (isinstance(item, dict) and (_text(item.get("observation")) or _text(item.get("interpretation"))))
        or (isinstance(item, str) and item.strip())
    ]
    if not substantive:
        report.hard_failures.append(
            "Campo essencial vazio: exegetical_analysis.development "
            "(desenvolvimento exegético sem nenhuma etapa com conteúdo)."
        )

    # --- Síntese ------------------------------------------------------------
    if "synthesis" in study:
        if _is_empty(study.get("synthesis")):
            report.hard_failures.append("Síntese vazia: o campo synthesis não tem conteúdo.")
    elif _is_empty(study.get("interpretive_context")):
        report.hard_failures.append(
            "Síntese vazia: interpretive_context ausente ou com todos os campos vazios."
        )

    # --- Tese x resumo -------------------------------------------------------
    if thesis and summary and _normalize_text(thesis) == _normalize_text(summary):
        report.hard_failures.append(
            "Tese principal idêntica ao resumo: a tese deve responder à pergunta "
            "central, não repetir o summary."
        )

    # --- Pergunta central genérica / curta -----------------------------------
    if question:
        normalized_question = _normalize_text(question)
        if normalized_question in _GENERIC_NORMALIZED or _GENERIC_QUESTION_RE.match(normalized_question):
            report.hard_failures.append(
                f"Pergunta central genérica: \"{question}\" não nasce de uma tensão "
                "identificável do texto."
            )
        elif len(question) < MIN_CENTRAL_QUESTION_CHARS or len(question.split()) < MIN_CENTRAL_QUESTION_WORDS:
            report.hard_failures.append(
                f"Pergunta central curta demais ({len(question)} caracteres): "
                f"\"{question}\" não formula uma questão interpretativa real."
            )
        if not question.rstrip().endswith("?"):
            report.warnings.append("Pergunta central não termina com \"?\": confira a formulação.")

    # --- Proporção de campos vazios -------------------------------------------
    empty_fields = [name for name in EXPECTED_STUDY_FIELDS if _is_empty(study.get(name))]
    ratio = len(empty_fields) / len(EXPECTED_STUDY_FIELDS)
    if ratio > EMPTY_FIELDS_WARNING_RATIO:
        message = (
            f"{len(empty_fields)} de {len(EXPECTED_STUDY_FIELDS)} campos esperados vazios "
            f"({ratio:.0%}): {', '.join(empty_fields)}."
        )
        if ratio > EMPTY_FIELDS_HARD_RATIO:
            report.hard_failures.append("Estudo quase todo vazio: " + message)
        else:
            report.warnings.append("Muitos campos vazios: " + message)

    # --- Avisos de substância ---------------------------------------------------
    if summary and len(summary) < 80:
        report.warnings.append(f"Resumo muito curto ({len(summary)} caracteres): pode não sintetizar o estudo.")
    if thesis and len(thesis) < 40:
        report.warnings.append(f"Tese principal muito curta ({len(thesis)} caracteres): pode não responder à pergunta central.")
    if len(substantive) == 1:
        report.warnings.append("Desenvolvimento exegético com uma etapa só: o argumento pode estar raso.")

    return report


def completeness_gate(study: dict) -> list:
    """Lista de problemas do estudo (strings em pt-BR), reprovações duras
    primeiro. Lista vazia = estudo completo. Para separar reprovação dura de
    aviso, use :func:`completeness_report`."""
    return completeness_report(study).problems
