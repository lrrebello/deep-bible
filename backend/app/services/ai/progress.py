"""Progresso por etapas das gerações (principal e Central Editorial).

Registro em memória: a geração é síncrona numa requisição; o frontend
consulta este registro com o token que ele mesmo gerou, enquanto espera.
Entradas velhas são descartadas. Os rótulos são texto humano para a tela,
sem linguagem de bastidor.
"""
import threading
import time

_GENERATION_PROGRESS: dict[str, dict] = {}
_PROGRESS_LOCK = threading.Lock()

_STAGE_LABELS = {
    "ancoras": "Lendo a passagem e definindo as âncoras do estudo",
    "sintese": "Costurando a síntese a partir das partes verificadas",
    "concluido": "Concluído",
    # Central Editorial — completar campos ausentes
    "verificar_campos": "Conferindo quais campos ainda estão vazios",
    "gerar_campos": "Gerando o conteúdo dos campos ausentes",
    "conferir_resultado": "Conferindo o que foi gerado antes de salvar",
    "salvar": "Salvando a nova versão como rascunho",
    "sem_campos": "Todos os campos já estavam preenchidos",
    "preparar": "Preparando a geração",
    "erro": "A geração não pôde ser concluída",
}
_BLOCK_LABELS = {
    "contexto_historico": "contexto histórico e cultural",
    "analise_literaria": "análise literária",
    "teologia": "teologia",
    "linguas_originais": "línguas originais",
    "tradicoes": "tradições e divergências",
    "aplicacao": "aplicação pastoral",
}


def stage_label(stage: str, detail: str = "") -> str:
    if stage.startswith("bloco:"):
        name = stage.split(":", 1)[1]
        if name.endswith(":concluido"):
            name = name[: -len(":concluido")]
            return "Parte de " + _BLOCK_LABELS.get(name, name) + " concluída"
        return "Gerando a parte de " + _BLOCK_LABELS.get(name, name)
    if stage.startswith("verificacao:"):
        name = stage.split(":", 1)[1]
        return "Conferindo a parte de " + _BLOCK_LABELS.get(name, name)
    return _STAGE_LABELS.get(stage, detail or "Gerando…")


def record_progress(token: str | None, stage: str, detail: str = ""):
    if not token:
        return
    now = time.time()
    with _PROGRESS_LOCK:
        for key in [k for k, v in _GENERATION_PROGRESS.items() if now - v["updated_at"] > 3600]:
            _GENERATION_PROGRESS.pop(key, None)
        entry = _GENERATION_PROGRESS.setdefault(
            token, {"stages": [], "updated_at": now, "started_at": now})
        entry["stages"].append(
            {"stage": stage, "label": stage_label(stage, detail), "detail": detail, "at": now})
        entry["current"] = entry["stages"][-1]
        entry["updated_at"] = now


def progress_callback(token: str | None):
    return lambda stage, detail="": record_progress(token, stage, detail)


def get_progress(token: str) -> dict:
    with _PROGRESS_LOCK:
        entry = _GENERATION_PROGRESS.get(token)
        if not entry:
            return {"found": False, "stages": [], "current": None, "status": "unknown", "result": None, "error": None}
        job = _JOBS.get(token) or {}
        return {
            "found": True,
            "status": job.get("status", "running"),
            "result": job.get("result"),
            "error": job.get("error"),
            "stages": list(entry["stages"]),
            "current": entry.get("current"),
            "started_at": entry.get("started_at"),
        }


# --- Jobs em segundo plano -------------------------------------------------
# Geração longa não pode ficar segurada numa requisição HTTP aberta (no
# celular a conexão cai e o navegador mostra "Load failed"). O endpoint
# dispara o job numa thread e responde na hora; o frontend acompanha pelo
# mesmo token de progresso. Fechar/recarregar a tela não mata o job.
_JOBS: dict[str, dict] = {}


def start_job(token: str, fn) -> dict:
    """Executa fn() em segundo plano; resultado/erro ficam no registro."""
    with _PROGRESS_LOCK:
        existing = _JOBS.get(token)
        if existing and existing["status"] == "running":
            return {"job_token": token, "status": "running"}
        _JOBS[token] = {"status": "running", "result": None, "error": None,
                        "started_at": time.time()}
    record_progress(token, "preparar")

    def _run():
        try:
            result = fn()
            with _PROGRESS_LOCK:
                _JOBS[token].update(status="done", result=result)
            record_progress(token, "concluido")
        except Exception as exc:  # erro humano já vem no detail quando houver
            detail = getattr(exc, "detail", None) or str(exc)
            with _PROGRESS_LOCK:
                # Limite folgado: motivo por provedor + próxima ação não
                # podem ser cortados no meio da frase.
                _JOBS[token].update(status="error", error=str(detail)[:2000])
            record_progress(token, "erro", str(detail)[:1000])

    threading.Thread(target=_run, daemon=True, name=f"generation-job-{token[:12]}").start()
    return {"job_token": token, "status": "running"}


def get_job(token: str) -> dict | None:
    with _PROGRESS_LOCK:
        job = _JOBS.get(token)
        return dict(job) if job else None
