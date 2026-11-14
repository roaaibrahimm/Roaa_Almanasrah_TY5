"""Per-page loaders. PDF pages never merge and image citations have no page."""
from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

import pypdfium2 as pdfium
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image, ImageOps
from pypdf import PdfReader

from app.config import Settings
from app.core import ServiceError
from app.ingestion.ocr import OCR
from app.ingestion.tables import linearize_tables

SUPPORTED = {".pdf", ".docx", ".md", ".html", ".htm", ".txt", ".png", ".jpg", ".jpeg"}


@dataclass
class Page:
    number: int | None
    text: str
    route: str
    quality: float = 1.0
    original_text: str | None = None
    words: list[dict] | None = None


class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden += 1
        if tag in {"p", "br", "div", "tr", "h1", "h2", "li"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def needs_ocr(text: str) -> bool:
    meaningful = [c for c in text if c.isalnum()]
    return len(meaningful) < 30 or text.count("\ufffd") > max(4, len(text) * .05)


def has_scan_image(page) -> bool:
    resources = page.get("/Resources")
    objects = resources.get_object().get("/XObject") if resources else None
    if not objects:
        return False
    for reference in objects.get_object().values():
        obj = reference.get_object()
        if obj.get("/Subtype") == "/Image" and int(obj.get("/Width",0))*int(obj.get("/Height",0)) > 500_000:
            return True
    return False


def page_needs_ocr(text: str, scan_image: bool) -> bool:
    # A small digital banner does not make the scanned body readable.
    return needs_ocr(text) or scan_image and sum(c.isalnum() for c in text) < 200


def pdf_image(path: Path, index: int, dpi: int) -> Image.Image:
    with pdfium.PdfDocument(str(path)) as pdf:
        page = pdf[index]
        bitmap = page.render(scale=dpi / 72)
        try:
            return bitmap.to_pil().copy()
        finally:
            bitmap.close()
            page.close()


def load(path: Path, settings: Settings, ocr: OCR) -> list[Page]:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ServiceError("Unsupported document type", 422)
    if suffix == ".pdf":
        reader = PdfReader(path)
        if len(reader.pages) > settings.max_pdf_pages:
            raise ServiceError("PDF exceeds page limit", 422)
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            # Arabic in layout mode is visually ordered, unsuitable for retrieval.
            if not re.search(r"[\u0600-\u06ff]", text):
                text = page.extract_text(extraction_mode="layout") or text
            if page_needs_ocr(text,has_scan_image(page)):
                with pdf_image(path, i, settings.ocr_dpi) as image:
                    result = ocr.read(image)
                recovered = result.text
                if text.strip() and len(text.strip()) > 30 and text.strip() not in recovered:
                    recovered = text + "\n" + recovered
                pages.append(Page(i + 1, recovered, "ocr", result.quality,
                                  original_text=text or recovered, words=result.words))
            else:
                pages.append(Page(i + 1, linearize_tables(text), "text", original_text=text))
        return pages
    if suffix in {".png", ".jpg", ".jpeg"}:
        with Image.open(path) as image:
            if image.width * image.height > 40_000_000:
                raise ServiceError("Image exceeds pixel limit", 422)
            upright = ImageOps.exif_transpose(image)
            try:
                result = ocr.read(upright)
            finally:
                upright.close()
        return [Page(None, result.text, "ocr", result.quality, words=result.words)]
    if suffix == ".docx":
        document = Document(path)
        parts = []
        for block in document.iter_inner_content():
            if isinstance(block, Paragraph):
                parts.append(block.text)
            elif isinstance(block, Table):
                rows = block.rows
                if not rows:
                    continue
                header = [c.text for c in rows[0].cells]
                for row in rows[1:]:
                    parts.append(" | ".join(f"{h}: {c.text}" for h, c in zip(header, row.cells)))
        return [Page(None, "\n\n".join(parts), "text")]
    text = path.read_text(encoding="utf-8-sig")
    if suffix in {".html", ".htm"}:
        parser = HTMLText()
        parser.feed(text)
        text = "".join(parser.parts)
    return [Page(None, text, "text")]
