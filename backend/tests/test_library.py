import json
import uuid

from sqlalchemy import text

from app.db.session import SessionLocal


def _insert_study(owner_id, status="draft", visibility="private", title=None, book_abbr="Gn", audience=None,
                  chapter=1, published_days_ago=0, topics=None, passage_label=None,
                  with_passage=True, content_extra=None):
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
        if content_extra:
            content.update(content_extra)
        db.execute(text("INSERT INTO study_revisions(study_id,version_number,content) VALUES (:i,1,CAST(:c AS jsonb))"),
                   {"i": sid, "c": json.dumps(content)})
        if with_passage:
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


def test_gallery_legacy_study_without_passages_keeps_bible_place(client, make_user):
    # Regressão 2026-12-22: Gênesis 2 adulto, importado antes da passagem
    # estruturada, aparecia depois de João 18–21 na ordem bíblica porque
    # não tinha linha em study_passages (NULLS LAST). O rótulo legível
    # tem que colocá-lo entre Gênesis 1 e 3, com as faixas adjacentes,
    # divisória e filtro por livro/testamento acompanhando.
    owner = make_user()
    marker = uuid.uuid4().hex[:6]
    gn1, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn1",
                           chapter=1, audience="adult")
    gn2_adult, _ = _insert_study(owner["id"], "published", "shared",
                                 title=f"{marker} Pó, fôlego e comunhão",
                                 chapter=2, audience="adult", with_passage=False,
                                 passage_label="Gênesis 2")
    gn2_youth, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn2 jovem",
                                 chapter=2, audience="youth", passage_label="Gênesis 2")
    gn2_child, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn2 criança",
                                 chapter=2, audience="child", passage_label="Gênesis 2")
    gn3, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} Gn3",
                           chapter=3, audience="adult")
    joao, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} João",
                            book_abbr="Jo", chapter=18, audience="adult",
                            passage_label="João 18–21")
    unknown, _ = _insert_study(owner["id"], "published", "shared", title=f"{marker} tema livre",
                               audience="adult", with_passage=False,
                               passage_label="Estudo temático sem passagem única")
    mine = [gn1, gn2_adult, gn2_youth, gn2_child, gn3, joao, unknown]

    rows = client.get("/api/v1/library/studies", params={"q": marker, "limit": 100}).json()
    ordered = [x["id"] for x in rows if x["id"] in mine]
    assert ordered == mine
    legacy = next(x for x in rows if x["id"] == gn2_adult)
    assert legacy["book_name"] == "Gênesis" and legacy["books"] == ["Gênesis"]
    assert next(x for x in rows if x["id"] == unknown)["book_name"] is None

    with SessionLocal() as db:
        genesis_id = db.execute(text(
            "SELECT id FROM bible_books WHERE abbreviation='Gn'")).scalar_one()
    by_book = [x["id"] for x in client.get(
        "/api/v1/library/studies",
        params={"q": marker, "book_id": genesis_id, "limit": 100}).json()]
    assert by_book == [gn1, gn2_adult, gn2_youth, gn2_child, gn3]
    by_testament = [x["id"] for x in client.get(
        "/api/v1/library/studies",
        params={"q": marker, "testament": "AT", "limit": 100}).json()]
    assert gn2_adult in by_testament and joao not in by_testament
    by_search = [x["id"] for x in client.get(
        "/api/v1/library/studies", params={"q": "Gênesis 2", "limit": 100}).json()]
    assert gn2_adult in by_search

    # Backfill idempotente: grava a passagem que falta uma vez, sem
    # tocar no conteúdo e sem duplicar na segunda rodada.
    from app.services.bible.passage_backfill import backfill_study_passages
    with SessionLocal() as db:
        before = db.execute(text(
            "SELECT content FROM study_revisions WHERE study_id=:i"),
            {"i": gn2_adult}).scalar_one()
        assert backfill_study_passages(db) >= 1
        db.commit()
        assert backfill_study_passages(db) == 0
        db.commit()
        passages = db.execute(text(
            "SELECT book_id, chapter_start, chapter_end FROM study_passages "
            "WHERE study_id=:i"), {"i": gn2_adult}).mappings().all()
        assert len(passages) == 1
        assert passages[0]["book_id"] == genesis_id
        assert passages[0]["chapter_start"] == 2
        assert db.execute(text(
            "SELECT content FROM study_revisions WHERE study_id=:i"),
            {"i": gn2_adult}).scalar_one() == before
        # Sem passagem identificável, o backfill não inventa nada.
        assert db.execute(text(
            "SELECT COUNT(*) FROM study_passages WHERE study_id=:i"),
            {"i": unknown}).scalar_one() == 0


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


