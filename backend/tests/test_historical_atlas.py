from app.services.geography.atlas import select_historical_atlas


def test_selects_united_monarchy_for_david_and_solomon():
    assert select_historical_atlas("2 Samuel 8:1–14")["key"] == "united-monarchy"
    assert select_historical_atlas("1 Reis 4:21–24")["key"] == "united-monarchy"


def test_selects_divided_kingdom_after_split():
    assert select_historical_atlas("1 Reis 12:1–20")["key"] == "divided-kingdom"
    assert select_historical_atlas("2 Reis 17:1–6")["key"] == "divided-kingdom"


def test_does_not_force_historical_atlas_for_unrelated_passages():
    assert select_historical_atlas("Salmos 23") is None
    assert select_historical_atlas("João 10:1–18") is None
