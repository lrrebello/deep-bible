import json
import uuid

from sqlalchemy import text

from app.db.session import SessionLocal


def _insert_study(owner_id, status="draft", visibility="private", title=None, book_abbr="Gn", audience=None,
                  chapter=1, published_days_ago=0, topics=None, passage_label=None):
    title = title or f"Estudo {uuid.uuid4().hex[:6]}"
    with SessionLocal() as db:
        sid = db.execute(text("""INSERT INTO shared_studies(cache_key,title,passage_label,status,visibility,created_by,published_at)
            VALUES (:k,:t,:p,CAST(:s AS varchar),:v,:u,
                    CASE WHEN CAST(:s AS varchar)='published'
                         THEN NOW() - make_interval(days => CAST(:d AS int)) END) RETURNING id"""),
            {"k": uuid.uuid4().hex + uuid.uuid4().hex, "t": title, "p": passage_label or f"Gênesis {chapter}",
             "s": status, "v": visibility, "u": owner_id, "d": published_days_ago}).scalar_one()
        content = {"title": title, "summary": "Resumo " * 100, "subtitle": "Sub", "translation": "Bíblia X"}
        if audience:
            content["audience_age_group"] = audience
        if topics is not None:
            content["theological_topics"] = topics
        db.execute(text("INSERT INTO study_revisions(study_id,version_number,content) VALUES (:i,1,CAST(:c AS jsonb))"),
                   {"i": sid, "c": json.dumps(content)})
        db.execute(text("INSERT INTO study_passages(study_id,book_id,chapter_start,verse_start,chapter_end,verse_end,position) SELECT :i,id,:ch,1,:ch,31,1 FROM bible_books WHERE abbreviation=:a"),
                   {"i": sid, "a": book_abbr, "ch": chapter})
        db.commit()
    return sid, title


def test_gallery_is_public_and_only_lists_published(client, make_user):
    owner = make_user()
    pub_id, pub_title = _insert_study(owner["id"], "published", "shared")
    draft_id, draft_title = _insert_study(owner["id"], "draft", "private")
    r = client.get("/api/v1/library/studies")  # sem login
    assert r.status_code == 200
    ids = [x["id"] for x in r.json()]
    assert pub_id in ids and draft_id not in ids
    item = next(x for x in r.json() if x["id"] == pub_id)
    assert "content" not in item and len(item["summary"]) <= 400 and item["translation"] == "Bíblia X"
    assert item["books"] == ["Gênesis"]


def test_gallery_filters(client, make_user):
    owner = make_user()
    gn, t1 = _insert_study(owner["id"], "published", "shared", book_abbr="Gn")
    mt, t2 = _insert_study(owner["id"], "published", "shared", book_abbr="Mt")
    by_q = [x["id"] for x in client.get("/api/v1/library/studies", params={"q": t1}).json()]
    assert by_q == [gn]
    nt = [x["id"] for x in client.get("/api/v1/library/studies", params={"testament": "NT"}).json()]
    assert mt in nt and gn not in nt
    assert client.get("/api/v1/library/studies", params={"testament": "XX"}).status_code == 422


def test_gallery_audience_filter(client, make_user):
    # Mesma passagem nos três públicos: o filtro por faixa separa, e estudo
    # antigo sem audience_age_group conta como adulto.
    owner = make_user()
    adult, _ = _insert_study(owner["id"], "published", "shared", audience="adult")
    youth, _ = _insert_study(owner["id"], "published", "shared", audience="youth")
    child, _ = _insert_study(owner["id"], "published", "shared", audience="child")
    legacy, _ = _insert_study(owner["id"], "published", "shared")
    mine = {adult, youth, child, legacy}

    def ids(params=None):
        rows = client.get("/api/v1/library/studies", params=params or {}).json()
        return {x["id"] for x in rows} & mine, {x["id"]: x["audience_age_group"] for x in rows}

    all_ids, audiences = ids()
    assert all_ids == mine
    assert audiences[adult] == "adult" and audiences[youth] == "youth"
    assert audiences[child] == "child" and audiences[legacy] == "adult"
    assert ids({"audience": "adult"})[0] == {adult, legacy}
    assert ids({"audience": "youth"})[0] == {youth}
    assert ids({"audience": "child"})[0] == {child}
    # Combina com os outros filtros e rejeita valor fora da lista.
    assert ids({"audience": "child", "testament": "NT"})[0] == set()
    assert client.get("/api/v1/library/studies", params={"audience": "idosos"}).status_code == 422


