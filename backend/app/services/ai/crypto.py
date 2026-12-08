import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings


def _fernet() -> Fernet:
    raw = (settings.ai_encryption_key or settings.secret_key).strip()
    if not raw:
        raise RuntimeError("Configure SECRET_KEY ou AI_ENCRYPTION_KEY no backend/.env.")
    # Aceita uma chave Fernet válida; caso seja fornecida uma senha longa, deriva uma chave estável.
    try:
        return Fernet(raw.encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        digest = hashlib.sha256(raw.encode("utf-8")).digest()
        return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(value: str) -> str:
    return _fernet().encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_secret(value: str) -> str:
    try:
        return _fernet().decrypt(value.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise RuntimeError("Não foi possível descriptografar a chave. Verifique se AI_ENCRYPTION_KEY é a mesma usada no cadastro.") from exc
