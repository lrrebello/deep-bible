"""Biblioteca de palavras/emoji dos jogos infantis (migração 014).

Público lê só as ativas sem login; manutenção exige studies.manage
(editor_admin). Excluir é desativação lógica.
"""
import uuid
from pathlib import Path

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def _unique_word():
    return f"palavra{uuid.uuid4().hex[:8]}"


def test_publico_sem_login_lista_semente(client):
    r = client.get("/api/v1/library/word-images")
    assert r.status_code == 200, r.text
    items = r.json()
    assert len(items) >= 200
    by_word = {item["word"]: item for item in items}
    assert by_word["agua"]["emoji"] == "💧"
    assert by_word["agua"]["image_url"] is None
    assert all(set(item) == {"word", "emoji", "image_url"} for item in items)


def test_escrita_e_leitura_editorial_negadas(client, make_user):
    word = _unique_word()
    # Visitante: sem token.
    assert client.get("/api/v1/editorial/word-images").status_code == 401
    assert client.post("/api/v1/editorial/word-images",
                       json={"word": word}).status_code == 401
    # Leitor comum (papel básico, sem studies.manage).
    reader = make_user()
    assert client.get("/api/v1/editorial/word-images",
                      headers=reader["headers"]).status_code == 403
    assert client.post("/api/v1/editorial/word-images", json={"word": word},
                       headers=reader["headers"]).status_code == 403
    assert client.patch("/api/v1/editorial/word-images/1",
                        json={"emoji": "⭐"},
                        headers=reader["headers"]).status_code == 403
    assert client.delete("/api/v1/editorial/word-images/1",
                         headers=reader["headers"]).status_code == 403
    assert client.post(
        "/api/v1/editorial/word-images/1/upload",
        files={"file": ("x.png", PNG_BYTES, "image/png")},
        headers=reader["headers"]).status_code == 403


def test_crud_editor_admin_e_conflito_normalizado(client, make_user):
    editor = make_user(["editor_admin"])
    headers = editor["headers"]
    # "Água" colide com a semente "agua": acento/caixa não criam outra.
    r = client.post("/api/v1/editorial/word-images",
                    json={"word": "Água", "emoji": "💧"}, headers=headers)
    assert r.status_code == 409, r.text

    word = _unique_word()
    r = client.post("/api/v1/editorial/word-images",
                    json={"word": f"  {word.capitalize()}  "}, headers=headers)
    assert r.status_code == 201, r.text
    created = r.json()
    assert created["word"] == word.capitalize()
    assert created["word_normalized"] == word
    assert created["emoji"] is None  # sem emoji: carta usa a inicial grande
    assert created["is_active"] is True
    assert created["image_url"] is None
    assert created["updated_at"]
    entry_id = created["id"]

    # Duplicada normalizada da recém-criada também é 409.
    r = client.post("/api/v1/editorial/word-images",
                    json={"word": word.upper()}, headers=headers)
    assert r.status_code == 409, r.text

    # PATCH: emoji, depois limpar o emoji com null explícito.
    r = client.patch(f"/api/v1/editorial/word-images/{entry_id}",
                     json={"emoji": "⭐"}, headers=headers)
    assert r.status_code == 200 and r.json()["emoji"] == "⭐", r.text
    r = client.patch(f"/api/v1/editorial/word-images/{entry_id}",
                     json={"emoji": None}, headers=headers)
    assert r.status_code == 200 and r.json()["emoji"] is None, r.text

    # Renomear para palavra existente colide; renomear livre funciona.
    r = client.patch(f"/api/v1/editorial/word-images/{entry_id}",
                     json={"word": "ÁGUA"}, headers=headers)
    assert r.status_code == 409, r.text
    renamed = _unique_word()
    r = client.patch(f"/api/v1/editorial/word-images/{entry_id}",
                     json={"word": renamed}, headers=headers)
    assert r.status_code == 200 and r.json()["word_normalized"] == renamed, r.text

    # Emoji longo demais é recusado na validação.
    r = client.post("/api/v1/editorial/word-images",
                    json={"word": _unique_word(), "emoji": "x" * 17},
                    headers=headers)
    assert r.status_code == 422, r.text

    # Desativar (DELETE lógico): some do público, continua na editorial.
    r = client.delete(f"/api/v1/editorial/word-images/{entry_id}",
                      headers=headers)
    assert r.status_code == 200 and r.json()["is_active"] is False, r.text
    public = client.get("/api/v1/library/word-images").json()
    assert renamed not in {item["word"] for item in public}
    editorial = client.get("/api/v1/editorial/word-images",
                           headers=headers).json()
    inactive = [item for item in editorial if item["id"] == entry_id]
    assert inactive and inactive[0]["is_active"] is False

    # Reativar pelo PATCH devolve ao público.
    r = client.patch(f"/api/v1/editorial/word-images/{entry_id}",
                     json={"is_active": True}, headers=headers)
    assert r.status_code == 200 and r.json()["is_active"] is True, r.text
    public = client.get("/api/v1/library/word-images").json()
    assert renamed in {item["word"] for item in public}

    # Limpeza: não deixar a palavra de teste ativa na biblioteca.
    client.delete(f"/api/v1/editorial/word-images/{entry_id}", headers=headers)


