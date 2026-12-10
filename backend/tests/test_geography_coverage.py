from app.services.geography.coverage import get_geography_coverage


def test_geography_coverage_is_chronological_and_tracks_known_catalog():
    periods = get_geography_coverage()
    assert [item["order"] for item in periods] == sorted(item["order"] for item in periods)
    by_id = {item["id"]: item for item in periods}
    assert by_id["primeval"]["status"] == "not_mappable"
    assert by_id["patriarchs"]["status"] == "partial"
    assert "ur-of-chaldeans" in by_id["patriarchs"]["mapped_places"]
    assert by_id["jesus-early-life"]["mapped_places_count"] >= 3
    assert by_id["judges"]["status"] == "not_started"
