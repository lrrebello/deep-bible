"""História Kids em PDF: montagem sem IA e endpoint de exportação.

Os testes de montagem são puros (sem banco); os de endpoint exigem o
PostgreSQL de teste, como o restante da suíte de integração.
"""

import io
import json
import os
import re
import uuid
import zlib
from pathlib import Path

import pytest
from PIL import Image

from app.services.studies.kids_pdf import (
    build_kids_story_pdf, kids_story_filename, match_stages_to_scenes,
    normalize_audience, plan_kids_story, KidsStage,
)

needs_db = pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Defina TEST_DATABASE_URL para rodar os testes de integração.")


def _image_bytes(fmt="PNG", color=(240, 180, 60), size=(320, 240)):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format=fmt)
    return buffer.getvalue()


def _child_content():
    return {
        "title": "Deus protege o seu povo",
        "subtitle": "Uma história para crianças em Apocalipse 12",
        "summary": "Jesus já venceu e Deus cuida do seu povo. Para pensar: você confia em Deus?",
        "audience_age_group": "child",
        "structure": [
            {"title": "A mulher brilhante", "reference": "Ap 12,1-2",
             "explanation": "Deus mostra o seu povo como uma mulher cheia de luz."},
            {"title": "O dragão aparece", "reference": "Ap 12,3-4",
             "explanation": "O inimigo de Deus aparece, mas não vence."},
            {"title": "O filho está seguro", "reference": "Ap 12,5-6",
             "explanation": "O filho vai para perto de Deus, e a mulher é cuidada no deserto."},
            {"title": "A batalha no céu", "reference": "Ap 12,7-12",
             "explanation": "Os anjos de Deus vencem o dragão, e o céu comemora."},
            {"title": "Asas de águia", "reference": "Ap 12,13-17",
             "explanation": "Deus protege a mulher, e quem segue Jesus não está sozinho."},
        ],
        "visual_scenes": [
            {"title": "A mulher com o sol e as estrelas", "reference": "Ap 12,1",
             "description": "A mulher brilhante no céu."},
            {"title": "O dragão vermelho", "reference": "Ap 12,3",
             "description": "O grande dragão aparece."},
            {"title": "Os anjos de Deus vencem", "reference": "Ap 12,7-9",
             "description": "Miguel e os anjos vencem o dragão."},
            {"title": "Asas de águia para um lugar seguro", "reference": "Ap 12,14",
             "description": "A mulher voa para o lugar que Deus preparou."},
        ],
        "pastoral_reflections": [
            "Jesus já venceu. Pergunta para hoje: quando você sente medo, você lembra que Jesus é mais forte? (Ap 12,11)",
            "Deus prepara um lugar seguro. Pergunta para hoje: de que jeito Deus tem cuidado de você? (Ap 12,6)",
        ],
        # Camadas de adulto que NÃO podem entrar na historinha.
        "theological_topics": [{"topic": "Tema adulto secreto"}],
        "limitations": ["Limitação adulta secreta"],
        "historical_context": [{"title": "Contexto adulto secreto"}],
    }


def _pdf_text(pdf: bytes) -> str:
    """Texto dos streams do PDF (suficiente para conferir o conteúdo)."""
    import base64

    chunks = []
    for match in re.finditer(rb"stream\r?\n(.*?)endstream", pdf, re.DOTALL):
        raw = match.group(1).strip(b"\r\n")
        for decode in (lambda data: zlib.decompress(base64.a85decode(data, adobe=True)),
                       zlib.decompress):
            try:
                chunks.append(decode(raw))
                break
            except Exception:
                continue
        else:
            chunks.append(raw)
    text = b"\n".join(chunks).decode("cp1252", errors="ignore")
    # Acentos saem escapados em octal nos literais do PDF (\351 = é).
    return re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), text)


