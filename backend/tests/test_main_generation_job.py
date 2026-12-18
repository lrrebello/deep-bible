"""Geração principal como job: sair da página não perde estudo nem cota.

Sem IA de verdade: a geração síncrona é substituída por dublês.
"""
import threading
import time

import pytest
from fastapi import BackgroundTasks, HTTPException

from app.api.v1 import studies
from app.services.ai.progress import get_progress

USER = {"id": 7, "roles": ["author"]}


def _payload(token):
    return studies.GenerateStudyRequest(
        passage_label="Mateus 3", version_code="ARA", version_name="ARA",
        passages=[{"reference": "Mateus 3", "text": "texto"}],
        audiences=["adult"], progress_token=token)


def _wait(token, owner=7, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        data = get_progress(token, owner=owner)
        if data["status"] in ("done", "error"):
            return data
        time.sleep(0.02)
    raise AssertionError("job não terminou")


class _FakeDb:
    def close(self):
        pass


def test_generate_set_responde_na_hora_e_salva_independente_do_cliente(monkeypatch):
    release = threading.Event()
    calls = []

    def fake_sync(payload, background_tasks, user, db):
        calls.append(payload.progress_token)
        assert release.wait(5)  # geração "longa": cliente já saiu da página
        return {"studies": [{"study_id": 42}], "errors": [], "complete": True}

    monkeypatch.setattr(studies, "_generate_study_set_sync", fake_sync)
    monkeypatch.setattr(studies, "SessionLocal", lambda: _FakeDb())
    token = "gen-teste-job-1"
    started = studies.generate_study_set(_payload(token), BackgroundTasks(), USER, _FakeDb())
    assert started == {"job_token": token, "status": "running"}
    # Disparar de novo com o mesmo token não gera de novo nem gasta cota.
    again = studies.generate_study_set(_payload(token), BackgroundTasks(), USER, _FakeDb())
    assert again["status"] == "running"
    release.set()
    data = _wait(token)
    assert data["status"] == "done"
    assert data["result"]["studies"][0]["study_id"] == 42
    assert calls == [token]
    assert data["stages"][0]["label"] == "Preparando a geração"
    assert data["stages"][-1]["label"] == "Concluído"
    # Token de outro usuário não revela o resultado.
    assert get_progress(token, owner=99)["status"] == "unknown"


def test_generate_direto_tambem_vira_job(monkeypatch):
    monkeypatch.setattr(studies, "_generate_study_sync",
                        lambda payload, bg, user, db: {"study_id": 9, "status": "draft"})
    monkeypatch.setattr(studies, "SessionLocal", lambda: _FakeDb())
    token = "gen-teste-job-2"
    started = studies.generate_study(_payload(token), BackgroundTasks(), USER, _FakeDb())
    assert started["status"] == "running"
    assert _wait(token)["result"]["study_id"] == 9


def test_erro_do_job_vira_mensagem_humana(monkeypatch):
    def boom(payload, background_tasks, user, db):
        raise HTTPException(status_code=502, detail={
            "message": "Nenhuma modalidade pôde ser gerada e nenhum estudo foi salvo.",
            "errors": [{"audience_age_group": "adult",
                        "detail": studies._human_generation_error(Exception("HTTP 429 quota"))}]})
    monkeypatch.setattr(studies, "_generate_study_set_sync", boom)
    monkeypatch.setattr(studies, "SessionLocal", lambda: _FakeDb())
    token = "gen-teste-job-3"
    studies.generate_study_set(_payload(token), BackgroundTasks(), USER, _FakeDb())
    data = _wait(token)
    assert data["status"] == "error"
    assert "cota de geração de hoje acabou" in data["error"]
    assert "{" not in data["error"]  # nada de dict cru na tela


def test_sem_token_mantem_sincrono(monkeypatch):
    monkeypatch.setattr(studies, "_generate_study_sync",
                        lambda payload, bg, user, db: {"study_id": 1})
    payload = _payload(None)
    assert studies.generate_study(payload, BackgroundTasks(), USER, _FakeDb()) == {"study_id": 1}
