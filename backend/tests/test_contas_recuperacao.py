"""Contas: faixa por nascimento, token de redefinição e SMTP opcional.

Unitários puros (sem banco): regras de idade/faixa definidas pelo Lucas
(infantil até 11, jovem 12-18, adulto a partir de 19), hash do token,
validação dos schemas e comportamento sem SMTP configurado.
"""
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.security import create_access_token
from app.schemas.accounts import ProfileUpdateRequest, RegisterRequest
from app.services.accounts import (
    age_on,
    audience_for_date_of_birth,
    generate_reset_token,
    hash_reset_token,
    reset_path,
    send_password_reset_email,
    smtp_configured,
    validate_date_of_birth,
)

TODAY = date(2026, 12, 23)


@pytest.mark.parametrize("dob,expected_age,expected_audience", [
    (date(2026, 12, 23), 0, "child"),
    (date(2015, 12, 23), 11, "child"),    # faz 11 hoje: ainda infantil
    (date(2014, 12, 24), 11, "child"),    # faz 12 amanhã: ainda infantil
    (date(2014, 12, 23), 12, "youth"),    # faz 12 hoje: jovem
    (date(2008, 12, 23), 18, "youth"),    # faz 18 hoje: ainda jovem
    (date(2007, 12, 24), 18, "youth"),    # faz 19 amanhã: ainda jovem
    (date(2007, 12, 23), 19, "adult"),    # faz 19 hoje: adulto
    (date(1985, 5, 10), 41, "adult"),
])
def test_faixa_por_data_de_nascimento(dob, expected_age, expected_audience):
    assert age_on(dob, TODAY) == expected_age
    assert audience_for_date_of_birth(dob, TODAY) == expected_audience


def test_aniversario_29_de_fevereiro():
    dob = date(2012, 2, 29)
    assert age_on(dob, date(2023, 2, 28)) == 10
    assert age_on(dob, date(2023, 3, 1)) == 11
    assert audience_for_date_of_birth(dob, date(2024, 2, 29)) == "youth"


def test_link_de_redefinicao_usa_fragmento():
    path = reset_path("abc123")
    assert path == "/redefinir-senha#token=abc123"
    assert "?token=" not in path


def test_sem_data_de_nascimento_sem_faixa():
    assert audience_for_date_of_birth(None, TODAY) is None
    assert validate_date_of_birth(None, TODAY) is None


def test_data_de_nascimento_futura_recusada():
    with pytest.raises(ValueError, match="futuro"):
        validate_date_of_birth(date(2026, 12, 24), TODAY)


def test_idade_implausivel_recusada():
    with pytest.raises(ValueError, match="120"):
        validate_date_of_birth(date(1900, 1, 1), TODAY)


def test_token_aleatorio_e_hash_sem_o_token():
    token = generate_reset_token()
    assert len(token) >= 40
    assert generate_reset_token() != token
    digest = hash_reset_token(token, "segredo-de-teste")
    assert len(digest) == 64
    assert token not in digest
    assert digest == hash_reset_token(token, "segredo-de-teste")
    assert digest != hash_reset_token(token, "outro-segredo")


def test_schema_cadastro_aceita_nascimento_opcional_e_recusa_futuro():
    payload = RegisterRequest(email="a@example.com", display_name="Ana",
                              password="senha-segura-123")
    assert payload.date_of_birth is None
    payload = RegisterRequest(email="a@example.com", display_name="Ana",
                              password="senha-segura-123",
                              date_of_birth=date(2017, 3, 2))
    assert audience_for_date_of_birth(payload.date_of_birth, TODAY) == "child"
    with pytest.raises(ValidationError):
        RegisterRequest(email="a@example.com", display_name="Ana",
                        password="senha-segura-123",
                        date_of_birth=date(2999, 1, 1))


def test_schema_perfil_distingue_ausente_de_apagar():
    assert ProfileUpdateRequest().model_fields_set == set()
    assert ProfileUpdateRequest(date_of_birth=None).model_fields_set == {"date_of_birth"}


