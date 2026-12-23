"""Rate limit simples em memória para autenticação (P0 de segurança).

Janela deslizante por chave (IP, ou IP+e-mail). Pensado para o deploy atual,
de instância única: se um dia houver mais de uma instância do backend, cada
uma conta separado e isto precisa virar um contador compartilhado (ex.:
PostgreSQL/Redis). O IP vem da conexão direta; atrás de proxy/túnel, todos
podem parecer o mesmo IP — nesse caso a chave IP+e-mail do login continua
protegendo a conta, e o limite de cadastro por IP deve ser revisto.
"""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, window_seconds: float, now: float) -> deque[float]:
        events = self._events[key]
        cutoff = now - window_seconds
        while events and events[0] <= cutoff:
            events.popleft()
        return events

    def retry_after(self, key: str, max_events: int, window_seconds: float) -> int:
        """Segundos até liberar, ou 0 se ainda pode tentar."""
        if max_events <= 0:
            return 0
        now = time.monotonic()
        with self._lock:
            events = self._prune(key, window_seconds, now)
            if len(events) < max_events:
                return 0
            return max(1, int(events[0] + window_seconds - now) + 1)

    def record(self, key: str, window_seconds: float) -> None:
        now = time.monotonic()
        with self._lock:
            self._prune(key, window_seconds, now).append(now)

    def clear(self, key: str) -> None:
        with self._lock:
            self._events.pop(key, None)


# Instâncias do processo: falhas de login, tentativas de cadastro e
# recuperação de senha (pedidos e tentativas de uso do link).
login_limiter = SlidingWindowRateLimiter()
register_limiter = SlidingWindowRateLimiter()
password_reset_limiter = SlidingWindowRateLimiter()
