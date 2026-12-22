"""Exportação da história Kids em PDF, sem IA.

O estudo infantil já vem estruturado; este módulo só monta um livro
ilustrado curto a partir dos campos existentes, no formato que o
Ecclesia Kids importa bem: capa com ilustração, páginas com imagem
grande e texto simples EXTRAÍVEL (não é imagem de texto), e a página
final "Para pensar" com as perguntas das reflexões pastorais.

Fora do PDF ficam as camadas de adulto (teologia, limitações, fontes,
contexto histórico). Imagem só entra se estiver aprovada — quem chama
passa o mapa scene_index -> arquivo já filtrado por status='approved',
com -1 para a cena central do infográfico.
"""

from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

# A4 em pontos.
PAGE_WIDTH, PAGE_HEIGHT = 595.28, 841.89
MARGIN = 48
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN

_AUDIENCE_ALIASES = {
    "child": "child", "crianca": "child", "infantil": "child",
    "youth": "youth", "jovem": "youth", "jovens": "youth",
    "adult": "adult", "adulto": "adult", "adultos": "adult",
}


def normalize_audience(content: dict | None) -> str:
    """Público do estudo; antigo sem o campo conta como adulto."""
    content = content or {}
    metadata = content.get("generation_metadata") or {}
    raw = content.get("audience_age_group") or metadata.get("audience_age_group") or "adult"
    key = unicodedata.normalize("NFD", str(raw).strip().lower())
    key = "".join(ch for ch in key if not unicodedata.combining(ch))
    return _AUDIENCE_ALIASES.get(key, "adult")


def _text(value) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, dict):
        for key in ("title", "titulo", "explanation", "explicacao", "description",
                    "descricao", "reflection", "text", "texto", "content"):
            if isinstance(value.get(key), str) and value[key].strip():
                return value[key].strip()
    return ""


def _field(item: dict, *keys: str) -> str:
    for key in keys:
        value = _text(item.get(key))
        if value:
            return value
    return ""


@dataclass
class KidsStage:
    title: str
    reference: str
    body: str
    scene_index: int | None = None


@dataclass
class KidsStory:
    title: str
    subtitle: str
    passage_label: str
    summary: str
    stages: list[KidsStage]
    questions: list[str]
    scenes: list[dict]
    cover_missing: bool
    missing_scenes: list[dict]
    warnings: list[str] = field(default_factory=list)


def _stages(content: dict) -> list[KidsStage]:
    raw = content.get("structure")
    stages: list[KidsStage] = []
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            title = _field(item, "title", "titulo")
            body = _field(item, "explanation", "explicacao", "description", "descricao", "text", "texto")
            if title or body:
                stages.append(KidsStage(
                    title=title or "A história continua",
                    reference=_field(item, "reference", "referencia"),
                    body=body,
                ))
    if stages:
        return stages
    # Sem estrutura: as próprias cenas viram as páginas da história.
    for scene in content.get("visual_scenes") or []:
        if isinstance(scene, dict):
            stages.append(KidsStage(
                title=_field(scene, "title", "titulo") or "A história continua",
                reference=_field(scene, "reference", "referencia"),
                body=_field(scene, "caption", "legenda", "explanation", "explicacao"),
            ))
    if stages:
        return stages
    summary = _text(content.get("summary"))
    return [KidsStage(title="A história", reference="", body=summary)] if summary else []


def _questions(content: dict) -> list[str]:
    questions = []
    for item in content.get("pastoral_reflections") or []:
        text = _text(item)
        if text:
            questions.append(text)
    return questions


def _normalize_words(text: str) -> set[str]:
    plain = unicodedata.normalize("NFD", text.lower())
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    stop = {"a", "o", "e", "de", "da", "do", "das", "dos", "em", "no", "na",
            "nos", "nas", "um", "uma", "que", "com", "para", "seu", "sua"}
    return {w for w in re.findall(r"[a-z0-9]+", plain) if len(w) > 2 and w not in stop}


