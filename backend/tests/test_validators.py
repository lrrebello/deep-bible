"""Testes unitários dos validadores em código puro (sem banco, sem rede).

Cobrem o catálogo bíblico (bible_catalog), o reconhecimento/validação de
referências e o portão de completude (validators).
"""
import pytest

from app.services.ai.bible_catalog import BOOKS, TOTAL_CHAPTERS, find_book, verse_count
from app.services.ai.validators import (
    completeness_gate,
    completeness_report,
    parse_reference,
    parse_references,
    validate_reference,
    validate_text_references,
)


# ---------------------------------------------------------------------------
# Catálogo
# ---------------------------------------------------------------------------

def test_catalog_has_66_books_and_1189_chapters():
    assert len(BOOKS) == 66
    assert TOTAL_CHAPTERS == 1189
    assert [book.order for book in BOOKS] == list(range(1, 67))


def test_catalog_chapter_counts_match_migration_002():
    # chapter_count da migration 002_catalogo_biblico.sql
    expected = {
        "Gênesis": 50, "Êxodo": 40, "Salmos": 150, "Isaías": 66, "João": 21,
        "Romanos": 16, "1 Coríntios": 16, "Obadias": 1, "Judas": 1,
        "Apocalipse": 22,
    }
    for name, chapters in expected.items():
        assert find_book(name).chapter_count == chapters


@pytest.mark.parametrize("book,chapter,verses", [
    ("Gn", 1, 31),
    ("Sl", 41, 13),
    ("Sl", 119, 176),
    ("Jo", 18, 40),
    ("Jo", 19, 42),
    ("Jo", 20, 31),
    ("Jo", 21, 25),
    ("Rm", 8, 39),
])
def test_catalog_verse_counts_sanity(book, chapter, verses):
    assert verse_count(book, chapter) == verses


def test_find_book_aliases_with_and_without_accent():
    assert find_book("Gênesis").abbreviation == "Gn"
    assert find_book("genesis").name == "Gênesis"
    assert find_book("Êx").name == "Êxodo"
    assert find_book("Ex").name == "Êxodo"
    assert find_book("Sl").name == "Salmos"
    assert find_book("Salmo").name == "Salmos"
    assert find_book("Sal").name == "Salmos"
    assert find_book("João").abbreviation == "Jo"
    assert find_book("Joao").name == "João"
    assert find_book("1Co").name == "1 Coríntios"
    assert find_book("1 Co").name == "1 Coríntios"
    assert find_book("I Co").name == "1 Coríntios"
    assert find_book("Cantares").name == "Cântico dos Cânticos"
    assert find_book("Livro Inventado") is None


def test_find_book_distinguishes_job_from_john_by_accent():
    assert find_book("Jó").name == "Jó"
    assert find_book("Jo").name == "João"


# ---------------------------------------------------------------------------
# Reconhecimento de referências (parse)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text,book,chapter,verse_start,verse_end", [
    ("Jo 19,30", "João", 19, 30, None),
    ("João 19:30", "João", 19, 30, None),
    ("Jo 19.30", "João", 19, 30, None),
    ("Sl 41,9", "Salmos", 41, 9, None),
    ("Salmo 41,9", "Salmos", 41, 9, None),
    ("Romanos 8:18-30", "Romanos", 8, 18, 30),
    ("1 Co 13,4-7", "1 Coríntios", 13, 4, 7),
    ("1Co 13,4-7", "1 Coríntios", 13, 4, 7),
    ("Êx 3,14", "Êxodo", 3, 14, None),
    ("Ex 3,14", "Êxodo", 3, 14, None),
    ("Jó 1,1", "Jó", 1, 1, None),
])
def test_parse_reference_formats(text, book, chapter, verse_start, verse_end):
    reference = parse_reference(f"como está escrito em {text}, o texto mostra")
    assert reference is not None
    assert reference.book == book
    assert reference.chapter == chapter
    assert reference.verse_start == verse_start
    assert reference.verse_end == verse_end
    assert reference.raw == text


