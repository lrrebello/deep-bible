"""Cliente API.Bible: traduções modernas licenciadas, com cache renovável.

Termos respeitados: cache local válido por 14 dias (máximo permitido: 30),
atribuição exibida junto ao texto, nenhum uso para treinar IA. A chave é
cadastrada pelo administrador e guardada cifrada, como os provedores de IA.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.ai.crypto import decrypt_secret

BASE_URL = "https://rest.api.bible/v1"
CACHE_TTL_DAYS = 14

# Abreviação interna -> código USFM usado pela API.Bible.
USFM_CODES = {
    "Gn": "GEN", "Êx": "EXO", "Lv": "LEV", "Nm": "NUM", "Dt": "DEU",
    "Js": "JOS", "Jz": "JDG", "Rt": "RUT", "1Sm": "1SA", "2Sm": "2SA",
    "1Rs": "1KI", "2Rs": "2KI", "1Cr": "1CH", "2Cr": "2CH", "Ed": "EZR",
    "Ne": "NEH", "Et": "EST", "Jó": "JOB", "Sl": "PSA", "Pv": "PRO",
    "Ec": "ECC", "Ct": "SNG", "Is": "ISA", "Jr": "JER", "Lm": "LAM",
    "Ez": "EZK", "Dn": "DAN", "Os": "HOS", "Jl": "JOL", "Am": "AMO",
    "Ob": "OBA", "Jn": "JON", "Mq": "MIC", "Na": "NAM", "Hc": "HAB",
    "Sf": "ZEP", "Ag": "HAG", "Zc": "ZEC", "Ml": "MAL", "Mt": "MAT",
    "Mc": "MRK", "Lc": "LUK", "Jo": "JHN", "At": "ACT", "Rm": "ROM",
    "1Co": "1CO", "2Co": "2CO", "Gl": "GAL", "Ef": "EPH", "Fp": "PHP",
    "Cl": "COL", "1Ts": "1TH", "2Ts": "2TH", "1Tm": "1TI", "2Tm": "2TI",
    "Tt": "TIT", "Fm": "PHM", "Hb": "HEB", "Tg": "JAS", "1Pe": "1PE",
    "2Pe": "2PE", "1Jo": "1JN", "2Jo": "2JN", "3Jo": "3JN", "Jd": "JUD",
    "Ap": "REV",
}


class ApiBibleError(Exception):
    """Erro com mensagem humana pronta para exibição."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