def _reference_verses(reference: str) -> set[tuple[int, int]]:
    """(capítulo, versículo) citados; intervalos expandidos com teto."""
    verses: set[tuple[int, int]] = set()
    for chapter, start, end in re.findall(r"(\d+)\s*[:,.]\s*(\d+)(?:\s*[-–]\s*(\d+))?", reference or ""):
        chapter_i, start_i = int(chapter), int(start)
        end_i = int(end) if end else start_i
        if end_i < start_i:
            end_i = start_i
        for verse in range(start_i, min(end_i, start_i + 60) + 1):
            verses.add((chapter_i, verse))
    return verses


def match_stages_to_scenes(stages: list[KidsStage], scenes: list[dict]) -> None:
    """Casa cada etapa com a cena correspondente, sem repetir cena.

    Estrutura e cenas nem sempre têm a mesma quantidade (Apocalipse 12:
    5 etapas, 4 cenas). O casamento é pela referência bíblica em comum,
    com o título como desempate — nunca por posição cega, que poria a
    batalha no céu na página errada.
    """
    candidates = []
    for stage_index, stage in enumerate(stages):
        stage_verses = _reference_verses(stage.reference)
        stage_words = _normalize_words(stage.title)
        for scene_index, scene in enumerate(scenes):
            if not isinstance(scene, dict):
                continue
            scene_verses = _reference_verses(_field(scene, "reference", "referencia"))
            overlap = len(stage_verses & scene_verses)
            same_chapter = bool(stage_verses and scene_verses
                                and {c for c, _ in stage_verses} & {c for c, _ in scene_verses})
            title_overlap = len(stage_words & _normalize_words(_field(scene, "title", "titulo")))
            # Mesmo capítulo sozinho não casa nada (Apocalipse 12 inteiro é
            # um capítulo só): é preciso versículo ou palavra do título em
            # comum; o capítulo só desempata.
            if overlap == 0 and title_overlap == 0:
                continue
            score = overlap * 100 + (20 if same_chapter else 0) + title_overlap * 5
            if stage_index == scene_index:
                score += 2
            if score >= 5:
                candidates.append((score, stage_index, scene_index))
    used_stages: set[int] = set()
    used_scenes: set[int] = set()
    for _score, stage_index, scene_index in sorted(candidates, reverse=True):
        if stage_index in used_stages or scene_index in used_scenes:
            continue
        stages[stage_index].scene_index = scene_index
        used_stages.add(stage_index)
        used_scenes.add(scene_index)


def plan_kids_story(content: dict, passage_label: str,
                    approved_scene_indexes: set[int]) -> KidsStory:
    """Plano da história + avisos do que está sem imagem aprovada."""
    content = content or {}
    if normalize_audience(content) != "child":
        raise ValueError(
            "A história Kids só é exportada de estudo para crianças. "
            "Este estudo é de outro público; gere ou importe a versão infantil dele.")
    scenes = [s for s in (content.get("visual_scenes") or []) if isinstance(s, dict)]
    stages = _stages(content)
    if not stages:
        raise ValueError(
            "Este estudo infantil ainda não tem estrutura nem resumo para montar a história. "
            "Complete o estudo antes de exportar.")
    match_stages_to_scenes(stages, scenes)
    missing = [
        {"scene_index": index, "title": _field(scene, "title", "titulo") or f"Cena {index + 1}"}
        for index, scene in enumerate(scenes)
        if index not in approved_scene_indexes
    ]
    return KidsStory(
        title=_text(content.get("title")) or "História bíblica",
        subtitle=_text(content.get("subtitle")),
        passage_label=(passage_label or _text(content.get("passage_label"))).strip(),
        summary=_text(content.get("summary")),
        stages=stages,
        questions=_questions(content),
        scenes=scenes,
        cover_missing=-1 not in approved_scene_indexes,
        missing_scenes=missing,
    )


