"""Pacote Bereia -> Ecclesia: allowlist por faixa, sem bastidor."""

from app.services.studies.ecclesia_package import build_ecclesia_package


def _content(audience):
    return {
        "title": "O arco que lembra a promessa",
        "subtitle": "Gênesis 9 para todos",
        "summary": "Deus faz aliança.",
        "audience_age_group": audience,
        "visual_purpose": "bastidor que não atravessa",
        "sources_to_verify": ["conferir locator"],
        "generation_metadata": {"model": "x"},
        "exegetical_analysis": {
            "central_question": "Quem sustenta o recomeço?",
            "main_thesis": "A promessa de Deus.",
        },
        "structure": [
            {"title": "Bênção", "reference": "Gn 9,1-7",
             "explanation": "Deus abençoa Noé."},
            {"title": "Arco", "reference": "Gn 9,8-17",
             "explanation": "O arco lembra a aliança."},
        ],
        "visual_scenes": [
            {"title": "Bênção", "caption": "Noé recebe a bênção",
             "reference": "Gn 9,1-7", "image_brief": "desenhar assim"},
            {"title": "Arco", "caption": "Arco no céu",
             "reference": "Gn 9,8-17", "image_brief": "desenhar assado"},
        ],
        "pastoral_reflections": ["Você confia na promessa?"],
        "historical_interpretations": [
            {"author": "Calvino", "work": "Comentário", "locator": "Gn 9",
             "summary": "Síntese.", "research_note": "conferir"}],
        "text_observations": [{"title": "Arco", "content": "Sinal."}],
    }


def _package(tmp_path, audience):
    cover = tmp_path / "study-41-scene--1-a.webp"
    cover.write_bytes(b"cover")
    scene = tmp_path / "study-41-scene-0-a.webp"
    scene.write_bytes(b"scene")
    return build_ecclesia_package(
        study_id=41, title="t", passage_label="Gênesis 9",
        version_number=2, published_at=None, content=_content(audience),
        approved_images={-1: cover, 0: scene})


def test_child_package_is_story_without_academic_layer(tmp_path):
    pkg = _package(tmp_path, "child")
    assert pkg["schema"] == "bereia.ecclesia-package/v1"
    assert pkg["audience_age_group"] == "child"
    assert [s["scene_index"] for s in pkg["stages"]] == [0, 1]
    assert pkg["questions"] == ["Você confia na promessa?"]
    assert "historical_interpretations" not in pkg["content"]
    assert pkg["cover_missing"] is False
    assert pkg["missing_scenes"] == [{"scene_index": 1, "title": "Arco"}]
    assert pkg["images"][0]["role"] == "cover"
    assert len(pkg["images"][0]["sha256"]) == 64


def test_adult_package_keeps_reader_layers_without_backstage(tmp_path):
    pkg = _package(tmp_path, "adult")
    assert pkg["thesis"] == "A promessa de Deus."
    assert "historical_interpretations" in pkg["content"]
    dumped = str(pkg)
    for backstage in ("visual_purpose", "image_brief", "research_note",
                      "sources_to_verify", "generation_metadata",
                      "bastidor que não atravessa"):
        assert backstage not in dumped
    assert pkg["content_hash"].startswith("sha256:")
    assert pkg["source_url"].endswith("/estudo/41")
