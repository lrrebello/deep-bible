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


def get_progress(token: str, owner=None) -> dict:
    with _PROGRESS_LOCK:
        entry = _GENERATION_PROGRESS.get(token)
        job = _JOBS.get(token) or {}
        # Resultado de estudo é privado: token de outro usuário não revela nada.
        if job.get("owner") is not None and owner != job.get("owner"):
            return {"found": False, "stages": [], "current": None, "status": "unknown", "result": None, "error": None}
        if not entry and not job:
            return {"found": False, "stages": [], "current": None, "status": "unknown", "result": None, "error": None}
        entry = entry or {"stages": [], "current": None, "started_at": job.get("started_at")}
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


def _human_error(detail) -> str:
    if isinstance(detail, dict):
        parts = [str(detail.get("message") or "A geração não pôde ser concluída.")]
        for item in detail.get("errors") or []:
            if isinstance(item, dict):
                reason = item.get("detail")
                if isinstance(reason, dict):
                    reason = reason.get("message")
                if reason:
                    parts.append(str(reason))
            elif item:
                parts.append(str(item))
        return " ".join(parts)
    return str(detail)


def start_job(token: str, fn, owner=None) -> dict:
    """Executa fn() em segundo plano; resultado/erro ficam no registro.

    Idempotente por token: repetir o disparo (clique duplo, retry de rede,
    voltar à página) nunca executa a geração de novo nem gasta cota extra.
    """
    with _PROGRESS_LOCK:
        now = time.time()
        for key in [k for k, v in _JOBS.items()
                    if v["status"] != "running" and now - v.get("finished_at", v["started_at"]) > 3600]:
            _JOBS.pop(key, None)
        existing = _JOBS.get(token)
        if existing:
            return {"job_token": token, "status": existing["status"]}
        _JOBS[token] = {"status": "running", "result": None, "error": None,
                        "started_at": now, "owner": owner}
    record_progress(token, "preparar")

    def _run():
        try:
            result = fn()
            with _PROGRESS_LOCK:
                _JOBS[token].update(status="done", result=result, finished_at=time.time())
            record_progress(token, "concluido")
        except Exception as exc:  # erro humano já vem no detail quando houver
            detail = getattr(exc, "detail", None) or str(exc)
            with _PROGRESS_LOCK:
                # Limite folgado: motivo por provedor + próxima ação não
                # podem ser cortados no meio da frase.
                _JOBS[token].update(status="error", error=_human_error(detail)[:2000], finished_at=time.time())
            record_progress(token, "erro", _human_error(detail)[:1000])

    threading.Thread(target=_run, daemon=True, name=f"generation-job-{token[:12]}").start()
    return {"job_token": token, "status": "running"}


def get_job(token: str) -> dict | None:
    with _PROGRESS_LOCK:
        job = _JOBS.get(token)
        return dict(job) if job else None
