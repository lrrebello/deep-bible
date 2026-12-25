"""Edição manual de estudo publicado cria revisão pendente fora do ar.

Sem banco: FakeDB despacha pelo SQL e registra as escritas, no mesmo molde
de test_editorial_maintenance.py.
"""
import json

import pytest
from fastapi import HTTPException

from app.api.v1 import editorial


class FakeResult:
    def __init__(self, rows=None, scalar=None):
        self._rows = rows or []
        self._scalar = scalar

    def mappings(self):
        return self

    def first(self):
        return self._rows[0] if self._rows else None

    def all(self):
        return list(self._rows)

    def scalar_one(self):
        return self._scalar

    def scalar(self):
        return self._scalar


class FakeDB:
    def __init__(self, status="published", published_revision_id=10):
        self.study = {
            "id": 7, "created_by": 1, "status": status,
            "visibility": "shared" if status == "published" else "private",
            "published_revision_id": published_revision_id,
            "deleted_at": None, "title": "Gênesis 1", "passage_label": "Gênesis 1",
            "author": "Lucas",
        }
        self.latest_revision_id = 10
        self.latest_version = 3
        self.previous_metadata = {
            "provider": "externo", "model": "claude",
            "generation": {"anchors": {"tese": "t"}, "blocks": {}},
            "checklist": {"fontes": True},
        }
        self.reviews = []  # (revision_id, decision)
        self.inserted = []
        self.calls = []
        self.committed = False

    def execute(self, statement, params=None):
        sql = " ".join(str(statement).split())
        params = params or {}
        self.calls.append((sql, params))
        if "LEFT JOIN app_users" in sql:
            row = dict(self.study)
            row.update({
                "revision_id": self.latest_revision_id,
                "version_number": self.latest_version,
                "content": {"title": "Gênesis 1", "summary": "resumo novo",
                            "audience_age_group": "adult"},
                "generated_by_model": "claude",
                "generation_metadata": self.previous_metadata,
                "change_summary": "correção",
                "revision_created_at": None,
            })
            return FakeResult([row])
        if "SELECT version_number,content FROM study_revisions" in sql:
            return FakeResult([{"version_number": 3, "content": {
                "title": "Gênesis 1", "summary": "resumo antigo",
                "audience_age_group": "adult"}}])
        if "SELECT decision FROM study_reviews" in sql:
            decisions = [d for r, d in self.reviews if r == params["revision"]]
            return FakeResult(scalar=decisions[-1] if decisions else None)
        if "FROM shared_studies" in sql and sql.startswith("SELECT"):
            return FakeResult([dict(self.study)])
        if "SELECT id,content,generation_metadata FROM study_revisions" in sql:
            return FakeResult([{"id": self.latest_revision_id,
                                "content": {"title": "Gênesis 1", "passage_label": "Gênesis 1"},
                                "generation_metadata": self.previous_metadata}])
        if "SELECT id,generation_metadata FROM study_revisions" in sql:
            return FakeResult([{"id": self.latest_revision_id,
                                "generation_metadata": self.previous_metadata}])
        if "COALESCE(MAX(version_number)" in sql:
            return FakeResult(scalar=self.latest_version + 1)
        if "INSERT INTO study_revisions" in sql:
            self.inserted.append(params)
            self.latest_revision_id = 99
            self.latest_version = params["version"]
            return FakeResult(scalar=99)
        if "published_revision_id=COALESCE" in sql:
            if self.study["published_revision_id"] is None:
                self.study["published_revision_id"] = params["previous"]
            return FakeResult([])
        if "SET status='draft'" in sql:
            self.study["status"] = "draft"
            return FakeResult([])
        if "SET status='in_review'" in sql:
            self.study["status"] = "in_review"
            return FakeResult([])
        if "SET status='published'" in sql:
            self.study["status"] = "published"
            self.study["visibility"] = "shared"
            self.study["published_revision_id"] = params["revision"]
            return FakeResult([])
        if "SELECT id FROM study_revisions" in sql:
            return FakeResult(scalar=self.latest_revision_id)
        if "INSERT INTO study_reviews" in sql:
            self.reviews.append((params["revision"], params["decision"]))
            return FakeResult([])
        if "EXISTS" in sql and "study_reviews" in sql:
            return FakeResult(scalar=any(
                r == params["r"] and d == "approved" for r, d in self.reviews))
        return FakeResult([])

    def commit(self):
        self.committed = True


