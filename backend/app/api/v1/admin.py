from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import require_permission
from app.db.session import get_db
from app.schemas.library import ApprovalRequest, RoleAssignmentRequest, SpecialtyAssignmentRequest
from app.services.accounts import (
    audience_for_date_of_birth,
    audit_account_event,
    issue_password_reset_token,
    reset_path,
)

router = APIRouter(prefix="/admin", tags=["Administração"])


@router.get("/users")
def list_users(user=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT u.id, u.email, u.display_name, u.is_active, u.approval_status, u.created_at,
               u.date_of_birth,
               (SELECT max(l.created_at) FROM account_access_logs l
                 WHERE l.user_id = u.id AND l.event = 'login_success') AS last_login_at,
               COALESCE(array_agg(DISTINCT r.slug) FILTER (WHERE r.slug IS NOT NULL), '{}') AS roles
        FROM app_users u LEFT JOIN user_roles ur ON ur.user_id=u.id
        LEFT JOIN roles r ON r.id=ur.role_id
        GROUP BY u.id ORDER BY u.created_at DESC
    """)).mappings().all()
    # O administrador vê só a faixa calculada, nunca a data de nascimento.
    result = []
    for row in rows:
        item = dict(row)
        item["audience_age_group"] = audience_for_date_of_birth(item.pop("date_of_birth"))
        result.append(item)
    return result


@router.post("/users/{user_id}/password-reset-link")
def create_password_reset_link(user_id: int, response: Response,
                               actor=Depends(require_permission("users.manage_roles")),
                               db: Session = Depends(get_db)):
    """Gera link de redefinição de uso único para entregar à pessoa.

    Funciona sem SMTP: o administrador copia o link e entrega pelo canal
    que já usa com a pessoa. Gerar um novo revoga o anterior. A auditoria
    registra quem gerou e para quem, nunca o token.
    """
    response.headers["Cache-Control"] = "no-store"
    target = db.execute(text("""
        SELECT u.id, u.display_name, u.is_active,
               EXISTS (SELECT 1 FROM user_roles ur JOIN roles r ON r.id = ur.role_id
                       WHERE ur.user_id = u.id AND r.slug = 'superadmin') AS is_superadmin
        FROM app_users u WHERE u.id = :id
    """), {"id": user_id}).mappings().first()
    if not target:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    if target["is_superadmin"] and "superadmin" not in actor["roles"]:
        raise HTTPException(status_code=403, detail="Somente um administrador geral pode gerar link para outro administrador geral.")
    if not target["is_active"]:
        raise HTTPException(status_code=409, detail="Esta conta está desativada; reative antes de gerar o link.")
    valid_minutes = settings.admin_password_reset_token_minutes
    token, expires_at = issue_password_reset_token(
        db, user_id, source="admin", created_by_user_id=actor["id"],
        valid_minutes=valid_minutes, secret_key=settings.secret_key)
    audit_account_event(db, actor["id"], "user.password_reset_link_created", user_id,
                        {"source": "admin", "expires_at": expires_at.isoformat()})
    db.commit()
    return {
        "user_id": user_id,
        "display_name": target["display_name"],
        "reset_path": reset_path(token),
        "expires_at": expires_at.isoformat(),
        "valid_minutes": valid_minutes,
        "message": "Link de uso único gerado. Entregue só à pessoa dona da conta; gerar outro link invalida este.",
    }


@router.post("/users/{user_id}/roles")
def assign_role(user_id: int, payload: RoleAssignmentRequest, actor=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    role = db.execute(text("SELECT id, slug FROM roles WHERE slug=:slug"), {"slug": payload.role_slug}).mappings().first()
    target = db.execute(text("SELECT id FROM app_users WHERE id=:id"), {"id": user_id}).first()
    if not role or not target:
        raise HTTPException(status_code=404, detail="Usuário ou papel não encontrado.")
    if role["slug"] == "superadmin" and "superadmin" not in actor["roles"]:
        raise HTTPException(status_code=403, detail="Somente um administrador geral pode conceder esse papel.")
    db.execute(text("INSERT INTO user_roles (user_id, role_id, assigned_by) VALUES (:user, :role, :actor) ON CONFLICT DO NOTHING"),
               {"user": user_id, "role": role["id"], "actor": actor["id"]})
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor, 'user.role_assigned', 'app_user', :entity, jsonb_build_object('role', CAST(:role AS text)))"),
               {"actor": actor["id"], "entity": str(user_id), "role": payload.role_slug})
    db.commit()
    return {"user_id": user_id, "role": payload.role_slug, "assigned": True}


@router.post("/users/{user_id}/specialties")
def assign_specialty(user_id: int, payload: SpecialtyAssignmentRequest, actor=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    specialty = db.execute(text("SELECT id, slug FROM reviewer_specialties WHERE slug=:slug"), {"slug": payload.specialty_slug}).mappings().first()
    if not specialty or not db.execute(text("SELECT 1 FROM app_users WHERE id=:id"), {"id": user_id}).first():
        raise HTTPException(status_code=404, detail="Usuário ou especialidade não encontrado.")
    is_reviewer = db.execute(text("SELECT EXISTS(SELECT 1 FROM user_roles ur JOIN roles r ON r.id=ur.role_id WHERE ur.user_id=:user AND r.slug IN ('reviewer','editor_admin','superadmin'))"), {"user": user_id}).scalar_one()
    if not is_reviewer:
        raise HTTPException(status_code=409, detail="Atribua primeiro o papel de revisor ao usuário.")
    db.execute(text("INSERT INTO user_specialties (user_id, specialty_id, assigned_by) VALUES (:user, :specialty, :actor) ON CONFLICT DO NOTHING"),
               {"user": user_id, "specialty": specialty["id"], "actor": actor["id"]})
    db.commit()
    return {"user_id": user_id, "specialty": payload.specialty_slug, "assigned": True}


@router.get("/roles")
def list_roles(user=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT slug, name, description FROM roles ORDER BY id")).mappings().all()
    return [dict(row) for row in rows]


@router.get("/specialties")
def list_specialties(user=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT slug, name, description FROM reviewer_specialties ORDER BY name")).mappings().all()
    return [dict(row) for row in rows]


@router.get("/suggestions")
def list_suggestions(user=Depends(require_permission("studies.manage")), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT scs.id, scs.study_id, s.title, scs.suggestion, scs.status,
               u.display_name AS suggested_by, scs.created_at
        FROM study_change_suggestions scs
        JOIN shared_studies s ON s.id=scs.study_id
        JOIN app_users u ON u.id=scs.suggested_by
        WHERE scs.status='pending'
        ORDER BY scs.created_at ASC
    """)).mappings().all()
    return [dict(row) for row in rows]