def test_upload_imagem_e_desativada_some_do_publico(client, make_user):
    editor = make_user(["editor_admin"])
    headers = editor["headers"]
    word = _unique_word()
    created = client.post("/api/v1/editorial/word-images",
                          json={"word": word, "emoji": "🖼️"},
                          headers=headers).json()
    entry_id = created["id"]
    storage_file = None
    try:
        # SVG é recusado pelos magic bytes, mesmo declarado como imagem.
        r = client.post(
            f"/api/v1/editorial/word-images/{entry_id}/upload",
            files={"file": ("x.svg", b"<svg xmlns='http://www.w3.org/2000/svg'/>",
                            "image/svg+xml")},
            headers=headers)
        assert r.status_code == 422, r.text

        r = client.post(
            f"/api/v1/editorial/word-images/{entry_id}/upload",
            files={"file": ("carta.png", PNG_BYTES, "image/png")},
            headers=headers)
        assert r.status_code == 200, r.text
        uploaded = r.json()
        assert uploaded["storage_filename"].startswith(f"word-{entry_id}-")
        assert uploaded["storage_filename"].endswith(".png")
        assert uploaded["image_url"] == (
            f"/api/v1/library/word-images/files/{uploaded['storage_filename']}")
        storage_file = (Path(__file__).resolve().parents[1] / "storage"
                        / "word-images" / uploaded["storage_filename"])

        # Público vê a imagem e baixa o arquivo sem login.
        public = client.get("/api/v1/library/word-images").json()
        mine = [item for item in public if item["word"] == word]
        assert mine and mine[0]["image_url"] == uploaded["image_url"]
        r = client.get(uploaded["image_url"])
        assert r.status_code == 200 and r.content == PNG_BYTES

        # Path traversal não escapa do armazenamento.
        r = client.get("/api/v1/library/word-images/files/..%2F..%2Fmain.py")
        assert r.status_code == 404

        # Desativada: some da lista pública e o arquivo vira 404.
        r = client.delete(f"/api/v1/editorial/word-images/{entry_id}",
                          headers=headers)
        assert r.status_code == 200, r.text
        public = client.get("/api/v1/library/word-images").json()
        assert word not in {item["word"] for item in public}
        assert client.get(uploaded["image_url"]).status_code == 404
    finally:
        client.delete(f"/api/v1/editorial/word-images/{entry_id}",
                      headers=headers)
        if storage_file is not None:
            storage_file.unlink(missing_ok=True)


def test_palavra_inexistente_404(client, make_user):
    editor = make_user(["editor_admin"])
    headers = editor["headers"]
    missing = 999_999_999
    assert client.patch(f"/api/v1/editorial/word-images/{missing}",
                        json={"emoji": "⭐"}, headers=headers).status_code == 404
    assert client.delete(f"/api/v1/editorial/word-images/{missing}",
                         headers=headers).status_code == 404
    assert client.post(
        f"/api/v1/editorial/word-images/{missing}/upload",
        files={"file": ("x.png", PNG_BYTES, "image/png")},
        headers=headers).status_code == 404
    assert client.get(
        "/api/v1/library/word-images/files/word-1-inexistente.png"
    ).status_code == 404
