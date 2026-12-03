from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from itertools import combinations
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from PIL import ImageOps
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Image,
    KeepTogether,
    PageBreak,
    PageBreakIfNotEmpty,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from .config import user_data_dir
from .models import ImportResult, Issue, Product

# Se mantiene la paleta original de las portadas de categoría.
CATEGORY_PALETTE: tuple[str, ...] = (
    "#2d6a4f",  # Verde hoja
    "#d97706",  # Naranja
    "#65a30d",  # Lima
    "#78350f",  # Chocolate
    "#a16207",  # Mostaza
    "#14532d",  # Yerba
    "#7c3aed",  # Té
    "#b91c1c",  # Rojo frutal
    "#9b2226",  # Burdeos
    "#1e3a8a",  # Azul profundo
    "#0e7490",  # Turquesa
    "#be185d",  # Rosa
    "#475569",  # Gris pizarra
    "#b45309",  # Ámbar
)

CORPORATE_GREEN = "#1e4a2e"
CORPORATE_GOLD = "#d4a373"
CARD_BACKGROUND = "#fafbf9"
IMAGE_RENDER_DPI = 300
SUPPORTED_ASSET_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp", ".gif", ".avif")


class CatalogDocTemplate(SimpleDocTemplate):
    """Documento PDF con índice paginado, marcadores y enlaces por categoría."""

    category_anchors: dict[str, str]

    def afterFlowable(self, flowable: Any) -> None:
        category = getattr(flowable, "_catalog_category", None)
        if not category:
            return
        anchor = self.category_anchors[category]
        label = getattr(flowable, "_catalog_toc_label", category)
        self.canv.bookmarkPage(anchor)
        self.canv.addOutlineEntry(_title_case(category), anchor, level=0, closed=False)
        self.notify("TOCEntry", (0, escape(label), self.page, anchor))


class CategoryCover(Flowable):
    """Portada de categoría: fotografía propia o banda con el color original."""

    def __init__(self, width: float, title: str, color: colors.HexColor, image_path: Path | None, font_size: int = 28):
        super().__init__()
        self.width = width
        self.title = title
        self.color = color
        self.image_path = image_path
        self.font_size = font_size
        self.height = 3.9 * cm
        self._catalog_category: str | None = None
        self._catalog_toc_label: str | None = None

    def wrap(self, available_width: float, available_height: float) -> tuple[float, float]:
        return self.width, self.height

    def draw(self) -> None:
        canvas = self.canv
        title_lines, title_size, title_height = _fit_category_title(
            self.title, self.width, self.height, self.font_size, _FONT_BOLD
        )
        if self.image_path and self.image_path.is_file():
            try:
                with PILImage.open(self.image_path) as source:
                    background = ImageOps.fit(
                        ImageOps.exif_transpose(source).convert("RGB"),
                        (1800, 1050),
                        method=PILImage.Resampling.LANCZOS,
                    )
                    canvas.drawImage(ImageReader(background), 0, 0, self.width, self.height)
                panel_height = min(
                    self.height - 0.4 * cm, max(2.1 * cm, title_height + 0.6 * cm)
                )
                canvas.saveState()
                canvas.setFillColor(colors.black)
                canvas.setFillAlpha(0.44)
                canvas.roundRect(
                    0.55 * cm,
                    (self.height - panel_height) / 2,
                    self.width - 1.1 * cm,
                    panel_height,
                    8,
                    fill=1,
                    stroke=0,
                )
                canvas.restoreState()
                self._draw_centered_title(canvas, title_lines, title_size)
            except Exception:
                self._draw_color_banner(canvas)
        else:
            self._draw_color_banner(canvas, title_lines, title_size)

    def _draw_centered_title(
        self, canvas: Any, lines: list[str], font_size: int
    ) -> None:
        canvas.setFillColor(colors.white)
        canvas.setFont(_FONT_BOLD, font_size)
        leading = font_size * 1.18
        first_baseline = (
            self.height / 2
            + (len(lines) - 1) * leading / 2
            - font_size * 0.25
        )
        for line_index, line in enumerate(lines):
            baseline = first_baseline - line_index * leading
            canvas.drawCentredString(self.width / 2, baseline, line)

    def _draw_color_banner(
        self,
        canvas: Any,
        title_lines: list[str] | None = None,
        title_size: int | None = None,
    ) -> None:
        canvas.setFillColor(self.color)
        canvas.roundRect(0, 0, self.width, self.height, 4, fill=1, stroke=0)
        if title_lines is None or title_size is None:
            title_lines, title_size, _ = _fit_category_title(
                self.title, self.width, self.height, self.font_size, _FONT_BOLD
            )
        self._draw_centered_title(canvas, title_lines, title_size)


_FONT_REGULAR = "Helvetica"
_FONT_BOLD = "Helvetica-Bold"
_FONT_ITALIC = "Helvetica-Oblique"
_FONT_BOLD_ITALIC = "Helvetica-BoldOblique"