def test_gallery_search_reference_matches_exact_chapter(client, make_user):
    # Regressão 2026-12-28: "Gênesis 1" trazia Gênesis 10–13 e 1 Coríntios
    # pela correspondência por trecho de texto.
    owner = make_user()
    marker = uuid.uuid4().hex[:6]
    gn1, _ = _insert_study(owner["id"], "published", "shared",
                           title=f"{marker} criação", chapter=1)
    gn13, _ = _insert_study(owner["id"], "published", "shared",
                            title=f"{marker} Abrão e Ló", chapter=13,
                            passage_label="Gênesis 13")
    co11, _ = _insert_study(owner["id"], "published", "shared",
                            title=f"{marker} ceia", book_abbr="1Co", chapter=11,
                            passage_label="1 Coríntios 11,17-34",
                            content_extra={"summary": "Como em Gênesis 1, Deus..."})

    def search(q):
        return [x["id"] for x in client.get(
            "/api/v1/library/studies", params={"q": q, "limit": 100}).json()]

    found = search("Gênesis 1")
    assert gn1 in found and gn13 not in found and co11 not in found
    assert gn13 in search("Gênesis 13")
    assert co11 in search("1 Coríntios 11")
    # Texto livre continua achando pelo título.
    assert gn13 in search(marker)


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


def test_published_study_public_showcase_and_full_only_logged_in(client, make_user):
    # Vitrine pública (2026-12-28): visitante vê infográfico e abas;
    # estudo completo, passagem e downloads só com conta. Conta nova
    # pendente já lê tudo; recusada volta a ser visitante.
    owner = make_user()
    sid, _ = _insert_study(
        owner["id"], "published", "shared",
        topics=[{"topic": "Confiança", "interpretations": [
            {"position": "Leitura", "explanation": "Aba Teologia."}]}],
        content_extra={
            "structure": [{"title": "Etapa", "reference": "Gn 1,1",
                           "explanation": "Infográfico."}],
            "pastoral_reflections": ["Primeira.", "Segunda completa."],
            "exegetical_analysis": {"main_thesis": "Tese completa."},
            "original_language_notes": [{"original_text": "בראשית"}],
        })

    public = client.get(f"/api/v1/library/studies/{sid}")
    assert public.status_code == 200
    body = public.json()
    assert body["access_level"] == "public"
    assert body["full_study_locked"] is True
    assert body["content"]["structure"][0]["explanation"] == "Infográfico."
    assert body["content"]["theological_topics"][0]["topic"] == "Confiança"
    assert body["content"]["pastoral_reflections"] == ["Primeira."]
    assert "exegetical_analysis" not in body["content"]
    assert "original_language_notes" not in body["content"]
    assert "generated_by_model" not in body
    # Downloads e passagem fechados para visitante; cartão OG aberto.
    assert client.get(
        f"/api/v1/library/studies/{sid}/passage-text").status_code == 401
    assert client.get(
        f"/api/v1/library/studies/{sid}/share-image.png").status_code == 401
    assert client.get(
        f"/api/v1/library/studies/{sid}/share-image.png",
        params={"formato": "og"}).status_code == 200
    # Pacote de exportação não é vitrine (host público do teste).
    assert client.get(
        f"/api/v1/library/studies/{sid}/ecclesia-package").status_code == 403

    # Conta recém-criada, ainda pendente: já lê o completo.
    registered = client.post("/api/v1/auth/register", json={
        "email": f"pendente-{uuid.uuid4().hex[:8]}@example.com",
        "display_name": "Leitor Novo", "password": "senha-segura-123"})
    assert registered.status_code == 201, registered.text
    pending_headers = {
        "Authorization": f"Bearer {registered.json()['access_token']}"}
    full = client.get(f"/api/v1/library/studies/{sid}",
                      headers=pending_headers).json()
    assert full["access_level"] == "full"
    assert full["full_study_locked"] is False
    assert full["content"]["exegetical_analysis"]["main_thesis"] == "Tese completa."
    assert full["content"]["pastoral_reflections"] == [
        "Primeira.", "Segunda completa."]
    assert client.get(f"/api/v1/library/studies/{sid}/share-image.png",
                      headers=pending_headers).status_code == 200

    # Cadastro recusado volta a ver só a vitrine.
    with SessionLocal() as db:
        db.execute(text(
            "UPDATE app_users SET approval_status='rejected' WHERE id=:id"),
            {"id": registered.json()["user"]["id"]})
        db.commit()
    rejected = client.get(f"/api/v1/library/studies/{sid}",
                          headers=pending_headers).json()
    assert rejected["access_level"] == "public"
    assert "exegetical_analysis" not in rejected["content"]
    assert client.get(f"/api/v1/library/studies/{sid}/share-image.png",
                      headers=pending_headers).status_code == 401
