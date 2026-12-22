"""Imagem de compartilhamento do infográfico (sem IA, sem token).

Monta um pôster PNG a partir dos campos já verificados do estudo e da
imagem aprovada da cena central, no tamanho certo para WhatsApp/redes
(1080x1350) e para o cartão Open Graph do Facebook (1200x630). É a
mesma ideia do infográfico da tela — a IA ilustra sem texto, o sistema
escreve por cima —, mas desenhada para o arquivo compartilhado, não um
recorte da tela. O rodapé leva o crédito e o endereço do estudo.

Só estudo publicado compartilha: quem chama (endpoint) garante isso e
passa somente imagens aprovadas.
"""

from __future__ import annotations

import io
import re
import unicodedata
from pathlib import Path

# Paleta do Bereia (globals.css): papel, tinta e dourado.
PAPER = (245, 241, 232)
INK = (41, 37, 31)
GOLD = (183, 121, 31)
GOLD_SOFT = (247, 239, 220)
MUTED = (95, 89, 79)
HEADER_BG = (29, 43, 35)
HEADER_TEXT = (250, 247, 240)
HEADER_GOLD = (226, 183, 102)

_FONT_CANDIDATES = {
    "serif_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ],
}


def _font(kind: str, size: int):
    from PIL import ImageFont

    for candidate in _FONT_CANDIDATES[kind]:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    # Sem fonte do sistema, a embutida do Pillow com tamanho pedido
    # ainda sai legível (Pillow >= 10).
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _text(value) -> str:
    if isinstance(value, str):
        return re.sub(r"\s+", " ", value).strip()
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, dict):
        for key in ("title", "topic", "explanation", "description",
                    "content", "text", "summary", "reference"):
            found = _text(value.get(key))
            if found:
                return found
    return ""


def _first(*values) -> str:
    for value in values:
        found = _text(value)
        if found and not re.match(
                r"^(não informado|nao informado|não incluído|sem informação|"
                r"não identificado|desconhecido)", found, re.IGNORECASE):
            return found
    return ""


# Legenda do leitor diz o sentido da etapa; descrição de composição é
# briefing de imagem (bastidor) e nunca vira legenda no pôster.
_BRIEFING_LANGUAGE = re.compile(
    r"(ao fundo|em primeiro plano|lado a lado|sem mostrar|sem violência|"
    r"sem texto|sem letras|composição|enquadramento|ilustraç|aquarela|"
    r"anime|estilo de arte|no rosto|expressão de)", re.IGNORECASE)


def _reader_caption(value) -> str:
    text = _text(value)
    return text if text and not _BRIEFING_LANGUAGE.search(text) else ""


def _verse_set(reference) -> set:
    verses = set()
    for chapter, start, end in re.findall(
            r"(\d+)\s*[:,.]\s*(\d+)(?:\s*[-–]\s*(\d+))?", _text(reference)):
        start_i = int(start)
        for verse in range(start_i, min(int(end or start), start_i + 80) + 1):
            verses.add((int(chapter), verse))
    return verses


def _structure_meaning(scene: dict, structure: list) -> str:
    scene_verses = _verse_set(scene.get("reference"))
    best, best_score = "", 0
    for item in structure:
        if not isinstance(item, dict):
            continue
        score = len(scene_verses & _verse_set(item.get("reference")))
        if score > best_score and _text(item.get("explanation")):
            best, best_score = _text(item.get("explanation")), score
    return best


def _arr(value) -> list:
    return value if isinstance(value, list) else []


