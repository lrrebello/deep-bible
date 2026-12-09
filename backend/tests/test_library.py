import json
import uuid

from sqlalchemy import text

from app.db.session import SessionLocal


def _insert_study(owner_id, status="draft", visibility="private", title=None, book_abbr="Gn"):
    title = title or f"Estudo {uuid.uuid4().hex[:6]}"
    with SessionLocal() as db:
        sid = db.execute(text("""INSERT INTO shared_studies(cache_key,title,passage_label,status,visibility,created_by,published_at)
            VALUES (:k,:t,'Gênesis 1',CAST(:s AS varchar),:v,:u, CASE WHEN CAST(:s AS varchar)='published' THEN NOW() END) RETURNING id"""),
            {"k": uuid.uuid4().hex + uuid.uuid4().hex, "t": title, "s": status, "v": visibility, "u": owner_id}).scalar_one()
        db.execute(text("INSERT INTO study_revisions(study_id,version_number,content) VALUES (:i,1,CAST(:c AS jsonb))"),
                   {"i": sid, "c": json.dumps({"title": title, "summary": "Resumo " * 100, "subtitle": "Sub", "translation": "Bíblia X"})})
        db.execute(text("INSERT INTO study_passages(study_id,book_id,chapter_start,verse_start,chapter_end,verse_end,position) SELECT :i,id,1,1,1,31,1 FROM bible_books WHERE abbreviation=:a"),
                   {"i": sid, "a": book_abbr})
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
