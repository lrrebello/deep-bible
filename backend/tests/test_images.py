import json
import uuid

import pytest
from sqlalchemy import text

from app.db.session import SessionLocal
from tests.test_library import _insert_study

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


@pytest.fixture()
def restore_image_config(client):
    with SessionLocal() as db:
        old = db.execute(text("SELECT * FROM image_provider_configs WHERE id=1")).mappings().first()
    yield
    with SessionLocal() as db:
        db.execute(text("DELETE FROM image_provider_configs WHERE id=1"))
        if old:
            db.execute(text("""INSERT INTO image_provider_configs(id,provider_slug,model_name,encrypted_api_key,active)
                VALUES(1,:p,:m,:k,:a)"""), {"p": old["provider_slug"], "m": old["model_name"], "k": old["encrypted_api_key"], "a": old["active"]})
        db.commit()


ACCOUNT = "0123456789abcdef0123456789abcdef"


def test_only_superadmin_can_configure_images(client, make_user):
    user = make_user()
    assert client.get("/api/v1/admin/images/config", headers=user["headers"]).status_code == 403
    assert client.put("/api/v1/admin/images/config", headers=user["headers"], json={"provider": "cloudflare"}).status_code == 403


def test_cloudflare_config_roundtrip_and_generation(client, make_user, monkeypatch, restore_image_config):
    admin = make_user(["superadmin"])
    h = admin["headers"]
    model = "@cf/black-forest-labs/flux-1-schnell"
    r = client.put("/api/v1/admin/images/config", headers=h, json={"provider": "cloudflare", "model_name": model, "api_key": "tok-secreto", "account_id": ACCOUNT, "active": True})
    assert r.status_code == 200, r.text
    cfg = client.get("/api/v1/admin/images/config", headers=h).json()
    assert cfg["provider"] == "cloudflare" and cfg["account_id"] == ACCOUNT and cfg["has_api_key"] is True
    assert "tok-secreto" not in json.dumps(cfg)
    # chave não é gravada em texto puro
    with SessionLocal() as db:
        stored = db.execute(text("SELECT encrypted_api_key FROM image_provider_configs WHERE id=1")).scalar()
    assert "tok-secreto" not in stored and ACCOUNT not in stored
    # trocar só o Account ID mantém o token
    assert client.put("/api/v1/admin/images/config", headers=h, json={"provider": "cloudflare", "model_name": model, "account_id": "f" * 32, "active": True}).status_code == 200
    assert client.get("/api/v1/admin/images/config", headers=h).json()["account_id"] == "f" * 32

    captured = {}

    def fake(account, token, model_name, prompt):
        captured.update(account=account, token=token, model=model_name, prompt=prompt)
        return PNG
    monkeypatch.setattr("app.api.v1.editorial.generate_cloudflare_image", fake)

    owner = make_user(["reviewer"])
    sid, _ = _insert_study(owner["id"], "in_review", "private")
    with SessionLocal() as db:
        db.execute(text("UPDATE study_revisions SET content = content || CAST(:c AS jsonb) WHERE study_id=:i"),
                   {"i": sid, "c": json.dumps({"visual_scenes": [{"title": "Cena", "description": "Descrição da cena", "image_brief": "Luz suave, oliveiras"}]})})
        db.commit()
    g = client.post(f"/api/v1/admin/images/studies/{sid}/generate", headers=owner["headers"], json={"scene_index": 0})
    assert g.status_code == 200, g.text
    assert captured["token"] == "tok-secreto" and captured["account"] == "f" * 32 and captured["model"] == model
    assert "Luz suave, oliveiras" in captured["prompt"] and len(captured["prompt"]) <= 2000  # image_brief é usado
    assert g.json()["url"].endswith(".png")
    assert g.json()["url"].startswith("/api/v1/library/images/")
    assert client.get(g.json()["url"]).status_code == 404
    editorial_images = client.get(f"/api/v1/admin/images/studies/{sid}", headers=owner["headers"]).json()
    preview_url = editorial_images[0]["public_url"]
    owner_preview = client.get(preview_url, headers=owner["headers"])
    assert owner_preview.status_code == 200 and owner_preview.content.startswith(bytes([137, 80, 78, 71]))
    stranger = make_user()
    assert client.get(preview_url, headers=stranger["headers"]).status_code == 403
    assert client.get(f"/api/v1/admin/images/studies/{sid}", headers=stranger["headers"]).status_code == 403

    # imagem pendente não aparece na biblioteca; aprovada aparece (somente em estudo publicado)
    with SessionLocal() as db:
        db.execute(text("UPDATE shared_studies SET status='published', visibility='shared', published_at=NOW() WHERE id=:i"), {"i": sid})
        db.commit()
    assert client.get(f"/api/v1/library/studies/{sid}/images").json() == []
    self_review = client.post(f"/api/v1/admin/images/{g.json()['image_id']}/review", params={"decision": "approved"}, headers=owner["headers"])
    assert self_review.status_code == 403
    reviewer = make_user(["reviewer"])
    assert client.post(f"/api/v1/admin/images/{g.json()['image_id']}/review", params={"decision": "approved"}, headers=reviewer["headers"]).status_code == 200
    imgs = client.get(f"/api/v1/library/studies/{sid}/images").json()
    assert len(imgs) == 1 and imgs[0]["scene_index"] == 0
    delivered = client.get(imgs[0]["public_url"])
    assert delivered.status_code == 200 and delivered.content.startswith(bytes([137, 80, 78, 71]))


