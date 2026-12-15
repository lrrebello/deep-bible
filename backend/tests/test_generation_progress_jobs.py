import time

from app.services.ai.progress import get_progress, record_progress, stage_label, start_job


def _wait(token, timeout=5):
    deadline = time.time() + timeout
    while time.time() < deadline:
        data = get_progress(token)
        if data["status"] in ("done", "error"):
            return data
        time.sleep(0.02)
    raise AssertionError("job não terminou")


def test_job_conclui_e_entrega_resultado():
    token = "teste-job-ok"
    assert start_job(token, lambda: {"version_number": 3})["status"] == "running"
    data = _wait(token)
    assert data["status"] == "done"
    assert data["result"] == {"version_number": 3}
    labels = [s["label"] for s in data["stages"]]
    assert labels[0] == "Preparando a geração"
    assert labels[-1] == "Concluído"


def test_job_erro_vira_mensagem_humana():
    token = "teste-job-erro"

    def boom():
        raise RuntimeError("provedor indisponível")

    start_job(token, boom)
    data = _wait(token)
    assert data["status"] == "error"
    assert data["error"] == "provedor indisponível"


def test_etapas_da_central_em_texto_humano():
    token = "teste-etapas"
    record_progress(token, "verificar_campos")
    record_progress(token, "bloco:teologia")
    record_progress(token, "verificacao:teologia")
    record_progress(token, "bloco:teologia:concluido")
    labels = [s["label"] for s in get_progress(token)["stages"]]
    assert labels == [
        "Conferindo quais campos ainda estão vazios",
        "Gerando a parte de teologia",
        "Conferindo a parte de teologia",
        "Parte de teologia concluída",
    ]
    assert "bloco" not in " ".join(labels).lower()
    assert stage_label("gerar_campos") == "Gerando o conteúdo dos campos ausentes"