def test_gallery_bible_order_is_default_and_sorts_work(client, make_user):
    # Publicados fora de ordem de propósito: o padrão é a ordem bíblica,
    # com as faixas da mesma passagem adjacentes (adulto, jovem, criança).
    owner = make_user()
    marker = uuid.uuid4().hex[:6]
    gn4_child, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn4 criança",
                                 chapter=4, audience="child", published_days_ago=1)
    gn1, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn1",
                           chapter=1, audience="adult", published_days_ago=5)
    gn4_adult, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn4 adulto",
                                 chapter=4, audience="adult", published_days_ago=9)
    mt, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Mt",
                          book_abbr="Mt", chapter=3, audience="adult", published_days_ago=2,
                          passage_label="Mateus 3")
    mine = [gn4_child, gn1, gn4_adult, mt]

    def ordered(params):
        rows = client.get("/api/v1/library/studies", params={"q": marker, **params}).json()
        return [x["id"] for x in rows if x["id"] in mine], rows

    bible, rows = ordered({})
    assert bible == [gn1, gn4_adult, gn4_child, mt]
    assert next(x for x in rows if x["id"] == gn1)["book_name"] == "Gênesis"
    assert ordered({"sort": "recent"})[0] == [gn4_child, mt, gn1, gn4_adult]
    assert ordered({"sort": "oldest"})[0] == [gn4_adult, gn1, mt, gn4_child]
    assert ordered({"sort": "title"})[0] == [gn1, gn4_adult, gn4_child, mt]
    assert client.get("/api/v1/library/studies", params={"sort": "aleatorio"}).status_code == 422


def test_gallery_search_covers_book_and_theme(client, make_user):
    owner = make_user()
    marker = uuid.uuid4().hex[:6]
    themed, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} tema",
                              chapter=4, topics=[{"title": "Ira e reconciliação"}])
    other, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} outro", chapter=2)
    by_theme = [x["id"] for x in client.get(
        "/api/v1/library/studies", params={"q": "reconciliação"}).json()]
    assert themed in by_theme and other not in by_theme
    by_passage = [x["id"] for x in client.get(
        "/api/v1/library/studies", params={"q": f"{marker}"}).json()]
    assert set(by_passage) == {themed, other}


def test_published_detail_hides_drafts(client, make_user):
    owner = make_user()
    draft_id, _ = _insert_study(owner["id"], "draft", "private")
    assert client.get(f"/api/v1/library/studies/{draft_id}").status_code == 404


def test_my_studies_requires_login_and_is_private(client, make_user):
    a, b = make_user(), make_user()
    sid, _ = _insert_study(a["id"], "draft", "private")
    assert client.get("/api/v1/library/my-studies").status_code == 401
    assert sid in [x["id"] for x in client.get("/api/v1/library/my-studies", headers=a["headers"]).json()]
    assert sid not in [x["id"] for x in client.get("/api/v1/library/my-studies", headers=b["headers"]).json()]
    assert client.get(f"/api/v1/library/my-studies/{sid}", headers=a["headers"]).json()["content"]["title"]
    assert client.get(f"/api/v1/library/my-studies/{sid}", headers=b["headers"]).status_code == 404


def _add_revision(study_id, version=2):
    with SessionLocal() as db:
        rid = db.execute(text(
            "INSERT INTO study_revisions(study_id,version_number,content) "
            "VALUES (:i,:v,CAST(:c AS jsonb)) RETURNING id"),
            {"i": study_id, "v": version, "c": json.dumps({"title": "Trabalho"})}).scalar_one()
        db.commit()
    return rid


def _add_map(study_id, revision_id, owner_id, status="approved", plan=None):
    with SessionLocal() as db:
        mid = db.execute(text("""
            INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,
                                   map_plan,prompt,storage_filename,model_name,status,
                                   created_by,reviewed_by,reviewed_at)
            VALUES(:s,:r,'Mapa','Evento','regional_context',CAST(:plan AS jsonb),
                   'prompt',NULL,'Atlas vetorial editorial',CAST(:status AS varchar),
                   :u,:u,NOW())
            RETURNING id
        """), {"s": study_id, "r": revision_id, "plan": json.dumps(plan or {"event": "Evento"}),
               "status": status, "u": owner_id}).scalar_one()
        db.commit()
    return mid


