"""Piloto Niceia: conteúdo completo no próprio evento da linha do tempo.

Regra do Lucas (2026-12-25): assuntos debatidos, fontes e decisão moram onde
o evento já está, sem estudo duplicado. Estes testes travam a estrutura
reutilizável e a régua editorial (primeira camada simples, tradição da
maioria primeiro, debate nomeado, fonte primária com obra e trecho).
"""

from app.services.timeline_data import EVENTS, get_global_timeline
from app.services.timeline_event_details import EVENT_DETAILS, attach_event_details


def _nicaea():
    return next(event for event in get_global_timeline()["events"] if event["id"] == "nicaea")


def test_nicaea_event_carries_full_detail_in_place():
    event = _nicaea()
    detail = event["detail"]
    assert detail["headline"]
    assert detail["first_layer"]["paragraphs"]
    assert detail["first_layer"]["key_point"]
    assert detail["first_layer"]["reflection"]


def test_detail_covers_debated_topics_with_positions_and_sources():
    topics = _nicaea()["detail"]["debated_topics"]
    titles = " ".join(topic["title"] for topic in topics)
    assert "começo" in titles
    assert "homoousios" in titles.lower() or "palavra" in titles
    for topic in topics:
        assert len(topic["positions"]) >= 2
        for position in topic["positions"]:
            assert position["label"] and position["stance"]
            assert position["source_ref"]


def test_primary_sources_have_work_and_locator():
    sources = _nicaea()["detail"]["primary_sources"]
    works = " ".join(source["work"] for source in sources)
    assert "Credo de 325" in works
    assert "Thalia" in works
    assert "De Decretis" in works
    for source in sources:
        assert source["author"] and source["work"] and source["locator"]
        assert source["summary"] and source["what_it_shows"]


def test_decision_and_open_questions_present():
    detail = _nicaea()["detail"]
    decision_text = " ".join(detail["decision"]["paragraphs"])
    assert "20 cânones" in decision_text
    assert "Páscoa" in decision_text
    assert "cânone da Bíblia" in detail["decision"]["not_decided"]
    open_titles = " ".join(item["title"] for item in detail["open_questions"])
    assert "Espírito Santo" in open_titles


def test_tradition_majority_first_and_divergence_named():
    traditions = _nicaea()["detail"]["traditions"]
    assert "maioria" in traditions[0]["label"]
    labels = " ".join(item["label"] for item in traditions)
    assert "não recebe" in labels
    assert "Historiografia" in labels


def test_attach_does_not_mutate_original_events():
    original = next(event for event in EVENTS if event["id"] == "nicaea")
    assert "detail" not in original
    attached = attach_event_details([original])[0]
    assert attached["detail"] is EVENT_DETAILS["nicaea"]
    other = attach_event_details([{"id": "sem-detalhe"}])[0]
    assert "detail" not in other


def test_every_detail_belongs_to_a_real_event():
    event_ids = {event["id"] for event in EVENTS}
    assert set(EVENT_DETAILS) <= event_ids


def test_download_markdown_carries_full_content_and_sources():
    from app.services.timeline_event_details import render_event_detail_markdown

    event = next(item for item in EVENTS if item["id"] == "nicaea")
    markdown = render_event_detail_markdown(event)
    assert markdown.startswith("# Concílio de Niceia")
    assert "## Assuntos debatidos" in markdown
    assert "## Fontes primárias" in markdown
    assert "Thalia" in markdown and "De Decretis" in markdown
    assert "20 cânones" in markdown
    assert "## O que continuou aberto" in markdown
    assert "## Tradições e interpretações" in markdown