AUTHOR = {"id": 1, "email": "autor@example.com", "roles": ["editor_admin"]}
REVIEWER = {"id": 2, "email": "revisora@example.com", "roles": ["editor_admin"]}
PAYLOAD = editorial.RevisionPayload(
    content={"title": "Gênesis 1", "summary": "resumo novo"},
    change_summary="Cortar repetição")


def test_editar_publicado_cria_revisao_pendente_sem_despublicar():
    db = FakeDB()
    result = editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    assert result["pending_revision"] is True
    assert result["published_unchanged"] is True
    assert result["status"] == "published"
    # Nada do que está no ar mudou.
    assert db.study["status"] == "published"
    assert db.study["visibility"] == "shared"
    assert db.study["published_revision_id"] == 10
    # Metadados preservados, com a edição manual registrada por cima.
    metadata = json.loads(db.inserted[0]["metadata"])
    assert metadata["provider"] == "externo"
    assert metadata["checklist"] == {"fontes": True}
    assert metadata["manual_edit"]["based_on_revision_id"] == 10
    assert metadata["manual_edit"]["pending_published_revision"] is True


def test_editar_publicado_legado_fixa_revisao_anterior_no_ar():
    db = FakeDB(published_revision_id=None)
    editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    assert db.study["published_revision_id"] == 10
    assert db.study["status"] == "published"


def test_fluxo_enviar_parecer_republicar_revisao_pendente():
    db = FakeDB()
    editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)

    sent = editorial.submit(7, user=AUTHOR, db=db)
    assert sent["pending_revision"] is True
    assert db.study["status"] == "published"
    assert db.study["published_revision_id"] == 10

    # Autor não revisa o próprio estudo pela regra normal.
    with pytest.raises(HTTPException) as exc:
        editorial.review(7, editorial.ReviewPayload(decision="approved"),
                         user=AUTHOR, db=db)
    assert exc.value.status_code == 403

    # Sem parecer aprovado, republicar é recusado e nada muda no ar.
    with pytest.raises(HTTPException) as exc:
        editorial.publish(7, user=REVIEWER, db=db)
    assert exc.value.status_code == 409
    assert db.study["published_revision_id"] == 10

    editorial.review(7, editorial.ReviewPayload(decision="approved"),
                     user=REVIEWER, db=db)
    assert db.study["status"] == "published"
    assert db.study["published_revision_id"] == 10

    published = editorial.publish(7, user=REVIEWER, db=db)
    assert published["published_revision_id"] == 99
    assert db.study["published_revision_id"] == 99


def test_parecer_correcoes_nao_despublica():
    db = FakeDB()
    editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    editorial.review(7, editorial.ReviewPayload(decision="changes_requested"),
                     user=REVIEWER, db=db)
    assert db.study["status"] == "published"
    assert db.study["published_revision_id"] == 10


def test_rascunho_continua_como_antes():
    db = FakeDB(status="draft", published_revision_id=None)
    result = editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    assert result == {"revision_id": 99, "version_number": 4, "status": "draft"}
    assert db.study["status"] == "draft"
    metadata = json.loads(db.inserted[0]["metadata"])
    assert metadata["provider"] == "externo"
    assert metadata["manual_edit"]["pending_published_revision"] is False


def test_arquivado_continua_bloqueado():
    db = FakeDB(status="archived", published_revision_id=None)
    with pytest.raises(HTTPException) as exc:
        editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    assert exc.value.status_code == 409


def test_detalhe_expoe_revisao_pendente_e_campos_alterados():
    db = FakeDB()
    editorial.save_revision(7, PAYLOAD, user=AUTHOR, db=db)
    editorial.review(7, editorial.ReviewPayload(decision="approved"),
                     user=REVIEWER, db=db)
    detail = editorial.editorial_study(7, user=AUTHOR, db=db)
    assert detail["has_pending_revision"] is True
    assert detail["published_version_number"] == 3
    assert detail["pending_changed_fields"] == ["summary"]
    assert detail["pending_review_decision"] == "approved"
