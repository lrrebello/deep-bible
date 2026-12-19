from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.bible.api_bible import ApiBibleError, fetch_chapter as fetch_api_bible_chapter

router = APIRouter(prefix="/bible", tags=["Bíblia"])

BOOK_SLUGS = {
    "Gn": "genesis", "Êx": "exodus", "Lv": "leviticus", "Nm": "numbers",
    "Dt": "deuteronomy", "Js": "joshua", "Jz": "judges", "Rt": "ruth",
    "1Sm": "1-samuel", "2Sm": "2-samuel", "1Rs": "1-kings", "2Rs": "2-kings",
    "1Cr": "1-chronicles", "2Cr": "2-chronicles", "Ed": "ezra", "Ne": "nehemiah",
    "Et": "esther", "Jó": "job", "Sl": "psalms", "Pv": "proverbs",
    "Ec": "ecclesiastes", "Ct": "song-of-solomon", "Is": "isaiah",
    "Jr": "jeremiah", "Lm": "lamentations", "Ez": "ezekiel", "Dn": "daniel",
    "Os": "hosea", "Jl": "joel", "Am": "amos", "Ob": "obadiah", "Jn": "jonah",
    "Mq": "micah", "Na": "nahum", "Hc": "habakkuk", "Sf": "zephaniah",
    "Ag": "haggai", "Zc": "zechariah", "Ml": "malachi", "Mt": "matthew",
    "Mc": "mark", "Lc": "luke", "Jo": "john", "At": "acts", "Rm": "romans",
    "1Co": "1-corinthians", "2Co": "2-corinthians", "Gl": "galatians",
    "Ef": "ephesians", "Fp": "philippians", "Cl": "colossians",
    "1Ts": "1-thessalonians", "2Ts": "2-thessalonians",
    "1Tm": "1-timothy", "2Tm": "2-timothy", "Tt": "titus", "Fm": "philemon",
    "Hb": "hebrews", "Tg": "james", "1Pe": "1-peter", "2Pe": "2-peter",
    "1Jo": "1-john", "2Jo": "2-john", "3Jo": "3-john", "Jd": "jude",
    "Ap": "revelation",
}
VERSION_SLUGS = {"BPM": "bpm", "ALM1911": "alm1911", "NVA": "nva"}

# Tradução principal do Bereia. A ARA vem da API.Bible; sem a chave
# cadastrada/ativa, o padrão cai para a BPM local (domínio público),
# sem esconder nenhuma tradução do seletor.
DEFAULT_VERSION_CODE = "ARA"
FALLBACK_VERSION_CODE = "BPM"


def _api_bible_configured(db: Session) -> bool:
    row = db.execute(text(
        "SELECT encrypted_api_key, is_active FROM bible_api_configs WHERE id=1"
    )).mappings().first()
    return bool(row and row["is_active"] and row["encrypted_api_key"])


def _version_is_available(version: dict, api_bible_configured: bool) -> bool:
    if not version.get("can_display_full_text"):
        return False
    if version.get("source_provider") == "api_bible":
        return api_bible_configured
    return True


def _default_version_code(versions: list[dict], api_bible_configured: bool) -> str | None:
    available = [v for v in versions if _version_is_available(v, api_bible_configured)]
    for code in (DEFAULT_VERSION_CODE, FALLBACK_VERSION_CODE):
        if any(v["code"] == code for v in available):
            return code
    return available[0]["code"] if available else None


@router.get("/catalog")
def bible_catalog(db: Session = Depends(get_db)):
    books = db.execute(text("""
        SELECT id, canonical_order, name, abbreviation, testament, chapter_count
        FROM bible_books ORDER BY canonical_order
    """)).mappings().all()
    versions = [dict(row) for row in db.execute(text("""
        SELECT code, name, language_code, can_display_full_text, license_name,
               source_provider, attribution
        FROM bible_versions WHERE is_active = TRUE
        ORDER BY CASE code WHEN 'ARA' THEN 0 WHEN 'BPM' THEN 1 ELSE 2 END, id
    """)).mappings().all()]
    api_bible_configured = _api_bible_configured(db)
    for version in versions:
        version["is_available"] = _version_is_available(version, api_bible_configured)
    return {
        "books": [dict(row) for row in books],
        "versions": versions,
        "default_version_code": _default_version_code(versions, api_bible_configured),
        "text_available": any(row["can_display_full_text"] for row in versions),
    }