def test_all_early_church_events_have_full_detail():
    events = [e for e in EVENTS if e["era_id"] == "igreja_antiga"]
    assert len(events) == 29
    assert {e["id"] for e in events} <= set(EVENT_DETAILS)
    for event in events:
        detail = EVENT_DETAILS[event["id"]]
        assert detail["headline"]
        assert len(detail["first_layer"]["paragraphs"]) >= 2
        assert detail["first_layer"]["key_point"] and detail["first_layer"]["reflection"]
        assert len(detail["debated_topics"]) >= 2
        for topic in detail["debated_topics"]:
            assert len(topic["positions"]) >= 2
            assert all(p["label"] and p["stance"] and p["source_ref"] for p in topic["positions"])
        assert len(detail["primary_sources"]) >= 3
        assert all(s["author"] and s["work"] and s["locator"] and s["summary"] and s["what_it_shows"] for s in detail["primary_sources"])
        assert detail["decision"]["paragraphs"] and detail["decision"]["not_decided"]
        assert len(detail["open_questions"]) >= 2
        assert any(word in detail["traditions"][0]["label"].lower() for word in ("maioria", "majoritária", "consenso"))
        assert detail["sources_note"]


def test_all_medieval_events_have_full_detail_and_download():
    """590–1516: continuação cronológica após a patrística, no mesmo padrão:
    conteúdo completo no evento, fontes com locator, debates e tradições."""
    from app.services.timeline_event_details import render_event_detail_markdown

    events = [e for e in EVENTS if e["era_id"] == "medieval"]
    assert len(events) == 33
    assert [e["year"] for e in sorted(events, key=lambda e: e["order"])] == sorted(e["year"] for e in events)
    assert {e["id"] for e in events} <= set(EVENT_DETAILS)
    for event in events:
        detail = EVENT_DETAILS[event["id"]]
        assert detail["headline"]
        assert len(detail["first_layer"]["paragraphs"]) >= 2
        assert detail["first_layer"]["key_point"] and detail["first_layer"]["reflection"]
        assert len(detail["debated_topics"]) >= 2
        for topic in detail["debated_topics"]:
            assert len(topic["positions"]) >= 2
            assert all(p["label"] and p["stance"] and p["source_ref"] for p in topic["positions"])
        assert len(detail["primary_sources"]) >= 3
        assert all(s["author"] and s["work"] and s["locator"] and s["summary"] and s["what_it_shows"] for s in detail["primary_sources"])
        assert detail["decision"]["paragraphs"] and detail["decision"]["not_decided"]
        assert len(detail["open_questions"]) >= 2
        assert any(word in detail["traditions"][0]["label"].lower() for word in ("maioria", "majoritária", "consenso"))
        assert detail["sources_note"]
        markdown = render_event_detail_markdown(event)
        assert markdown.startswith(f"# {event['title']}")
        assert "## Assuntos debatidos" in markdown
        assert "## Fontes primárias" in markdown
        assert "## Tradições e interpretações" in markdown


def test_all_early_modern_events_have_full_detail_and_download():
    """1648–1800: continuação cronológica após a Reforma, no mesmo padrão:
    conteúdo completo no evento, fontes com locator, debates e tradições.
    Despertamento, Aldersgate e Carey saíram do resumo da era moderna."""
    from app.services.timeline_event_details import render_event_detail_markdown

    events = [e for e in EVENTS if e["era_id"] == "pos_reforma"]
    assert len(events) == 36
    assert [e["year"] for e in sorted(events, key=lambda e: e["order"])] == sorted(e["year"] for e in events)
    assert events[0]["year"] >= 1648 and events[-1]["year"] <= 1800
    assert {e["id"] for e in events} <= set(EVENT_DETAILS)
    for event in events:
        detail = EVENT_DETAILS[event["id"]]
        assert detail["headline"]
        assert len(detail["first_layer"]["paragraphs"]) >= 2
        assert detail["first_layer"]["key_point"] and detail["first_layer"]["reflection"]
        assert len(detail["debated_topics"]) >= 2
        for topic in detail["debated_topics"]:
            assert len(topic["positions"]) >= 2
            assert all(p["label"] and p["stance"] and p["source_ref"] for p in topic["positions"])
        assert len(detail["primary_sources"]) >= 3
        assert all(s["author"] and s["work"] and s["locator"] and s["summary"] and s["what_it_shows"] for s in detail["primary_sources"])
        assert detail["decision"]["paragraphs"] and detail["decision"]["not_decided"]
        assert len(detail["open_questions"]) >= 2
        assert any(word in detail["traditions"][0]["label"].lower() for word in ("maioria", "majoritária", "consenso"))
        assert detail["sources_note"]
        markdown = render_event_detail_markdown(event)
        assert markdown.startswith(f"# {event['title']}")
        assert "## Assuntos debatidos" in markdown
        assert "## Fontes primárias" in markdown
        assert "## Tradições e interpretações" in markdown