def test_images_of_unpublished_study_are_not_public(client, make_user):
    owner = make_user()
    sid, _ = _insert_study(owner["id"], "draft", "private")
    assert client.get(f"/api/v1/library/studies/{sid}/images").status_code == 404


def test_cloudflare_requires_token_when_switching_provider(client, make_user, restore_image_config):
    admin = make_user(["superadmin"])
    r = client.put("/api/v1/admin/images/config", headers=admin["headers"], json={"provider": "cloudflare", "model_name": "@cf/black-forest-labs/flux-1-schnell", "account_id": ACCOUNT, "active": True})
    assert r.status_code == 422


def test_cloudflare_module_validates_inputs():
    from app.services.images.cloudflare import generate_cloudflare_image
    with pytest.raises(ValueError):
        generate_cloudflare_image("../../x", "t", "@cf/black-forest-labs/flux-1-schnell", "p")
    with pytest.raises(ValueError):
        generate_cloudflare_image(ACCOUNT, "t", "@cf/outro/modelo", "p")


class _FakeResponse:
    def __init__(self, body, content_type):
        self._body, self.headers = body, {"Content-Type": content_type}
    def read(self): return self._body
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_cloudflare_module_parses_json_and_binary(monkeypatch):
    import base64
    from app.services.images import cloudflare as cf
    seen = {}

    def fake_urlopen(request, timeout=0):
        seen["url"], seen["auth"], seen["body"] = request.full_url, request.headers.get("Authorization"), json.loads(request.data)
        return _FakeResponse(json.dumps({"result": {"image": base64.b64encode(PNG).decode()}, "success": True}).encode(), "application/json")
    monkeypatch.setattr(cf.urllib.request, "urlopen", fake_urlopen)
    assert cf.generate_cloudflare_image(ACCOUNT, "tok", "@cf/black-forest-labs/flux-1-schnell", "x" * 5000) == PNG
    assert seen["url"].endswith(f"/accounts/{ACCOUNT}/ai/run/@cf/black-forest-labs/flux-1-schnell")
    assert seen["auth"] == "Bearer tok" and len(seen["body"]["prompt"]) <= 2000

    monkeypatch.setattr(cf.urllib.request, "urlopen", lambda r, timeout=0: _FakeResponse(PNG, "image/png"))
    assert cf.generate_cloudflare_image(ACCOUNT, "tok", "@cf/bytedance/stable-diffusion-xl-lightning", "p") == PNG


def _study_with_scene(owner_id):
    sid, _ = _insert_study(owner_id, "draft", "private")
    with SessionLocal() as db:
        db.execute(text("UPDATE study_revisions SET content = content || CAST(:c AS jsonb) WHERE study_id=:i"),
                   {"i": sid, "c": json.dumps({"visual_scenes": [{"title": "Cena do jardim", "description": "Descrição", "image_brief": "Luz suave"}]})})
        db.commit()
    return sid