def share_image_filename(title: str, passage_label: str) -> str:
    base = unicodedata.normalize("NFD", f"{passage_label} {title}".lower())
    base = "".join(ch for ch in base if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", base).strip("-")[:70].strip("-")
    return f"bereia-{slug or 'estudo'}.png"


def plan_share_image(content: dict, passage_label: str) -> dict:
    """Os textos do pôster, derivados dos mesmos campos do infográfico."""
    content = content or {}
    infographic = (content.get("editorial_infographics") or {}).get("illustrated") or {}
    steps_source = (_arr(infographic.get("steps")) or _arr(content.get("visual_scenes"))
                    or _arr(content.get("structure")))
    steps = []
    for item in steps_source[:6]:
        if not isinstance(item, dict):
            continue
        title = _first(item.get("title"), item.get("topic"))
        if not title:
            continue
        steps.append({
            "title": title,
            "reference": _first(item.get("reference"),
                                 (_arr(item.get("references")) or [None])[0]),
            "body": _first(_reader_caption(item.get("caption")),
                           _structure_meaning(item, _arr(content.get("structure"))),
                           _reader_caption(item.get("explanation")),
                           _reader_caption(item.get("content")),
                           _reader_caption(item.get("description"))),
        })
    key_verse = content.get("key_verse") or (_arr(content.get("key_verses")) or [None])[0]
    return {
        "title": _first(content.get("title")) or "Estudo bíblico",
        "subtitle": _first(content.get("subtitle")),
        "passage_label": (passage_label or _text(content.get("passage_label"))).strip(),
        "summary": _first(infographic.get("summary"), content.get("summary")),
        "steps": steps,
        "key_verse_text": _first(infographic.get("key_verse_text"),
                                 key_verse.get("text") if isinstance(key_verse, dict) else None,
                                 content.get("key_verse_text")),
        "key_verse_reference": _first(
            infographic.get("key_verse_reference"),
            key_verse.get("reference") if isinstance(key_verse, dict) else None,
            content.get("key_verse_reference")),
    }


def _wrap(draw, text: str, font, width: int, max_lines: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    else:
        if current and len(lines) < max_lines:
            lines.append(current)
        return lines
    # Sobrou texto além do limite: reticências na última linha.
    if lines:
        last = lines[-1]
        while last and draw.textlength(last + "…", font=font) > width:
            last = last.rsplit(" ", 1)[0] if " " in last else ""
        lines[-1] = (last + "…") if last else "…"
    return lines


def _draw_lines(draw, lines, x, y, font, fill, line_height):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return y


def _hero_image(approved_images: dict):
    """Cena central (-1) primeiro; depois a primeira cena aprovada."""
    from PIL import Image, ImageOps

    order = [-1] + sorted(index for index in approved_images if index >= 0)
    for index in order:
        source = approved_images.get(index)
        if source is None:
            continue
        try:
            raw = Path(source).read_bytes() if isinstance(source, (str, Path)) else bytes(source)
            with Image.open(io.BytesIO(raw)) as image:
                return ImageOps.exif_transpose(image).convert("RGB")
        except Exception:
            continue
    return None


def _paste_cover(canvas, image, box, radius=18):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    scale = max(width / image.width, height / image.height)
    resized = image.resize((max(width, round(image.width * scale)),
                            max(height, round(image.height * scale))))
    left = (resized.width - width) // 2
    # Recorte favorecendo o topo: rosto/personagem costuma estar lá.
    top = (resized.height - height) // 4
    cropped = resized.crop((left, top, left + width, top + height))
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, width, height], radius=radius, fill=255)
    canvas.paste(cropped, (x0, y0), mask)


def _footer(draw, width, height, site_label, font_bold, font):
    band = 92
    draw.rectangle([0, height - band, width, height], fill=HEADER_BG)
    draw.text((48, height - band + 18), "✦ Bereia · Bíblia em Profundidade",
              font=font_bold, fill=HEADER_TEXT)
    if site_label:
        draw.text((48, height - band + 52), site_label, font=font, fill=HEADER_GOLD)


