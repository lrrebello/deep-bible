"""Plano de leitura da Bíblia em 365 dias.

A divisão é sequencial e respeita os livros: nenhum dia mistura dois
livros. Cada livro recebe dias em proporção aos seus capítulos (no
mínimo um dia, nem que seja Obadias com um capítulo só), pelo método
dos maiores restos, e os capítulos do livro são repartidos entre os
seus dias diferindo no máximo um capítulo. Resultado: 365 dias, de 1
a 4 capítulos por dia, os 1189 capítulos cobertos exatamente uma vez.

A tabela de dias nasce daqui, sem geração nenhuma. O conteúdo de cada
dia (resumo curto e reflexão) mora no banco
(``reading_plan_day_content``) e entra em lotes à frente do uso; dia
sem conteúdo ainda mostra a passagem e, quando houver, o estudo
profundo publicado que cruza aqueles capítulos.
"""
from __future__ import annotations

import math

# (ordem canônica, nome, sigla, testamento, capítulos) — mesmo catálogo
# da migração 002, sem texto bíblico protegido.
BOOKS = [
    (1, "Gênesis", "Gn", "AT", 50), (2, "Êxodo", "Êx", "AT", 40),
    (3, "Levítico", "Lv", "AT", 27), (4, "Números", "Nm", "AT", 36),
    (5, "Deuteronômio", "Dt", "AT", 34), (6, "Josué", "Js", "AT", 24),
    (7, "Juízes", "Jz", "AT", 21), (8, "Rute", "Rt", "AT", 4),
    (9, "1 Samuel", "1Sm", "AT", 31), (10, "2 Samuel", "2Sm", "AT", 24),
    (11, "1 Reis", "1Rs", "AT", 22), (12, "2 Reis", "2Rs", "AT", 25),
    (13, "1 Crônicas", "1Cr", "AT", 29), (14, "2 Crônicas", "2Cr", "AT", 36),
    (15, "Esdras", "Ed", "AT", 10), (16, "Neemias", "Ne", "AT", 13),
    (17, "Ester", "Et", "AT", 10), (18, "Jó", "Jó", "AT", 42),
    (19, "Salmos", "Sl", "AT", 150), (20, "Provérbios", "Pv", "AT", 31),
    (21, "Eclesiastes", "Ec", "AT", 12),
    (22, "Cântico dos Cânticos", "Ct", "AT", 8),
    (23, "Isaías", "Is", "AT", 66), (24, "Jeremias", "Jr", "AT", 52),
    (25, "Lamentações", "Lm", "AT", 5), (26, "Ezequiel", "Ez", "AT", 48),
    (27, "Daniel", "Dn", "AT", 12), (28, "Oseias", "Os", "AT", 14),
    (29, "Joel", "Jl", "AT", 3), (30, "Amós", "Am", "AT", 9),
    (31, "Obadias", "Ob", "AT", 1), (32, "Jonas", "Jn", "AT", 4),
    (33, "Miqueias", "Mq", "AT", 7), (34, "Naum", "Na", "AT", 3),
    (35, "Habacuque", "Hc", "AT", 3), (36, "Sofonias", "Sf", "AT", 3),
    (37, "Ageu", "Ag", "AT", 2), (38, "Zacarias", "Zc", "AT", 14),
    (39, "Malaquias", "Ml", "AT", 4), (40, "Mateus", "Mt", "NT", 28),
    (41, "Marcos", "Mc", "NT", 16), (42, "Lucas", "Lc", "NT", 24),
    (43, "João", "Jo", "NT", 21), (44, "Atos", "At", "NT", 28),
    (45, "Romanos", "Rm", "NT", 16), (46, "1 Coríntios", "1Co", "NT", 16),
    (47, "2 Coríntios", "2Co", "NT", 13), (48, "Gálatas", "Gl", "NT", 6),
    (49, "Efésios", "Ef", "NT", 6), (50, "Filipenses", "Fp", "NT", 4),
    (51, "Colossenses", "Cl", "NT", 4),
    (52, "1 Tessalonicenses", "1Ts", "NT", 5),
    (53, "2 Tessalonicenses", "2Ts", "NT", 3),
    (54, "1 Timóteo", "1Tm", "NT", 6), (55, "2 Timóteo", "2Tm", "NT", 4),
    (56, "Tito", "Tt", "NT", 3), (57, "Filemom", "Fm", "NT", 1),
    (58, "Hebreus", "Hb", "NT", 13), (59, "Tiago", "Tg", "NT", 5),
    (60, "1 Pedro", "1Pe", "NT", 5), (61, "2 Pedro", "2Pe", "NT", 3),
    (62, "1 João", "1Jo", "NT", 5), (63, "2 João", "2Jo", "NT", 1),
    (64, "3 João", "3Jo", "NT", 1), (65, "Judas", "Jd", "NT", 1),
    (66, "Apocalipse", "Ap", "NT", 22),
]

TOTAL_DAYS = 365


def _days_per_book() -> list[int]:
    """Um dia garantido por livro; o resto, proporcional aos capítulos."""
    total_chapters = sum(book[4] for book in BOOKS)
    remaining = TOTAL_DAYS - len(BOOKS)
    quotas = [book[4] / total_chapters * remaining for book in BOOKS]
    extra = [math.floor(quota) for quota in quotas]
    leftover = remaining - sum(extra)
    by_remainder = sorted(
        range(len(BOOKS)), key=lambda i: quotas[i] - extra[i], reverse=True)
    for index in by_remainder[:leftover]:
        extra[index] += 1
    return [1 + value for value in extra]


def build_plan() -> list[dict]:
    """Os 365 dias: livro, capítulos e referência pronta para a tela."""
    plan: list[dict] = []
    day = 1
    for (order, name, abbreviation, testament, chapters), days in zip(
            BOOKS, _days_per_book()):
        base, bigger = divmod(chapters, days)
        chapter = 1
        for position in range(days):
            size = base + (1 if position < bigger else 0)
            start, end = chapter, chapter + size - 1
            reference = (f"{name} {start}" if start == end
                         else f"{name} {start}–{end}")
            plan.append({
                "day": day,
                "book_order": order,
                "book_name": name,
                "book_abbreviation": abbreviation,
                "testament": testament,
                "chapter_start": start,
                "chapter_end": end,
                "chapter_count": size,
                "reference": reference,
            })
            chapter = end + 1
            day += 1
    return plan


PLAN = build_plan()
PLAN_BY_DAY = {entry["day"]: entry for entry in PLAN}
