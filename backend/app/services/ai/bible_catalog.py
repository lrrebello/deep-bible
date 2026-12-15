"""Catálogo bíblico em código puro: 66 livros, capítulos e versículos por capítulo.

Fonte/critério
--------------
Nome, abreviatura, testamento e quantidade de capítulos seguem exatamente a
migration ``database/migrations/002_catalogo_biblico.sql`` (cânon protestante
de 66 livros). A contagem de versículos por capítulo (``verse_counts``) é a
versificação padrão amplamente usada nas traduções em português (Almeida e
derivadas) e na tradição KJV: 1.189 capítulos e 31.102 versículos no total.
Exemplos de conferência: Gn 1 tem 31 versículos; Sl 41 tem 13; Sl 119 tem
176; Jo 18/19/20/21 têm 40/42/31/25; Rm 8 tem 39.

Limitação conhecida (versificação)
----------------------------------
Traduções e tradições dividem alguns trechos de forma diferente, sobretudo
no Antigo Testamento: títulos dos Salmos contados ou não como versículo 1,
Joel e Malaquias com fronteira de capítulos distinta no texto hebraico,
diferenças pontuais em livros como Neemias, Eclesiastes e Daniel. Por isso
este catálogo NÃO deve ser usado como régua absoluta no limite do capítulo:
``validators.validate_reference`` trata versículo até 2 acima do teto do
capítulo como "suspeita" (possível diferença de versificação) e só marca
"inexistente" acima dessa margem. Capítulo além do livro é sempre
"inexistente", pois segue o ``chapter_count`` da migration 002.

Aliases
-------
Cada livro traz nome, abreviatura da migration e aliases comuns de citação
(ex.: "Salmo"/"Sal", "Cantares", "Apoc"). Variantes sem acento ("Genesis",
"Joao", "Ex") e, para livros numerados, formas com numeral romano ("I Co")
e ordinal ("1ª Coríntios", "1º Samuel") são geradas automaticamente em
``_build_books``. Exceção deliberada: "Jó" NÃO gera a variante sem acento
"Jo", porque "Jo" é a abreviatura de João — a busca é sensível a esse acento.

Módulo puro: sem rede, sem banco, sem dependências além da biblioteca padrão.
"""

from dataclasses import dataclass
import re
import unicodedata

__all__ = [
    "BibleBook",
    "BOOKS",
    "BOOKS_BY_NAME",
    "TOTAL_CHAPTERS",
    "TOTAL_VERSES",
    "find_book",
    "normalize_alias",
    "verse_count",
]