def test_all_modern_events_have_full_detail_and_download():
    """1800–1914: continuação cronológica após 1648–1800, no mesmo padrão:
    conteúdo completo no evento, fontes com locator, debates e tradições.
    Oxford, Azusa, Fundamentals, Edimburgo e a Sociedade Bíblica saíram
    do resumo da era moderna."""
    from app.services.timeline_event_details import render_event_detail_markdown

    events = [e for e in EVENTS if e["era_id"] == "moderna"]
    assert len(events) == 36
    assert [e["year"] for e in sorted(events, key=lambda e: e["order"])] == sorted(e["year"] for e in events)
    assert events[0]["year"] >= 1800 and events[-1]["year"] <= 1914
    assert {e["id"] for e in events} <= set(EVENT_DETAILS)
    for event in events:
        detail = EVENT_DETAILS[event["id"]]
        assert detail["headline"]
        assert len(detail["first_layer"]["paragraphs"]) >= 2
        assert detail["first_layer"]["key_point"] and detail["first_layer"]["reflection"]
        assert len(detail["debated_topics"]) >= 2
        for topic in detail["debated_topics"]:
            assert len(topic["positions"]) >= 2
            assert all(p["label"] and p["stance"] and p["source_ref"] for p in topic["positions"])
        assert len(detail["primary_sources"]) >= 3
        assert all(s["author"] and s["work"] and s["locator"] and s["summary"] and s["what_it_shows"] for s in detail["primary_sources"])
        assert detail["decision"]["paragraphs"] and detail["decision"]["not_decided"]
        assert len(detail["open_questions"]) >= 2
        assert any(word in detail["traditions"][0]["label"].lower() for word in ("maioria", "majoritária", "consenso"))
        assert detail["sources_note"]
        markdown = render_event_detail_markdown(event)
        assert markdown.startswith(f"# {event['title']}")
        assert "## Assuntos debatidos" in markdown
        assert "## Fontes primárias" in markdown
        assert "## Tradições e interpretações" in markdown


def test_all_contemporary_events_have_full_detail_and_download():
    """1914–hoje: fechamento cronológico da história da igreja, no mesmo
    padrão: conteúdo completo no evento, fontes com locator, debates e
    tradições. Barmen, Vaticano II, CMI, renovação carismática e Lausanne
    saíram do resumo da era contemporânea."""
    from app.services.timeline_event_details import render_event_detail_markdown

    events = [e for e in EVENTS if e["era_id"] == "contemporanea"]
    assert len(events) == 36
    assert [e["year"] for e in sorted(events, key=lambda e: e["order"])] == sorted(e["year"] for e in events)
    assert events[0]["year"] >= 1914 and events[-1]["year"] <= 2026
    assert {e["id"] for e in events} <= set(EVENT_DETAILS)
    for event in events:
        detail = EVENT_DETAILS[event["id"]]
        assert detail["headline"]
        assert len(detail["first_layer"]["paragraphs"]) >= 2
        assert detail["first_layer"]["key_point"] and detail["first_layer"]["reflection"]
        assert len(detail["debated_topics"]) >= 2
        for topic in detail["debated_topics"]:
            assert len(topic["positions"]) >= 2
            assert all(p["label"] and p["stance"] and p["source_ref"] for p in topic["positions"])
        assert len(detail["primary_sources"]) >= 3
        assert all(s["author"] and s["work"] and s["locator"] and s["summary"] and s["what_it_shows"] for s in detail["primary_sources"])
        assert detail["decision"]["paragraphs"] and detail["decision"]["not_decided"]
        assert len(detail["open_questions"]) >= 2
        assert any(word in detail["traditions"][0]["label"].lower() for word in ("maioria", "majoritária", "consenso"))
        assert detail["sources_note"]
        markdown = render_event_detail_markdown(event)
        assert markdown.startswith(f"# {event['title']}")
        assert "## Assuntos debatidos" in markdown
        assert "## Fontes primárias" in markdown
        assert "## Tradições e interpretações" in markdown