def kids_story_filename(title: str, passage_label: str) -> str:
    base = unicodedata.normalize("NFD", f"{title} {passage_label}".lower())
    base = "".join(ch for ch in base if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:70].strip("-")
    return f"{slug or 'historia'}-kids.pdf"


# ------------------------------------------------------------------ PDF

def _pdf_text(text: str) -> str:
    """Texto seguro para a fonte embutida (WinAnsi), acentos preservados."""
    replacements = {"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'",
                    "\u2026": "...", "\u00a0": " "}
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text.encode("cp1252", errors="ignore").decode("cp1252")


def _wrap(text: str, font: str, size: float, width: float) -> list[str]:
    from reportlab.pdfbase.pdfmetrics import stringWidth

    lines: list[str] = []
    for paragraph in _pdf_text(text).split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = f"{current} {word}"
            if stringWidth(trial, font, size) <= width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def _image_jpeg(source) -> tuple[bytes, int, int] | None:
    """Converte PNG/JPEG/WebP aprovado para JPEG embutível; None se ilegível."""
    try:
        from PIL import Image, ImageOps

        raw = Path(source).read_bytes() if isinstance(source, (str, Path)) else bytes(source)
        with Image.open(io.BytesIO(raw)) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((1600, 1600))
            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=86)
            return buffer.getvalue(), image.width, image.height
    except Exception:
        return None


