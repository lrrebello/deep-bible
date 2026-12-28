"""Log de acesso: privacidade (máscara/resumo) e integração com contas."""
import os
import uuid
from pathlib import Path

import pytest

from app.services.access_log import device_summary, mask_ip


def test_mask_ip_nao_guarda_ip_completo():
    assert mask_ip("203.0.113.87") == "203.0.113.•"
    assert mask_ip("2001:db8:abcd:1234:5678::1") == "2001:db8:abcd:1234::/64"
    assert mask_ip("nao-e-ip") is None
    assert mask_ip(None) is None


def test_device_summary_resume_sem_guardar_user_agent():
    ua = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
          "AppleWebKit/605.1.15 Version/17.0 Mobile/15E148 Safari/604.1")
    assert device_summary(ua) == "Safari · iPhone"
    assert device_summary("Mozilla/5.0 (Windows NT 10.0) Chrome/120.0 Safari/537.36") == "Chrome · Windows"
    assert device_summary(None) is None


def test_migration_log_acesso_minimiza_dados():
    sql = (Path(__file__).resolve().parents[2] / "database" / "migrations"
           / "013_log_acesso_contas.sql").read_text(encoding="utf-8")
    assert "account_access_logs" in sql
    assert "ip_masked" in sql and "device_summary" in sql
    columns = sql.split("CREATE TABLE", 1)[1].lower()
    for forbidden in ("password_hash", "token", "date_of_birth", "email"):
        assert forbidden not in columns


pytestmark_integration = pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Defina TEST_DATABASE_URL para rodar os testes de integração.",
)


@pytestmark_integration
def test_log_acesso_admin_e_proprio_sem_dado_sensivel(client, make_user):
    admin = make_user(roles=("superadmin",))
    email = f"acesso{uuid.uuid4().hex[:10]}@example.com"
    created = client.post("/api/v1/auth/register", json={
        "email": email, "display_name": "Pessoa Acesso",
        "password": "senha-segura-123", "date_of_birth": "1990-05-10",
    }, headers={"User-Agent": "Mozilla/5.0 (iPhone) Safari/604.1"})
    assert created.status_code == 201, created.text
    headers = {"Authorization": f"Bearer {created.json()['access_token']}"}
    assert client.post("/api/v1/auth/login", json={
        "email": email, "password": "senha-errada-123"}).status_code == 401
    assert client.post("/api/v1/auth/login", json={
        "email": email, "password": "senha-segura-123"}).status_code == 200
    # E-mail inexistente não cria registro nem revela a tentativa.
    assert client.post("/api/v1/auth/login", json={
        "email": f"ninguem{uuid.uuid4().hex[:8]}@example.com",
        "password": "senha-errada-123"}).status_code == 401

    own = client.get("/api/v1/auth/me/access-logs", headers=headers)
    assert own.status_code == 200, own.text
    events = [item["event"] for item in own.json()]
    assert events[:3] == ["login_success", "login_failed", "registered"]
    assert "1990-05-10" not in own.text and "senha" not in own.text

    logs = client.get("/api/v1/admin/access-logs",
                      params={"search": email}, headers=admin["headers"])
    assert logs.status_code == 200, logs.text
    items = logs.json()["items"]
    assert [item["event"] for item in items][:3] == [
        "login_success", "login_failed", "registered"]
    assert all("date_of_birth" not in item for item in items)
    assert items[-1]["device_summary"] == "Safari · iPhone"

    users = client.get("/api/v1/admin/users", headers=admin["headers"]).json()
    listed = next(u for u in users if u["email"] == email)
    assert listed["last_login_at"]
    assert "date_of_birth" not in listed

    # Quem não administra usuários não vê o log dos outros.
    assert client.get("/api/v1/admin/access-logs",
                      headers=headers).status_code == 403
