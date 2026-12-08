import json
import urllib.error
import urllib.request

def generate_gemini_image(api_key: str, model_name: str, prompt: str, aspect_ratio: str = "16:9") -> bytes:
    """Gera uma imagem pela Gemini Developer API (Nano Banana)."""
    model = model_name.strip()
    if not model or any(c in model for c in "/?#"):
        raise ValueError("Nome de modelo Gemini inválido.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect_ratio, "imageSize": "1K"}
        }
    }
    request = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "BibliaEmProfundidade/1.0"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini HTTP {exc.code}: {detail[:700]}") from exc
    except Exception as exc:
        raise RuntimeError(f"Não foi possível conectar ao Gemini: {exc}") from exc
    for candidate in payload.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                import base64
                mime = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                if mime not in ("image/png", "image/jpeg", "image/webp"):
                    raise RuntimeError(f"Formato de imagem inesperado: {mime}")
                return base64.b64decode(inline["data"])
    message = payload.get("promptFeedback", {}).get("blockReason") or "A API não retornou dados de imagem."
    raise RuntimeError(str(message))
