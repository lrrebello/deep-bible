import base64
import json
import re
import urllib.error
import urllib.request

# Modelos de texto-para-imagem do Cloudflare Workers AI aceitos por este módulo.
# FLUX.1 schnell responde em JSON (campo "image" em base64); os modelos SDXL respondem com a imagem binária.
CLOUDFLARE_MODELS = {
    "@cf/black-forest-labs/flux-1-schnell": "FLUX.1 schnell (recomendado, rápido)",
    "@cf/bytedance/stable-diffusion-xl-lightning": "SDXL Lightning (alternativa)",
}
_ACCOUNT_RE = re.compile(r"^[0-9a-fA-F]{32}$")


def generate_cloudflare_image(account_id: str, api_token: str, model_name: str, prompt: str) -> bytes:
    """Gera uma imagem pela API REST do Cloudflare Workers AI. O token vai só no cabeçalho Authorization."""
    account_id = account_id.strip()
    model = model_name.strip()
    if not _ACCOUNT_RE.match(account_id):
        raise ValueError("Account ID do Cloudflare inválido (são 32 caracteres hexadecimais).")
    if model not in CLOUDFLARE_MODELS:
        raise ValueError("Modelo Cloudflare não suportado.")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    body = {"prompt": prompt[:2000]}
    if "flux-1-schnell" in model:
        body["steps"] = 4
    request = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_token.strip()}",
                 "User-Agent": "BibliaEmProfundidade/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            content_type = response.headers.get("Content-Type", "")
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        hint = ""
        if exc.code in (401, 403):
            hint = " (verifique o token e o Account ID; o token precisa da permissão Workers AI)"
        elif exc.code in (429, 402):
            hint = " (limite diário gratuito possivelmente atingido; tente após 00:00 UTC)"
        raise RuntimeError(f"Cloudflare HTTP {exc.code}{hint}: {detail[:500]}") from exc
    except Exception as exc:
        raise RuntimeError(f"Não foi possível conectar ao Cloudflare: {exc}") from exc

    if content_type.startswith("image/"):
        return raw
    try:
        payload = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise RuntimeError("Resposta inesperada do Cloudflare (não é imagem nem JSON).") from exc
    result = payload.get("result") or {}
    image_b64 = result.get("image") if isinstance(result, dict) else None
    if not image_b64:
        errors = payload.get("errors") or "A API não retornou dados de imagem."
        raise RuntimeError(f"Cloudflare: {str(errors)[:500]}")
    return base64.b64decode(image_b64)