@router.post("/suggestions/{suggestion_id}/decision")
def decide_suggestion(suggestion_id: int, decision: str, user=Depends(require_permission("studies.manage")), db: Session = Depends(get_db)):
    if decision not in ("accepted", "rejected"):
        raise HTTPException(status_code=422, detail="A decisão deve ser accepted ou rejected.")
    result = db.execute(text("""
        UPDATE study_change_suggestions
        SET status=:decision, reviewed_by=:reviewer, reviewed_at=NOW()
        WHERE id=:id AND status='pending'
        RETURNING id, study_id
    """), {"decision": decision, "reviewer": user["id"], "id": suggestion_id}).mappings().first()
    if not result:
        raise HTTPException(status_code=404, detail="Sugestão pendente não encontrada.")
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor, :action, 'study_change_suggestion', :entity, jsonb_build_object('decision', CAST(:decision AS text)))"),
               {"actor": user["id"], "action": f"study.suggestion_{decision}", "entity": str(suggestion_id), "decision": decision})
    db.commit()
    return {"suggestion_id": suggestion_id, "study_id": result["study_id"], "status": decision}


@router.delete("/users/{user_id}/roles/{role_slug}")
def revoke_role(user_id: int, role_slug: str, actor=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    if role_slug == "superadmin":
        count = db.execute(text("SELECT count(*) FROM user_roles ur JOIN roles r ON r.id=ur.role_id WHERE r.slug='superadmin'")).scalar_one()
        if count <= 1:
            raise HTTPException(status_code=409, detail="Não é permitido remover o último administrador geral.")
    result = db.execute(text("""
        DELETE FROM user_roles ur USING roles r
        WHERE ur.role_id=r.id AND ur.user_id=:user AND r.slug=:role
        RETURNING ur.user_id
    """), {"user": user_id, "role": role_slug}).first()
    if not result:
        raise HTTPException(status_code=404, detail="Atribuição de papel não encontrada.")
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor, 'user.role_revoked', 'app_user', :entity, jsonb_build_object('role', CAST(:role AS text)))"),
               {"actor": actor["id"], "entity": str(user_id), "role": role_slug})
    db.commit()
    return {"user_id": user_id, "role": role_slug, "revoked": True}


