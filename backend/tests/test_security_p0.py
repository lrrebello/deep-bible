"""P0 de segurança: fail-fast de segredos, CORS fechado e rate limit.

Unitários puros (sem banco): a config é instanciada isolada com _env_file=None
e o limitador é exercitado direto.
"""
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.rate_limit import SlidingWindowRateLimiter

VALID = {
    "database_url": "postgresql+psycopg://u:p@localhost:5432/db",
    "secret_key": "x" * 48,
}


def make(**overrides):
    return Settings(_env_file=None, **{**VALID, **overrides})


def test_sem_database_url_recusa():
    with pytest.raises(ValidationError, match="DATABASE_URL"):
        make(database_url="")


def test_sem_secret_key_recusa_com_instrucao_de_geracao():
    with pytest.raises(ValidationError, match="SECRET_KEY não configurada"):
        make(secret_key="")


@pytest.mark.parametrize("placeholder", [
    "CHANGE-ME-BEFORE-DEPLOYMENT-USE-A-LONG-RANDOM-SECRET",
    "troque-por-uma-chave-aleatoria-longa",
])
def test_secret_de_exemplo_recusa(placeholder):
    with pytest.raises(ValidationError, match="valor de exemplo"):
        make(secret_key=placeholder)


def test_secret_curta_recusa():
    with pytest.raises(ValidationError, match="curta demais"):
        make(secret_key="curta")


def test_config_valida_sobe():
    settings = make()
    assert settings.cors_allow_lan is False


def test_cors_padrao_so_frontend_e_localhost():
    origins = make().allowed_cors_origins
    assert origins == ["http://localhost:3000", "http://127.0.0.1:3000"]
    assert not any("hopto" in o for o in origins)


def test_cors_origins_extras_do_env():
    settings = make(cors_origins="https://biblia.exemplo.com/, https://outra.exemplo.com")
    assert settings.allowed_cors_origins[-2:] == [
        "https://biblia.exemplo.com",
        "https://outra.exemplo.com",
    ]


def test_rate_limit_bloqueia_apos_maximo_e_libera_com_clear():
    limiter = SlidingWindowRateLimiter()
    key = "login:1.2.3.4:a@b.com"
    for _ in range(5):
        assert limiter.retry_after(key, 5, 900) == 0
        limiter.record(key, 900)
    assert limiter.retry_after(key, 5, 900) > 0
    # Outra conta do mesmo IP não é afetada.
    assert limiter.retry_after("login:1.2.3.4:outra@b.com", 5, 900) == 0
    limiter.clear(key)
    assert limiter.retry_after(key, 5, 900) == 0


def test_rate_limit_janela_expirada_libera():
    limiter = SlidingWindowRateLimiter()
    limiter.record("k", 0.001)
    import time
    time.sleep(0.01)
    assert limiter.retry_after("k", 1, 0.001) == 0
