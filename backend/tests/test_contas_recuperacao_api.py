"""Integração de contas: nascimento/faixa, link do admin e sessões.

Exige TEST_DATABASE_URL (banco de teste). Sem SMTP configurado no
ambiente de teste, "esqueci minha senha" é neutro e não cria token; a
recuperação acontece pelo link gerado na Administração.
"""
import os
import uuid
from datetime import date, timedelta
from urllib.parse import parse_qs, urlparse

import pytest
from sqlalchemy import text

from app.db.session import SessionLocal

pytestmark = pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Defina TEST_DATABASE_URL para rodar os testes de integração.",
)


def _register(client, date_of_birth=None):
    email = f"conta{uuid.uuid4().hex[:10]}@example.com"
    body = {"email": email, "display_name": "Pessoa Teste",
            "password": "senha-original-123"}
    if date_of_birth:
        body["date_of_birth"] = date_of_birth
    r = client.post("/api/v1/auth/register", json=body)
    assert r.status_code == 201, r.text
    data = r.json()
    return email, data["user"]["id"], {"Authorization": f"Bearer {data['access_token']}"}, data


def _token_from_path(path):
    return parse_qs(urlparse(path).fragment)["token"][0]


def test_nascimento_faixa_e_perfil(client):
    dob = (date.today() - timedelta(days=365 * 10)).isoformat()
    _, _, headers, data = _register(client, dob)
    assert data["user"]["audience_age_group"] == "child"
    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["date_of_birth"] == dob
    assert me["audience_age_group"] == "child"
    # Apagar a data limpa a faixa; data futura é recusada.
    r = client.patch("/api/v1/auth/me", json={"date_of_birth": None}, headers=headers)
    assert r.status_code == 200, r.text
    assert r.json()["date_of_birth"] is None
    assert r.json()["audience_age_group"] is None
    future = (date.today() + timedelta(days=1)).isoformat()
    assert client.patch("/api/v1/auth/me", json={"date_of_birth": future},
                        headers=headers).status_code == 422


def test_esqueci_senha_resposta_neutra_sem_smtp(client):
    email, user_id, _, _ = _register(client)
    existing = client.post("/api/v1/auth/forgot-password", json={"email": email})
    missing = client.post("/api/v1/auth/forgot-password",
                          json={"email": f"ninguem{uuid.uuid4().hex[:8]}@example.com"})
    assert existing.status_code == missing.status_code == 200
    assert existing.json() == missing.json()
    with SessionLocal() as db:
        count = db.execute(text(
            "SELECT count(*) FROM password_reset_tokens WHERE user_id = :id"),
            {"id": user_id}).scalar_one()
    assert count == 0  # sem SMTP, não cria token nem revoga link do admin


def test_link_do_admin_uso_unico_e_invalida_sessoes(client, make_user):
    admin = make_user(roles=("superadmin",))
    email, user_id, old_headers, _ = _register(
        client, (date.today() - timedelta(days=365 * 15)).isoformat())

    r = client.post(f"/api/v1/admin/users/{user_id}/password-reset-link",
                    headers=admin["headers"])
    assert r.status_code == 200, r.text
    assert r.headers.get("cache-control") == "no-store"
    token = _token_from_path(r.json()["reset_path"])

    # Banco e auditoria guardam só hash/registro, nunca o token.
    with SessionLocal() as db:
        stored = db.execute(text(
            "SELECT token_hash FROM password_reset_tokens WHERE user_id = :id"),
            {"id": user_id}).scalar_one()
        audit = db.execute(text(
            "SELECT details::text FROM audit_logs "
            "WHERE action = 'user.password_reset_link_created' AND entity_id = :id"),
            {"id": str(user_id)}).scalar_one()
    assert stored != token and token not in stored
    assert token not in audit

    # Lista do admin mostra a faixa, não a data de nascimento.
    users = client.get("/api/v1/admin/users", headers=admin["headers"]).json()
    listed = next(u for u in users if u["id"] == user_id)
    assert "date_of_birth" not in listed
    assert listed["audience_age_group"] == "youth"

    reset = client.post("/api/v1/auth/reset-password",
                        json={"token": token, "new_password": "senha-nova-456"})
    assert reset.status_code == 200, reset.text
    # Uso único: o mesmo link não serve de novo.
    reuse = client.post("/api/v1/auth/reset-password",
                        json={"token": token, "new_password": "outra-senha-789"})
    assert reuse.status_code == 400
    # Sessão antiga encerrada; senha antiga não entra; a nova entra.
    assert client.get("/api/v1/auth/me", headers=old_headers).status_code == 401
    assert client.post("/api/v1/auth/login", json={
        "email": email, "password": "senha-original-123"}).status_code == 401
    login = client.post("/api/v1/auth/login", json={
        "email": email, "password": "senha-nova-456"})
    assert login.status_code == 200, login.text


def test_gerar_novo_link_revoga_o_anterior(client, make_user):
    admin = make_user(roles=("superadmin",))
    _, user_id, _, _ = _register(client)
    first = client.post(f"/api/v1/admin/users/{user_id}/password-reset-link",
                        headers=admin["headers"]).json()
    second = client.post(f"/api/v1/admin/users/{user_id}/password-reset-link",
                         headers=admin["headers"]).json()
    old = client.post("/api/v1/auth/reset-password", json={
        "token": _token_from_path(first["reset_path"]),
        "new_password": "senha-nova-456"})
    assert old.status_code == 400
    new = client.post("/api/v1/auth/reset-password", json={
        "token": _token_from_path(second["reset_path"]),
        "new_password": "senha-nova-456"})
    assert new.status_code == 200, new.text


def test_link_invalido_erro_generico(client):
    r = client.post("/api/v1/auth/reset-password", json={
        "token": "token-inexistente-mas-longo-o-bastante",
        "new_password": "senha-nova-456"})
    assert r.status_code == 400
    assert "inválido ou já expirou" in r.json()["detail"]
