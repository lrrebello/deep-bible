import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db

bearer_scheme = HTTPBearer(auto_error=False)
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return f"pbkdf2_sha256${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, salt_hex, digest_hex = stored_hash.split("$", 2)
        if scheme != "pbkdf2_sha256":
            return False
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 310_000)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int, token_version: int = 0) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_minutes)
    # "tv" é a versão de sessão da conta: redefinir a senha sobe a versão
    # no banco e todo JWT emitido antes deixa de ser aceito.
    return jwt.encode(
        {"sub": str(user_id), "exp": expires, "tv": int(token_version or 0)},
        settings.secret_key, algorithm=JWT_ALGORITHM,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticação necessária.", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(credentials.credentials, settings.secret_key, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get("sub", ""))
        # Token antigo, sem "tv", vale como versão 0: continua aceito até a
        # primeira redefinição de senha subir a versão da conta.
        token_version = int(payload.get("tv", 0))
    except (jwt.PyJWTError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada.", headers={"WWW-Authenticate": "Bearer"})
    user = db.execute(text("SELECT id, email, display_name, is_active, approval_status, date_of_birth, token_version FROM app_users WHERE id = :id"), {"id": user_id}).mappings().first()
    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Conta não encontrada ou desativada.")
    if token_version != int(user["token_version"] or 0):
        raise HTTPException(status_code=401, detail="Sua sessão foi encerrada porque a senha foi redefinida. Entre novamente.", headers={"WWW-Authenticate": "Bearer"})
    roles = db.execute(text("SELECT r.slug FROM roles r JOIN user_roles ur ON ur.role_id=r.id WHERE ur.user_id=:id ORDER BY r.slug"), {"id": user_id}).scalars().all()
    return {**dict(user), "roles": list(roles)}


def _approval_block(user) -> HTTPException:
    if user.get("approval_status") == "rejected":
        return HTTPException(status_code=403, detail="Seu cadastro não foi aprovado pelo administrador. Você pode ver o infográfico e as abas dos estudos publicados; para pedir uma nova análise, fale com o administrador.")
    return HTTPException(status_code=403, detail="Sua conta está aguardando aprovação do administrador. Enquanto isso, você já pode ler os estudos completos e baixar os arquivos, mas ainda não pode gerar estudos nem usar a área interna.")


def get_reader_user(user=Depends(get_current_user)):
    """Logado para ler o estudo completo e baixar arquivos.

    Conta nova aguardando aprovação já lê tudo (aprovação é para gerar
    e para a área interna); cadastro recusado não.
    """
    if user.get("approval_status") == "rejected":
        raise HTTPException(
            status_code=403,
            detail="Seu cadastro não foi aprovado pelo administrador. "
                   "Você pode ver o infográfico e as abas dos estudos; "
                   "para pedir uma nova análise, fale com o administrador.")
    return user


def get_approved_user(user=Depends(get_current_user)):
    """Usuário logado E aprovado. Cadastro pendente/recusado só lê o publicado."""
    if user.get("approval_status") != "approved":
        raise _approval_block(user)
    return user


def require_permission(permission_slug: str):
    def dependency(user=Depends(get_current_user), db: Session = Depends(get_db)):
        if user.get("approval_status") != "approved":
            raise _approval_block(user)
        allowed = db.execute(text("""
            SELECT EXISTS (
                SELECT 1 FROM user_roles ur
                JOIN role_permissions rp ON rp.role_id=ur.role_id
                JOIN permissions p ON p.id=rp.permission_id
                WHERE ur.user_id=:user_id AND p.slug=:permission
            )
        """), {"user_id": user["id"], "permission": permission_slug}).scalar_one()
        if not allowed:
            raise HTTPException(status_code=403, detail="Você não possui permissão para esta ação.")
        return user
    return dependency