def test_manual_image_upload_pending_with_provenance(client, make_user):
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    r = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                    files={"file": ("cena.png", PNG, "image/png")},
                    data={"scene_index": "0", "caption": "O jardim à noite", "alt_text": "Oliveiras sob a lua"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "pending" and body["scene_index"] == 0
    assert body["title"] == "O jardim à noite" and body["model"] == "Upload manual"
    images = client.get(f"/api/v1/admin/images/studies/{sid}", headers=owner["headers"]).json()
    assert len(images) == 1 and images[0]["status"] == "pending"
    assert "upload" in images[0]["prompt"] and "Oliveiras sob a lua" in images[0]["prompt"]
    # quem enviou não aprova a própria imagem; outra pessoa aprova
    assert client.post(f"/api/v1/admin/images/{body['image_id']}/review",
                       params={"decision": "approved"}, headers=owner["headers"]).status_code == 403
    reviewer = make_user(["reviewer"])
    assert client.post(f"/api/v1/admin/images/{body['image_id']}/review",
                       params={"decision": "approved"}, headers=reviewer["headers"]).status_code == 200
    with SessionLocal() as db:
        audit = db.execute(text("SELECT COUNT(*) FROM audit_logs WHERE action='study.image_uploaded_manual' AND entity_id=:id"),
                           {"id": str(body["image_id"])}).scalar_one()
    assert audit == 1


def test_manual_image_upload_central_scene_defaults(client, make_user):
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    r = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                    files={"file": ("capa.jpg", b"\xff\xd8\xff" + b"0" * 32, "image/jpeg")},
                    data={"scene_index": "-1"})
    assert r.status_code == 200, r.text
    assert r.json()["title"] == "Cena central do infográfico"
    assert r.json()["alt_text"] == "Cena central do infográfico"


def test_manual_image_upload_rejects_invalid_type_and_scene(client, make_user):
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    svg = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                      files={"file": ("x.svg", b"<svg onload=alert(1)>", "image/svg+xml")},
                      data={"scene_index": "0"})
    assert svg.status_code == 422 and "PNG, JPEG ou WebP" in svg.json()["detail"]
    mismatch = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                           files={"file": ("x.jpg", PNG, "image/jpeg")},
                           data={"scene_index": "0"})
    assert mismatch.status_code == 422
    bad_scene = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                            files={"file": ("x.png", PNG, "image/png")},
                            data={"scene_index": "7"})
    assert bad_scene.status_code == 422 and "Cena não encontrada" in bad_scene.json()["detail"]
    assert client.get(f"/api/v1/admin/images/studies/{sid}", headers=owner["headers"]).json() == []


def test_manual_image_upload_rejects_oversize(client, make_user, monkeypatch):
    import app.api.v1.editorial as editorial
    monkeypatch.setattr(editorial, "MAX_MANUAL_IMAGE_BYTES", 64)
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    big = b"\x89PNG\r\n\x1a\n" + b"0" * 200
    r = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                    files={"file": ("big.png", big, "image/png")},
                    data={"scene_index": "0"})
    assert r.status_code == 422 and "grande demais" in r.json()["detail"]


def test_manual_image_upload_permission(client, make_user):
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    stranger = make_user()
    r = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=stranger["headers"],
                    files={"file": ("x.png", PNG, "image/png")},
                    data={"scene_index": "0"})
    assert r.status_code == 403
    assert client.post(f"/api/v1/admin/images/studies/{sid}/upload",
                       files={"file": ("x.png", PNG, "image/png")},
                       data={"scene_index": "0"}).status_code in (401, 403)


