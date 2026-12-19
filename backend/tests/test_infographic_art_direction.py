"""Direção de arte e cena própria do infográfico (sem chamar IA)."""
from app.api.v1.editorial import (
    IMAGE_ART_DIRECTION_CHILD_EN,
    IMAGE_ART_DIRECTION_CHILD_PT,
    IMAGE_ART_DIRECTION_EN,
    IMAGE_ART_DIRECTION_PT,
    IMAGE_ART_DIRECTION_YOUTH_EN,
    IMAGE_ART_DIRECTION_YOUTH_PT,
    INFOGRAPHIC_SCENE_COMPOSITION_PT,
    ImageGeneratePayload,
)


def test_art_direction_proibe_texto_e_estilo_infantil():
    for text in (IMAGE_ART_DIRECTION_PT, IMAGE_ART_DIRECTION_EN):
        assert "aquarela" in text.lower() or "watercolor" in text.lower()
    assert "PROIBIDO" in IMAGE_ART_DIRECTION_PT
    assert "cartoon" in IMAGE_ART_DIRECTION_PT
    assert "texto" in IMAGE_ART_DIRECTION_PT
    assert "FORBIDDEN" in IMAGE_ART_DIRECTION_EN


def test_art_direction_infantil_e_moderna_sem_retrô():
    assert "contemporânea" in IMAGE_ART_DIRECTION_CHILD_PT
    assert "anos 70/80" in IMAGE_ART_DIRECTION_CHILD_PT
    assert "texto" in IMAGE_ART_DIRECTION_CHILD_PT
    assert "Contemporary" in IMAGE_ART_DIRECTION_CHILD_EN
    assert "1970s/1980s" in IMAGE_ART_DIRECTION_CHILD_EN


def test_art_direction_jovem_e_anime_shounen_epico():
    # Padrão aprovado pelo Lucas em 2026-12-19 (cena de prova Jacó e o anjo).
    assert "anime japonês shounen épico" in IMAGE_ART_DIRECTION_YOUTH_PT.lower()
    assert "cinematográfica panorâmica" in IMAGE_ART_DIRECTION_YOUTH_PT
    assert "emoção no rosto" in IMAGE_ART_DIRECTION_YOUTH_PT
    assert "sem violência gráfica" in IMAGE_ART_DIRECTION_YOUTH_PT
    assert "sem sexualização" in IMAGE_ART_DIRECTION_YOUTH_PT
    assert "texto" in IMAGE_ART_DIRECTION_YOUTH_PT
    assert "shounen anime" in IMAGE_ART_DIRECTION_YOUTH_EN
    assert "no graphic violence" in IMAGE_ART_DIRECTION_YOUTH_EN


def test_composicao_da_prancha_reserva_ceu_para_o_titulo():
    assert "título" in INFOGRAPHIC_SCENE_COMPOSITION_PT
    assert "metade superior" in INFOGRAPHIC_SCENE_COMPOSITION_PT


def test_payload_aceita_cena_do_infografico():
    assert ImageGeneratePayload(scene_index=-1).scene_index == -1
    assert ImageGeneratePayload(scene_index=0).scene_index == 0
