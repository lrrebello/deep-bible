"""Plano de leitura da Bíblia em 365 dias — área separada dos estudos.

A divisão dos dias nasce do código (services/bible/reading_plan.py):
sequencial, respeitando os livros, sem geração nenhuma. O conteúdo de
cada dia (breve introdução e verdades práticas) mora em ``reading_plan_day_content``
e entra em lotes à frente do uso; dia sem conteúdo ainda mostra a
passagem e o estudo profundo publicado que cruza aqueles capítulos,
quando houver. Ler o plano é público; marcar o dia como lido é do
usuário logado (conta aguardando aprovação também marca, como lê tudo).
Alimentar o conteúdo dos próximos lotes é manutenção editorial
(``studies.manage``), sem precisar de atualização do sistema.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import (
    bearer_scheme, get_current_user, get_reader_user, require_permission,
)
from app.db.session import get_db
from app.services.accounts import audience_for_date_of_birth
from app.services.bible.reading_plan import PLAN, PLAN_BY_DAY, TOTAL_DAYS

router = APIRouter(prefix="/reading-plan", tags=["Plano de leitura 365 dias"])

# Faixa do estudo publicado, mesma leitura da biblioteca: o campo mora
# no conteúdo da revisão publicada; estudo antigo sem o campo é adulto.
_AUDIENCE_SQL = """
    CASE lower(COALESCE(NULLIF(sr.content->>'audience_age_group', ''),
                        NULLIF(sr.content#>>'{generation_metadata,audience_age_group}', ''),
                        'adult'))
        WHEN 'child' THEN 'child' WHEN 'crianca' THEN 'child'
        WHEN 'criança' THEN 'child' WHEN 'infantil' THEN 'child'
        WHEN 'youth' THEN 'youth' WHEN 'jovem' THEN 'youth'
        WHEN 'jovens' THEN 'youth'
        ELSE 'adult'
    END
"""


def _optional_user(credentials, db):
    """Usuário logado que pode ler, ou None para visitante/sessão inválida."""
    if credentials is None:
        return None
    try:
        user = get_current_user(credentials, db)
    except HTTPException:
        return None
    return user if user.get("approval_status") != "rejected" else None


def _studies_by_day(db: Session, audience: str | None = None) -> dict[int, list[dict]]:
    """Estudos publicados cuja passagem cruza os capítulos de cada dia.

    Quem está logado e informou a data de nascimento vê só os estudos
    da própria faixa etária (criança/jovem/adulto): sem isso, um dia de
    quatro capítulos mostrava os três estudos de cada capítulo e a tela
    enchia. Visitante, e conta sem data de nascimento, vê todos.
    """
    rows = db.execute(text(f"""
        SELECT s.id, s.title, s.passage_label,
               ({_AUDIENCE_SQL}) AS audience_age_group,
               b.canonical_order AS book_order,
               sp.chapter_start, sp.chapter_end
        FROM shared_studies s
        JOIN study_passages sp ON sp.study_id = s.id
        JOIN bible_books b ON b.id = sp.book_id
        LEFT JOIN LATERAL (
            SELECT content FROM study_revisions
            WHERE study_id = s.id
              AND id = COALESCE(s.published_revision_id,
                                (SELECT id FROM study_revisions
                                 WHERE study_id = s.id
                                 ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.status = 'published' AND s.visibility = 'shared'
          AND s.deleted_at IS NULL
        ORDER BY b.canonical_order, sp.chapter_start, s.id
    """)).mappings().all()
    by_day: dict[int, list[dict]] = {}
    seen: set[tuple[int, int]] = set()
    for entry in PLAN:
        for row in rows:
            if row["book_order"] != entry["book_order"]:
                continue
            if row["chapter_end"] < entry["chapter_start"]:
                continue
            if row["chapter_start"] > entry["chapter_end"]:
                continue
            key = (entry["day"], row["id"])
            if key in seen:
                continue
            if audience and row["audience_age_group"] != audience:
                continue
            seen.add(key)
            by_day.setdefault(entry["day"], []).append({
                "id": row["id"],
                "title": row["title"],
                "passage_label": row["passage_label"],
                "audience_age_group": row["audience_age_group"],
            })
    return by_day


def _day_payload(entry: dict, content, studies: list[dict],
                 completed: bool) -> dict:
    truths = list(content["practical_truths"] or []) if content else []
    if content and not truths and content["reflection"]:
        truths = [content["reflection"]]
    return {
        **entry,
        "title": content["title"] if content else None,
        # summary/reflection ficam como compatibilidade; a tela usa
        # introduction + practical_truths.
        "summary": content["summary"] if content else None,
        "introduction": content["summary"] if content else None,
        "reflection": content["reflection"] if content else None,
        "practical_truths": truths,
        "has_content": content is not None,
        "studies": studies,
        "completed": completed,
    }


@router.get("")
def get_reading_plan(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """Os 365 dias com conteúdo, estudos ligados e progresso de quem lê."""
    user = _optional_user(credentials, db)
    contents = {
        row["day"]: row for row in db.execute(text(
            "SELECT day, title, summary, reflection, practical_truths "
            "FROM reading_plan_day_content")).mappings().all()
    }
    completed_days: set[int] = set()
    if user is not None:
        completed_days = set(db.execute(text(
            "SELECT day FROM reading_plan_progress WHERE user_id = :user"),
            {"user": user["id"]}).scalars().all())
    audience = (audience_for_date_of_birth(user.get("date_of_birth"))
                if user is not None else None)
    studies = _studies_by_day(db, audience)
    days = [
        _day_payload(entry, contents.get(entry["day"]),
                     studies.get(entry["day"], []),
                     entry["day"] in completed_days)
        for entry in PLAN
    ]
    next_day = next((d["day"] for d in days if not d["completed"]), None)
    return {
        "total_days": TOTAL_DAYS,
        "days_with_content": len(contents),
        "completed_count": len(completed_days),
        "next_day": next_day,
        "logged_in": user is not None,
        "audience_age_group": audience,
        "days": days,
    }


class ProgressPayload(BaseModel):
    completed: bool


@router.put("/days/{day}/progress")
def set_day_progress(day: int, payload: ProgressPayload,
                     user=Depends(get_reader_user),
                     db: Session = Depends(get_db)):
    """Marca (ou desmarca) o dia como lido, só no progresso de quem lê."""
    if day not in PLAN_BY_DAY:
        raise HTTPException(404, "Dia fora do plano de 365 dias.")
    if payload.completed:
        db.execute(text("""
            INSERT INTO reading_plan_progress (user_id, day)
            VALUES (:user, :day)
            ON CONFLICT (user_id, day) DO NOTHING
        """), {"user": user["id"], "day": day})
    else:
        db.execute(text(
            "DELETE FROM reading_plan_progress "
            "WHERE user_id = :user AND day = :day"),
            {"user": user["id"], "day": day})
    db.commit()
    completed_count = db.execute(text(
        "SELECT COUNT(*) FROM reading_plan_progress WHERE user_id = :user"),
        {"user": user["id"]}).scalar_one()
    return {"day": day, "completed": payload.completed,
            "completed_count": completed_count}


class DayContentPayload(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    # Formato atual: breve introdução + verdades práticas. summary e
    # reflection seguem aceitos para lotes antigos.
    introduction: str | None = Field(default=None, max_length=4000)
    practical_truths: list[str] = Field(default_factory=list, max_length=5)
    summary: str | None = Field(default=None, max_length=4000)
    reflection: str | None = Field(default=None, max_length=2000)


@router.put("/days/{day}/content")
def set_day_content(day: int, payload: DayContentPayload,
                    user=Depends(require_permission("studies.manage")),
                    db: Session = Depends(get_db)):
    """Alimenta introdução e verdades práticas de um dia (lotes à frente)."""
    if day not in PLAN_BY_DAY:
        raise HTTPException(404, "Dia fora do plano de 365 dias.")
    introduction = (payload.introduction or payload.summary or "").strip()
    truths = [t.strip() for t in payload.practical_truths if t.strip()]
    if not truths and payload.reflection:
        truths = [payload.reflection.strip()]
    if not introduction or not truths:
        raise HTTPException(
            422, "Informe a breve introdução e ao menos uma verdade prática.")
    db.execute(text("""
        INSERT INTO reading_plan_day_content
            (day, title, summary, reflection, practical_truths, updated_by)
        VALUES (:day, :title, :summary, :reflection, :truths, :user)
        ON CONFLICT (day) DO UPDATE SET
            title = EXCLUDED.title, summary = EXCLUDED.summary,
            reflection = EXCLUDED.reflection,
            practical_truths = EXCLUDED.practical_truths,
            updated_by = EXCLUDED.updated_by, updated_at = NOW()
    """), {"day": day, "title": payload.title.strip(),
           "summary": introduction, "reflection": truths[0],
           "truths": truths, "user": user["id"]})
    db.commit()
    return {"day": day, "reference": PLAN_BY_DAY[day]["reference"],
            "has_content": True}
