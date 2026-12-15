"""Correção manual de ponto do mapa: proposta pendente, nunca edição no ar.

PATCH /api/v1/admin/images/maps/{map_id}/locations/{location_id}
"""
import json

from sqlalchemy import text

from app.db.session import SessionLocal
from tests.test_library import _insert_study

PLAN = {
    "event": "De Jerusalém a Betânia",
    "map_type": "itinerary",
    "route_stages": [
        {"place": "Jerusalém", "visit_order": 1},
        {"place": "Betânia", "visit_order": 2},
    ],
    "context_places": [{"name": "Betânia"}],
    "verified_locations": [
        {"name": "Jerusalém", "modern_name": "Jerusalém", "latitude": 31.778,
         "longitude": 35.2354, "confidence": "high", "visit_order": 1},
        {"id": "bethany", "name": "Betânia", "modern_name": "al-Eizariya",
         "latitude": 31.7714, "longitude": 35.2613, "confidence": "approximate",
         "visit_order": 2},
    ],
    "uncertainty_note": "Betânia é identificação tradicional.",
}


def _published_study_with_approved_map(owner_id):
    sid, _ = _insert_study(owner_id, "published", "shared")
    with SessionLocal() as db:
        revision_id = db.execute(
            text("SELECT id FROM study_revisions WHERE study_id=:i"), {"i": sid}
        ).scalar_one()
        db.execute(text("UPDATE shared_studies SET published_revision_id=:r WHERE id=:i"),
                   {"r": revision_id, "i": sid})
        map_id = db.execute(text("""
            INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,
                                   map_plan,prompt,storage_filename,model_name,status,
                                   created_by,reviewed_by,reviewed_at)
            VALUES(:s,:r,'Mapa aprovado','De Jerusalém a Betânia','itinerary',
                   CAST(:plan AS jsonb),'prompt',NULL,'Atlas vetorial editorial',
                   'approved',:u,:u,NOW())
            RETURNING id
        """), {"s": sid, "r": revision_id, "plan": json.dumps(PLAN), "u": owner_id}).scalar_one()
        db.commit()
    return sid, revision_id, map_id


def _map_row(map_id):
    with SessionLocal() as db:
        return db.execute(text("SELECT * FROM study_maps WHERE id=:i"),
                          {"i": map_id}).mappings().first()