@router.get("/chapter/{book_id}/{chapter}")
def bible_chapter(
    book_id: int,
    chapter: int,
    version: str | None = Query(default=None, min_length=2, max_length=30),
    verse_start: int | None = Query(default=None, ge=1),
    verse_end: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
):
    book = db.execute(text("""
        SELECT id, name, abbreviation, chapter_count
        FROM bible_books WHERE id=:book_id
    """), {"book_id": book_id}).mappings().first()
    if not book:
        raise HTTPException(status_code=404, detail="Livro bíblico não encontrado.")
    if chapter < 1 or chapter > book["chapter_count"]:
        raise HTTPException(status_code=400, detail=f"{book['name']} não possui o capítulo {chapter}.")
    if verse_start and verse_end and verse_end < verse_start:
        raise HTTPException(status_code=400, detail="O versículo final não pode ser anterior ao inicial.")

    if version is None:
        # Sem tradução pedida: ARA é a principal; sem chave da API.Bible
        # (ou sem a ARA ativa), cai para a BPM local em vez de quebrar.
        active_versions = [dict(row) for row in db.execute(text("""
            SELECT code, can_display_full_text, source_provider
            FROM bible_versions WHERE is_active = TRUE ORDER BY id
        """)).mappings().all()]
        version = _default_version_code(
            active_versions, _api_bible_configured(db)
        ) or FALLBACK_VERSION_CODE
    return fetch_chapter_text(db, dict(book), chapter, version, verse_start, verse_end)


def fetch_chapter_text(db: Session, book: dict, chapter: int, version: str,
                       verse_start: int | None = None,
                       verse_end: int | None = None) -> dict:
    """Texto de um capítulo na tradução pedida, com atribuição.

    Tradução moderna vem da API.Bible (cache de 14 dias e atribuição da
    integração existente); domínio público vem da fonte local. O texto
    nunca é copiado para o estudo: é buscado na fonte ao exibir. Quem
    chama decide o que fazer com o HTTPException (o bloco "Ler a
    passagem" mostra aviso humano e o estudo continua normal).
    """
    version_row = db.execute(text("""
        SELECT code, name, license_name, can_display_full_text, source_provider, attribution
        FROM bible_versions WHERE code=:code AND is_active=TRUE
    """), {"code": version.upper()}).mappings().first()
    if not version_row or not version_row["can_display_full_text"]:
        raise HTTPException(status_code=400, detail="Tradução indisponível para exibição integral.")
    if version_row["source_provider"] == "api_bible":
        try:
            result = fetch_api_bible_chapter(db, version_row["code"], book["abbreviation"], chapter)
        except ApiBibleError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
        verses = [v for v in result["verses"]
                  if (verse_start is None or v["number"] >= verse_start)
                  and (verse_end is None or v["number"] <= verse_end)]
        if not verses:
            raise HTTPException(status_code=404, detail="Não há versículos nesse intervalo.")
        return {
            "book": book["name"], "abbreviation": book["abbreviation"], "chapter": chapter,
            "version": version_row["code"], "version_name": version_row["name"],
            "verses": verses,
            "copyright": result.get("copyright") or version_row["attribution"] or version_row["license_name"],
            "source": "API.Bible",
        }
    version_slug = VERSION_SLUGS.get(version.upper())
    book_slug = BOOK_SLUGS.get(book["abbreviation"])
    if not version_slug or not book_slug:
        raise HTTPException(status_code=400, detail="Livro ou tradução ainda não integrado à fonte textual.")

    url = f"https://api.midvash.com/v1/{version_slug}/{book_slug}/{chapter}"
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "BibliaEmProfundidade/0.4"})
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (400, 404):
            raise HTTPException(status_code=404, detail="O capítulo não foi encontrado nesta tradução.")
        raise HTTPException(status_code=502, detail="A fonte bíblica está temporariamente indisponível.")
    except (URLError, TimeoutError, json.JSONDecodeError):
        raise HTTPException(status_code=502, detail="Não foi possível conectar à fonte do texto bíblico.")

    data = payload.get("data") or {}
    raw_verses = data.get("verses") or []
    verses = []
    for index, item in enumerate(raw_verses, start=1):
        if isinstance(item, dict):
            number = int(item.get("verse") or item.get("number") or index)
            verse_text = str(item.get("text") or "")
        else:
            number = index
            verse_text = str(item)
        if verse_start is not None and number < verse_start:
            continue
        if verse_end is not None and number > verse_end:
            continue
        verses.append({"number": number, "text": verse_text})
    if not verses:
        raise HTTPException(status_code=404, detail="Não há versículos nesse intervalo.")
    meta = payload.get("meta") or {}
    return {
        "book": book["name"], "abbreviation": book["abbreviation"], "chapter": chapter,
        "version": version_row["code"], "version_name": version_row["name"],
        "verses": verses, "copyright": meta.get("copyright") or version_row["license_name"],
        "source": "Midvash Bible API",
    }
