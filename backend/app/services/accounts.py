"""Contas: faixa etária por data de nascimento e recuperação de senha.

Funções puras (testáveis sem banco) + envio opcional de e-mail via SMTP
configurado por variáveis de ambiente. Sem SMTP, a recuperação continua
funcionando pelo link de uso único gerado na Administração.

Regras de faixa definidas pelo Lucas: infantil até 11 anos, jovem de 12 a
18 anos (inclusive) e adulto a partir de 19. A faixa só sugere o filtro da
biblioteca; nunca impede ver as outras faixas.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import secrets
import smtplib
import ssl
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage

from sqlalchemy import text as _text

logger = logging.getLogger(__name__)

MAX_PLAUSIBLE_AGE = 120

AUDIENCE_LABELS = {
    "child": "Infantil (até 11 anos)",
    "youth": "Jovem (12 a 18 anos)",
    "adult": "Adulto (a partir de 19 anos)",
}


def age_on(date_of_birth: date, today: date | None = None) -> int:
    """Idade completa na data de referência (aniversário conta no dia)."""
    today = today or date.today()
    years = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        years -= 1
    return years


def validate_date_of_birth(value: date | None, today: date | None = None) -> date | None:
    """Valida a data opcional: não futura e idade plausível (até 120)."""
    if value is None:
        return None
    today = today or date.today()
    if value > today:
        raise ValueError("A data de nascimento não pode estar no futuro.")
    if age_on(value, today) > MAX_PLAUSIBLE_AGE:
        raise ValueError("Confira a data de nascimento: a idade ficou acima de 120 anos.")
    return value


def audience_for_date_of_birth(
    date_of_birth: date | None, today: date | None = None
) -> str | None:
    """Faixa da biblioteca: child <= 11, youth 12-18, adult >= 19."""
    if date_of_birth is None:
        return None
    age = age_on(date_of_birth, today)
    if age <= 11:
        return "child"
    if age <= 18:
        return "youth"
    return "adult"


# ---------------------------------------------------------------------------
# Token de redefinição de senha
# ---------------------------------------------------------------------------

def generate_reset_token() -> str:
    """Token aleatório de alta entropia (32 bytes), seguro para URL."""
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str, secret_key: str) -> str:
    """Hash guardado no banco: HMAC-SHA256 com a SECRET_KEY.

    O token em claro nunca é persistido nem registrado em log/auditoria;
    um vazamento do banco, sozinho, não entrega links utilizáveis.
    """
    return hmac.new(
        secret_key.encode("utf-8"), token.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def reset_expiry(minutes: int, now: datetime | None = None) -> datetime:
    return (now or datetime.now(timezone.utc)) + timedelta(minutes=minutes)


def reset_path(token: str) -> str:
    # Fragmento (#), não query (?): o navegador não envia o fragmento ao
    # servidor, então o token não cai em log de acesso do proxy/frontend.
    return f"/redefinir-senha#token={token}"


def public_reset_url(token: str, public_base_url: str) -> str:
    return f"{public_base_url.rstrip('/')}{reset_path(token)}"


# ---------------------------------------------------------------------------
# E-mail opcional via SMTP (variáveis de ambiente; sem segredo no código)
# ---------------------------------------------------------------------------

def smtp_configured(settings) -> bool:
    return bool(
        getattr(settings, "smtp_host", "").strip()
        and getattr(settings, "smtp_from", "").strip()
    )


def send_password_reset_email(settings, to_email: str, reset_url: str, valid_minutes: int) -> bool:
    """Envia o link por SMTP se configurado. Retorna False sem SMTP.

    Nunca registra o link/token em log. Falha de envio também não vaza o
    link: só o tipo do erro vai para o log do servidor.
    """
    if not smtp_configured(settings):
        return False
    message = EmailMessage()
    message["Subject"] = "Bereia — redefinir sua senha"
    message["From"] = settings.smtp_from
    message["To"] = to_email
    message.set_content(
        "Olá!\n\n"
        "Recebemos um pedido para redefinir a senha da sua conta no Bereia.\n"
        f"Abra o link abaixo para criar uma nova senha (válido por {valid_minutes} minutos, uso único):\n\n"
        f"{reset_url}\n\n"
        "Se não foi você que pediu, ignore este e-mail: sua senha continua a mesma.\n"
    )
    timeout = max(1, int(getattr(settings, "smtp_timeout_seconds", 10)))
    try:
        if getattr(settings, "smtp_use_ssl", False):
            server = smtplib.SMTP_SSL(
                settings.smtp_host, settings.smtp_port,
                timeout=timeout, context=ssl.create_default_context(),
            )
        else:
            server = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=timeout)
        with server:
            if not getattr(settings, "smtp_use_ssl", False) and getattr(settings, "smtp_use_tls", True):
                server.starttls(context=ssl.create_default_context())
            if getattr(settings, "smtp_username", "").strip():
                smtp_password = settings.smtp_password
                if hasattr(smtp_password, "get_secret_value"):
                    smtp_password = smtp_password.get_secret_value()
                server.login(settings.smtp_username, smtp_password)
            server.send_message(message)
    except Exception as exc:  # noqa: BLE001 - resposta ao usuário é neutra
        logger.warning("Falha ao enviar e-mail de redefinição de senha: %s", type(exc).__name__)
        return False
    return True


# ---------------------------------------------------------------------------
# Persistência do token e auditoria (quem chama faz o commit)
# ---------------------------------------------------------------------------


def issue_password_reset_token(db, user_id: int, source: str,
                               created_by_user_id: int | None, valid_minutes: int,
                               secret_key: str) -> tuple[str, object]:
    """Cria um token de uso único, revogando os anteriores ainda válidos.

    Devolve (token em claro, expiração). O token em claro só existe nesta
    resposta/e-mail: no banco e na auditoria vai só o hash/registro do fato.
    Quem chama faz o commit (token + auditoria na mesma transação).
    """
    token = generate_reset_token()
    expires_at = reset_expiry(valid_minutes)
    db.execute(_text("""
        UPDATE password_reset_tokens SET revoked_at = NOW()
        WHERE user_id = :user_id AND used_at IS NULL AND revoked_at IS NULL
    """), {"user_id": user_id})
    db.execute(_text("""
        INSERT INTO password_reset_tokens
            (user_id, token_hash, source, created_by_user_id, expires_at)
        VALUES (:user_id, :token_hash, :source, :created_by, :expires_at)
    """), {
        "user_id": user_id,
        "token_hash": hash_reset_token(token, secret_key),
        "source": source,
        "created_by": created_by_user_id,
        "expires_at": expires_at,
    })
    return token, expires_at


def audit_account_event(db, actor_user_id: int | None, action: str, user_id: int, details: dict) -> None:
    db.execute(_text("""
        INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
        VALUES (:actor, :action, 'app_user', :entity, CAST(:details AS jsonb))
    """), {"actor": actor_user_id, "action": action, "entity": str(user_id),
           "details": json.dumps(details)})


