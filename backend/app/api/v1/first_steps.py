"""Trilha Primeiros Passos — novos convertidos, área separada.

Não é faixa etária nem estudo aprofundado: são 10 passos em ordem, em
linguagem adulta simples, sem exegese nem textos originais. Ler a
trilha é público; marcar o passo como feito é do usuário logado, sem
nota nem ranking. O prompt de geração da trilha é próprio e separado
dos prompts de estudo adulto/jovem/infantil, que não mudam.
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
from app.services.bible.first_steps import (
    STEPS, STEPS_BY_NUMBER, TOTAL_STEPS, build_first_steps_prompt,
)

router = APIRouter(prefix="/first-steps", tags=["Trilha Primeiros Passos"])


def _optional_user(credentials, db):
    if credentials is None:
        return None
    try:
        user = get_current_user(credentials, db)
    except HTTPException:
        return None
    return user if user.get("approval_status") != "rejected" else None


def _studies_by_step(db: Session) -> dict[int, list[dict]]:
    """Estudo aprofundado adulto publicado que cruza a passagem do passo."""
    rows = db.execute(text("""
        SELECT s.id, s.title, s.passage_label,
               b.canonical_order AS book_order,
               sp.chapter_start, sp.chapter_end
        FROM shared_studies s
        JOIN study_passages sp ON sp.study_id = s.id
        JOIN bible_books b ON b.id = sp.book_id
        WHERE s.status = 'published' AND s.visibility = 'shared'
          AND s.deleted_at IS NULL
        ORDER BY b.canonical_order, sp.chapter_start, s.id
    """)).mappings().all()
    by_step: dict[int, list[dict]] = {}
    seen: set[tuple[int, int]] = set()
    for entry in STEPS:
        for row in rows:
            if row["book_order"] != entry["book_order"]:
                continue
            if row["chapter_end"] < entry["chapter_start"]:
                continue
            if row["chapter_start"] > entry["chapter_end"]:
                continue
            key = (entry["step"], row["id"])
            if key in seen:
                continue
            seen.add(key)
            by_step.setdefault(entry["step"], []).append({
                "id": row["id"],
                "title": row["title"],
                "passage_label": row["passage_label"],
            })
    return by_step


@router.get("")
def get_first_steps(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """Os 10 passos com conteúdo, estudos ligados e progresso de quem lê."""
    user = _optional_user(credentials, db)
    contents = {
        row["step"]: row for row in db.execute(text(
            "SELECT step, objective, introduction, practical_truth, "
            "weekly_practice, questions FROM first_steps_content")
        ).mappings().all()
    }
    completed: set[int] = set()
    if user is not None:
        completed = set(db.execute(text(
            "SELECT step FROM first_steps_progress WHERE user_id = :user"),
            {"user": user["id"]}).scalars().all())
    studies = _studies_by_step(db)
    steps = []
    for entry in STEPS:
        content = contents.get(entry["step"])
        steps.append({
            **entry,
            "objective": content["objective"] if content else None,
            "introduction": content["introduction"] if content else None,
            "practical_truth": content["practical_truth"] if content else None,
            "weekly_practice": content["weekly_practice"] if content else None,
            "questions": list(content["questions"] or []) if content else [],
            "has_content": content is not None,
            "studies": studies.get(entry["step"], []),
            "completed": entry["step"] in completed,
        })
    next_step = next((s["step"] for s in steps if not s["completed"]), None)
    return {
        "total_steps": TOTAL_STEPS,
        "steps_with_content": len(contents),
        "completed_count": len(completed),
        "next_step": next_step,
        "logged_in": user is not None,
        "steps": steps,
    }


class ProgressPayload(BaseModel):
    completed: bool


@router.put("/steps/{step}/progress")
def set_step_progress(step: int, payload: ProgressPayload,
                      user=Depends(get_reader_user),
                      db: Session = Depends(get_db)):
    """Marca (ou desmarca) o passo como feito, só no progresso de quem lê."""
    if step not in STEPS_BY_NUMBER:
        raise HTTPException(404, "Passo fora da trilha Primeiros Passos.")
    if payload.completed:
        db.execute(text("""
            INSERT INTO first_steps_progress (user_id, step)
            VALUES (:user, :step)
            ON CONFLICT (user_id, step) DO NOTHING
        """), {"user": user["id"], "step": step})
    else:
        db.execute(text(
            "DELETE FROM first_steps_progress "
            "WHERE user_id = :user AND step = :step"),
            {"user": user["id"], "step": step})
    db.commit()
    completed_count = db.execute(text(
        "SELECT COUNT(*) FROM first_steps_progress WHERE user_id = :user"),
        {"user": user["id"]}).scalar_one()
    return {"step": step, "completed": payload.completed,
            "completed_count": completed_count}


@router.get("/steps/{step}/prompt")
def get_step_prompt(step: int,
                    user=Depends(require_permission("studies.manage"))):
    """Prompt separado da trilha para gerar o passo numa IA externa.

    Editorial apenas. Não altera nem reaproveita os prompts de estudo
    adulto/jovem/infantil.
    """
    if step not in STEPS_BY_NUMBER:
        raise HTTPException(404, "Passo fora da trilha Primeiros Passos.")
    return build_first_steps_prompt(step)


class StepContentPayload(BaseModel):
    objective: str = Field(min_length=1, max_length=600)
    introduction: str = Field(min_length=1, max_length=4000)
    practical_truth: str = Field(min_length=1, max_length=1000)
    weekly_practice: str = Field(min_length=1, max_length=1000)
    questions: list[str] = Field(default_factory=list, max_length=5)


@router.put("/steps/{step}/content")
def set_step_content(step: int, payload: StepContentPayload,
                     user=Depends(require_permission("studies.manage")),
                     db: Session = Depends(get_db)):
    """Alimenta/edita o conteúdo de um passo (manutenção editorial)."""
    if step not in STEPS_BY_NUMBER:
        raise HTTPException(404, "Passo fora da trilha Primeiros Passos.")
    questions = [q.strip() for q in payload.questions if q.strip()]
    db.execute(text("""
        INSERT INTO first_steps_content
            (step, objective, introduction, practical_truth,
             weekly_practice, questions, updated_by)
        VALUES (:step, :objective, :introduction, :truth,
                :practice, :questions, :user)
        ON CONFLICT (step) DO UPDATE SET
            objective = EXCLUDED.objective,
            introduction = EXCLUDED.introduction,
            practical_truth = EXCLUDED.practical_truth,
            weekly_practice = EXCLUDED.weekly_practice,
            questions = EXCLUDED.questions,
            updated_by = EXCLUDED.updated_by, updated_at = NOW()
    """), {"step": step, "objective": payload.objective.strip(),
           "introduction": payload.introduction.strip(),
           "truth": payload.practical_truth.strip(),
           "practice": payload.weekly_practice.strip(),
           "questions": questions, "user": user["id"]})
    db.commit()
    return {"step": step, "has_content": True}
