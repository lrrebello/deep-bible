"""Texto base do estudo: parser do rótulo, importação estruturada e trava.

Estudo importado por JSON só trazia o rótulo em texto; estes testes
cobrem a leitura desse rótulo, os campos estruturados novos do prompt e
o planejamento que impede livro inteiro de virar parede de texto. O
texto em si nunca é gravado no estudo: é buscado na fonte ao exibir.
"""
from app.services.bible.passage import (
    is_short_passage, match_version, parse_passage_label, plan_chapters,
    structured_passage,
)

BOOKS = [
    {"id": 1, "name": "Gênesis", "abbreviation": "Gn", "chapter_count": 50},
    {"id": 19, "name": "Salmos", "abbreviation": "Sl", "chapter_count": 150},
    {"id": 23, "name": "Isaías", "abbreviation": "Is", "chapter_count": 66},
    {"id": 40, "name": "Mateus", "abbreviation": "Mt", "chapter_count": 28},
    {"id": 43, "name": "João", "abbreviation": "Jo", "chapter_count": 21},
    {"id": 62, "name": "1 João", "abbreviation": "1Jo", "chapter_count": 5},
    {"id": 66, "name": "Apocalipse", "abbreviation": "Ap", "chapter_count": 22},
]


def test_parse_versiculos_no_mesmo_capitulo():
    passage = parse_passage_label("João 21,15-17", BOOKS)
    assert passage["book_abbreviation"] == "Jo"
    assert (passage["chapter_start"], passage["verse_start"]) == (21, 15)
    assert (passage["chapter_end"], passage["verse_end"]) == (21, 17)
    assert is_short_passage(passage)


def test_parse_intervalo_de_capitulos_e_capitulo_unico():
    passage = parse_passage_label("João 18–21", BOOKS)
    assert (passage["chapter_start"], passage["chapter_end"]) == (18, 21)
    assert passage["verse_start"] is None and passage["verse_end"] is None
    assert not is_short_passage(passage)

    genesis = parse_passage_label("Gênesis 2", BOOKS)
    assert (genesis["chapter_start"], genesis["chapter_end"]) == (2, 2)
    assert not is_short_passage(genesis)


def test_parse_formatos_variados():
    assert parse_passage_label("Mateus 3", BOOKS)["chapter_start"] == 3
    assert parse_passage_label("Apocalipse 12", BOOKS)["book_abbreviation"] == "Ap"
    isaias = parse_passage_label("Isaías 14,12-15", BOOKS)
    assert (isaias["verse_start"], isaias["verse_end"]) == (12, 15)
    salmo = parse_passage_label("Salmo 42,1-5", BOOKS)
    assert salmo["book_abbreviation"] == "Sl"
    primeira = parse_passage_label("1 João 1,9", BOOKS)
    assert primeira["book_abbreviation"] == "1Jo"
    abreviado = parse_passage_label("Jo 21,15-17", BOOKS)
    assert abreviado["book_abbreviation"] == "Jo"
    cruzado = parse_passage_label("João 18,1-19,42", BOOKS)
    assert (cruzado["chapter_start"], cruzado["chapter_end"]) == (18, 19)
    assert (cruzado["verse_start"], cruzado["verse_end"]) == (1, 42)


def test_parse_recusa_sem_passagem_unica():
    # Livro inteiro, estudo temático e capítulo inexistente: sem bloco.
    assert parse_passage_label("João", BOOKS) is None
    assert parse_passage_label("Concílio de Niceia", BOOKS) is None
    assert parse_passage_label("João 99", BOOKS) is None
    assert parse_passage_label("João 21,17-15", BOOKS) is None
    assert parse_passage_label("", BOOKS) is None
    assert parse_passage_label(None, BOOKS) is None


def test_passagem_estruturada_do_json():
    content = {"generation_metadata": {"passage": {
        "book": "João", "chapter_start": 21, "verse_start": 15,
        "chapter_end": 21, "verse_end": 17}}}
    passage = structured_passage(content, BOOKS)
    assert passage["book_id"] == 43
    assert passage["verse_end"] == 17

    capitulo = {"generation_metadata": {"passage": {
        "book": "Gênesis", "chapter_start": 2, "verse_start": None,
        "chapter_end": 2, "verse_end": None}}}
    assert structured_passage(capitulo, BOOKS)["verse_start"] is None

    # Campo inválido não quebra a importação: cai para o parser do rótulo.
    assert structured_passage({"generation_metadata": {"passage": {
        "book": "João", "chapter_start": "21"}}}, BOOKS) is None
    assert structured_passage({}, BOOKS) is None


def test_trava_livro_inteiro_um_capitulo_por_vez():
    livro = parse_passage_label("João 1-21", BOOKS)
    plan = plan_chapters(livro)
    assert plan["mode"] == "long"
    assert plan["chapters"] == []
    assert plan["available_chapters"] == list(range(1, 22))

    um = plan_chapters(livro, requested_chapter=21)
    assert um["mode"] == "single"
    assert [c["chapter"] for c in um["chapters"]] == [21]

    assert plan_chapters(livro, requested_chapter=99)["mode"] == "invalid"


def test_plano_intervalo_curto_com_filtro_nas_pontas():
    passage = parse_passage_label("João 18,1-19,42", BOOKS)
    plan = plan_chapters(passage)
    assert plan["mode"] == "full"
    assert plan["chapters"] == [
        {"chapter": 18, "verse_start": 1, "verse_end": None},
        {"chapter": 19, "verse_start": None, "verse_end": 42},
    ]


def test_resolver_traducao_por_codigo_ou_nome():
    versions = [
        {"id": 1, "code": "ARA", "name": "Almeida Revista e Atualizada"},
        {"id": 2, "code": "BPM", "name": "Bíblia Portuguesa Mundial"},
    ]
    assert match_version(versions, ["ARA"])["id"] == 1
    assert match_version(versions, ["Almeida Revista e Atualizada"])["id"] == 1
    assert match_version(versions, [None, "NVI"]) is None