def test_parse_chapter_range():
    reference = parse_reference("o trecho de Jo 18–21 encerra o evangelho")
    assert reference.book == "João"
    assert reference.chapter == 18
    assert reference.chapter_end == 21
    assert reference.verse_start is None
    assert validate_reference(reference).status == "ok"


def test_parse_chapter_only_and_single_chapter_book():
    chapter_only = parse_reference("em João 19, o relato avança")
    assert (chapter_only.chapter, chapter_only.verse_start) == (19, None)

    # Livro de capítulo único: o número sozinho é o versículo.
    jude = parse_reference("cf. Jd 5")
    assert (jude.book, jude.chapter, jude.verse_start) == ("Judas", 1, 5)


def test_parse_multiple_references_in_order():
    references = parse_references("Sl 41,9 é citado em Jo 13,18; veja também Rm 8,39.")
    assert [(r.book, r.chapter, r.verse_start) for r in references] == [
        ("Salmos", 41, 9),
        ("João", 13, 18),
        ("Romanos", 8, 39),
    ]


def test_text_without_reference_has_no_gross_false_positive():
    text = (
        "Em 2024, os 12 discípulos foram mencionados 3 vezes na reunião, "
        "que durou 2,5 horas e custou 19,90 reais para 30 pessoas. "
        "O salmo foi lido em voz alta e João tinha 19 anos de ministério."
    )
    assert parse_references(text) == []
    assert validate_text_references(text) == []


# ---------------------------------------------------------------------------
# Validação de referências
# ---------------------------------------------------------------------------

def test_validate_nonexistent_verse():
    result = validate_reference("Sl 41,31")  # Salmo 41 tem 13 versículos
    assert result.status == "inexistente"
    assert "13 versículos" in result.reason


def test_validate_existing_verses():
    assert validate_reference("Sl 41,9").status == "ok"
    assert validate_reference("Jo 19,30").status == "ok"
    assert validate_reference("Rm 8,39").status == "ok"


def test_validate_nonexistent_chapter():
    result = validate_reference("Jo 22,1")  # João tem 21 capítulos
    assert result.status == "inexistente"
    assert "21 capítulos" in result.reason


def test_validate_verse_within_versification_margin_is_suspect():
    # Teto do Salmo 41 é 13; +1/+2 pode ser diferença de versificação.
    assert validate_reference("Sl 41,14").status == "suspeita"
    assert validate_reference("Sl 41,15").status == "suspeita"
    assert validate_reference("Sl 41,16").status == "inexistente"


def test_validate_unknown_book_and_inverted_range():
    assert validate_reference("Xyz 1,1").status == "inexistente"
    assert "Livro desconhecido" in validate_reference("Xyz 1,1").reason
    assert validate_reference("Jo 19,30-28").status == "suspeita"
    assert validate_reference("Jo 21–18").status == "suspeita"


def test_validate_accepts_reference_dict_and_unpacking():
    status, reason = validate_reference({"book": "Salmos", "chapter": 41, "verse": 31})
    assert status == "inexistente"
    assert reason


def test_validate_text_references_returns_only_problems_as_written():
    text = "A traição ecoa Sl 41,31, mas o cumprimento está em Jo 19,30 e Rm 8,99."
    problems = validate_text_references(text)
    assert [(p.raw, p.status) for p in problems] == [
        ("Sl 41,31", "inexistente"),
        ("Rm 8,99", "inexistente"),
    ]
    assert all(p.reason for p in problems)


# ---------------------------------------------------------------------------
# Portão de completude
# ---------------------------------------------------------------------------

