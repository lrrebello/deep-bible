from app.services.geography.atlas import select_historical_atlas


def test_selects_united_monarchy_for_david_and_solomon():
    assert select_historical_atlas("2 Samuel 8:1–14")["key"] == "united-monarchy"
    assert select_historical_atlas("1 Reis 4:21–24")["key"] == "united-monarchy"


def test_selects_divided_kingdom_after_split():
    assert select_historical_atlas("1 Reis 12:1–20")["key"] == "divided-kingdom"
    assert select_historical_atlas("2 Reis 17:1–6")["key"] == "divided-kingdom"


def test_selects_abraham_journey_by_passage_and_event():
    assert select_historical_atlas("Gênesis 12:1–20")["key"] == "abraham-journey"
    assert select_historical_atlas("Gênesis 13:1–18")["key"] == "abraham-journey"


def test_selects_exodus_crossing_for_relevant_passage():
    assert select_historical_atlas("Êxodo 14:1–31")["key"] == "exodus"
    assert select_historical_atlas("Êxodo 3:1–10") is None


def test_structured_ai_plan_can_select_event_atlas():
    study = {"geography_map": {"suggested_atlas": "exodus"}}
    assert select_historical_atlas("Êxodo 13", study)["key"] == "exodus"


def test_selects_paul_journey_for_acts_13_and_14():
    assert select_historical_atlas("Atos 13:1–12")["key"] == "paul-first-journey"
    assert select_historical_atlas("Atos 14:1–28")["key"] == "paul-first-journey"


def test_does_not_force_historical_atlas_for_unrelated_passages():
    assert select_historical_atlas("Salmos 23") is None
    assert select_historical_atlas("João 10:1–18") is None