def _strip_accents(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_alias(value: str) -> str:
    """Normaliza um nome/abreviatura para busca: minúsculas, espaços colapsados,
    sem ponto final e sem espaço entre o numeral inicial e o nome ("1 Co" ->
    "1co", igual à abreviatura "1Co"). Acentos são preservados aqui; a busca
    sem acento é um passo separado em :func:`find_book`."""
    text = re.sub(r"\s+", " ", str(value or "").strip().casefold()).rstrip(".")
    return re.sub(r"^(\d)\s+", r"\1", text)


@dataclass(frozen=True)
class BibleBook:
    """Um livro do catálogo. ``verse_counts[i]`` é a quantidade de versículos
    do capítulo ``i + 1``."""

    order: int
    name: str
    abbreviation: str
    testament: str
    verse_counts: tuple
    aliases: tuple

    @property
    def chapter_count(self) -> int:
        return len(self.verse_counts)

    @property
    def total_verses(self) -> int:
        return sum(self.verse_counts)

    def verse_count(self, chapter: int):
        """Versículos do capítulo (1-based) ou ``None`` se o capítulo não existe."""
        if 1 <= chapter <= len(self.verse_counts):
            return self.verse_counts[chapter - 1]
        return None


# (ordem canônica, nome, abreviatura, testamento, versículos por capítulo, aliases extras)
# Nome/abreviatura/testamento idênticos aos da migration 002_catalogo_biblico.sql.
_BOOK_DATA = (
    (1, 'Gênesis', 'Gn', 'AT',
     (31, 25, 24, 26, 32, 22, 24, 22, 29, 32, 32, 20, 18, 24, 21, 16, 27, 33, 38, 18, 34, 24, 20, 67,
         34, 35, 46, 22, 35, 43, 55, 32, 20, 31, 29, 43, 36, 30, 23, 23, 57, 38, 34, 34, 28, 34, 31, 22,
         33, 26),
     ('Gen', 'Gên')),
    (2, 'Êxodo', 'Êx', 'AT',
     (22, 25, 22, 31, 23, 30, 25, 32, 35, 29, 10, 51, 22, 31, 27, 36, 16, 27, 25, 26, 36, 31, 33, 18,
         40, 37, 21, 43, 46, 38, 18, 35, 23, 35, 35, 38, 29, 31, 43, 38),
     ('Êxod',)),
    (3, 'Levítico', 'Lv', 'AT',
     (17, 16, 17, 35, 19, 30, 38, 36, 24, 20, 47, 8, 59, 57, 33, 34, 16, 30, 37, 27, 24, 33, 44, 23,
         55, 46, 34),
     ('Lev',)),
    (4, 'Números', 'Nm', 'AT',
     (54, 34, 51, 49, 31, 27, 89, 26, 23, 36, 35, 16, 33, 45, 41, 50, 13, 32, 22, 29, 35, 41, 30, 25,
         18, 65, 23, 31, 40, 16, 54, 42, 56, 29, 34, 13),
     ('Num', 'Núm')),
    (5, 'Deuteronômio', 'Dt', 'AT',
     (46, 37, 29, 49, 33, 25, 26, 20, 29, 22, 32, 32, 18, 29, 23, 22, 20, 22, 21, 20, 23, 30, 25, 22,
         19, 19, 26, 68, 29, 20, 30, 52, 29, 12),
     ('Deut',)),
    (6, 'Josué', 'Js', 'AT',
     (18, 24, 17, 24, 15, 27, 26, 35, 27, 43, 23, 24, 33, 15, 63, 10, 18, 28, 51, 9, 45, 34, 16, 33),
     ('Jos',)),
    (7, 'Juízes', 'Jz', 'AT',
     (36, 23, 31, 24, 31, 40, 25, 35, 57, 18, 40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25),
     ()),
    (8, 'Rute', 'Rt', 'AT',
     (22, 23, 18, 22),
     ('Rut',)),
    (9, '1 Samuel', '1Sm', 'AT',
     (28, 36, 21, 22, 12, 21, 17, 22, 27, 27, 15, 25, 23, 52, 35, 23, 58, 30, 24, 42, 15, 23, 29, 22,
         44, 25, 12, 25, 11, 31, 13),
     ()),
    (10, '2 Samuel', '2Sm', 'AT',
     (27, 32, 39, 12, 25, 23, 29, 18, 13, 19, 27, 31, 39, 33, 37, 23, 29, 33, 43, 26, 22, 51, 39, 25),
     ()),
    (11, '1 Reis', '1Rs', 'AT',
     (53, 46, 28, 34, 18, 38, 51, 66, 28, 29, 43, 33, 34, 31, 34, 34, 24, 46, 21, 43, 29, 53),
     ()),
    (12, '2 Reis', '2Rs', 'AT',
     (18, 25, 27, 44, 27, 33, 20, 29, 37, 36, 21, 21, 25, 29, 38, 20, 41, 37, 37, 21, 26, 20, 37, 20,
         30),
     ()),
    (13, '1 Crônicas', '1Cr', 'AT',
     (54, 55, 24, 43, 26, 81, 40, 40, 44, 14, 47, 40, 14, 17, 29, 43, 27, 17, 19, 8, 30, 19, 32, 31,
         31, 32, 34, 21, 30),
     ()),
    (14, '2 Crônicas', '2Cr', 'AT',
     (17, 18, 17, 22, 14, 42, 22, 18, 31, 19, 23, 16, 22, 15, 19, 14, 19, 34, 11, 37, 20, 12, 21, 27,
         28, 23, 9, 27, 36, 27, 21, 33, 25, 33, 27, 23),
     ()),
    (15, 'Esdras', 'Ed', 'AT',
     (11, 70, 13, 24, 17, 22, 28, 36, 15, 44),
     ('Esd',)),
    (16, 'Neemias', 'Ne', 'AT',
     (11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31),
     ('Nee',)),
    (17, 'Ester', 'Et', 'AT',
     (22, 23, 15, 17, 14, 14, 10, 17, 32, 3),
     ('Est',)),
    (18, 'Jó', 'Jó', 'AT',
     (22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35, 22, 16, 21, 29, 29, 34, 30, 17, 25,
         6, 14, 23, 28, 25, 31, 40, 22, 33, 37, 16, 33, 24, 41, 30, 24, 34, 17),
     ()),
    (19, 'Salmos', 'Sl', 'AT',
     (6, 12, 8, 8, 12, 10, 17, 9, 20, 18, 7, 8, 6, 7, 5, 11, 15, 50, 14, 9, 13, 31, 6, 10, 22, 12, 14,
         9, 11, 12, 24, 11, 22, 22, 28, 12, 40, 22, 13, 17, 13, 11, 5, 26, 17, 11, 9, 14, 20, 23, 19, 9,
         6, 7, 23, 13, 11, 11, 17, 12, 8, 12, 11, 10, 13, 20, 7, 35, 36, 5, 24, 20, 28, 23, 10, 12, 20,
         72, 13, 19, 16, 8, 18, 12, 13, 17, 7, 18, 52, 17, 16, 15, 5, 23, 11, 13, 12, 9, 9, 5, 8, 28, 22,
         35, 45, 48, 43, 13, 31, 7, 10, 10, 9, 8, 18, 19, 2, 29, 176, 7, 8, 9, 4, 8, 5, 6, 5, 6, 8, 8, 3,
         18, 3, 3, 21, 26, 9, 8, 24, 13, 10, 7, 12, 15, 21, 10, 20, 14, 9, 6),
     ('Salmo', 'Sal')),
    (20, 'Provérbios', 'Pv', 'AT',
     (33, 22, 35, 27, 23, 35, 27, 36, 18, 32, 31, 28, 25, 35, 33, 33, 28, 24, 29, 30, 31, 29, 35, 34,
         28, 28, 27, 28, 27, 33, 31),
     ('Prov',)),
    (21, 'Eclesiastes', 'Ec', 'AT',
     (18, 26, 22, 16, 20, 12, 29, 17, 18, 20, 10, 14),
     ('Ecl',)),
    (22, 'Cântico dos Cânticos', 'Ct', 'AT',
     (17, 17, 11, 16, 16, 13, 13, 14),
     ('Cantares', 'Cânticos', 'Cântico')),
    (23, 'Isaías', 'Is', 'AT',
     (31, 22, 26, 6, 30, 13, 25, 22, 21, 34, 16, 6, 22, 32, 9, 14, 14, 7, 25, 6, 17, 25, 18, 23, 12,
         21, 13, 29, 24, 33, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31, 29, 25, 28, 28, 25, 13, 15, 22, 26,
         11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24),
     ()),
    (24, 'Jeremias', 'Jr', 'AT',
     (19, 37, 25, 31, 31, 30, 34, 22, 26, 25, 23, 17, 27, 22, 21, 21, 27, 23, 15, 18, 14, 30, 40, 10,
         38, 24, 22, 17, 32, 24, 40, 44, 26, 22, 19, 32, 21, 28, 18, 16, 18, 22, 13, 30, 5, 28, 7, 47,
         39, 46, 64, 34),
     ('Jer',)),
    (25, 'Lamentações', 'Lm', 'AT',
     (22, 22, 66, 22, 22),
     ('Lam', 'Lamentações de Jeremias')),
    (26, 'Ezequiel', 'Ez', 'AT',
     (28, 10, 27, 17, 17, 14, 27, 18, 11, 22, 25, 28, 23, 23, 8, 63, 24, 32, 14, 49, 32, 31, 49, 27,
         17, 21, 36, 26, 21, 26, 18, 32, 33, 31, 15, 38, 28, 23, 29, 49, 26, 20, 27, 31, 25, 24, 23, 35),
     ()),
    (27, 'Daniel', 'Dn', 'AT',
     (21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13),
     ('Dan',)),
    (28, 'Oseias', 'Os', 'AT',
     (11, 23, 5, 19, 15, 11, 16, 14, 17, 15, 12, 14, 16, 9),
     ()),
    (29, 'Joel', 'Jl', 'AT',
     (20, 32, 21),
     ()),
    (30, 'Amós', 'Am', 'AT',
     (15, 16, 15, 13, 27, 14, 17, 14, 15),
     ()),
    (31, 'Obadias', 'Ob', 'AT',
     (21,),
     ('Abd',)),
    (32, 'Jonas', 'Jn', 'AT',
     (17, 10, 10, 11),
     ('Jon',)),
    (33, 'Miqueias', 'Mq', 'AT',
     (16, 13, 12, 13, 15, 16, 20),
     ('Miq',)),
    (34, 'Naum', 'Na', 'AT',
     (15, 13, 19),
     ()),
    (35, 'Habacuque', 'Hc', 'AT',
     (17, 20, 19),
     ('Hab',)),
    (36, 'Sofonias', 'Sf', 'AT',
     (18, 15, 20),
     ('Sof',)),
    (37, 'Ageu', 'Ag', 'AT',
     (15, 23),
     ()),
    (38, 'Zacarias', 'Zc', 'AT',
     (21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21),
     ('Zac',)),
    (39, 'Malaquias', 'Ml', 'AT',
     (14, 17, 18, 6),
     ('Mal',)),
    (40, 'Mateus', 'Mt', 'NT',
     (25, 23, 17, 25, 48, 34, 29, 34, 38, 42, 30, 50, 58, 36, 39, 28, 27, 35, 30, 34, 46, 46, 39, 51,
         46, 75, 66, 20),
     ('Mat',)),
    (41, 'Marcos', 'Mc', 'NT',
     (45, 28, 35, 41, 43, 56, 37, 38, 50, 52, 33, 44, 37, 72, 47, 20),
     ('Mar',)),
    (42, 'Lucas', 'Lc', 'NT',
     (80, 52, 38, 44, 39, 49, 50, 56, 62, 42, 54, 59, 35, 35, 32, 31, 37, 43, 48, 47, 38, 71, 56, 53),
     ('Luc',)),
    (43, 'João', 'Jo', 'NT',
     (51, 25, 36, 54, 47, 71, 53, 59, 41, 42, 57, 50, 38, 31, 27, 33, 26, 40, 42, 31, 25),
     ()),
    (44, 'Atos', 'At', 'NT',
     (26, 47, 26, 37, 42, 15, 60, 40, 43, 48, 30, 25, 52, 28, 41, 40, 34, 28, 41, 38, 40, 30, 35, 27,
         27, 32, 44, 31),
     ('Atos dos Apóstolos',)),
    (45, 'Romanos', 'Rm', 'NT',
     (32, 29, 31, 25, 21, 23, 25, 39, 33, 21, 36, 21, 14, 23, 33, 27),
     ('Rom',)),
    (46, '1 Coríntios', '1Co', 'NT',
     (31, 16, 23, 21, 13, 20, 40, 13, 27, 33, 34, 31, 13, 40, 58, 24),
     ()),
    (47, '2 Coríntios', '2Co', 'NT',
     (24, 17, 18, 18, 21, 18, 16, 24, 15, 18, 33, 21, 14),
     ()),
    (48, 'Gálatas', 'Gl', 'NT',
     (24, 21, 29, 31, 26, 18),
     ('Gál',)),
    (49, 'Efésios', 'Ef', 'NT',
     (23, 22, 21, 32, 33, 24),
     ('Efe',)),
    (50, 'Filipenses', 'Fp', 'NT',
     (30, 30, 21, 23),
     ('Fil',)),
    (51, 'Colossenses', 'Cl', 'NT',
     (29, 23, 25, 18),
     ('Col',)),
    (52, '1 Tessalonicenses', '1Ts', 'NT',
     (10, 20, 13, 18, 28),
     ()),
    (53, '2 Tessalonicenses', '2Ts', 'NT',
     (12, 17, 18),
     ()),
    (54, '1 Timóteo', '1Tm', 'NT',
     (20, 15, 16, 16, 25, 21),
     ()),
    (55, '2 Timóteo', '2Tm', 'NT',
     (18, 26, 17, 22),
     ()),
    (56, 'Tito', 'Tt', 'NT',
     (16, 15, 15),
     ()),
    (57, 'Filemom', 'Fm', 'NT',
     (25,),
     ('Filem',)),
    (58, 'Hebreus', 'Hb', 'NT',
     (14, 18, 19, 16, 14, 20, 28, 13, 28, 39, 40, 29, 25),
     ('Heb',)),
    (59, 'Tiago', 'Tg', 'NT',
     (27, 26, 18, 17, 20),
     ('Tia',)),
    (60, '1 Pedro', '1Pe', 'NT',
     (25, 25, 22, 19, 14),
     ()),
    (61, '2 Pedro', '2Pe', 'NT',
     (21, 22, 18),
     ()),
    (62, '1 João', '1Jo', 'NT',
     (10, 29, 24, 21, 21),
     ()),
    (63, '2 João', '2Jo', 'NT',
     (13,),
     ()),
    (64, '3 João', '3Jo', 'NT',
     (14,),
     ()),
    (65, 'Judas', 'Jd', 'NT',
     (25,),
     ('Jud',)),
    (66, 'Apocalipse', 'Ap', 'NT',
     (20, 29, 22, 11, 14, 17, 17, 13, 21, 11, 19, 17, 18, 20, 8, 21, 18, 24, 21, 15, 27, 21),
     ('Apoc',)),
)
_ROMAN = {"1": "I", "2": "II", "3": "III"}


def _numbered_variants(name: str, abbreviation: str) -> list:
    """Formas de citação dos livros numerados: "I Coríntios", "I Co",
    "1ª Coríntios", "1º Samuel" etc."""
    if not name[:1].isdigit():
        return []
    digit, rest_name = name[0], name[2:]
    rest_abbr = abbreviation[1:]
    variants = [
        f"{_ROMAN[digit]} {rest_name}",
        f"{_ROMAN[digit]} {rest_abbr}",
        f"{digit}º {rest_name}",
        f"{digit}ª {rest_name}",
        f"{digit}º {rest_abbr}",
        f"{digit}ª {rest_abbr}",
    ]
    return variants


def _build_books() -> tuple:
    # Primeiro passo: aliases base de todos os livros, para saber quais
    # variantes sem acento colidiriam com alias de outro livro (ex.: "Jó" ->
    # "jo" colide com a abreviatura de João e deve ser descartada).
    base_aliases = []
    for _order, name, abbreviation, _testament, _counts, extras in _BOOK_DATA:
        aliases = [name, abbreviation, *extras, *_numbered_variants(name, abbreviation)]
        base_aliases.append(aliases)

    owner_by_normalized = {}
    for index, aliases in enumerate(base_aliases):
        for alias in aliases:
            owner_by_normalized.setdefault(normalize_alias(alias), index)

    books = []
    for index, (order, name, abbreviation, testament, counts, _extras) in enumerate(_BOOK_DATA):
        aliases = list(base_aliases[index])
        for alias in list(aliases):
            unaccented = _strip_accents(alias)
            if unaccented == alias:
                continue
            owner = owner_by_normalized.get(normalize_alias(unaccented))
            if owner is not None and owner != index:
                continue  # colisão com outro livro: não gera a variante
            aliases.append(unaccented)
        # Deduplica preservando a ordem (comparação normalizada).
        seen, unique = set(), []
        for alias in aliases:
            key = normalize_alias(alias)
            if key not in seen:
                seen.add(key)
                unique.append(alias)
        books.append(
            BibleBook(
                order=order,
                name=name,
                abbreviation=abbreviation,
                testament=testament,
                verse_counts=tuple(counts),
                aliases=tuple(unique),
            )
        )
    return tuple(books)


BOOKS = _build_books()
BOOKS_BY_NAME = {book.name: book for book in BOOKS}
TOTAL_CHAPTERS = sum(book.chapter_count for book in BOOKS)
TOTAL_VERSES = sum(book.total_verses for book in BOOKS)

_ALIAS_INDEX = {}
for _book in BOOKS:
    for _alias in _book.aliases:
        _ALIAS_INDEX.setdefault(normalize_alias(_alias), _book)

# Índice secundário sem acentos, só para chaves que não colidem entre livros.
_UNACCENTED_INDEX = {}
_AMBIGUOUS_UNACCENTED = set()
for _book in BOOKS:
    for _alias in _book.aliases:
        key = _strip_accents(normalize_alias(_alias))
        current = _UNACCENTED_INDEX.get(key)
        if current is not None and current is not _book:
            _AMBIGUOUS_UNACCENTED.add(key)
        else:
            _UNACCENTED_INDEX[key] = _book
for _key in _AMBIGUOUS_UNACCENTED:
    _UNACCENTED_INDEX.pop(_key, None)


def find_book(value):
    """Resolve nome, abreviatura ou alias (com/sem acento, qualquer caixa)
    para o :class:`BibleBook`, ou ``None`` se desconhecido.

    Atenção ao acento que distingue livros: ``find_book("Jó")`` é Jó e
    ``find_book("Jo")`` é João.
    """
    if isinstance(value, BibleBook):
        return value
    if not value or not str(value).strip():
        return None
    normalized = normalize_alias(str(value))
    book = _ALIAS_INDEX.get(normalized)
    if book is not None:
        return book
    return _UNACCENTED_INDEX.get(_strip_accents(normalized))


def verse_count(book, chapter: int):
    """Quantidade de versículos de ``chapter`` do livro (nome/alias/objeto),
    ou ``None`` se livro ou capítulo não existirem."""
    resolved = find_book(book)
    if resolved is None:
        return None
    return resolved.verse_count(chapter)