def _split_category_word(
    word: str, max_width: float, font_name: str, font_size: int
) -> list[str]:
    """Divide sólo palabras excepcionalmente largas que no entran ni solas."""
    chunks: list[str] = []
    current = ""
    for character in word:
        candidate = current + character
        if current and pdfmetrics.stringWidth(candidate, font_name, font_size) > max_width:
            chunks.append(current)
            current = character
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def _balanced_category_lines(
    title: str, max_width: float, font_name: str, font_size: int, max_lines: int
) -> list[str] | None:
    """Busca saltos por palabras y equilibra el ancho de las líneas centradas."""
    words: list[str] = []
    for word in title.split():
        if pdfmetrics.stringWidth(word, font_name, font_size) <= max_width:
            words.append(word)
        else:
            words.extend(_split_category_word(word, max_width, font_name, font_size))
    if not words:
        return [""]

    for line_count in range(1, min(max_lines, len(words)) + 1):
        best_lines: list[str] | None = None
        best_score: float | None = None
        for break_points in combinations(range(1, len(words)), line_count - 1):
            boundaries = (0, *break_points, len(words))
            lines = [
                " ".join(words[boundaries[i]:boundaries[i + 1]])
                for i in range(line_count)
            ]
            widths = [
                pdfmetrics.stringWidth(line, font_name, font_size) for line in lines
            ]
            if any(width > max_width for width in widths):
                continue
            average_width = sum(widths) / len(widths)
            width_variance = sum((width - average_width) ** 2 for width in widths)
            word_counts = [
                boundaries[i + 1] - boundaries[i] for i in range(line_count)
            ]
            average_words = sum(word_counts) / len(word_counts)
            count_variance = sum(
                (count - average_words) ** 2 for count in word_counts
            )
            score = width_variance + count_variance * (font_size ** 2) * 0.15
            if best_score is None or score < best_score:
                best_score = score
                best_lines = lines
        if best_lines is not None:
            return best_lines
    return None