def _published_with_working_revision(owner_id):
    """Publicado na revisão 1, com revisão de trabalho (2) mais nova fora do ar."""
    sid, _ = _insert_study(owner_id, "published", "shared")
    with SessionLocal() as db:
        published_revision = db.execute(
            text("SELECT id FROM study_revisions WHERE study_id=:i"), {"i": sid}).scalar_one()
        db.execute(text("UPDATE shared_studies SET published_revision_id=:r WHERE id=:i"),
                   {"r": published_revision, "i": sid})
        db.commit()
    return sid, published_revision, _add_revision(sid)


def test_public_map_generated_on_working_revision_is_visible_without_live_map(client, make_user):
    # Caso do bug: mapa gerado/aprovado na manutenção (revisão de trabalho)
    # ficava invisível para o visitante porque a leitura só olhava a publicada.
    owner = make_user()
    sid, _published_revision, working_revision = _published_with_working_revision(owner["id"])
    map_id = _add_map(sid, working_revision, owner["id"])
    rows = client.get(f"/api/v1/library/studies/{sid}/maps").json()
    assert [row["id"] for row in rows] == [map_id]


def test_public_map_on_published_revision_wins_over_working_revision(client, make_user):
    # Havendo mapa no ar, mapa aprovado na revisão de trabalho não o substitui
    # antes da republicação.
    owner = make_user()
    sid, published_revision, working_revision = _published_with_working_revision(owner["id"])
    live_id = _add_map(sid, published_revision, owner["id"])
    _add_map(sid, working_revision, owner["id"])
    rows = client.get(f"/api/v1/library/studies/{sid}/maps").json()
    assert [row["id"] for row in rows] == [live_id]


def test_public_map_correction_proposal_stays_off_air_even_when_approved(client, make_user):
    # Correção manual aprovada, sem mapa no ar: continua fora do ar até republicar.
    owner = make_user()
    sid, _published_revision, working_revision = _published_with_working_revision(owner["id"])
    _add_map(sid, working_revision, owner["id"],
             plan={"event": "Evento", "provenance": {"origin": "manual_point_correction"}})
    assert client.get(f"/api/v1/library/studies/{sid}/maps").json() == []


def test_public_map_pending_on_working_revision_is_not_visible(client, make_user):
    owner = make_user()
    sid, _published_revision, working_revision = _published_with_working_revision(owner["id"])
    _add_map(sid, working_revision, owner["id"], status="pending")
    assert client.get(f"/api/v1/library/studies/{sid}/maps").json() == []


def test_my_study_map_visible_to_owner_and_editorial_before_publication(client, make_user):
    # Tela do estudo não publicado (prévia/autor): mapa aprovado aparece para
    # dono e equipe editorial; estranho e visitante, não.
    owner = make_user()
    sid, _ = _insert_study(owner["id"], "draft", "private")
    with SessionLocal() as db:
        revision_id = db.execute(
            text("SELECT id FROM study_revisions WHERE study_id=:i"), {"i": sid}).scalar_one()
    map_id = _add_map(sid, revision_id, owner["id"])

    assert client.get(f"/api/v1/library/my-studies/{sid}/maps").status_code == 401
    rows = client.get(f"/api/v1/library/my-studies/{sid}/maps", headers=owner["headers"]).json()
    assert [row["id"] for row in rows] == [map_id]
    # Mapa vetorial: sem arquivo, public_url null (a tela não pode quebrar nisso).
    assert rows[0]["public_url"] is None

    editor = make_user(["editor_admin"])
    rows = client.get(f"/api/v1/library/my-studies/{sid}/maps", headers=editor["headers"]).json()
    assert [row["id"] for row in rows] == [map_id]

    stranger = make_user()
    assert client.get(f"/api/v1/library/my-studies/{sid}/maps",
                      headers=stranger["headers"]).status_code == 403
    # E o endpoint público continua fechado para estudo não publicado.
    assert client.get(f"/api/v1/library/studies/{sid}/maps").status_code == 404