def build_share_image(content: dict, passage_label: str, approved_images: dict,
                      site_label: str = "", og: bool = False) -> bytes:
    """PNG do pôster. `og=True` gera o cartão 1200x630 do Open Graph."""
    from PIL import Image, ImageDraw

    plan = plan_share_image(content, passage_label)
    hero = _hero_image(approved_images or {})
    if og:
        return _build_og(plan, hero, site_label)

    width, height = 1080, 1350
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)
    margin = 48
    content_width = width - 2 * margin

    # Cabeçalho: passagem, título e subtítulo sobre verde escuro.
    title_font = _font("serif_bold", 54)
    subtitle_font = _font("sans", 30)
    passage_font = _font("sans_bold", 30)
    title_lines = _wrap(draw, plan["title"], title_font, content_width, 2)
    subtitle_lines = _wrap(draw, plan["subtitle"], subtitle_font, content_width, 1) \
        if plan["subtitle"] else []
    header_height = 44 + 40 + len(title_lines) * 64 + len(subtitle_lines) * 42 + 34
    draw.rectangle([0, 0, width, header_height], fill=HEADER_BG)
    y = 40
    if plan["passage_label"]:
        draw.text((margin, y), plan["passage_label"].upper(), font=passage_font,
                  fill=HEADER_GOLD)
    y += 46
    y = _draw_lines(draw, title_lines, margin, y, title_font, HEADER_TEXT, 64)
    y = _draw_lines(draw, subtitle_lines, margin, y + 2, subtitle_font,
                    (222, 216, 200), 42)

    y = header_height + 36
    footer_top = height - 92
    if hero is not None:
        hero_height = 420
        _paste_cover(canvas, hero, (margin, y, width - margin, y + hero_height))
        y += hero_height + 34

    if plan["summary"]:
        summary_font = _font("sans", 31)
        lines = _wrap(draw, plan["summary"], summary_font, content_width, 3)
        y = _draw_lines(draw, lines, margin, y, summary_font, INK, 42) + 18

    steps = plan["steps"]
    if steps:
        band_font = _font("sans_bold", 28)
        draw.rounded_rectangle([margin, y, width - margin, y + 54], radius=12, fill=GOLD_SOFT)
        label = f"✦ A jornada em {len(steps)} etapa{'s' if len(steps) != 1 else ''} ✦"
        label_width = draw.textlength(label, font=band_font)
        draw.text(((width - label_width) / 2, y + 11), label, font=band_font, fill=(110, 87, 51))
        y += 54 + 26

        step_title_font = _font("sans_bold", 31)
        step_ref_font = _font("sans_bold", 25)
        step_body_font = _font("sans", 27)
        available = footer_top - 24 - y
        # Quantas etapas cabem sem apertar: título (+ corpo de 1 linha).
        per_step = 88
        shown = max(1, min(len(steps), available // per_step))
        for index, step in enumerate(steps[:shown]):
            draw.ellipse([margin, y + 2, margin + 44, y + 46], fill=GOLD)
            number = str(index + 1)
            number_width = draw.textlength(number, font=step_ref_font)
            draw.text((margin + (44 - number_width) / 2, y + 9), number,
                      font=step_ref_font, fill=(255, 255, 255))
            text_x = margin + 64
            title = step["title"]
            if step["reference"]:
                title = f"{title}  ·  {step['reference']}"
            title_lines = _wrap(draw, title, step_title_font, width - margin - text_x, 1)
            _draw_lines(draw, title_lines, text_x, y, step_title_font, INK, 38)
            if step["body"]:
                body_lines = _wrap(draw, step["body"], step_body_font,
                                   width - margin - text_x, 1)
                _draw_lines(draw, body_lines, text_x, y + 40, step_body_font, MUTED, 34)
            y += per_step
        if shown < len(steps):
            draw.text((margin + 64, y - 8), f"… e mais {len(steps) - shown} etapa{'s' if len(steps) - shown != 1 else ''} no estudo completo",
                      font=step_body_font, fill=MUTED)

    _footer(draw, width, height, site_label, _font("sans_bold", 30), _font("sans", 26))
    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def _build_og(plan: dict, hero, site_label: str) -> bytes:
    """Cartão 1200x630: texto à esquerda, ilustração à direita."""
    from PIL import Image, ImageDraw

    width, height = 1200, 630
    canvas = Image.new("RGB", (width, height), HEADER_BG)
    draw = ImageDraw.Draw(canvas)
    margin = 56
    text_width = 640 if hero is not None else width - 2 * margin
    if hero is not None:
        _paste_cover(canvas, hero, (width - 440, 0, width, height), radius=0)
        # Véu para a imagem não brigar com o texto.
        veil = Image.new("RGB", (72, height), HEADER_BG)
        canvas.paste(veil, (width - 440, 0), Image.linear_gradient("L").resize((72, height))
                     .point(lambda value: (255 - value) // 2))

    y = 64
    if plan["passage_label"]:
        draw.text((margin, y), plan["passage_label"].upper(),
                  font=_font("sans_bold", 32), fill=HEADER_GOLD)
        y += 52
    title_font = _font("serif_bold", 58)
    y = _draw_lines(draw, _wrap(draw, plan["title"], title_font, text_width, 3),
                    margin, y, title_font, HEADER_TEXT, 68) + 14
    description = plan["subtitle"] or plan["summary"]
    if description:
        desc_font = _font("sans", 30)
        y = _draw_lines(draw, _wrap(draw, description, desc_font, text_width, 3),
                        margin, y, desc_font, (222, 216, 200), 40)
    draw.text((margin, height - 96), "✦ Bereia · Bíblia em Profundidade",
              font=_font("sans_bold", 30), fill=HEADER_TEXT)
    if site_label:
        draw.text((margin, height - 56), site_label, font=_font("sans", 26),
                  fill=HEADER_GOLD)
    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
