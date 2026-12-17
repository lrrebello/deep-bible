from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rate_limit import login_limiter, register_limiter
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.db.session import get_db
from app.schemas.accounts import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Autenticação"])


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
        INSERT INTO app_users (email, display_name, password_hash, approval_status)
        VALUES (:email, :display_name, :password_hash, 'pending')
        RETURNING id, email, display_name, approval_status
    """), {"email": email, "display_name": payload.display_name.strip(), "password_hash": hash_password(payload.password)}).mappings().one()
    db.commit()
    # Cadastro novo nasce pendente: sem papel e sem geração até o
    # administrador aprovar. O token permite ler o publicado e ver o estado.
    return {"access_token": create_access_token(row["id"]), "token_type": "bearer",
            "message": "Conta criada. Ela está aguardando aprovação do administrador; enquanto isso você pode ler os estudos publicados.",
            "user": {**dict(row), "roles": []}}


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
    row = db.execute(text("SELECT id, email, display_name, password_hash, is_active, approval_status FROM app_users WHERE lower(email)=:email"), {"email": email}).mappings().first()
    if not row or not verify_password(payload.password, row["password_hash"]):
        login_limiter.record(key, window)
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")
    if not row["is_active"]:
        raise HTTPException(status_code=403, detail="Esta conta está desativada.")
    login_limiter.clear(key)
    roles = db.execute(text("SELECT r.slug FROM roles r JOIN user_roles ur ON ur.role_id=r.id WHERE ur.user_id=:id ORDER BY r.slug"), {"id": row["id"]}).scalars().all()
    user = {"id": row["id"], "email": row["email"], "display_name": row["display_name"], "approval_status": row["approval_status"], "roles": list(roles)}
    return {"access_token": create_access_token(row["id"]), "token_type": "bearer", "user": user}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"id": user["id"], "email": user["email"], "display_name": user["display_name"], "approval_status": user["approval_status"], "roles": user["roles"]}