def complete_study():
    """Estudo completo de exemplo: todos os campos esperados preenchidos."""
    return {
        "title": "Está consumado: a morte de Jesus em João 19",
        "subtitle": "Cumprimento, testemunho e entrega no relato joanino",
        "summary": (
            "O estudo percorre João 19 do julgamento à sepultura, mostrando como o "
            "relato apresenta a morte de Jesus como cumprimento das Escrituras e "
            "entrega voluntária, com testemunhas que confirmam os fatos narrados."
        ),
        "visual_purpose": "Mostrar a progressão do julgamento à sepultura em uma linha do tempo.",
        "historical_interpretations": [
            {"author": "Agostinho", "summary": "Lê a cruz como vitória e entrega."}
        ],
        "interpretive_context": {
            "literary_context": "Clímax do Livro da Glória (Jo 13–21).",
            "book_context": "O evangelho apresenta Jesus como o Cordeiro de Deus.",
            "speaker_and_audience": "Narrador onisciente para leitores que já conhecem a tradição.",
            "historical_cultural_context": "Judeia sob administração romana, festa da Páscoa.",
            "geographical_context": "Jerusalém: pretório, Gólgota e jardim do sepulcro.",
            "biblical_canonical_context": "Ecos de Sl 22 e Êx 12 na narrativa da paixão.",
            "theological_context": "Morte como glorificação e cumprimento.",
            "original_meaning": "Jesus morre como rei entronizado, não como vítima passiva.",
            "interpretive_limits": "O texto não detalha a cronologia sinótica da Páscoa.",
        },
        "exegetical_analysis": {
            "central_question": "Como João 19 apresenta a morte de Jesus simultaneamente como cumprimento das Escrituras e como entrega voluntária?",
            "main_thesis": (
                "João constrói a paixão como entronização: cada episódio cumpre uma "
                "Escritura e, ao mesmo tempo, mostra Jesus conduzindo os acontecimentos "
                "até declarar a obra completa em Jo 19,30."
            ),
            "development": [
                {"reference": "Jo 19,1-16", "observation": "Pilatos apresenta Jesus como rei.",
                 "reasoning": "A ironia do título real percorre o julgamento.",
                 "interpretation": "A realeza de Jesus é afirmada por quem o condena.",
                 "limits": "Não resolve a intenção histórica de Pilatos."},
                {"reference": "Jo 19,17-30", "observation": "Citações de cumprimento se acumulam.",
                 "reasoning": "Vestes, sede e ossos ligam o relato aos Salmos e à Páscoa.",
                 "interpretation": "A morte é lida como cumprimento, não acidente.",
                 "limits": "As citações são do narrador, não falas dos personagens."},
                {"reference": "Jo 19,31-42", "observation": "Testemunhas confirmam a morte e o sepultamento.",
                 "reasoning": "Sangue e água e o túmulo novo fecham o relato com verificação.",
                 "interpretation": "O evangelho ancora a fé em testemunho ocular.",
                 "limits": "O simbolismo de sangue e água admite leituras diversas."},
            ],
            "alternative_readings": [
                {"reading": "Leitura apenas histórica", "arguments": "Trata o relato como crônica.",
                 "assessment": "Ignora as citações de cumprimento do narrador."}
            ],
        },
        "traditions_and_evidence": [
            {"tradition_or_claim": "Local do Gólgota", "description": "Identificação tradicional.",
             "assessment": "Plausível, sem certeza arqueológica."}
        ],
        "visual_scenes": [
            {"title": "O Gólgota", "description": "Crucificação fora dos muros.", "reference": "Jo 19,17-22"}
        ],
        "original_language_notes": [
            {"language": "greek", "transliteration": "tetelestai",
             "contextual_meaning": "Está consumado/completo.", "references": ["Jo 19,30"]}
        ],
        "text_observations": [
            {"title": "Citações de cumprimento", "content": "Quatro citações explícitas no capítulo.",
             "references": ["Jo 19,24", "Jo 19,36"]}
        ],
        "historical_context": [
            {"title": "Crucificação romana", "content": "Pena reservada a não cidadãos e rebeldes.",
             "confidence": "estabelecido"}
        ],
        "structure": [
            {"title": "Julgamento", "reference": "Jo 19,1-16", "explanation": "Jesus diante de Pilatos."},
            {"title": "Crucificação", "reference": "Jo 19,17-30", "explanation": "Morte e cumprimento."},
            {"title": "Sepultamento", "reference": "Jo 19,31-42", "explanation": "Testemunho e túmulo."},
        ],
        "characters": [
            {"name": "Pilatos", "role": "Governador romano", "notes": "Declara inocência e entrega Jesus."}
        ],
        "theological_topics": [
            {"topic": "Cumprimento das Escrituras",
             "interpretations": [{"position": "Leitura joanina", "explanation": "A paixão cumpre Salmos e Páscoa."}]}
        ],
        "cross_references": [
            {"reference": "Sl 22,18", "relationship": "Vestes repartidas por sorte."}
        ],
        "pastoral_reflections": ["A entrega de Jesus sustenta a confiança de quem sofre injustiça."],
        "limitations": ["A cronologia joanina da Páscoa difere da dos sinóticos."],
        "sources_to_verify": ["Comentário de João para a cronologia da última ceia."],
        "near_context": {
            "preceding_events": [{"reference": "Jo 18,1-11", "event": "Prisão no jardim.",
                                  "connection": "Leva ao julgamento de Jo 19."}],
            "later_developments": [{"reference": "Jo 20,1-10", "development": "Túmulo vazio.",
                                    "connection": "Segue o sepultamento de Jo 19,42."}],
            "character_trajectories": [],
            "narrative_echoes": [],
        },
        "geography": [
            {"place_name": "Gólgota", "reference": "Jo 19,17", "note": "Fora dos muros de Jerusalém."}
        ],
    }