def _fit_category_title(
    title: str,
    cover_width: float,
    cover_height: float,
    preferred_font_size: int,
    font_name: str,
) -> tuple[list[str], int, float]:
    """Ajusta el título al ancho y alto de la banda sin recortarlo."""
    horizontal_inset = 0.8 * cm
    vertical_inset = 0.45 * cm
    max_width = max(1.0, cover_width - 2 * horizontal_inset)
    max_height = max(12.0, cover_height - 2 * vertical_inset)

    for font_size in range(preferred_font_size, 7, -1):
        leading = font_size * 1.18
        max_lines_by_height = max(
            1, int((max_height - font_size) // leading) + 1
        )
        # Conserva una o dos líneas grandes; usa más líneas sólo cuando haga falta.
        lines = _balanced_category_lines(
            title, max_width, font_name, font_size, min(2, max_lines_by_height)
        )
        if lines is None:
            lines = _balanced_category_lines(
                title, max_width, font_name, font_size, max_lines_by_height
            )
        if lines is None:
            continue
        text_height = font_size + (len(lines) - 1) * leading
        if text_height <= max_height:
            return lines, font_size, text_height

    # Respaldo excepcional: un tamaño pequeño evita recortar un nombre extremo.
    font_size = 7
    lines = _balanced_category_lines(title, max_width, font_name, font_size, 99) or [title]
    leading = font_size * 1.12
    text_height = font_size + (len(lines) - 1) * leading
    return lines, font_size, min(text_height, max_height)


def _register_fonts() -> None:
    """Carga Montserrat opcional sin exigir variantes que no estén instaladas."""
    global _FONT_REGULAR, _FONT_BOLD, _FONT_ITALIC, _FONT_BOLD_ITALIC
    font_dir = Path(__file__).resolve().parent.parent / "fonts"
    regular = font_dir / "Montserrat-Regular.ttf"
    bold = font_dir / "Montserrat-Bold.ttf"
    italic = font_dir / "Montserrat-Italic.ttf"
    bold_italic = font_dir / "Montserrat-BoldItalic.ttf"
    if not regular.is_file():
        return
    try:
        pdfmetrics.registerFont(TTFont("DeLaBuena-Regular", str(regular)))
        _FONT_REGULAR = "DeLaBuena-Regular"
        if bold.is_file():
            pdfmetrics.registerFont(TTFont("DeLaBuena-Bold", str(bold)))
            _FONT_BOLD = "DeLaBuena-Bold"
        else:
            _FONT_BOLD = _FONT_REGULAR
        if italic.is_file():
            pdfmetrics.registerFont(TTFont("DeLaBuena-Italic", str(italic)))
            _FONT_ITALIC = "DeLaBuena-Italic"
        else:
            _FONT_ITALIC = _FONT_REGULAR
        if bold_italic.is_file():
            pdfmetrics.registerFont(TTFont("DeLaBuena-BoldItalic", str(bold_italic)))
            _FONT_BOLD_ITALIC = "DeLaBuena-BoldItalic"
        else:
            _FONT_BOLD_ITALIC = _FONT_BOLD
        pdfmetrics.registerFontFamily(
            "DeLaBuena-Regular",
            normal=_FONT_REGULAR,
            bold=_FONT_BOLD,
            italic=_FONT_ITALIC,
            boldItalic=_FONT_BOLD_ITALIC,
        )
    except Exception:
        # Un archivo de fuente opcional defectuoso no debe impedir generar PDF.
        _FONT_REGULAR, _FONT_BOLD = "Helvetica", "Helvetica-Bold"
        _FONT_ITALIC, _FONT_BOLD_ITALIC = "Helvetica-Oblique", "Helvetica-BoldOblique"


_register_fonts()


def _money(value: Decimal | None, symbol: str) -> str:
    if value is None:
        return ""
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    text = f"{rounded:,.2f}"
    # Convención monetaria local: separador de miles punto y decimal coma.
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    if text.endswith(",00"):
        text = text[:-3]
    return f"{symbol}{text}"


def _title_case(value: str) -> str:
    """Conserva la presentación Title Case que usaba el generador original."""
    if not value:
        return value
    return " ".join(part[:1].upper() + part[1:].lower() for part in str(value).strip().split())


def _category_file_stem(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    ascii_value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^A-Za-z0-9]+", "_", ascii_value).strip("_").upper()


def _find_asset(folder: Path | None, stem: str) -> Path | None:
    """Busca recursos por nombre base, sin depender de mayúsculas o extensión."""
    if folder is None or not folder.is_dir():
        return None
    wanted = re.sub(r"[^a-zA-Z0-9]+", "", stem).casefold()
    candidates = [
        path for path in folder.iterdir()
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_ASSET_EXTENSIONS
        and re.sub(r"[^a-zA-Z0-9]+", "", path.stem).casefold() == wanted
    ]
    if not candidates:
        return None
    priority = {ext: index for index, ext in enumerate(SUPPORTED_ASSET_EXTENSIONS)}
    return sorted(candidates, key=lambda path: (priority.get(path.suffix.lower(), 99), path.name.casefold()))[0]


def _paragraph(text: str, style: ParagraphStyle) -> Paragraph:
    """Escapa contenido de planillas para evitar que & y < se interpreten como XML."""
    safe = escape(text or "").replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br/>")
    return Paragraph(safe, style)


def _resize_image(path: Path, max_w: float, max_h: float) -> Image:
    with PILImage.open(path) as source:
        source = ImageOps.exif_transpose(source)
        width, height = source.size
        if width <= 0 or height <= 0:
            raise ValueError(f"Imagen inválida: {path}")
        factor = min(max_w / width, max_h / height, 1)
        # Las fotos suelen venir de teléfonos en resoluciones de varios megapíxeles.
        # Se conservan a 300 DPI respecto de su tamaño impreso en el catálogo:
        # suficiente para impresión, con mucho menos memoria y peso de PDF.
        max_pixels = (
            max(1, round(max_w / 72 * IMAGE_RENDER_DPI)),
            max(1, round(max_h / 72 * IMAGE_RENDER_DPI)),
        )
        resized = source.copy()
        # thumbnail reduce sólo si hace falta; ImageOps.contain podía ampliar fotos pequeñas.
        resized.thumbnail(max_pixels, PILImage.Resampling.LANCZOS)
        buffer = io.BytesIO()
        has_transparency = (
            ("A" in resized.getbands() and resized.getchannel("A").getextrema()[0] < 255)
            or (resized.mode == "P" and "transparency" in resized.info)
        )
        if has_transparency:
            resized.convert("RGBA").save(buffer, format="PNG", optimize=True)
        else:
            resized.convert("RGB").save(
                buffer, format="JPEG", quality=90, optimize=True, progressive=True, subsampling=0
            )
        buffer.seek(0)
    flowable = Image(buffer, width=width * factor, height=height * factor)
    flowable._catalog_image_buffer = buffer  # mantener el buffer vivo hasta construir el PDF
    return flowable


def _safe_color(value: str, fallback: str) -> colors.HexColor:
    if re.fullmatch(r"#[0-9a-fA-F]{6}", value or ""):
        return colors.HexColor(value)
    return colors.HexColor(fallback)


def _draw_asset(canvas: Any, path: Path | None, x: float, y: float, width: float, height: float) -> None:
    if path is None or not path.is_file():
        return
    try:
        with PILImage.open(path) as source:
            image = ImageOps.contain(ImageOps.exif_transpose(source).convert("RGBA"), (700, 700))
            canvas.drawImage(ImageReader(image), x, y, width=width, height=height, mask="auto", preserveAspectRatio=True, anchor="c")
    except Exception:
        return


def _draw_cover(settings: dict[str, Any], image_dir: Path | None,
                primary: colors.HexColor, secondary: colors.HexColor):
    business = settings["business"]
    logo = _find_asset(image_dir, "logo")
    cover = _find_asset(image_dir, "portada")
    whatsapp = _find_asset(image_dir, "whatsapp")
    instagram = _find_asset(image_dir, "instagram")

    def callback(canvas, doc):
        canvas.saveState()
        page_w, page_h = doc.pagesize
        background_drawn = False
        if cover:
            try:
                with PILImage.open(cover) as source:
                    background = ImageOps.fit(
                        ImageOps.exif_transpose(source).convert("RGB"),
                        (max(1, int(page_w * 2)), max(1, int(page_h * 2))),
                        method=PILImage.Resampling.LANCZOS,
                    )
                canvas.drawImage(ImageReader(background), 0, 0, width=page_w, height=page_h)
                canvas.saveState()
                canvas.setFillColor(colors.black)
                canvas.setFillAlpha(0.42)
                canvas.rect(0, 0, page_w, page_h, fill=1, stroke=0)
                canvas.restoreState()
                background_drawn = True
            except Exception:
                background_drawn = False
        if not background_drawn:
            canvas.setFillColor(primary)
            canvas.rect(0, 0, page_w, page_h, fill=1, stroke=0)

        canvas.setFillColor(secondary)
        canvas.rect(0, 0, page_w, 0.28 * cm, fill=1, stroke=0)
        if logo:
            try:
                with PILImage.open(logo) as source:
                    image = ImageOps.contain(ImageOps.exif_transpose(source).convert("RGBA"), (850, 850))
                w, h = image.size
                factor = min(5.2 * cm / w, 4.7 * cm / h, 1)
                canvas.drawImage(ImageReader(image), (page_w - w * factor) / 2,
                                 page_h * .65, width=w * factor, height=h * factor, mask="auto")
            except Exception:
                pass

        canvas.setFillColor(colors.white)
        canvas.setFont(_FONT_BOLD, 29 if len(business.get("name", "")) < 22 else 23)
        canvas.drawCentredString(page_w / 2, page_h * .55, business.get("name", "De La Buena").upper())
        canvas.setFillColor(secondary)
        canvas.setFont(_FONT_ITALIC, 14)
        canvas.drawCentredString(page_w / 2, page_h * .505, business.get("tagline", ""))
        canvas.setStrokeColor(secondary)
        canvas.setLineWidth(2)
        canvas.line(page_w * .3, page_h * .475, page_w * .7, page_h * .475)
        canvas.setFillColor(colors.white)
        canvas.setFont(_FONT_REGULAR, 13)
        canvas.drawCentredString(page_w / 2, page_h * .435, "Catálogo de productos")

        # Barra inferior de contacto recuperada del diseño original.
        bar_height = 1.8 * cm
        canvas.setFillColor(colors.black)
        canvas.setFillAlpha(0.35)
        canvas.rect(0, 0, page_w, bar_height, fill=1, stroke=0)
        canvas.setFillAlpha(1.0)
        icon_size = 0.9 * cm
        y_text = 0.6 * cm
        canvas.setFillColor(colors.white)
        phone_text = " / ".join(business.get("whatsapp", []))
        instagram_text = business.get("instagram", "")
        if phone_text:
            x_icon = 2.5 * cm
            _draw_asset(canvas, whatsapp, x_icon, y_text - 0.2 * cm, icon_size, icon_size)
            canvas.setFont(_FONT_REGULAR, 10)
            canvas.drawString(x_icon + 1.2 * cm, y_text, phone_text)
        if instagram_text:
            x_icon = page_w - 9.0 * cm
            _draw_asset(canvas, instagram, x_icon, y_text - 0.2 * cm, icon_size, icon_size)
            canvas.setFont(_FONT_REGULAR, 10)
            canvas.drawString(x_icon + 1.2 * cm, y_text, instagram_text)
        canvas.restoreState()
    return callback


def _draw_header(settings: dict[str, Any], primary: colors.HexColor,
                 secondary: colors.HexColor, profile: str, image_dir: Path | None = None):
    """Membrete interior fiel al original: banda, logo, línea dorada y pie corporativo."""
    business = settings["business"]
    logo = _find_asset(image_dir, "logo")

    def callback(canvas, doc):
        canvas.saveState()
        width, height = doc.pagesize
        band_height = 1.5 * cm
        canvas.setFillColor(primary)
        canvas.rect(0, height - band_height, width, band_height, fill=1, stroke=0)

        if logo:
            _draw_asset(canvas, logo, 1.0 * cm, height - 1.3 * cm, 1.0 * cm, 1.0 * cm)

        canvas.setFillColor(colors.white)
        canvas.setFont(_FONT_BOLD, 12)
        canvas.drawString(2.3 * cm, height - 1.1 * cm, business.get("name", "De La Buena").upper())

        # El perfil interno se identifica por su contenido, no por una leyenda en el membrete.
        if profile == "comercios":
            canvas.setFillColor(colors.white)
            canvas.setFont(_FONT_REGULAR, 8)
            canvas.drawRightString(width - 1.25 * cm, height - 1.05 * cm, "CATÁLOGO PARA COMERCIOS")

        # Línea dorada y pie institucional del generador original.
        canvas.setStrokeColor(secondary)
        canvas.setLineWidth(1.5)
        canvas.line(1.5 * cm, 1.5 * cm, width - 1.5 * cm, 1.5 * cm)
        canvas.setFillColor(primary)
        canvas.setFont(_FONT_REGULAR, 7)
        canvas.drawCentredString(
            width / 2, 1.0 * cm, f"{business.get('name', 'De La Buena')} — Catálogo de productos"
        )
        canvas.setFont(_FONT_REGULAR, 7)
        canvas.drawRightString(width - 1.5 * cm, 1.0 * cm, f"{doc.page}")
        canvas.restoreState()
    return callback


def _category_intro_map(settings: dict[str, Any], result: ImportResult) -> dict[str, str]:
    configured = settings.get("paths", {}).get("category_descriptions") or "descripciones_categorias.txt"
    configured_path = Path(configured).expanduser()
    if configured_path.is_absolute():
        candidates = [configured_path]
    else:
        # Compatibilidad con el generador original (archivo junto al proyecto),
        # y también con el nuevo uso local (archivo junto al Excel o en datos de usuario).
        candidates = []
        if result.source_path:
            candidates.append(result.source_path.parent / configured_path)
        candidates.extend([
            user_data_dir() / configured_path,
            Path(__file__).resolve().parent.parent / configured_path,
            Path.cwd() / configured_path,
        ])
    seen: set[Path] = set()
    path: Path | None = None
    for candidate in candidates:
        normalized = candidate.expanduser()
        if normalized in seen:
            continue
        seen.add(normalized)
        if normalized.is_file():
            path = normalized
            break
    descriptions: dict[str, str] = {}
    if path is None:
        return descriptions
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        result.issues.append(Issue(0, "descripciones_categorias", f"No se pudo leer el archivo opcional: {exc}", "warning"))
        return descriptions
    for line in lines:
        if ":" not in line:
            continue
        category, description = line.split(":", 1)
        if category.strip() and description.strip():
            descriptions[category.strip().casefold()] = description.strip()
    return descriptions


LEGACY_VEGAN_CATEGORIES = {
    "JUGO CLASICOS",
    "JUGO BLEND",
    "JUGO KID",
    "JUGO ORGANICO",
    "YERBA MATE",
    "TE EN HEBRAS",
    "VINOS ORGANICOS",
}


def _has_non_negated_claim(text: str, phrase: str) -> bool:
    # Busca una mención completa y descarta negaciones directas como "no es orgánico".
    start = 0
    while True:
        index = text.find(phrase, start)
        if index < 0:
            return False
        end = index + len(phrase)
        left_ok = index == 0 or not (phrase[0].isalpha() and text[index - 1].isalpha())
        right_ok = end == len(text) or not (phrase[-1].isalpha() and text[end].isalpha())
        prefix = text[max(0, index - 48):index]
        negated = re.search(r"\bNO(?:\s+\w+){0,5}\s*$", prefix) is not None
        if left_ok and right_ok and not negated:
            return True
        start = index + 1


def _legacy_seal_flags(product: Product) -> dict[str, bool]:
    # Mantiene las reglas del generador original y respeta un valor explícito,
    # incluido False, cuando la planilla realmente informa esa columna.
    text = unicodedata.normalize(
        "NFKD", f"{product.name} {product.description}"
    )
    text = "".join(char for char in text if not unicodedata.combining(char)).upper()
    organic = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("ORGANICO", "ORGANICA", "ORGANICOS", "ORGANICAS", "ORG.")
    )
    vegan = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("VEGANO", "VEGANA", "VEGANOS", "VEGANAS")
    )
    gluten_free = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("SIN GLUTEN", "SIN TACC", "APTO CELIACOS")
    )
    # Compatibilidad histórica: estas categorías eran veganas por defecto.
    vegan = vegan or product.category.upper() in LEGACY_VEGAN_CATEGORIES
    flags = {
        "organic": organic,
        "vegan": vegan,
        "gluten_free": gluten_free,
    }
    for field_name in flags:
        explicit_value = getattr(product, field_name)
        if explicit_value is not None:
            flags[field_name] = explicit_value is True
    return flags

