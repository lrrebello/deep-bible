"""Log de acesso às contas com privacidade (minimização de dados).

Registra apenas eventos de autenticação de contas existentes: cadastro,
login com sucesso, login recusado e redefinição de senha concluída.
Nunca guarda senha, token, e-mail digitado, data de nascimento nem o IP
completo: o IP vai mascarado e o navegador vira um resumo curto
(ex.: "Safari · iPhone"). Registros com mais de 180 dias são apagados
a cada novo registro.
"""
from __future__ import annotations

import ipaddress
import re

from sqlalchemy import text as _text

RETENTION_DAYS = 180
ACCESS_EVENTS = (
    "registered",
    "login_success",
    "login_failed",
    "password_reset_completed",
)


def mask_ip(value: str | None) -> str | None:
    """Mascara o IP: IPv4 perde o último trecho, IPv6 fica só no prefixo."""
    if not value:
        return None
    try:
        address = ipaddress.ip_address(value.strip())
    except ValueError:
        return None
    if isinstance(address, ipaddress.IPv4Address):
        parts = str(address).split(".")
        return ".".join(parts[:3] + ["•"])
    network = ipaddress.ip_network(f"{address}/64", strict=False)
    return f"{network.network_address}/64"


def device_summary(user_agent: str | None) -> str | None:
    """Resumo curto e genérico do aparelho/navegador, sem o UA completo."""
    if not user_agent:
        return None
    ua = user_agent[:500]
    if re.search(r"iPhone", ua):
        device = "iPhone"
    elif re.search(r"iPad", ua):
        device = "iPad"
    elif re.search(r"Android", ua):
        device = "Android"
    elif re.search(r"Windows", ua):
        device = "Windows"
    elif re.search(r"Macintosh|Mac OS", ua):
        device = "Mac"
    elif re.search(r"Linux", ua):
        device = "Linux"
    else:
        device = "Aparelho desconhecido"
    if re.search(r"Edg/", ua):
        browser = "Edge"
    elif re.search(r"OPR/|Opera", ua):
        browser = "Opera"
    elif re.search(r"Firefox/", ua):
        browser = "Firefox"
    elif re.search(r"CriOS/|Chrome/", ua):
        browser = "Chrome"
    elif re.search(r"Safari/", ua):
        browser = "Safari"
    else:
        browser = "Navegador desconhecido"
    return f"{browser} · {device}"


def record_access_event(db, user_id: int, event: str, request=None) -> None:
    """Grava o evento e aplica a retenção. Quem chama faz o commit."""
    if event not in ACCESS_EVENTS or not user_id:
        return
    ip = None
    user_agent = None
    if request is not None:
        # IP da conexão direta; X-Forwarded-For é falsificável sem proxy
        # confiável configurado, então não é usado.
        ip = request.client.host if getattr(request, "client", None) else None
        headers = getattr(request, "headers", {}) or {}
        user_agent = headers.get("user-agent")
    db.execute(_text("""
        INSERT INTO account_access_logs (user_id, event, ip_masked, device_summary)
        VALUES (:user_id, :event, :ip_masked, :device_summary)
    """), {"user_id": user_id, "event": event, "ip_masked": mask_ip(ip),
           "device_summary": device_summary(user_agent)})
    db.execute(_text("""
        DELETE FROM account_access_logs
        WHERE created_at < NOW() - make_interval(days => :days)
    """), {"days": RETENTION_DAYS})
