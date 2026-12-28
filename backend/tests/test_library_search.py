"""Busca da biblioteca por referência: capítulo exato, sem trecho de texto.

Regressão 2026-12-28: buscar "Gênesis 1" trazia 17 resultados porque a
correspondência era por trecho do texto — Gênesis 10, 11, 12, 13 e até
1 Coríntios (resumo citando Gênesis 1) entravam. Referência com capítulo
casa pela passagem do estudo; texto livre continua buscando no conteúdo.
"""
from app.api.v1.library import _library_search_matches, _parse_search_passage
from app.services.bible.passage import normalize_text

BOOKS = [
    {"id": 1, "name": "Gênesis", "abbreviation": "Gn", "chapter_count": 50},
    {"id": 46, "name": "1 Coríntios", "abbreviation": "1Co", "chapter_count": 16},
    {"id": 43, "name": "João", "abbreviation": "Jo", "chapter_count": 21},
]


def _row(book_id, chapter_start, chapter_end=None, verse_start=1, verse_end=None,
         **extra):
    row = {
        "_book_ids": [book_id],
        "_chapter_start": chapter_start,
        "_chapter_end": chapter_end or chapter_start,
        "_verse_start": verse_start,
        "_verse_end": verse_end,
        "title": "", "passage_label": "", "subtitle": "",
        "_summary_full": "", "_topics_text": "", "book_name": "", "books": [],
    }
    row.update(extra)
    return row


def _matches(query, row):
    return _library_search_matches(
        row, normalize_text(query), _parse_search_passage(query, BOOKS))


def test_genesis_1_nao_traz_genesis_10_a_13_nem_outro_livro():
    assert _matches("Gênesis 1", _row(1, 1))
    for chapter in (10, 11, 12, 13):
        assert not _matches("Gênesis 1", _row(1, chapter)), chapter
    # 1 Coríntios 11 citando Gênesis 1 no resumo não é Gênesis 1.
    corintios = _row(46, 11, _summary_full="Como em Gênesis 1, Deus cria...")
    assert not _matches("Gênesis 1", corintios)
    # Sem acento e por abreviação também é referência.
    assert _matches("genesis 1", _row(1, 1))
    assert _matches("Gn 1", _row(1, 1))
    assert not _matches("Gn 1", _row(1, 13))


def test_intervalo_panoramico_cobre_o_capitulo_buscado():
    joao_panoramico = _row(43, 18, chapter_end=21)
    assert _matches("João 21", joao_panoramico)
    assert _matches("João 18", joao_panoramico)
    assert not _matches("João 17", joao_panoramico)
    assert _matches("João 18–21", joao_panoramico)
    assert not _matches("João 18–21", _row(43, 3))


def test_versiculo_respeita_a_fronteira_do_estudo():
    restauracao = _row(43, 21, verse_start=15, verse_end=17)
    assert _matches("João 21,15-17", restauracao)
    assert _matches("João 21,16", restauracao)
    assert _matches("João 21.16", restauracao)
    assert not _matches("João 21,18", restauracao)
    assert _matches("João 21", restauracao)


def test_texto_livre_continua_buscando_no_conteudo():
    themed = _row(1, 4, title="Caim e Abel", _topics_text='[{"title": "Ira"}]',
                  book_name="Gênesis", books=["Gênesis"])
    assert _matches("ira", themed)
    assert _matches("Caim", themed)
    # Livro sem capítulo é texto livre: traz os estudos do livro.
    assert _matches("Gênesis", themed)
    assert not _matches("reconciliação", themed)
    # Referência inválida (capítulo que não existe) não vira passagem.
    assert _parse_search_passage("Gênesis 99", BOOKS) is None