def test_complete_study_passes_gate():
    study = complete_study()
    assert completeness_gate(study) == []
    report = completeness_report(study)
    assert report.passed
    assert not report.is_hard_failure
    assert report.hard_failures == []
    assert report.warnings == []


def test_gate_rejects_thesis_equal_to_summary():
    study = complete_study()
    # Igualdade mesmo com caixa/acentos/pontuação diferentes.
    study["exegetical_analysis"]["main_thesis"] = study["summary"].upper().replace(".", "!")
    report = completeness_report(study)
    assert report.is_hard_failure
    assert any("idêntica ao resumo" in problem for problem in report.hard_failures)


def test_gate_rejects_empty_synthesis():
    study = complete_study()
    study["interpretive_context"] = {key: "" for key in study["interpretive_context"]}
    report = completeness_report(study)
    assert report.is_hard_failure
    assert any("Síntese vazia" in problem for problem in report.hard_failures)


def test_gate_rejects_generic_central_question():
    study = complete_study()
    study["exegetical_analysis"]["central_question"] = (
        "Qual é a mensagem central do trecho em seu contexto?"
    )
    report = completeness_report(study)
    assert report.is_hard_failure
    assert any("genérica" in problem for problem in report.hard_failures)


def test_gate_rejects_too_short_central_question():
    study = complete_study()
    study["exegetical_analysis"]["central_question"] = "O que é isso?"
    report = completeness_report(study)
    assert report.is_hard_failure
    assert any("curta demais" in problem for problem in report.hard_failures)


@pytest.mark.parametrize("mutate", [
    lambda s: s.update(title=""),
    lambda s: s.update(summary="   "),
    lambda s: s["exegetical_analysis"].update(central_question=""),
    lambda s: s["exegetical_analysis"].update(main_thesis=""),
    lambda s: s["exegetical_analysis"].update(development=[]),
    lambda s: s.update(exegetical_analysis={}),
])
def test_gate_rejects_empty_essential_fields(mutate):
    study = complete_study()
    mutate(study)
    report = completeness_report(study)
    assert report.is_hard_failure
    assert any("essencial" in problem for problem in report.hard_failures)


def test_gate_warns_when_many_fields_empty_but_essentials_present():
    study = complete_study()
    for field_name in (
        "subtitle", "visual_purpose", "historical_interpretations",
        "traditions_and_evidence", "visual_scenes", "original_language_notes",
        "text_observations", "historical_context", "characters",
        "theological_topics", "geography",
    ):
        study[field_name] = [] if isinstance(study[field_name], list) else ""
    report = completeness_report(study)
    assert report.passed  # aviso não reprova
    assert any("campos vazios" in warning for warning in report.warnings)
    assert completeness_gate(study) == report.problems


def test_gate_rejects_invalid_study():
    assert completeness_report(None).is_hard_failure
    assert completeness_report({}).is_hard_failure
    assert completeness_gate("não é um estudo")
