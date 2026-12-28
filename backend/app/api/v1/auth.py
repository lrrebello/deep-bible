from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import login_limiter, password_reset_limiter, register_limiter
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.db.session import get_db
from app.schemas.accounts import (
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.services.access_log import record_access_event
from app.services.accounts import (
    audience_for_date_of_birth,
    audit_account_event,
    hash_reset_token,
    issue_password_reset_token,
    public_reset_url,
    send_password_reset_email,
    smtp_configured,
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])

# Hash descartável para o login gastar o mesmo tempo com e-mail inexistente
# (não revelar por temporização se a conta existe).
_DUMMY_PASSWORD_HASH = hash_password("conta-inexistente-temporizacao")

_FORGOT_MESSAGE = (
    "Se houver uma conta com esse e-mail, você receberá as instruções para "
    "redefinir a senha. Se não chegar nada, confira a caixa de spam ou fale "
    "com o administrador, que também pode gerar um link para você."
)


def _client_ip(request: Request) -> str:
    # IP da conexão direta. X-Forwarded-For é falsificável sem proxy
    # confiável configurado, então não é usado para o limite.
    return request.client.host if request.client else "desconhecido"


def _too_many(retry_after: int, message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=message,
        headers={"Retry-After": str(retry_after)},
    )


def _public_user(row, roles) -> dict:
    """Dados do próprio usuário (login, cadastro e /me).

    Inclui a data de nascimento e a faixa calculada só para a própria
    pessoa; listas de terceiros/admin nunca usam este formato.
    """
    date_of_birth = row.get("date_of_birth") if hasattr(row, "get") else None
    return {
        "id": row["id"],
        "email": row["email"],
        "display_name": row["display_name"],
        "approval_status": row["approval_status"],
        "roles": list(roles),
        "date_of_birth": date_of_birth.isoformat() if date_of_birth else None,
        "audience_age_group": audience_for_date_of_birth(date_of_birth),
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    key = f"register:{_client_ip(request)}"
    window = settings.auth_register_window_minutes * 60
    retry = register_limiter.retry_after(key, settings.auth_register_max_attempts, window)
    if retry:
        raise _too_many(retry, "Muitas tentativas de cadastro. Aguarde alguns minutos e tente novamente.")
    register_limiter.record(key, window)
    email = payload.email.lower().strip()
    exists = db.execute(text("SELECT 1 FROM app_users WHERE lower(email)=:email"), {"email": email}).first()
    if exists:
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    row = db.execute(text("""
        INSERT INTO app_users (email, display_name, password_hash, approval_status, date_of_birth)
        VALUES (:email, :display_name, :password_hash, 'pending', :date_of_birth)
        RETURNING id, email, display_name, approval_status, date_of_birth, token_version
    """), {"email": email, "display_name": payload.display_name.strip(),
           "password_hash": hash_password(payload.password),
           "date_of_birth": payload.date_of_birth}).mappings().one()
    record_access_event(db, row["id"], "registered", request)
    db.commit()
    # Cadastro novo nasce pendente: sem papel e sem geração até o
    # administrador aprovar. O token permite ler o publicado e ver o estado.
    return {"access_token": create_access_token(row["id"], row["token_version"]), "token_type": "bearer",
            "message": "Conta criada. Você já pode ler os estudos completos e baixar imagens e PDFs; gerar estudos novos aguarda a aprovação do administrador.",
            "user": _public_user(row, [])}


@router.post("/login")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    # Chave por IP+e-mail: protege a conta sem bloquear todo mundo que
    # compartilha o mesmo IP (ex.: atrás de túnel/proxy).
    key = f"login:{_client_ip(request)}:{email}"
    window = settings.auth_login_window_minutes * 60
    retry = login_limiter.retry_after(key, settings.auth_login_max_failures, window)
    if retry:
        raise _too_many(
            retry,
            "Muitas tentativas de login com senha incorreta. "
            f"Aguarde cerca de {max(1, retry // 60)} minuto(s) e tente novamente.",
        )
    row = db.execute(text("SELECT id, email, display_name, password_hash, is_active, approval_status, date_of_birth, token_version FROM app_users WHERE lower(email)=:email"), {"email": email}).mappings().first()
    stored_hash = row["password_hash"] if row else _DUMMY_PASSWORD_HASH
    if not verify_password(payload.password, stored_hash) or not row:
        login_limiter.record(key, window)
        if row:
            # Só conta existente entra no log; e-mail digitado nunca é guardado.
            record_access_event(db, row["id"], "login_failed", request)
            db.commit()
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")
    if not row["is_active"]:
        record_access_event(db, row["id"], "login_failed", request)
        db.commit()
        raise HTTPException(status_code=403, detail="Esta conta está desativada.")
    login_limiter.clear(key)
    record_access_event(db, row["id"], "login_success", request)
    db.commit()
    roles = db.execute(text("SELECT r.slug FROM roles r JOIN user_roles ur ON ur.role_id=r.id WHERE ur.user_id=:id ORDER BY r.slug"), {"id": row["id"]}).scalars().all()
    return {"access_token": create_access_token(row["id"], row["token_version"]),
            "token_type": "bearer", "user": _public_user(row, roles)}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return _public_user(user, user["roles"])


@router.get("/me/access-logs")
def my_access_logs(user=Depends(get_current_user), db: Session = Depends(get_db)):
    """A própria pessoa vê os acessos recentes da conta dela."""
    rows = db.execute(text("""
        SELECT event, ip_masked, device_summary, created_at
        FROM account_access_logs
        WHERE user_id = :id
          AND created_at >= NOW() - make_interval(days => 180)
        ORDER BY created_at DESC, id DESC
        LIMIT 20
    """), {"id": user["id"]}).mappings().all()
    return [dict(row) for row in rows]


@router.patch("/me")
def update_profile(payload: ProfileUpdateRequest, user=Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """Atualiza nome e/ou data de nascimento da própria conta."""
    fields = payload.model_fields_set
    updates: dict = {}
    if "display_name" in fields:
        if payload.display_name is None or len(payload.display_name.strip()) < 2:
            raise HTTPException(status_code=422, detail="Informe um nome com pelo menos 2 caracteres.")
        updates["display_name"] = payload.display_name.strip()
    if "date_of_birth" in fields:
        updates["date_of_birth"] = payload.date_of_birth  # None apaga a data
    if not updates:
        return _public_user(user, user["roles"])
    assignments = ", ".join(f"{column} = :{column}" for column in updates)
    row = db.execute(text(f"""
        UPDATE app_users SET {assignments}, updated_at = NOW()
        WHERE id = :id
        RETURNING id, email, display_name, approval_status, date_of_birth
    """), {**updates, "id": user["id"]}).mappings().one()
    # Auditoria registra quais campos mudaram, nunca o valor da data.
    audit_account_event(db, user["id"], "user.profile_updated", user["id"],
           {"fields": sorted(updates.keys())})
    db.commit()
    return _public_user(row, user["roles"])


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, request: Request,
                    background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Resposta sempre neutra: não revela se o e-mail tem conta.

    Com SMTP configurado, envia o link por e-mail (em segundo plano, para
    o tempo de resposta não denunciar a conta). Sem SMTP, nada é criado —
    assim ninguém revoga, pedindo aqui, um link que o administrador gerou
    para entregar à pessoa — e a mensagem orienta falar com ele.
    """
    email = payload.email.lower().strip()
    ip = _client_ip(request)
    window = settings.auth_password_reset_window_minutes * 60
    keys = [(f"reset-request:{ip}:{email}", settings.auth_password_reset_max_attempts),
            (f"reset-request-ip:{ip}", settings.auth_password_reset_max_attempts * 4)]
    limited = any(password_reset_limiter.retry_after(key, limit, window) for key, limit in keys)
    for key, _limit in keys:
        password_reset_limiter.record(key, window)
    if limited or not smtp_configured(settings):
        return {"message": _FORGOT_MESSAGE}
    row = db.execute(text("""
        SELECT id FROM app_users WHERE lower(email) = :email AND is_active
    """), {"email": email}).mappings().first()
    if row:
        valid_minutes = settings.password_reset_token_minutes
        token, _expires_at = issue_password_reset_token(
            db, row["id"], source="email", created_by_user_id=None,
            valid_minutes=valid_minutes, secret_key=settings.secret_key)
        audit_account_event(db, None, "user.password_reset_requested", row["id"],
               {"source": "email"})
        db.commit()
        background_tasks.add_task(
            send_password_reset_email, settings, email,
            public_reset_url(token, settings.public_base_url), valid_minutes)
    return {"message": _FORGOT_MESSAGE}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, request: Request,
                   response: Response, db: Session = Depends(get_db)):
    """Troca a senha com o link de uso único e encerra sessões antigas."""
    response.headers["Cache-Control"] = "no-store"
    ip = _client_ip(request)
    window = settings.auth_password_reset_window_minutes * 60
    key = f"reset-attempt:{ip}"
    if password_reset_limiter.retry_after(key, settings.auth_password_reset_max_attempts * 4, window):
        raise _too_many(window, "Muitas tentativas de redefinição. Aguarde um pouco e tente novamente.")
    password_reset_limiter.record(key, window)
    invalid = HTTPException(
        status_code=400,
        detail="Este link é inválido ou já expirou. Peça um novo link na tela de entrada ou fale com o administrador.")
    token_hash = hash_reset_token(payload.token.strip(), settings.secret_key)
    # Reivindica o token de forma atômica: uso único mesmo com dois cliques.
    claimed = db.execute(text("""
        UPDATE password_reset_tokens SET used_at = NOW()
        WHERE token_hash = :token_hash AND used_at IS NULL
          AND revoked_at IS NULL AND expires_at > NOW()
        RETURNING user_id, source
    """), {"token_hash": token_hash}).mappings().first()
    if not claimed:
        db.rollback()
        raise invalid
    user = db.execute(text("""
        UPDATE app_users
        SET password_hash = :password_hash,
            token_version = token_version + 1,
            updated_at = NOW()
        WHERE id = :id AND is_active
        RETURNING id, email
    """), {"password_hash": hash_password(payload.new_password),
           "id": claimed["user_id"]}).mappings().first()
    if not user:
        db.rollback()
        raise invalid
    db.execute(text("""
        UPDATE password_reset_tokens SET revoked_at = NOW()
        WHERE user_id = :user_id AND used_at IS NULL AND revoked_at IS NULL
    """), {"user_id": user["id"]})
    audit_account_event(db, user["id"], "user.password_reset_completed", user["id"],
           {"source": claimed["source"]})
    record_access_event(db, user["id"], "password_reset_completed", request)
    db.commit()
    login_limiter.clear(f"login:{ip}:{user['email'].lower()}")
    return {"message": "Senha redefinida. Entre com a nova senha; sessões antigas foram encerradas."}
