"""Trava de geração simultânea: uma geração pesada por vez no servidor.

Sem IA de verdade: dublês bloqueados em eventos. A cota gratuita não
sustenta duas gerações ao mesmo tempo; quem chega depois recebe mensagem
clara e não gasta cota.
"""
import threading
import time
import uuid

import pytest
from fastapi import BackgroundTasks, HTTPException

from app.api.v1 import studies
from app.services.ai import progress
from app.services.ai.progress import (
    GenerationBusyError, acquire_generation_slot, active_generation,
    generation_slot, get_progress, release_generation_slot, start_job,
)


def _token():
    return "gate-" + uuid.uuid4().hex[:12]


def _wait_done(token, timeout=5, owner=None):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if get_progress(token, owner=owner)["status"] in ("done", "error"):
            return
        time.sleep(0.02)
    raise AssertionError("job não terminou")


def test_segunda_geracao_e_recusada_com_nome_e_sem_gastar():
    slot = acquire_generation_slot("Lucas", "um estudo de Mateus 3")
    try:
        with pytest.raises(GenerationBusyError) as exc:
            acquire_generation_slot("Maria", "um estudo de João 1")
        mensagem = str(exc.value)
        assert "Lucas" in mensagem
        assert "Mateus 3" in mensagem
        assert "Nada foi gerado nem consumido" in mensagem
    finally:
        release_generation_slot(slot)
    assert active_generation() is None


def test_job_ocupado_recusa_e_nao_executa_a_funcao():
    release = threading.Event()
    token_a, token_b = _token(), _token()
    start_job(token_a, lambda: release.wait(5) or {"ok": True},
              owner_name="Lucas", label="um estudo de Mateus 3")
    chamadas = []
    try:
        with pytest.raises(GenerationBusyError):
            start_job(token_b, lambda: chamadas.append(1),
                      owner_name="Maria", label="um estudo de João 1")
        assert chamadas == []  # nem começou: cota intacta
        # Mesmo token de novo continua idempotente, sem recusar o dono.
        assert start_job(token_a, lambda: None)["status"] == "running"
    finally:
        release.set()
    _wait_done(token_a)
    # Terminou a primeira, a vez libera para a próxima.
    start_job(token_b, lambda: {"ok": True}, owner_name="Maria")
    _wait_done(token_b)
    assert active_generation() is None


def test_erro_no_job_libera_a_trava():
    token = _token()

    def boom():
        raise RuntimeError("falhou")

    start_job(token, boom, owner_name="Lucas")
    _wait_done(token)
    assert active_generation() is None


def test_job_orfao_sem_sinal_de_vida_libera_a_trava(monkeypatch):
    slot = acquire_generation_slot("Lucas", "um estudo longo", token=_token())
    monkeypatch.setattr(progress, "_GENERATION_STALE_SECONDS", 60)
    with progress._PROGRESS_LOCK:
        progress._ACTIVE_GENERATION["heartbeat_at"] = time.time() - 3600
    # Sem etapa nova há tempo demais: a vez destrava sozinha.
    outro = acquire_generation_slot("Maria", "um estudo de João 1")
    release_generation_slot(outro)
    release_generation_slot(slot)  # liberar a órfã depois não quebra nada
    assert active_generation() is None


def test_geracao_principal_recusa_segunda_pessoa_com_409(monkeypatch):
    release = threading.Event()
    monkeypatch.setattr(studies, "_generate_study_set_sync",
                        lambda payload, bg, user, db: release.wait(5) or {"studies": []})
    monkeypatch.setattr(studies, "SessionLocal", lambda: type("Db", (), {"close": lambda self: None})())

    def payload(token):
        return studies.GenerateStudyRequest(
            passage_label="Mateus 3", version_code="ARA", version_name="ARA",
            passages=[{"reference": "Mateus 3", "text": "texto"}],
            audiences=["adult"], progress_token=token)

    lucas = {"id": 1, "display_name": "Lucas", "roles": ["author"]}
    maria = {"id": 2, "display_name": "Maria", "roles": ["author"]}
    token_a = _token()
    studies.generate_study_set(payload(token_a), BackgroundTasks(), lucas, None)
    try:
        with pytest.raises(HTTPException) as exc:
            studies.generate_study_set(payload(_token()), BackgroundTasks(), maria, None)
        assert exc.value.status_code == 409
        assert "Lucas" in exc.value.detail
        assert "espere a geração atual terminar" in exc.value.detail
    finally:
        release.set()
    _wait_done(token_a, owner=lucas["id"])


def test_slot_sincrono_ocupa_e_libera():
    with generation_slot("Lucas", "uma geração na Central Editorial"):
        with pytest.raises(GenerationBusyError):
            acquire_generation_slot("Maria", "outra geração")
    assert active_generation() is None