def _request(api_key: str, path: str, params: dict | None = None, opener=urlopen) -> dict:
    url = f"{BASE_URL}{path}"
    if params:
        url = f"{url}?{urlencode(params)}"
    request = Request(url, headers={
        "Accept": "application/json",
        "api-key": api_key,
        "User-Agent": "Bereia/1.0",
    })
    try:
        with opener(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise ApiBibleError(
                "A chave da API.Bible foi recusada ou esta tradução não está "
                "liberada na conta. Confira a chave e as traduções escolhidas "
                "em Admin → Inteligência artificial.", 502) from exc
        if exc.code == 404:
            raise ApiBibleError("O capítulo não foi encontrado nesta tradução.", 404) from exc
        if exc.code == 429:
            raise ApiBibleError(
                "A cota mensal gratuita da API.Bible acabou por enquanto. "
                "Use uma tradução de domínio público ou espere a renovação da cota.", 429) from exc
        raise ApiBibleError("A API.Bible está temporariamente indisponível.", 502) from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ApiBibleError("Não foi possível conectar à API.Bible.", 502) from exc


def get_api_key(db: Session) -> str:
    row = db.execute(text(
        "SELECT encrypted_api_key, is_active FROM bible_api_configs WHERE id=1"
    )).mappings().first()
    if not row or not row["is_active"] or not row["encrypted_api_key"]:
        raise ApiBibleError(
            "Esta tradução vem da API.Bible e a chave ainda não foi cadastrada. "
            "Um administrador pode cadastrá-la em Admin → Inteligência artificial; "
            "enquanto isso, use uma tradução de domínio público.", 409)
    return decrypt_secret(row["encrypted_api_key"])


def resolve_bible_id(db: Session, api_key: str, version_code: str, opener=urlopen) -> str:
    row = db.execute(text(
        "SELECT external_id FROM bible_versions WHERE code=:code"
    ), {"code": version_code}).mappings().first()
    if row and row["external_id"]:
        return row["external_id"]
    payload = _request(api_key, "/bibles",
                       {"language": "por", "abbreviation": version_code}, opener)
    candidates = payload.get("data") or []
    exact = [b for b in candidates
             if str(b.get("abbreviation") or "").upper() == version_code.upper()]
    chosen = (exact or candidates or [None])[0]
    if not chosen or not chosen.get("id"):
        raise ApiBibleError(
            f"A tradução {version_code} não foi encontrada na conta da API.Bible. "
            "Confira se ela está entre as traduções escolhidas no plano.", 409)
    bible_id = str(chosen["id"])
    db.execute(text("UPDATE bible_versions SET external_id=:eid WHERE code=:code"),
               {"eid": bible_id, "code": version_code})
    db.commit()
    return bible_id


def parse_verse_content(content) -> list[dict]:
    """Aceita content-type=json (itens) ou texto com números de versículo."""
    verses: list[dict] = []
    if isinstance(content, list):
        current = None
        for item in content:
            if not isinstance(item, dict):
                continue
            for child in item.get("items") or [item]:
                if not isinstance(child, dict):
                    continue
                attrs = child.get("attrs") or {}
                verse_id = str(attrs.get("verseId") or "")
                if child.get("name") == "verse" or verse_id:
                    match = re.search(r"\.(\d+)$", verse_id)
                    current = int(match.group(1)) if match else (current or 0) + 1
                    verses.append({"number": current, "text": ""})
                elif child.get("type") == "text" and verses:
                    verses[-1]["text"] += str(child.get("text") or "")
        return [{"number": v["number"], "text": v["text"].strip()}
                for v in verses if v["text"].strip()]
    text_content = str(content or "")
    parts = re.split(r"\[(\d+)\]\s*", text_content)
    if len(parts) > 2:
        for i in range(1, len(parts), 2):
            body = " ".join(parts[i + 1].split()) if i + 1 < len(parts) else ""
            if body:
                verses.append({"number": int(parts[i]), "text": body})
        return verses
    for line in text_content.splitlines():
        match = re.match(r"\s*(\d+)\s+(.+)", line)
        if match:
            verses.append({"number": int(match.group(1)),
                           "text": " ".join(match.group(2).split())})
    return verses


def fetch_chapter(db: Session, version_code: str, abbreviation: str,
                  chapter: int, opener=urlopen) -> dict:
    """Capítulo via cache (14 dias) ou API.Bible. Retorna verses + copyright."""
    cached = db.execute(text("""
        SELECT verses, copyright, fetched_at FROM bible_text_cache
        WHERE version_code=:v AND book_abbreviation=:b AND chapter=:c
    """), {"v": version_code, "b": abbreviation, "c": chapter}).mappings().first()
    if cached:
        fetched = cached["fetched_at"]
        if fetched.tzinfo is None:
            fetched = fetched.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - fetched < timedelta(days=CACHE_TTL_DAYS):
            verses = cached["verses"]
            if isinstance(verses, str):
                verses = json.loads(verses)
            return {"verses": verses, "copyright": cached["copyright"], "cached": True}

    api_key = get_api_key(db)
    bible_id = resolve_bible_id(db, api_key, version_code, opener)
    usfm = USFM_CODES.get(abbreviation)
    if not usfm:
        raise ApiBibleError("Livro ainda não integrado à API.Bible.", 400)
    payload = _request(
        api_key,
        f"/bibles/{quote(bible_id, safe='')}/chapters/{usfm}.{chapter}",
        {"content-type": "json", "include-notes": "false",
         "include-titles": "false", "include-chapter-numbers": "false",
         "include-verse-numbers": "true", "include-verse-spans": "true"},
        opener,
    )
    data = payload.get("data") or {}
    verses = parse_verse_content(data.get("content"))
    if not verses:
        raise ApiBibleError("Não há versículos nesse intervalo.", 404)
    copyright_text = data.get("copyright")
    db.execute(text("""
        INSERT INTO bible_text_cache (version_code, book_abbreviation, chapter, verses, copyright, fetched_at)
        VALUES (:v,:b,:c,CAST(:verses AS jsonb),:copyright,NOW())
        ON CONFLICT (version_code, book_abbreviation, chapter)
        DO UPDATE SET verses=EXCLUDED.verses, copyright=EXCLUDED.copyright, fetched_at=NOW()
    """), {"v": version_code, "b": abbreviation, "c": chapter,
           "verses": json.dumps(verses, ensure_ascii=False),
           "copyright": copyright_text})
    db.commit()
    return {"verses": verses, "copyright": copyright_text, "cached": False}


def test_connection(db: Session, opener=urlopen) -> dict:
    api_key = get_api_key(db)
    payload = _request(api_key, "/bibles", {"language": "por"}, opener)
    bibles = payload.get("data") or []
    return {"connected": True, "portuguese_bibles": len(bibles)}
