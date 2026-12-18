"""Tradução padrão do Bereia: ARA principal, BPM local como reserva."""
from app.api.v1.bible import _default_version_code, _version_is_available

VERSIONS = [
    {"code": "BPM", "can_display_full_text": True, "source_provider": None},
    {"code": "ALM1911", "can_display_full_text": True, "source_provider": None},
    {"code": "ARA", "can_display_full_text": True, "source_provider": "api_bible"},
    {"code": "NVT", "can_display_full_text": True, "source_provider": "api_bible"},
]


def test_ara_e_a_traducao_principal_com_api_bible_configurada():
    assert _default_version_code(VERSIONS, api_bible_configured=True) == "ARA"


def test_sem_chave_api_bible_padrao_cai_para_bpm_local():
    assert _default_version_code(VERSIONS, api_bible_configured=False) == "BPM"
    ara = next(v for v in VERSIONS if v["code"] == "ARA")
    bpm = next(v for v in VERSIONS if v["code"] == "BPM")
    assert _version_is_available(ara, api_bible_configured=False) is False
    assert _version_is_available(bpm, api_bible_configured=False) is True


def test_sem_ara_ativa_usa_bpm_mesmo_com_chave():
    versions = [v for v in VERSIONS if v["code"] != "ARA"]
    assert _default_version_code(versions, api_bible_configured=True) == "BPM"


def test_sem_nenhuma_traducao_disponivel_retorna_none():
    assert _default_version_code([], api_bible_configured=True) is None
