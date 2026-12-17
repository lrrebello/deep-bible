"""Cadastro pendente de aprovação e portas de geração atrás de permissão.

Regra: conta nova nasce pendente, sem papel; só lê o publicado e vê o
próprio estado. Gerar com IA exige conta aprovada E permissão
studies.request_generation em todas as portas (principal e editoriais).
"""
import uuid

import pytest
from sqlalchemy import text

from app.db.session import SessionLocal

pytestmark = pytest.mark.skipif(
    not __import__("os").environ.get("TEST_DATABASE_URL"),
    reason="Defina TEST_DATABASE_URL para rodar os testes de integração.",
)

# Todas as portas que chamam provedor de IA (texto, imagem, mapa, infográfico).
_GENERATE_BODY = {
    "passage_label": "João 1", "version_code": "ARA", "version_name": "Almeida Revista e Atualizada",
    "passages": [{"reference": "João 1:1", "text": "No princípio era o Verbo."}],
}
GENERATION_PATHS = [
    ("POST", "/api/v1/studies/generate", _GENERATE_BODY),
    ("POST", "/api/v1/studies/generate-set", _GENERATE_BODY),
    ("POST", "/api/v1/editorial/studies/1/blocks/contexto/generate", None),
    ("POST", "/api/v1/editorial/studies/1/complete-missing", None),
    ("POST", "/api/v1/editorial/studies/1/theology/generate", None),
    ("POST", "/api/v1/editorial/studies/1/infographics/summary/generate", None),
    ("POST", "/api/v1/editorial/studies/1/infographics/illustrated/generate", None),
    ("POST", "/api/v1/editorial/studies/1/visual-scenes/generate", None),
    ("POST", "/api/v1/admin/images/studies/1/generate", {"scene_index": 0}),
    ("POST", "/api/v1/admin/images/studies/1/maps/generate", {}),
]


def _register(client):
    email = f"pendente{uuid.uuid4().hex[:10]}@example.com"
    r = client.post("/api/v1/auth/register", json={
        "email": email, "display_name": "Novo Usuário", "password": "senha-segura-123"})
    assert r.status_code == 201, r.text
    data = r.json()
    return email, data["user"]["id"], {"Authorization": f"Bearer {data['access_token']}"}, data


def _approve(client, admin_headers, user_id, role="reader"):
    r = client.post(f"/api/v1/admin/users/{user_id}/approval",
                    json={"decision": "approved", "role_slug": role}, headers=admin_headers)
    assert r.status_code == 200, r.text
    return r.json()


def test_cadastro_novo_nasce_pendente_sem_papel(client):
    _, _, headers, data = _register(client)
    assert data["user"]["approval_status"] == "pending"
    assert data["user"]["roles"] == []
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["approval_status"] == "pending"
    # Leitura publicada continua aberta.
    assert client.get("/api/v1/library/studies").status_code == 200


def test_pendente_nao_gera_em_nenhuma_porta(client):
    _, _, headers, _ = _register(client)
    for method, path, body in GENERATION_PATHS:
        r = client.request(method, path, json=body, headers=headers)
        assert r.status_code == 403, f"{path}: {r.status_code} {r.text}"
        assert "aguardando aprovação" in r.json()["detail"]


def test_pendente_nao_entra_na_area_interna(client):
    _, _, headers, _ = _register(client)
    for path in ["/api/v1/library/my-studies", "/api/v1/library/my-notes",
                 "/api/v1/editorial/queue"]:
        r = client.get(path, headers=headers)
        assert r.status_code == 403, f"{path}: {r.status_code}"


def test_admin_aprova_como_leitor_sem_geracao(client, make_user):
    admin = make_user(roles=("superadmin",))
    _, user_id, headers, _ = _register(client)
    pending = client.get("/api/v1/admin/users/pending", headers=admin["headers"])
    assert pending.status_code == 200
    assert any(u["id"] == user_id for u in pending.json())

    result = _approve(client, admin["headers"], user_id)  # padrão: reader
    assert result == {"user_id": user_id, "approval_status": "approved", "role": "reader"}
    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["approval_status"] == "approved" and me["roles"] == ["reader"]
    # Aprovado sem permissão de geração continua sem gerar.
    for method, path, body in GENERATION_PATHS:
        r = client.request(method, path, json=body, headers=headers)
        assert r.status_code == 403, f"{path}: {r.status_code} {r.text}"
    # Auditoria registrada.
    with SessionLocal() as db:
        actions = db.execute(text(
            "SELECT action FROM audit_logs WHERE entity_type='app_user' AND entity_id=:id"),
            {"id": str(user_id)}).scalars().all()
    assert "user.approval_approved" in actions


def test_admin_aprova_como_colaborador_e_gera(client, make_user):
    admin = make_user(roles=("superadmin",))
    _, user_id, headers, _ = _register(client)
    _approve(client, admin["headers"], user_id, role="contributor")
    # Passa da barreira de permissão: a resposta já não é 403 de aprovação/
    # permissão (pode falhar depois por provedor/passagem, nunca por acesso).
    for method, path, body in GENERATION_PATHS:
        r = client.request(method, path, json=body, headers=headers)
        assert r.status_code != 403, f"{path}: {r.status_code} {r.text}"


def test_admin_recusa_e_conta_nao_gera(client, make_user):
    admin = make_user(roles=("superadmin",))
    email, user_id, headers, _ = _register(client)
    r = client.post(f"/api/v1/admin/users/{user_id}/approval",
                    json={"decision": "rejected"}, headers=admin["headers"])
    assert r.status_code == 200, r.text
    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["approval_status"] == "rejected"
    r = client.post("/api/v1/studies/generate", json=_GENERATE_BODY, headers=headers)
    assert r.status_code == 403 and "não foi aprovado" in r.json()["detail"]
    # Login continua funcionando, com o estado visível.
    login = client.post("/api/v1/auth/login", json={"email": email, "password": "senha-segura-123"})
    assert login.status_code == 200
    assert login.json()["user"]["approval_status"] == "rejected"
    # Recusado pode ser aprovado depois, se o admin mudar de ideia.
    _approve(client, admin["headers"], user_id)


def test_quem_nao_e_admin_nao_aprova(client, make_user):
    comum = make_user(roles=("contributor",))
    _, user_id, _, _ = _register(client)
    r = client.post(f"/api/v1/admin/users/{user_id}/approval",
                    json={"decision": "approved"}, headers=comum["headers"])
    assert r.status_code == 403
    assert client.get("/api/v1/admin/users/pending", headers=comum["headers"]).status_code == 403


def test_contas_existentes_seguem_aprovadas(client, make_user):
    # make_user simula conta anterior à regra (aprovada na migração/helper).
    beta = make_user(roles=("user",))
    me = client.get("/api/v1/auth/me", headers=beta["headers"]).json()
    assert me["approval_status"] == "approved"
    login = client.post("/api/v1/auth/login", json={
        "email": _email_of(beta["id"]), "password": "senha-segura-123"})
    assert login.status_code == 200


def _email_of(user_id):
    with SessionLocal() as db:
        return db.execute(text("SELECT email FROM app_users WHERE id=:id"),
                          {"id": user_id}).scalar_one()
