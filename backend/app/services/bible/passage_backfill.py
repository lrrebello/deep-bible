"""Backfill idempotente de ``study_passages`` para estudos legados.

Estudos importados antes de a importação gravar a passagem estruturada
ficaram só com o rótulo em texto ("Gênesis 2"). Sem linha em
``study_passages``, a ordem bíblica da biblioteca os jogava para o fim
(NULLS LAST), depois de João — foi o caso do Gênesis 2 adulto.

Este backfill deriva a passagem do conteúdo estruturado do JSON ou do
rótulo, com o mesmo parser do texto base, e insere a linha que falta.
Não toca no conteúdo publicado, não inventa passagem quando o rótulo não
identifica uma única, e rodar de novo não duplica nada.
"""
from sqlalchemy import text

from app.services.bible.passage import parse_passage_label, structured_passage


def derive_study_passage(content, passage_label, books):
    """Passagem estruturada do conteúdo ou do rótulo; None sem certeza."""
    content = content if isinstance(content, dict) else {}
    return structured_passage(content, books) or parse_passage_label(
        passage_label or content.get("passage_label"), books)


def backfill_study_passages(db) -> int:
    """Insere study_passages para estudos sem nenhuma; devolve quantos.

    O chamador decide o commit. Idempotente: estudo que já tem passagem
    nem entra na consulta, e o INSERT usa ON CONFLICT DO NOTHING.
    """
    books = [dict(r) for r in db.execute(text(
        "SELECT id, name, abbreviation, testament, canonical_order, chapter_count "
        "FROM bible_books ORDER BY canonical_order")).mappings().all()]
    if not books:
        return 0
    rows = db.execute(text("""
        SELECT s.id, s.passage_label, sr.content
        FROM shared_studies s
        LEFT JOIN LATERAL (
            SELECT content FROM study_revisions
            WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.deleted_at IS NULL
          AND NOT EXISTS (SELECT 1 FROM study_passages sp WHERE sp.study_id=s.id)
    """)).mappings().all()
    inserted = 0
    for row in rows:
        passage = derive_study_passage(row["content"], row["passage_label"], books)
        if not passage or not passage.get("book_id"):
            continue
        result = db.execute(text("""
            INSERT INTO study_passages
                (study_id, book_id, chapter_start, verse_start,
                 chapter_end, verse_end, position)
            VALUES (:study, :book, :cs, :vs, :ce, :ve, 1)
            ON CONFLICT (study_id, position) DO NOTHING
        """), {"study": row["id"], "book": passage["book_id"],
               "cs": passage["chapter_start"],
               "vs": passage.get("verse_start") or 1,
               "ce": passage["chapter_end"],
               "ve": passage.get("verse_end") or 999})
        inserted += result.rowcount or 0
    return inserted