def test_smtp_desligado_por_padrao_e_nao_envia():
    settings = Settings(_env_file=None,
                        database_url="postgresql+psycopg://u:p@localhost/db",
                        secret_key="x" * 48)
    assert smtp_configured(settings) is False
    assert send_password_reset_email(settings, "a@example.com", "https://x/y", 60) is False
    assert settings.public_base_url == "http://localhost:3000"
    configured = SimpleNamespace(smtp_host="smtp.example.com", smtp_from="bereia@example.com")
    assert smtp_configured(configured) is True


def test_access_token_carrega_versao_de_sessao():
    from app.core.config import settings
    token = create_access_token(7, token_version=3)
    payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    assert payload["sub"] == "7"
    assert payload["tv"] == 3


def test_migracao_012_idempotente_e_so_hash_do_token():
    sql = (Path(__file__).resolve().parents[2]
           / "database" / "migrations" / "012_contas_recuperacao_e_nascimento.sql"
           ).read_text(encoding="utf-8")
    assert "ADD COLUMN IF NOT EXISTS date_of_birth" in sql
    assert "ADD COLUMN IF NOT EXISTS token_version" in sql
    assert "CREATE TABLE IF NOT EXISTS password_reset_tokens" in sql
    assert "token_hash CHAR(64) NOT NULL UNIQUE" in sql
    assert "used_at" in sql and "revoked_at" in sql and "expires_at" in sql
    assert "'012'" in sql


class _FakeResult:
    def __init__(self, row=None):
        self._row = row

    def mappings(self):
        return self

    def first(self):
        return self._row


class _FakeDb:
    """Banco falso: registra comandos/parâmetros, sem PostgreSQL."""

    def __init__(self, row=None):
        self.calls = []
        self._row = row
        self.rolled_back = False

    def execute(self, statement, params=None):
        self.calls.append((str(statement), params or {}))
        return _FakeResult(self._row)

    def rollback(self):
        self.rolled_back = True


def test_emitir_token_revoga_anteriores_e_so_guarda_hash():
    from app.services.accounts import issue_password_reset_token
    db = _FakeDb()
    token, _expires = issue_password_reset_token(
        db, user_id=9, source="admin", created_by_user_id=1,
        valid_minutes=60, secret_key="segredo-de-teste")
    statements = [sql for sql, _ in db.calls]
    assert any("revoked_at = NOW()" in sql for sql in statements)
    assert any("INSERT INTO password_reset_tokens" in sql for sql in statements)
    for _sql, params in db.calls:
        assert token not in str(params.values())
    insert_params = db.calls[-1][1]
    assert insert_params["token_hash"] == hash_reset_token(token, "segredo-de-teste")


def test_esqueci_senha_sem_smtp_nao_toca_no_banco_e_e_neutro(monkeypatch):
    from types import SimpleNamespace as NS

    from fastapi import BackgroundTasks

    from app.api.v1.auth import forgot_password
    from app.core.config import settings
    from app.schemas.accounts import ForgotPasswordRequest

    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "smtp_from", "")

    class ExplodingDb:
        def execute(self, *args, **kwargs):
            raise AssertionError("sem SMTP não deve consultar/criar token")

    request = NS(client=NS(host="203.0.113.77"))
    result = forgot_password(
        ForgotPasswordRequest(email="alguem@example.com"), request,
        BackgroundTasks(), db=ExplodingDb())
    assert "Se houver uma conta" in result["message"]
    assert "administrador" in result["message"]


def test_reset_com_token_invalido_erro_generico():
    from types import SimpleNamespace as NS

    from fastapi import HTTPException, Response

    from app.api.v1.auth import reset_password
    from app.schemas.accounts import ResetPasswordRequest

    db = _FakeDb(row=None)
    request = NS(client=NS(host="203.0.113.78"))
    with pytest.raises(HTTPException) as excinfo:
        reset_password(
            ResetPasswordRequest(token="token-inexistente-mas-longo-o-bastante",
                                 new_password="senha-nova-456"),
            request, Response(), db=db)
    assert excinfo.value.status_code == 400
    assert "inválido ou já expirou" in excinfo.value.detail
    assert db.rolled_back is True
