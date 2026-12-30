"""Plano de leitura em 365 dias (migração 015).

Divisão sequencial respeitando os livros, lote inicial de Gênesis com
resumo/reflexão, progresso por usuário e conteúdo alimentado só pela
manutenção editorial.
"""
from app.services.bible.reading_plan import BOOKS, PLAN, TOTAL_DAYS


def test_divisao_365_dias_respeitando_livros():
    assert len(PLAN) == TOTAL_DAYS == 365
    assert [entry["day"] for entry in PLAN] == list(range(1, 366))
    # Todos os capítulos exatamente uma vez, na ordem, sem misturar livros.
    covered = []
    for entry in PLAN:
        assert 1 <= entry["chapter_count"] <= 4
        covered.extend(
            (entry["book_order"], chapter)
            for chapter in range(entry["chapter_start"],
                                 entry["chapter_end"] + 1))
    expected = [
        (order, chapter)
        for order, _name, _abbr, _testament, chapters in BOOKS
        for chapter in range(1, chapters + 1)
    ]
    assert covered == expected
    assert len(covered) == 1189
    # Fronteiras: Gênesis fecha no dia 14, Apocalipse fecha o ano.
    assert PLAN[0]["reference"] == "Gênesis 1–4"
    assert PLAN[13]["reference"] == "Gênesis 48–50"
    assert PLAN[14]["book_name"] == "Êxodo"
    assert PLAN[-1]["reference"] == "Apocalipse 20–22"
    # Livro de um capítulo só ganha o seu dia inteiro.
    obadias = [e for e in PLAN if e["book_name"] == "Obadias"]
    assert len(obadias) == 1 and obadias[0]["reference"] == "Obadias 1"


def test_publico_sem_login_ve_plano_e_lote_inicial(client):
    r = client.get("/api/v1/reading-plan")
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["total_days"] == 365
    assert data["logged_in"] is False
    assert data["completed_count"] == 0
    assert data["next_day"] == 1
    assert len(data["days"]) == 365
    genesis = data["days"][:14]
    assert all(day["has_content"] and day["introduction"]
               and len(day["practical_truths"]) == 2
               for day in genesis)
    assert data["days_with_content"] >= 14
    # Dia sem lote ainda mostra a passagem, sem resumo inventado.
    assert data["days"][14]["reference"].startswith("Êxodo")


def test_progresso_por_usuario(client, make_user):
    assert client.put("/api/v1/reading-plan/days/1/progress",
                      json={"completed": True}).status_code == 401
    reader = make_user()
    other = make_user()
    r = client.put("/api/v1/reading-plan/days/1/progress",
                   json={"completed": True}, headers=reader["headers"])
    assert r.status_code == 200, r.text
    assert r.json() == {"day": 1, "completed": True, "completed_count": 1}
    # Marcar de novo não duplica; o progresso é só de quem marcou.
    client.put("/api/v1/reading-plan/days/1/progress",
               json={"completed": True}, headers=reader["headers"])
    mine = client.get("/api/v1/reading-plan",
                      headers=reader["headers"]).json()
    assert mine["completed_count"] == 1 and mine["next_day"] == 2
    assert mine["days"][0]["completed"] is True
    theirs = client.get("/api/v1/reading-plan",
                        headers=other["headers"]).json()
    assert theirs["completed_count"] == 0
    assert theirs["days"][0]["completed"] is False
    # Desmarcar e dia fora do plano.
    r = client.put("/api/v1/reading-plan/days/1/progress",
                   json={"completed": False}, headers=reader["headers"])
    assert r.json()["completed_count"] == 0
    assert client.put("/api/v1/reading-plan/days/366/progress",
                      json={"completed": True},
                      headers=reader["headers"]).status_code == 404


def test_conteudo_so_manutencao_editorial(client, make_user):
    payload = {"title": "Teste", "introduction": "Você vai ler a saída do Egito.",
               "practical_truths": ["Deus liberta para adorar."]}
    assert client.put("/api/v1/reading-plan/days/15/content",
                      json=payload).status_code == 401
    reader = make_user()
    assert client.put("/api/v1/reading-plan/days/15/content", json=payload,
                      headers=reader["headers"]).status_code == 403
    editor = make_user(["editor_admin"])
    r = client.put("/api/v1/reading-plan/days/15/content", json=payload,
                   headers=editor["headers"])
    assert r.status_code == 200, r.text
    assert r.json()["reference"].startswith("Êxodo")
    day = client.get("/api/v1/reading-plan").json()["days"][14]
    assert day["has_content"] is True and day["title"] == "Teste"
    assert day["introduction"].startswith("Você vai ler")
    assert day["practical_truths"] == ["Deus liberta para adorar."]