def test_stage_scene_matching_by_reference_not_position():
    content = _child_content()
    story = plan_kids_story(content, "Apocalipse 12", {-1, 0, 1, 2, 3})
    # 5 etapas, 4 cenas: a batalha (etapa 4) casa com a cena dos anjos
    # (índice 2) pela referência, e "O filho está seguro" fica sem cena.
    assert [stage.scene_index for stage in story.stages] == [0, 1, None, 2, 3]
    assert story.cover_missing is False
    assert story.missing_scenes == []


def test_matching_without_references_uses_titles():
    stages = [KidsStage(title="Asas de águia", reference="", body="x"),
              KidsStage(title="A mulher brilhante", reference="", body="y")]
    scenes = [{"title": "A mulher com o sol"}, {"title": "Asas de águia no deserto"}]
    match_stages_to_scenes(stages, scenes)
    assert [stage.scene_index for stage in stages] == [1, 0]


def test_build_pdf_with_approved_images():
    content = _child_content()
    images = {-1: _image_bytes("PNG"), 0: _image_bytes("JPEG", (90, 160, 240)),
              2: _image_bytes("WEBP", (120, 200, 120)), 3: _image_bytes("PNG", (240, 120, 120))}
    pdf, story = build_kids_story_pdf(content, "Apocalipse 12", images)
    assert pdf.startswith(b"%PDF")
    assert story.cover_missing is False
    # Cena 1 (dragão) sem imagem aprovada: aviso, página só com texto.
    assert story.missing_scenes == [{"scene_index": 1, "title": "O dragão vermelho"}]
    text = _pdf_text(pdf)
    for expected in ("Deus protege o seu povo", "Apocalipse 12", "A mulher brilhante",
                     "A batalha no céu", "Asas de águia", "Para pensar",
                     "Jesus já venceu"):
        assert expected in text
    for forbidden in ("Tema adulto secreto", "Limitação adulta secreta",
                      "Contexto adulto secreto"):
        assert forbidden not in text
    # Capa + 5 etapas + Para pensar.
    assert len(re.findall(rb"/Type\s*/Page[^s]", pdf)) == 7
    assert pdf.count(b"/Subtype /Image") >= 4


def test_build_pdf_without_any_image():
    pdf, story = build_kids_story_pdf(_child_content(), "Apocalipse 12", {})
    assert pdf.startswith(b"%PDF")
    assert story.cover_missing is True
    assert [item["scene_index"] for item in story.missing_scenes] == [0, 1, 2, 3]
    assert "Para pensar" in _pdf_text(pdf)


def test_build_pdf_rejects_wrong_audience():
    for audience in ("adult", "youth"):
        content = _child_content()
        content["audience_age_group"] = audience
        with pytest.raises(ValueError, match="só é exportada de estudo para crianças"):
            build_kids_story_pdf(content, "Apocalipse 12", {})
    assert normalize_audience({}) == "adult"
    assert normalize_audience({"generation_metadata": {"audience_age_group": "infantil"}}) == "child"
    assert kids_story_filename("Deus protege o seu povo", "Apocalipse 12") == \
        "deus-protege-o-seu-povo-apocalipse-12-kids.pdf"


def _make_child_study(owner_id, status="draft", visibility="private", audience="child"):
    from sqlalchemy import text

    from app.db.session import SessionLocal
    from tests.test_library import _insert_study

    sid, _title = _insert_study(owner_id, status, visibility, audience=audience)
    content = _child_content()
    content["audience_age_group"] = audience
    with SessionLocal() as db:
        db.execute(text("UPDATE shared_studies SET passage_label='Apocalipse 12', "
                        "published_revision_id=(SELECT id FROM study_revisions WHERE study_id=:i LIMIT 1) "
                        "WHERE id=:i"), {"i": sid})
        db.execute(text("UPDATE study_revisions SET content=CAST(:c AS jsonb) WHERE study_id=:i"),
                   {"i": sid, "c": json.dumps(content)})
        db.commit()
    return sid


