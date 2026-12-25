"""Pessoas da igreja antiga e destino dos apóstolos (2026-12-25).

Pedido do Lucas: descrição detalhada dos principais nomes (origens,
livros, onde pastorearam, ministério, morte) e fechar a lacuna entre a
geração apostólica e Niceia. Régua: tradição da maioria primeiro, debate
nomeado, morte/martírio separando evidência de tradição posterior.
"""

from app.services.timeline_data import EVENTS, TIMELINE_SPANS, get_global_timeline
from app.services.timeline_event_details import EVENT_DETAILS, render_event_detail_markdown
from app.services.timeline_people import (
    PEOPLE_DETAILS,
    attach_people_details,
    render_person_detail_markdown,
)


def _early_church_spans():
    return [s for s in TIMELINE_SPANS if s["era_id"] == "igreja_antiga"]


def test_all_21_early_church_people_have_full_detail():
    spans = _early_church_spans()
    assert len(spans) == 21
    assert {s["id"] for s in spans} <= set(PEOPLE_DETAILS)
    for span in spans:
        detail = PEOPLE_DETAILS[span["id"]]
        assert detail["headline"]
        assert detail["origins"]
        assert len(detail["ministry"]) >= 1
        assert all(m["place"] and m["role"] for m in detail["ministry"])
        assert len(detail["works"]) >= 1  # Macrina não deixou escritos preservados
        assert all(w["title"] and w["note"] for w in detail["works"])
        assert len(detail["life"]) >= 2
        assert detail["death"]["summary"] and detail["death"]["evidence"]
        assert detail["traditions"]
        assert len(detail["sources"]) >= 2


def test_people_detail_attached_in_timeline_and_searchable_content():
    timeline = get_global_timeline()
    spans = {s["id"]: s for s in timeline["spans"]}
    augustine = spans["augustine"]
    assert augustine["person_detail"]["headline"]
    works = " ".join(w["title"] for w in augustine["person_detail"]["works"])
    assert "Confissões" in works
    assert "Cidade de Deus" in works
    places = " ".join(m["place"] for m in augustine["person_detail"]["ministry"])
    assert "Hipona" in places


def test_attach_people_does_not_mutate_original_spans():
    original = next(s for s in TIMELINE_SPANS if s["id"] == "augustine")
    assert "person_detail" not in original
    attached = attach_people_details([original])[0]
    assert attached["person_detail"] is PEOPLE_DETAILS["augustine"]
    other = attach_people_details([{"id": "sem-ficha"}])[0]
    assert "person_detail" not in other


def test_person_download_markdown_carries_full_detail():
    span = next(s for s in TIMELINE_SPANS if s["id"] == "augustine")
    markdown = render_person_detail_markdown(span)
    assert markdown.startswith("# Agostinho")
    assert "## Origens" in markdown
    assert "## Onde pastoreou" in markdown
    assert "## Livros e escritos" in markdown
    assert "Confissões" in markdown
    assert "## Morte" in markdown
    assert "## Fontes" in markdown


def test_apostles_destiny_event_closes_the_gap():
    event = next(e for e in EVENTS if e["id"] == "apostles-destiny")
    assert event["era_id"] == "romano"
    detail = EVENT_DETAILS["apostles-destiny"]
    assert detail["headline"]
    assert detail["first_layer"]["paragraphs"]
    names = [a["name"] for a in detail["apostles"]]
    assert len(names) == 14
    for expected in ("Pedro", "André", "João", "Tomé", "Paulo"):
        assert any(expected in name for name in names)
    for apostle in detail["apostles"]:
        assert apostle["nt"] and apostle["early_source"]
        assert apostle["later_tradition"] and apostle["evidence"]
    # Só Tiago, filho de Zebedeu, tem morte narrada no NT.
    nt_deaths = [a for a in detail["apostles"] if a["evidence"] == "NT"]
    assert len(nt_deaths) == 1 and "Zebedeu" in nt_deaths[0]["name"]


def test_apostles_download_markdown_separates_layers():
    event = next(e for e in EVENTS if e["id"] == "apostles-destiny")
    markdown = render_event_detail_markdown(event)
    assert "## Apóstolo por apóstolo" in markdown
    assert "**No Novo Testamento:**" in markdown
    assert "**Fonte antiga:**" in markdown
    assert "**Tradição posterior:**" in markdown
    assert "Pedro" in markdown and "Tomé" in markdown