def test_image_does_not_leak_between_studies_same_passage_different_audience(client, make_user):
    """Regressão (Apocalipse 12 jovem x infantil): imagem enviada para um
    estudo nunca aparece no outro estudo da mesma passagem. O backend
    sempre filtrou por study_id; o vazamento relatado era estado da tela
    sobrevivendo à troca de estudo — este teste trava o lado do servidor."""
    owner = make_user(["reviewer"])
    ids = {}
    for audience in ("youth", "child"):
        sid, _ = _insert_study(owner["id"], "draft", "private")
        with SessionLocal() as db:
            db.execute(text("UPDATE shared_studies SET passage_label='Apocalipse 12' WHERE id=:i"), {"i": sid})
            db.execute(text("UPDATE study_revisions SET content = content || CAST(:c AS jsonb) WHERE study_id=:i"),
                       {"i": sid, "c": json.dumps({
                           "passage_label": "Apocalipse 12",
                           "audience_age_group": audience,
                           "visual_scenes": [{"title": "O dragão", "description": "Cena", "image_brief": "Dragão"}],
                       })})
            db.commit()
        ids[audience] = sid
    assert ids["youth"] != ids["child"]

    r = client.post(f"/api/v1/admin/images/studies/{ids['youth']}/upload", headers=owner["headers"],
                    files={"file": ("dragao-anime.png", PNG, "image/png")},
                    data={"scene_index": "0", "caption": "Dragão anime jovem"})
    assert r.status_code == 200, r.text
    assert r.json()["study_id"] == ids["youth"]

    youth_images = client.get(f"/api/v1/admin/images/studies/{ids['youth']}", headers=owner["headers"]).json()
    child_images = client.get(f"/api/v1/admin/images/studies/{ids['child']}", headers=owner["headers"]).json()
    assert len(youth_images) == 1 and youth_images[0]["title"] == "Dragão anime jovem"
    assert child_images == []
    with SessionLocal() as db:
        owners = db.execute(text("SELECT study_id FROM study_images WHERE id=:i"),
                            {"i": r.json()["image_id"]}).scalars().all()
    assert owners == [ids["youth"]]


def test_manual_upload_same_image_same_scene_does_not_duplicate(client, make_user):
    """Caso Gênesis 12 (2026-12-27): JSON já trazia as imagens e importar
    todas juntas pelo upload manual duplicou cada cena (12 pendentes).
    Mesmo arquivo, mesma cena: devolve a existente, sem nova linha."""
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    first = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                        files={"file": ("01-cena.png", PNG, "image/png")},
                        data={"scene_index": "0", "caption": "Veio no JSON"})
    assert first.status_code == 200 and first.json()["duplicate"] is False
    again = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                        files={"file": ("01-cena.png", PNG, "image/png")},
                        data={"scene_index": "0", "caption": "Upload manual repetido"})
    assert again.status_code == 200, again.text
    assert again.json()["duplicate"] is True
    assert again.json()["image_id"] == first.json()["image_id"]
    assert "não dupliquei" in again.json()["message"].lower()
    images = client.get(f"/api/v1/admin/images/studies/{sid}", headers=owner["headers"]).json()
    assert len(images) == 1 and images[0]["status"] == "pending"


def test_manual_upload_same_image_different_scene_is_allowed(client, make_user):
    """A mesma imagem como cena central e como cena 1 são usos distintos."""
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    for scene in ("-1", "0"):
        r = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                        files={"file": ("cena.png", PNG, "image/png")},
                        data={"scene_index": scene})
        assert r.status_code == 200 and r.json()["duplicate"] is False
    images = client.get(f"/api/v1/admin/images/studies/{sid}", headers=owner["headers"]).json()
    assert sorted(img["scene_index"] for img in images) == [-1, 0]


def test_manual_upload_after_rejection_is_allowed(client, make_user):
    owner = make_user(["reviewer"])
    sid = _study_with_scene(owner["id"])
    first = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                        files={"file": ("cena.png", PNG, "image/png")},
                        data={"scene_index": "0"})
    reviewer = make_user(["reviewer"])
    assert client.post(f"/api/v1/admin/images/{first.json()['image_id']}/review",
                       params={"decision": "rejected"}, headers=reviewer["headers"]).status_code == 200
    again = client.post(f"/api/v1/admin/images/studies/{sid}/upload", headers=owner["headers"],
                        files={"file": ("cena.png", PNG, "image/png")},
                        data={"scene_index": "0"})
    assert again.status_code == 200 and again.json()["duplicate"] is False
    assert again.json()["image_id"] != first.json()["image_id"]