def _approve_image(study_id, owner_id, scene_index):
    from sqlalchemy import text

    from app.db.session import SessionLocal

    root = Path(__file__).resolve().parents[1] / "storage" / "study-images"
    root.mkdir(parents=True, exist_ok=True)
    filename = f"test-kids-{uuid.uuid4().hex}.png"
    (root / filename).write_bytes(_image_bytes("PNG"))
    with SessionLocal() as db:
        db.execute(text("""
            INSERT INTO study_images(study_id,scene_index,title,prompt,storage_filename,
                                     public_url,model_name,status,created_by,reviewed_at)
            VALUES (:s,:i,'Cena','teste',:f,:u,'Upload manual','approved',:o,NOW())
        """), {"s": study_id, "i": scene_index, "f": filename,
               "u": f"/api/v1/library/images/{filename}", "o": owner_id})
        db.commit()
    return root / filename


@needs_db
def test_kids_story_endpoint_owner_draft_and_readiness(client, make_user):
    # Exportação é administrativa: dono/revisor não exporta, editor sim.
    owner = make_user(["editor_admin"])
    sid = _make_child_study(owner["id"])
    files = [_approve_image(sid, owner["id"], index) for index in (-1, 0, 2, 3)]
    try:
        readiness = client.get(f"/api/v1/library/studies/{sid}/kids-story",
                               headers=owner["headers"])
        assert readiness.status_code == 200, readiness.text
        body = readiness.json()
        assert body["cover_missing"] is False
        assert body["missing_scenes"] == [{"scene_index": 1, "title": "O dragão vermelho"}]

        r = client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf",
                       headers=owner["headers"])
        assert r.status_code == 200, r.text
        assert r.headers["content-type"].startswith("application/pdf")
        assert "deus-protege-o-seu-povo-apocalipse-12-kids.pdf" in \
            r.headers["content-disposition"]
        assert r.headers["x-bereia-kids-missing-scenes"] == "1"
        assert r.content.startswith(b"%PDF")

        # Rascunho não vaza: estranho e visitante recebem 404.
        stranger = make_user()
        assert client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf",
                          headers=stranger["headers"]).status_code == 404
        assert client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf").status_code == 404
    finally:
        for path in files:
            path.unlink(missing_ok=True)


@needs_db
def test_kids_story_endpoint_published_public_and_wrong_audience(client, make_user):
    owner = make_user(["editor_admin"])
    sid = _make_child_study(owner["id"], status="published", visibility="shared")
    # Publicado não é público para exportar: visitante e leitor recebem 403.
    assert client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf").status_code == 403
    reader = make_user(["reader"])
    assert client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf",
                      headers=reader["headers"]).status_code == 403
    reviewer = make_user(["reviewer"])
    assert client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf",
                      headers=reviewer["headers"]).status_code == 403
    r = client.get(f"/api/v1/library/studies/{sid}/kids-story.pdf",
                   headers=owner["headers"])
    assert r.status_code == 200, r.text
    assert r.headers["x-bereia-kids-cover-missing"] == "1"

    adult = _make_child_study(owner["id"], audience="adult")
    denied = client.get(f"/api/v1/library/studies/{adult}/kids-story.pdf",
                        headers=owner["headers"])
    assert denied.status_code == 422
    assert "crianças" in denied.json()["detail"]


@needs_db
def test_child_story_reader_pdf_published_child_only(client, make_user):
    # PDF da família no Bereia: leitor logado baixa o infantil publicado;
    # visitante não baixa (vitrine), e adulto não tem história ilustrada.
    owner = make_user(["editor_admin"])
    sid = _make_child_study(owner["id"], status="published", visibility="shared")
    assert client.get(
        f"/api/v1/library/studies/{sid}/historia-infantil.pdf").status_code == 401
    reader = make_user(["reader"])
    r = client.get(f"/api/v1/library/studies/{sid}/historia-infantil.pdf",
                   headers=reader["headers"])
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("application/pdf")
    assert r.content.startswith(b"%PDF")

    adult = _make_child_study(owner["id"], audience="adult",
                              status="published", visibility="shared")
    denied = client.get(f"/api/v1/library/studies/{adult}/historia-infantil.pdf",
                        headers=reader["headers"])
    assert denied.status_code == 422