def _seal_flags(product: Product, detection: str = "legacy") -> dict[str, bool]:
    """Devuelve sellos según compatibilidad histórica o datos explícitos."""
    if detection == "explicit":
        return {
            "organic": product.organic is True,
            "vegan": product.vegan is True,
            "gluten_free": product.gluten_free is True,
        }
    return _legacy_seal_flags(product)


def _product_block(product: Product, styles: dict[str, ParagraphStyle], profile: str,
                   show_prices: bool, show_descriptions: bool, currency: str,
                   image_max: tuple[float, float], category_color: colors.HexColor,
                   image_dir: Path | None, seal_detection: str = "legacy") -> list[Any]:
    details: list[Any] = []

    # Por defecto se conserva exactamente la detección histórica de sellos.
    # El modo "explicit" es una alternativa conservadora para negocios que
    # prefieran no inferir atributos a partir de textos o categorías.
    if seal_detection not in {"legacy", "explicit"}:
        seal_detection = "legacy"
    flags = _seal_flags(product, seal_detection)
    title_cells: list[Any] = [_paragraph(_title_case(product.name), styles["product"])]
    for field_name, label, asset_name in (
        ("organic", "Orgánico", "sello_organico"),
        ("vegan", "Vegano", "sello_vegano"),
        ("gluten_free", "Sin TACC", "sello_singluten"),
    ):
        if flags[field_name]:
            asset = _find_asset(image_dir, asset_name)
            if asset:
                try:
                    title_cells.append(_resize_image(asset, 0.95 * cm, 0.95 * cm))
                    continue
                except Exception:
                    pass
            title_cells.append(_paragraph(label, styles["badges"]))
    title_widths = [None] + [1.0 * cm] * (len(title_cells) - 1)
    title_table = Table([title_cells], colWidths=title_widths, hAlign="LEFT")
    title_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    details.append(title_table)
    if product.brand:
        details.append(_paragraph(_title_case(product.brand), styles["meta"]))
    metadata = "  ·  ".join(x for x in [product.size, product.presentation] if x)
    if metadata:
        details.append(_paragraph(metadata, styles["meta"]))

    if show_prices:
        price_lines: list[str] = []
        price_heading = "Información para el comercio:"
        if profile == "interno":
            if product.cost_price is not None:
                price_lines.append(f"<b>Compra:</b> {escape(_money(product.cost_price, currency))}")
            if product.sale_price is not None:
                price_lines.append(f"<b>Venta sugerida:</b> {escape(_money(product.sale_price, currency))}")
            if product.margin is not None:
                margin_percent = (product.margin * Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
                price_lines.append(f"<b>Margen declarado:</b> {margin_percent}%")
        elif profile == "comercios":
            price_heading = "Precio para comercios:"
            if product.wholesale_price is not None:
                price_lines.append(f"<b>Precio comercio:</b> {escape(_money(product.wholesale_price, currency))}")
        else:
            price_heading = "Precio de venta:"
            if product.sale_price is not None:
                price_lines.append(f"<b>Precio:</b> {escape(_money(product.sale_price, currency))}")
        if price_lines:
            price_content = [
                Paragraph(escape(price_heading), styles["price_heading"]),
                Paragraph("<br/>".join(price_lines), styles["price"]),
            ]
            price_box = Table([[price_content]], hAlign="LEFT")
            price_box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#e6e9e6")),
                ("LINEABOVE", (0, 0), (-1, -1), 0.35, colors.HexColor(CORPORATE_GREEN)),
                ("LINEBELOW", (0, 0), (-1, -1), 0.7, colors.HexColor(CORPORATE_GOLD)),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            details.append(price_box)

    image_flowable: Any = None
    if product.image_path and product.image_path.exists():
        try:
            image_flowable = _resize_image(product.image_path, *image_max)
        except Exception:
            image_flowable = _paragraph("Imagen no disponible", styles["meta"])

    if image_flowable is not None:
        table = Table([[image_flowable, details]], colWidths=[image_max[0] + 0.55 * cm, None], hAlign="LEFT")
    else:
        table = Table([[details]], colWidths=[None], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(CARD_BACKGROUND)),
        ("BOX", (0, 0), (-1, -1), 0.45, colors.HexColor("#dddddd")),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, category_color),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    flowables: list[Any] = [table]
    if show_descriptions and product.description:
        # La versión original insertaba un espacio después de puntos pegados a la palabra siguiente.
        description = re.sub(r"\.([A-Za-zÁÉÍÓÚÜÑáéíóúüñ])", r". \1", product.description)
        flowables.extend([Spacer(1, 0.2 * cm), _paragraph("Descripción:", styles["description_title"]),
                          _paragraph(description, styles["description"])])
    elif show_descriptions:
        flowables.append(_paragraph("Descripción próximamente.", styles["placeholder"]))
    return flowables