def build_kids_story_pdf(content: dict, passage_label: str,
                         approved_images: dict[int, object]) -> tuple[bytes, KidsStory]:
    """Monta o PDF. `approved_images`: scene_index -> caminho ou bytes,
    já filtrado por imagem aprovada (-1 = cena central da capa)."""
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    story = plan_kids_story(content, passage_label, set(approved_images))
    images: dict[int, tuple[bytes, int, int]] = {}
    for index, source in approved_images.items():
        converted = _image_jpeg(source)
        if converted:
            images[index] = converted
        else:
            story.warnings.append(
                "capa" if index == -1 else f"cena {index + 1}")
    # Arquivo aprovado ilegível conta como sem imagem no aviso.
    story.cover_missing = -1 not in images
    story.missing_scenes = [
        {"scene_index": index, "title": _field(scene, "title", "titulo") or f"Cena {index + 1}"}
        for index, scene in enumerate(story.scenes) if index not in images
    ]

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=(PAGE_WIDTH, PAGE_HEIGHT))
    pdf.setTitle(_pdf_text(story.title))
    pdf.setAuthor("Bereia — Bíblia em Profundidade")
    pdf.setSubject(_pdf_text(f"História Kids — {story.passage_label}"))
    cream = HexColor("#FFF7E8")
    ink = HexColor("#3A2E22")
    accent = HexColor("#B7791F")
    soft = HexColor("#F3E3C2")
    page_number = 0

    def new_page() -> float:
        nonlocal page_number
        page_number += 1
        pdf.setFillColor(cream)
        pdf.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)
        pdf.setFillColor(accent)
        pdf.circle(36, PAGE_HEIGHT - 46, 5, stroke=0, fill=1)
        pdf.circle(PAGE_WIDTH - 36, PAGE_HEIGHT - 46, 5, stroke=0, fill=1)
        pdf.setFillColor(ink)
        pdf.setFont("Helvetica", 10)
        footer = _pdf_text(story.passage_label)
        if footer:
            pdf.drawString(MARGIN, 34, footer)
        pdf.drawRightString(PAGE_WIDTH - MARGIN, 34, str(page_number))
        return PAGE_HEIGHT - 78

    def draw_lines(lines: list[str], y: float, font: str, size: float,
                   leading: float, align: str = "left") -> float:
        pdf.setFont(font, size)
        pdf.setFillColor(ink)
        for line in lines:
            if align == "center":
                pdf.drawCentredString(PAGE_WIDTH / 2, y, line)
            else:
                pdf.drawString(MARGIN, y, line)
            y -= leading
        return y

    def draw_image(index: int | None, y_top: float, max_height: float) -> float:
        if index is None or index not in images:
            return y_top
        data, width, height = images[index]
        scale = min(CONTENT_WIDTH / width, max_height / height)
        draw_width, draw_height = width * scale, height * scale
        x = (PAGE_WIDTH - draw_width) / 2
        y = y_top - draw_height
        pdf.setFillColor(soft)
        pdf.roundRect(x - 6, y - 6, draw_width + 12, draw_height + 12, 14, stroke=0, fill=1)
        pdf.drawImage(ImageReader(io.BytesIO(data)), x, y,
                      width=draw_width, height=draw_height,
                      preserveAspectRatio=True, mask="auto")
        return y - 24

    # Capa: título, passagem, ilustração central (ou a primeira cena
    # aprovada como reserva, para o Ecclesia sugerir capa) e resumo.
    y = new_page()
    if story.passage_label:
        pdf.setFillColor(accent)
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawCentredString(PAGE_WIDTH / 2, y, _pdf_text(story.passage_label.upper()))
        y -= 42
    y = draw_lines(_wrap(story.title, "Helvetica-Bold", 34, CONTENT_WIDTH),
                   y, "Helvetica-Bold", 34, 40, align="center")
    subtitle = story.subtitle or (f"Uma história de {story.passage_label}" if story.passage_label else "")
    if subtitle:
        y -= 6
        y = draw_lines(_wrap(subtitle, "Helvetica", 17, CONTENT_WIDTH),
                       y, "Helvetica", 17, 23, align="center")
    cover_index = -1 if -1 in images else next(
        (i for i in range(len(story.scenes)) if i in images), None)
    y = draw_image(cover_index, y - 18, 400)
    if story.summary:
        draw_lines(_wrap(story.summary, "Helvetica", 15, CONTENT_WIDTH - 30),
                   y - 4, "Helvetica", 15, 22, align="center")
    pdf.showPage()

    # Uma página por etapa da estrutura.
    for stage in story.stages:
        y = new_page()
        if stage.reference:
            pdf.setFillColor(accent)
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(MARGIN, y, _pdf_text(stage.reference.upper()))
            y -= 36
        y = draw_lines(_wrap(stage.title, "Helvetica-Bold", 27, CONTENT_WIDTH),
                       y, "Helvetica-Bold", 27, 33)
        y = draw_image(stage.scene_index, y - 14, 390)
        body_lines = _wrap(stage.body, "Helvetica", 18, CONTENT_WIDTH) if stage.body else []
        # Texto longo continua na página seguinte da mesma etapa, sem cortar.
        while body_lines:
            room = max(1, int((y - 64) // 27))
            chunk, body_lines = body_lines[:room], body_lines[room:]
            y = draw_lines(chunk, y - 6, "Helvetica", 18, 27)
            if body_lines:
                pdf.showPage()
                y = new_page()
        pdf.showPage()

    # Página final: perguntas para pensar.
    if story.questions:
        y = new_page()
        y = draw_lines(["Para pensar"], y, "Helvetica-Bold", 28, 34)
        y -= 14
        for question in story.questions:
            lines = _wrap(question, "Helvetica", 17, CONTENT_WIDTH - 26)
            needed = len(lines) * 25 + 18
            if y - needed < 64:
                pdf.showPage()
                y = new_page()
                y = draw_lines(["Para pensar"], y, "Helvetica-Bold", 28, 34)
                y -= 14
            pdf.setFillColor(accent)
            pdf.circle(MARGIN + 6, y + 5, 5, stroke=0, fill=1)
            pdf.setFillColor(ink)
            pdf.setFont("Helvetica", 17)
            for line in lines:
                pdf.drawString(MARGIN + 26, y, line)
                y -= 25
            y -= 18
        pdf.showPage()

    pdf.save()
    return buffer.getvalue(), story