@router.delete("/users/{user_id}/specialties/{specialty_slug}")
def revoke_specialty(user_id: int, specialty_slug: str, actor=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    result = db.execute(text("""
        DELETE FROM user_specialties us USING reviewer_specialties rs
        WHERE us.specialty_id=rs.id AND us.user_id=:user AND rs.slug=:specialty
        RETURNING us.user_id
    """), {"user": user_id, "specialty": specialty_slug}).first()
    if not result:
        raise HTTPException(status_code=404, detail="Atribuição de especialidade não encontrada.")
    db.commit()
    return {"user_id": user_id, "specialty": specialty_slug, "revoked": True}


@router.get("/review-queue")
def review_queue(user=Depends(require_permission("studies.review")), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, s.updated_at,
               sr.id AS revision_id, sr.version_number, sr.content
        FROM shared_studies s
        JOIN LATERAL (
            SELECT id, version_number, content FROM study_revisions
            WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1
        ) sr ON TRUE
        WHERE s.status='in_review'
        ORDER BY s.updated_at ASC
    """)).mappings().all()
    return [dict(row) for row in rows]


@router.get("/users/pending")
def list_pending_users(user=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT id, email, display_name, approval_status, created_at
        FROM app_users WHERE approval_status='pending'
        ORDER BY created_at ASC
    """)).mappings().all()
    return [dict(row) for row in rows]


@router.post("/users/{user_id}/approval")
def decide_approval(user_id: int, payload: ApprovalRequest, actor=Depends(require_permission("users.manage_roles")), db: Session = Depends(get_db)):
    target = db.execute(text("SELECT id, approval_status FROM app_users WHERE id=:id FOR UPDATE"), {"id": user_id}).mappings().first()
    if not target:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    if payload.decision == "rejected" and target["approval_status"] != "pending":
        raise HTTPException(status_code=409, detail="Só é possível recusar um cadastro que está aguardando aprovação.")
    if payload.decision == "approved" and target["approval_status"] == "approved":
        raise HTTPException(status_code=409, detail="Este cadastro já foi aprovado.")
    role = None
    if payload.decision == "approved":
        role = db.execute(text("SELECT id, slug FROM roles WHERE slug=:slug"), {"slug": payload.role_slug}).mappings().first()
        if not role:
            raise HTTPException(status_code=404, detail="Papel não encontrado.")
        if role["slug"] == "superadmin" and "superadmin" not in actor["roles"]:
            raise HTTPException(status_code=403, detail="Somente um administrador geral pode conceder esse papel.")
    db.execute(text("""
        UPDATE app_users SET approval_status=:decision,
               approval_decided_by=:actor, approval_decided_at=NOW(), updated_at=NOW()
        WHERE id=:id
    """), {"decision": payload.decision, "actor": actor["id"], "id": user_id})
    if role:
        db.execute(text("INSERT INTO user_roles (user_id, role_id, assigned_by) VALUES (:user, :role, :actor) ON CONFLICT DO NOTHING"),
                   {"user": user_id, "role": role["id"], "actor": actor["id"]})
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor, :action, 'app_user', :entity, jsonb_build_object('role', CAST(:role AS text)))"),
               {"actor": actor["id"], "action": f"user.approval_{payload.decision}", "entity": str(user_id),
                "role": payload.role_slug if role else None})
    db.commit()
    return {"user_id": user_id, "approval_status": payload.decision,
            "role": payload.role_slug if role else None}


@router.get("/access-logs")
def list_access_logs(
    event: str | None = Query(default=None, max_length=40),
    search: str | None = Query(default=None, max_length=160),
    limit: int = Query(default=100, ge=1, le=200),
    user=Depends(require_permission("users.manage_roles")),
    db: Session = Depends(get_db),
):
    """Log de acesso às contas, só para quem administra usuários.

    Mostra quem, o evento e quando, com IP mascarado e aparelho resumido.
    Nunca expõe data de nascimento, senha, token nem e-mail digitado em
    tentativa falha (isso nem é guardado). Retenção de 180 dias.
    """
    allowed = {"registered", "login_success", "login_failed",
               "password_reset_completed"}
    if event is not None and event not in allowed:
        raise HTTPException(status_code=422, detail="Evento de acesso inválido.")
    rows = db.execute(text("""
        SELECT l.id, l.user_id, u.display_name, u.email, l.event,
               l.ip_masked, l.device_summary, l.created_at
        FROM account_access_logs l
        JOIN app_users u ON u.id = l.user_id
        WHERE l.created_at >= NOW() - make_interval(days => 180)
          AND (CAST(:event AS text) IS NULL OR l.event = :event)
          AND (CAST(:search AS text) IS NULL
               OR lower(u.display_name) LIKE :pattern
               OR lower(u.email) LIKE :pattern)
        ORDER BY l.created_at DESC, l.id DESC
        LIMIT :limit
    """), {"event": event,
           "search": search.strip() if search and search.strip() else None,
           "pattern": f"%{search.strip().lower()}%" if search and search.strip() else None,
           "limit": limit}).mappings().all()
    return {"retention_days": 180, "items": [dict(row) for row in rows]}