def generate_pdf(result: ImportResult, settings: dict[str, Any], output: Path, *,
                 orientation: str, profile: str = "interno", image_dir: Path | None = None) -> Path:
    if not result.can_generate:
        raise ValueError("No se puede generar el PDF: hay errores de validación o no hay productos válidos.")
    if orientation not in {"vertical", "horizontal"}:
        raise ValueError("Orientación inválida.")
    if profile not in {"interno", "publico", "comercios"}:
        raise ValueError("Perfil comercial inválido.")
    if profile == "comercios" and any(p.wholesale_price is None or p.wholesale_price <= 0 for p in result.products):
        raise ValueError("El perfil Comercios requiere PRECIO COMERCIO válido para todos los productos.")

    output.parent.mkdir(parents=True, exist_ok=True)
    business = settings["business"]
    primary = _safe_color(business.get("primary_color", ""), CORPORATE_GREEN)
    secondary = _safe_color(business.get("secondary_color", ""), CORPORATE_GOLD)
    pagesize = A4 if orientation == "vertical" else landscape(A4)
    margin = 1.0 * cm if orientation == "vertical" else 1.5 * cm
    categories = sorted({p.category for p in result.products}, key=str.lower)
    category_anchors = {category: f"categoria-{index + 1}" for index, category in enumerate(categories)}
    category_colors = {
        category: colors.HexColor(CATEGORY_PALETTE[index % len(CATEGORY_PALETTE)])
        for index, category in enumerate(categories)
    }
    doc = CatalogDocTemplate(
        str(output), pagesize=pagesize, leftMargin=margin, rightMargin=margin,
        topMargin=1.5 * cm, bottomMargin=1.25 * cm,
        title=f"Catálogo - {business['name']}", author=business["name"],
    )
    doc.category_anchors = category_anchors

    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle("CatalogTitle", parent=base["Title"], fontName=_FONT_BOLD,
                                 fontSize=20, leading=25, textColor=primary, alignment=TA_LEFT, spaceAfter=9),
        "category": ParagraphStyle("Category", parent=base["Heading1"], fontName=_FONT_BOLD,
                                    fontSize=28 if orientation == "vertical" else 32, leading=34 if orientation == "vertical" else 38,
                                    textColor=primary, spaceAfter=7),
        "brand": ParagraphStyle("Brand", parent=base["Heading2"], fontName=_FONT_BOLD,
                                 fontSize=14 if orientation == "vertical" else 13, leading=19 if orientation == "vertical" else 16,
                                 textColor=primary, spaceBefore=5, spaceAfter=3),
        "product": ParagraphStyle("Product", parent=base["Normal"], fontName=_FONT_BOLD,
                                   fontSize=16 if orientation == "vertical" else 15.5, leading=21 if orientation == "vertical" else 19,
                                   textColor=colors.HexColor("#1a1a1a"), spaceAfter=1),
        "meta": ParagraphStyle("Meta", parent=base["Normal"], fontName=_FONT_REGULAR,
                                fontSize=9 if orientation == "vertical" else 8.5,
                                leading=12 if orientation == "vertical" else 11, textColor=colors.HexColor("#555555"), spaceAfter=1),
        "description": ParagraphStyle("Description", parent=base["Normal"], fontName=_FONT_ITALIC,
                                       fontSize=10.5 if orientation == "vertical" else 10,
                                       leading=14.5 if orientation == "vertical" else 13.5,
                                       textColor=colors.HexColor("#333333"),
                                       backColor=colors.HexColor(CARD_BACKGROUND), borderColor=colors.HexColor("#e1e5e0"),
                                       borderWidth=0.35, borderPadding=5, spaceAfter=5),
        "description_title": ParagraphStyle("DescriptionTitle", parent=base["Normal"], fontName=_FONT_BOLD,
                                             fontSize=8 if orientation == "horizontal" else 8.5, leading=12,
                                             textColor=primary, spaceBefore=1, spaceAfter=7),
        "placeholder": ParagraphStyle("Placeholder", parent=base["Normal"], fontName=_FONT_ITALIC,
                                       fontSize=8, leading=10, textColor=colors.HexColor("#999999")),
        "badges": ParagraphStyle("Badges", parent=base["Normal"], fontName=_FONT_BOLD,
                                  fontSize=7.5, leading=10, textColor=primary),
        "price_heading": ParagraphStyle("PriceHeading", parent=base["Normal"], fontName=_FONT_BOLD,
                                          fontSize=8.5 if orientation == "vertical" else 8,
                                          leading=10, textColor=colors.HexColor(CORPORATE_GREEN),
                                          spaceAfter=1),
        "price": ParagraphStyle("Price", parent=base["Normal"], fontName=_FONT_REGULAR,
                                 fontSize=10 if orientation == "vertical" else 9.5,
                                 leading=13.5 if orientation == "vertical" else 12, textColor=colors.HexColor("#202520"), spaceBefore=1),
        "index": ParagraphStyle("Index", parent=base["Normal"], fontName=_FONT_REGULAR,
                                 fontSize=11, leading=16, textColor=primary),
    }
    toc = TableOfContents()
    toc.levelStyles = [styles["index"]]
    toc.dotsMinLevel = 0
    story: list[Any] = [PageBreak(), _paragraph("Índice de categorías", styles["title"]), Spacer(1, 0.2 * cm), toc, PageBreakIfNotEmpty()]

    image_max = (3.3 * cm, 3.3 * cm) if orientation == "vertical" else (3.2 * cm, 3.2 * cm)
    descriptions = _category_intro_map(settings, result)
    intro_style = ParagraphStyle("CategoryIntro", parent=base["Normal"], fontName=_FONT_ITALIC,
                                 fontSize=11 if orientation == "vertical" else 10.5,
                                 leading=15 if orientation == "vertical" else 14, textColor=primary, spaceAfter=6)

    # Las categorías sin portada fotográfica pueden aprovechar el espacio libre.
    # KeepTogether decidirá si el comienzo completo entra aquí o debe pasar a otra página.
    for category in categories:
        category_color = category_colors[category]
        category_image = _find_asset(image_dir, _category_file_stem(category))
        # SimpleDocTemplate reserva 6 pt de padding en cada lado del frame.
        frame_width = doc.width - 12
        category_cover = CategoryCover(frame_width, _title_case(category), category_color, category_image,
                                       font_size=28 if orientation == "vertical" else 32)
        category_cover.height = doc.height - 12 if category_image else 3.5 * cm
        products = sorted(
            (product for product in result.products if product.category == category),
            key=lambda product: (product.brand.lower(), product.name),
        )
        count = len(products)
        category_cover._catalog_category = category
        category_cover._catalog_toc_label = f"{_title_case(category)}  ·  {count} {'producto' if count == 1 else 'productos'}"

        # El inicio de sección se prepara como un bloque: título, introducción,
        # marca y primer producto. Si no cabe en el espacio restante, ReportLab
        # lo traslada completo a la página siguiente y evita títulos huérfanos.
        category_prefix: list[Any] = [category_cover]
        if category.casefold() in descriptions:
            category_prefix.extend([
                Spacer(1, 0.2 * cm),
                _paragraph(descriptions[category.casefold()], intro_style),
            ])
        category_prefix.append(Spacer(1, 0.15 * cm))

        current_brand: str | None = None
        for product_index, product in enumerate(products):
            brand_intro: list[Any] = []
            if product.brand != current_brand:
                brand_intro.extend([
                    Spacer(1, 0.1 * cm),
                    Table([[""]], colWidths=[doc.width], rowHeights=[1],
                          style=TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.6, secondary)])),
                    _paragraph(_title_case(product.brand), styles["brand"]),
                ])
                current_brand = product.brand

            blocks = _product_block(
                product, styles, profile,
                settings["catalog"].get("show_prices", True),
                settings["catalog"].get("show_descriptions", True),
                settings["catalog"].get("currency_symbol", "$"),
                image_max, category_color, image_dir,
                settings["catalog"].get("seal_detection", "legacy"),
            )
            # El encabezado de categoría y la marca se mantienen junto a la ficha
            # (la tarjeta), no a toda la descripción. Así una descripción extensa
            # puede continuar en otra página sin hacer desperdiciar espacio arriba.
            if product_index == 0 and not category_image:
                # La banda de color y la primera ficha pueden compartir la página anterior.
                story.append(KeepTogether([*category_prefix, *brand_intro, blocks[0]]))
                product_details = blocks[1:]
            elif product_index == 0:
                # Una portada fotográfica ocupa deliberadamente una página propia.
                story.extend(category_prefix)
                story.append(KeepTogether([*brand_intro, blocks[0]]) if brand_intro else blocks[0])
                product_details = blocks[1:]
            elif brand_intro:
                # También se evita dejar el nombre de una marca separado de su primer producto.
                story.append(KeepTogether([*brand_intro, blocks[0]]))
                product_details = blocks[1:]
            else:
                # Productos consecutivos de una misma marca mantienen su composición completa.
                product_details = blocks

            if product_details:
                # Separación moderada entre opciones de una misma categoría:
                # conserva una pausa visual sin desperdiciar una franja excesiva.
                story.append(KeepTogether([*product_details, Spacer(1, 0.4 * cm)]))
            else:
                story.append(Spacer(1, 0.4 * cm))

    doc.multiBuild(
        story,
        onFirstPage=_draw_cover(settings, image_dir, primary, secondary),
        onLaterPages=_draw_header(settings, primary, secondary, profile, image_dir),
    )
    return output


