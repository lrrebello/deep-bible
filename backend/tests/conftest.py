"""Configuração dos testes. Exige um PostgreSQL de TESTE (nunca use o banco real).

Defina TEST_DATABASE_URL, por exemplo:
  export TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/biblia_teste
Os testes aplicam as migrações nesse banco e criam usuários próprios.
"""
import os
import uuid

import pytest

TEST_URL = os.environ.get("TEST_DATABASE_URL")
if TEST_URL:
    os.environ["DATABASE_URL"] = TEST_URL
else:
    # A config agora recusa subir sem DATABASE_URL/SECRET_KEY (P0); para os
    # testes unitários puros basta um valor sintático, sem conectar.
    os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://teste:teste@localhost:5432/biblia_teste")
os.environ.setdefault("SECRET_KEY", "chave-de-teste-chave-de-teste-chave-de-teste")
# A suíte cria muitos usuários do mesmo IP; o rate limit de cadastro não
# deve interferir nos testes de integração.
os.environ.setdefault("AUTH_REGISTER_MAX_ATTEMPTS", "100000")

pytestmark = pytest.mark.skipif(not TEST_URL, reason="Defina TEST_DATABASE_URL para rodar os testes de integração.")


# Testes unitários puros (sem banco) rodam mesmo sem TEST_DATABASE_URL.
PURE_UNIT_TEST_FILES = {"test_validators.py", "test_block_pipeline.py", "test_ai_provider_defaults.py", "test_study_pipeline.py", "test_ai_client_retry.py", "test_editorial_maintenance.py", "test_editorial_pending_revision.py", "test_atlas_eras.py", "test_infographic_art_direction.py", "test_generation_progress_jobs.py", "test_main_generation_job.py", "test_generation_gate.py", "test_editorial_provider_fallback.py", "test_security_p0.py", "test_api_bible.py", "test_bible_default_version.py", "test_import_study_json.py", "test_kids_pdf.py", "test_external_prompt.py", "test_prompt_identity_and_field_roles.py", "test_contextual_methodology.py", "test_original_language_notes.py", "test_share_image.py", "test_passage_text.py", "test_contas_recuperacao.py", "test_timeline_event_details.py", "test_ecclesia_package.py", "test_public_access.py", "test_library_search.py", "test_access_log.py", "test_previous_context.py"}


def pytest_collection_modifyitems(config, items):
    if TEST_URL:
        return
    skip = pytest.mark.skip(reason="Defina TEST_DATABASE_URL para rodar os testes de integração.")
    for item in items:
        if item.path.name not in PURE_UNIT_TEST_FILES:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from app.scripts.apply_migrations import main as migrate
    migrate()
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def make_user(client):
    def _make(roles=()):
        email = f"t{uuid.uuid4().hex[:10]}@example.com"
        r = client.post("/api/v1/auth/register", json={"email": email, "display_name": "Teste Usuário", "password": "senha-segura-123"})
        assert r.status_code == 201, r.text
        data = r.json()
        # Cadastro novo nasce pendente; os testes existentes pressupõem
        # conta aprovada, como as contas que já existiam antes da regra.
        from sqlalchemy import text as _text
        from app.db.session import SessionLocal as _SessionLocal
        with _SessionLocal() as _db:
            _db.execute(_text("UPDATE app_users SET approval_status='approved' WHERE id=:id"), {"id": data["user"]["id"]})
            _db.commit()
        if roles:
            from sqlalchemy import text
            from app.db.session import SessionLocal
            with SessionLocal() as db:
                for slug in roles:
                    db.execute(text("INSERT INTO user_roles(user_id, role_id) SELECT :u, id FROM roles WHERE slug=:s ON CONFLICT DO NOTHING"), {"u": data["user"]["id"], "s": slug})
                db.commit()
        return {"id": data["user"]["id"], "headers": {"Authorization": f"Bearer {data['access_token']}"}}
    return _make
