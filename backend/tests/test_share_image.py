"""Imagem de compartilhamento do infográfico + endpoint público.

Montagem pura (sem banco); o endpoint exige o PostgreSQL de teste,
como o restante da suíte de integração. Só estudo publicado compartilha.
"""

import io
import json
import os
import uuid

import pytest
from PIL import Image

from app.services.studies.share_image import (
    build_share_image, plan_share_image, share_image_filename,
)

needs_db = pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Defina TEST_DATABASE_URL para rodar os testes de integração.")


def _content():
    return {
        "title": "A guerra que já tem vencedor",
        "subtitle": "Um caminho devocional por Apocalipse 12",
        "summary": "Apocalipse 12 mostra a história por trás da história: "
                   "uma mulher que dá à luz, um dragão que quer devorar o "
                   "filho e um povo que vence pelo sangue do Cordeiro.",
        "visual_scenes": [
            {"title": "A mulher vestida do sol", "reference": "Ap 12,1-2",
             "description": "A mulher no céu, com o sol por vestido."},
            {"title": "O grande dragão vermelho", "reference": "Ap 12,3-4",
             "description": "O dragão com sete cabeças e dez chifres."},
            {"title": "Miguel e os anjos em batalha", "reference": "Ap 12,7-9",
             "description": "A guerra no céu, com Miguel e seus anjos."},
        ],
    }


def _image_bytes(color=(240, 180, 60), size=(800, 1000)):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


def test_poster_is_whatsapp_sized_png_with_credit():
    png = build_share_image(_content(), "Apocalipse 12", {-1: _image_bytes()},
                            site_label="bereia.hopto.org/estudo/7")
    with Image.open(io.BytesIO(png)) as image:
        assert image.format == "PNG"
        assert image.size == (1080, 1350)


def test_og_card_is_1200x630():
    png = build_share_image(_content(), "Apocalipse 12", {-1: _image_bytes()},
                            site_label="bereia.hopto.org/estudo/7", og=True)
    with Image.open(io.BytesIO(png)) as image:
        assert image.size == (1200, 630)


def test_poster_without_approved_image_still_builds():
    png = build_share_image(_content(), "Apocalipse 12", {},
                            site_label="bereia.hopto.org/estudo/7")
    with Image.open(io.BytesIO(png)) as image:
        assert image.size == (1080, 1350)
    # Imagem aprovada ilegível não derruba o pôster.
    png = build_share_image(_content(), "Apocalipse 12", {-1: "não é imagem".encode()})
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


def test_plan_uses_infographic_fields_and_skips_empty():
    content = _content()
    content["editorial_infographics"] = {"illustrated": {"steps": [
        {"title": "Etapa do infográfico", "reference": "Ap 12,1",
         "description": "Texto do quadro."},
        {"title": "", "description": ""},
    ]}}
    plan = plan_share_image(content, "Apocalipse 12")
    assert plan["title"] == "A guerra que já tem vencedor"
    assert [step["title"] for step in plan["steps"]] == ["Etapa do infográfico"]
    assert share_image_filename("A guerra que já tem vencedor", "Apocalipse 12") == \
        "bereia-apocalipse-12-a-guerra-que-ja-tem-vencedor.png"


@needs_db
def test_share_image_endpoint_only_for_published(client, make_user):
    from sqlalchemy import text

    from app.db.session import SessionLocal

    owner = make_user()

    def insert(status, visibility):
        with SessionLocal() as db:
            sid = db.execute(text(
                """INSERT INTO shared_studies(cache_key,title,passage_label,status,visibility,created_by)
                   VALUES (:k,'Título','Apocalipse 12',CAST(:s AS varchar),:v,:u) RETURNING id"""),
                {"k": uuid.uuid4().hex + uuid.uuid4().hex, "s": status,
                 "v": visibility, "u": owner["id"]}).scalar_one()
            db.execute(text(
                "INSERT INTO study_revisions(study_id,version_number,content) "
                "VALUES (:i,1,CAST(:c AS jsonb))"),
                {"i": sid, "c": json.dumps(_content())})
            db.commit()
        return sid

    published = insert("published", "shared")
    draft = insert("draft", "private")
    personal = insert("published", "private")

    # Baixar o pôster é só para logado; o cartão OG segue público.
    assert client.get(
        f"/api/v1/library/studies/{published}/share-image.png").status_code == 401
    response = client.get(f"/api/v1/library/studies/{published}/share-image.png",
                          headers=owner["headers"])
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    with Image.open(io.BytesIO(response.content)) as image:
        assert image.size == (1080, 1350)

    og = client.get(f"/api/v1/library/studies/{published}/share-image.png",
                    params={"formato": "og"})
    assert og.status_code == 200
    with Image.open(io.BytesIO(og.content)) as image:
        assert image.size == (1200, 630)

    # Rascunho e estudo pessoal não compartilham.
    assert client.get(f"/api/v1/library/studies/{draft}/share-image.png",
                      headers=owner["headers"]).status_code == 404
    assert client.get(f"/api/v1/library/studies/{personal}/share-image.png",
                      headers=owner["headers"]).status_code == 404
    assert client.get(
        f"/api/v1/library/studies/{published}/share-image.png",
        params={"formato": "story"},
        headers=owner["headers"]).status_code == 422


def test_plan_step_body_is_reader_caption_not_image_briefing():
    content = {
        "title": "Antes que a raiva decida por você",
        "structure": [
            {"title": "Dois irmãos", "reference": "Gn 4,1-2",
             "explanation": "Caim e Abel nascem e crescem com dons diferentes."},
            {"title": "Deus fala", "reference": "Gn 4,6-7",
             "explanation": "Antes da tragédia, Deus chama Caim a dominar o pecado."},
        ],
        "visual_scenes": [
            {"title": "Um bebê chamado Caim", "reference": "Gn 4,1-2",
             "description": "Adão e Eva com o bebê nos braços, com esperança e cansaço no rosto."},
            {"title": "O rosto que caiu", "reference": "Gn 4,5-7",
             "caption": "Deus avisa antes que a raiva vire crime.",
             "description": "Caim irado, enquanto Abel aparece ao fundo com o rebanho."},
            {"title": "Sem legenda nem estrutura", "reference": "Gn 4,16",
             "description": "Caim sozinho no campo, sem mostrar violência."},
        ],
    }
    plan = plan_share_image(content, "Gênesis 4")
    bodies = [step["body"] for step in plan["steps"]]
    assert bodies[0] == "Caim e Abel nascem e crescem com dons diferentes."
    assert bodies[1] == "Deus avisa antes que a raiva vire crime."
    assert bodies[2] == ""