def _attribute_label(value: bool | None) -> str:
    if value is True:
        return "Sí"
    if value is False:
        return "No"
    return "Pendiente"


def write_public_csv(result: ImportResult, output: Path, profile: str = "publico") -> Path:
    """Exporta CSV según perfil, manteniendo la exportación completa histórica para uso interno."""
    if profile not in {"interno", "publico", "comercios"}:
        raise ValueError("Perfil inválido para exportar CSV.")
    output.parent.mkdir(parents=True, exist_ok=True)

    if profile == "interno":
        # El CSV histórico contenía todas las columnas de la planilla de origen
        # y agregaba RUTA_IMAGEN. Se conserva para el perfil interno.
        fieldnames = list(result.source_headers)
        if not fieldnames:
            fieldnames = ["PRODUCTOS", "CATEGORIA", "MARCAS", "PRECIO NEGOCIO",
                          "PRECIO VTA SUGERIDO", "GANANCIA", "TAMAÑO", "PRESENTACION",
                          "DESCRIPCION", "IMAGEN"]
        if "RUTA_IMAGEN" not in fieldnames:
            fieldnames.append("RUTA_IMAGEN")
        with output.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for product in sorted(result.products, key=lambda p: (p.category.casefold(), p.brand.casefold(), p.name.casefold())):
                row = dict(product.source_values)
                row["RUTA_IMAGEN"] = str(product.image_path) if product.image_path else ""
                writer.writerow(row)
        return output

    price_header = "PRECIO COMERCIO" if profile == "comercios" else "PRECIO PUBLICO"
    fieldnames = ["SKU", "PRODUCTO", "CATEGORIA", "MARCA", price_header,
                  "TAMAÑO", "PRESENTACION", "DESCRIPCION", "ORGANICO", "VEGANO", "SIN_TACC", "IMAGEN"]
    with output.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for product in sorted(result.products, key=lambda p: (p.category.casefold(), p.brand.casefold(), p.name.casefold())):
            price = product.wholesale_price if profile == "comercios" else product.sale_price
            numeric_price = format(price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f") if price is not None else ""
            writer.writerow({
                "SKU": product.sku, "PRODUCTO": product.name, "CATEGORIA": product.category,
                "MARCA": product.brand, price_header: numeric_price,
                "TAMAÑO": product.size, "PRESENTACION": product.presentation,
                "DESCRIPCION": product.description, "ORGANICO": _attribute_label(product.organic),
                "VEGANO": _attribute_label(product.vegan), "SIN_TACC": _attribute_label(product.gluten_free),
                "IMAGEN": product.image_path.name if product.image_path else "",
            })
    return output


def write_validation_report(result: ImportResult, output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_file": result.source_path.name if result.source_path else None,
        "products_ready": len(result.products),
        "errors": [
            {"row_number": issue.row_number, "field": issue.field, "message": issue.message, "severity": issue.severity}
            for issue in result.errors
        ],
        "warnings": [
            {"row_number": issue.row_number, "field": issue.field, "message": issue.message, "severity": issue.severity}
            for issue in result.warnings
        ],
        "excluded_rows": [
            {"row_number": issue.row_number, "field": issue.field, "message": issue.message, "severity": issue.severity}
            for issue in result.excluded
        ],
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return output