def test_correction_creates_pending_proposal_without_touching_published_map(client, make_user):
    owner = make_user()
    corrector = make_user(["reviewer"])
    approver = make_user(["reviewer"])
    sid, published_revision_id, map_id = _published_study_with_approved_map(owner["id"])

    # Sem permissão de revisão, sem correção.
    stranger = make_user()
    r = client.patch(f"/api/v1/admin/images/maps/{map_id}/locations/bethany",
                     headers=stranger["headers"],
                     json={"name": "Betânia", "confidence": "disputed",
                           "latitude": 31.77, "longitude": 35.26})
    assert r.status_code == 403, r.text

    # Vocabulário de confiança e coordenadas plausíveis são validados.
    for payload in (
        {"name": "Betânia", "confidence": "certeza_absoluta", "latitude": 31.77, "longitude": 35.26},
        {"name": "Betânia", "confidence": "disputed", "latitude": -15.8, "longitude": -47.9},
        {"name": "  ", "confidence": "disputed", "latitude": 31.77, "longitude": 35.26},
    ):
        r = client.patch(f"/api/v1/admin/images/maps/{map_id}/locations/bethany",
                         headers=corrector["headers"], json=payload)
        assert r.status_code == 422, r.text
    r = client.patch(f"/api/v1/admin/images/maps/{map_id}/locations/nao-existe",
                     headers=corrector["headers"],
                     json={"name": "X", "confidence": "high", "latitude": 31.7, "longitude": 35.2})
    assert r.status_code == 404, r.text
    r = client.patch("/api/v1/admin/images/maps/999999999/locations/bethany",
                     headers=corrector["headers"],
                     json={"name": "X", "confidence": "high", "latitude": 31.7, "longitude": 35.2})
    assert r.status_code == 404, r.text

    # Correção válida: nasce proposta pendente nova, fora do ar.
    r = client.patch(f"/api/v1/admin/images/maps/{map_id}/locations/bethany",
                     headers=corrector["headers"],
                     json={"name": "Betânia (al-Eizariya)", "confidence": "disputed",
                           "latitude": 31.7701, "longitude": 35.2601})
    assert r.status_code == 200, r.text
    proposal = r.json()
    assert proposal["status"] == "pending"
    assert proposal["map_id"] != map_id
    assert proposal["requires_separate_approval"] is True
    # Revisão de trabalho nova; a publicada continua fixada.
    assert proposal["revision_id"] != published_revision_id
    with SessionLocal() as db:
        study = db.execute(text(
            "SELECT status,published_revision_id FROM shared_studies WHERE id=:i"),
            {"i": sid}).mappings().first()
    assert study["status"] == "published"
    assert study["published_revision_id"] == published_revision_id

    # Mapa aprovado/publicado intacto; biblioteca continua servindo ele.
    source = _map_row(map_id)
    assert source["status"] == "approved"
    assert source["map_plan"] == PLAN
    published_maps = client.get(f"/api/v1/library/studies/{sid}/maps").json()
    assert [m["id"] for m in published_maps] == [map_id]

    # Proposta carrega a correção + proveniência; nome acompanha as etapas.
    row = _map_row(proposal["map_id"])
    assert row["status"] == "pending" and row["created_by"] == corrector["id"]
    locations = {loc.get("id") or loc["name"]: loc for loc in row["map_plan"]["verified_locations"]}
    assert locations["bethany"]["name"] == "Betânia (al-Eizariya)"
    assert locations["bethany"]["confidence"] == "disputed"
    assert locations["bethany"]["latitude"] == 31.7701
    assert row["map_plan"]["route_stages"][1]["place"] == "Betânia (al-Eizariya)"
    assert row["map_plan"]["context_places"][0]["name"] == "Betânia (al-Eizariya)"
    corrections = row["map_plan"]["manual_corrections"]
    assert len(corrections) == 1
    assert corrections[0]["previous"]["name"] == "Betânia"
    assert corrections[0]["corrected_by"] == corrector["id"]
    assert corrections[0]["source_map_id"] == map_id
    assert row["map_plan"]["provenance"]["origin"] == "manual_point_correction"

    # Auditoria registrada.
    with SessionLocal() as db:
        audit = db.execute(text("""
            SELECT details FROM audit_logs
            WHERE action='study.map_point_corrected' AND entity_id=:i
        """), {"i": str(proposal["map_id"])}).mappings().all()
    assert len(audit) == 1
    assert audit[0]["details"]["source_map_id"] == map_id
    assert audit[0]["details"]["study_id"] == sid

    # Segundo ponto corrigido em sequência acumula na MESMA proposta pendente
    # (location_id pelo nome, quando o ponto não tem id).
    r = client.patch(f"/api/v1/admin/images/maps/{proposal['map_id']}/locations/Jerusalém",
                     headers=corrector["headers"],
                     json={"name": "Jerusalém", "confidence": "high",
                           "latitude": 31.7767, "longitude": 35.2345})
    assert r.status_code == 200, r.text
    assert r.json()["map_id"] == proposal["map_id"]
    assert r.json()["amended_pending_proposal"] is True
    row = _map_row(proposal["map_id"])
    assert len(row["map_plan"]["manual_corrections"]) == 2
    with SessionLocal() as db:
        pending = db.execute(text(
            "SELECT COUNT(*) FROM study_maps WHERE study_id=:i AND status='pending'"),
            {"i": sid}).scalar_one()
    assert pending == 1

    # Quem corrigiu não aprova a própria proposta; outra pessoa aprova.
    r = client.post(f"/api/v1/admin/images/maps/{proposal['map_id']}/review?decision=approved",
                    headers=corrector["headers"])
    assert r.status_code == 403, r.text
    r = client.post(f"/api/v1/admin/images/maps/{proposal['map_id']}/review?decision=approved",
                    headers=approver["headers"])
    assert r.status_code == 200, r.text
    # Mesmo aprovada, a proposta está na revisão de trabalho: o mapa no ar
    # só muda na republicação do estudo.
    published_maps = client.get(f"/api/v1/library/studies/{sid}/maps").json()
    assert [m["id"] for m in published_maps] == [map_id]


def test_correction_on_draft_attaches_to_current_revision(client, make_user):
    owner = make_user()
    corrector = make_user(["editor_admin"])
    sid, _ = _insert_study(owner["id"], "draft", "private")
    with SessionLocal() as db:
        revision_id = db.execute(
            text("SELECT id FROM study_revisions WHERE study_id=:i"), {"i": sid}
        ).scalar_one()
        map_id = db.execute(text("""
            INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,
                                   map_plan,prompt,storage_filename,model_name,status,created_by)
            VALUES(:s,:r,'Mapa pendente','Evento','itinerary',CAST(:plan AS jsonb),
                   'prompt',NULL,'Atlas vetorial editorial','pending',:u)
            RETURNING id
        """), {"s": sid, "r": revision_id, "plan": json.dumps(PLAN), "u": owner["id"]}).scalar_one()
        db.commit()

    r = client.patch(f"/api/v1/admin/images/maps/{map_id}/locations/bethany",
                     headers=corrector["headers"],
                     json={"name": "Betânia", "confidence": "approximate",
                           "latitude": 31.772, "longitude": 35.262})
    assert r.status_code == 200, r.text
    assert r.json()["revision_id"] == revision_id
    assert _map_row(map_id)["map_plan"] == PLAN  # origem intacta
    with SessionLocal() as db:
        revisions = db.execute(text(
            "SELECT COUNT(*) FROM study_revisions WHERE study_id=:i"), {"i": sid}).scalar_one()
    assert revisions == 1  # rascunho não ganha revisão nova só pela correção
