"""Bounded Tesseract OCR with deskewing and optional word boxes."""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

from app.config import Settings
from app.core import ServiceError


@dataclass
class OCRResult:
    text: str
    words: list[dict]
    quality: float


def preprocess(image: Image.Image) -> Image.Image:
    """Normalize orientation, illumination and modest skew; preserve source separately."""
    gray = np.array(ImageOps.grayscale(ImageOps.exif_transpose(image)))
    if max(gray.shape) > 3400:
        scale = 3400 / max(gray.shape)
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    edges = cv2.Canny(gray, 60, 180)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 1800, 100,
                            minLineLength=gray.shape[1] // 4, maxLineGap=30)
    angles = []
    if lines is not None:
        for x1, y1, x2, y2 in lines.reshape(-1, 4):
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            if abs(angle) < 12:
                angles.append(angle)
    if angles:
        angle = float(np.median(angles))
        if abs(angle) > .15:
            h, w = gray.shape
            matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
            gray = cv2.warpAffine(gray, matrix, (w, h), borderValue=255)
    return Image.fromarray(gray)


class OCR:
    def __init__(self, settings: Settings):
        self.settings = settings

    def read(self, image: Image.Image, *, psm: int | None = None) -> OCRResult:
        pytesseract.pytesseract.tesseract_cmd = self.settings.tesseract_cmd
        try:
            available = set(pytesseract.get_languages(config=""))
            if not set(self.settings.ocr_langs.split("+")) <= available:
                raise ServiceError("Required Tesseract languages are unavailable")
            prepared = preprocess(image)
            try:
                data = pytesseract.image_to_data(
                    prepared, lang=self.settings.ocr_langs,
                    config=f"--psm {psm or self.settings.ocr_psm}",
                    output_type=pytesseract.Output.DICT, timeout=45)
            finally:
                prepared.close()
        except (pytesseract.TesseractNotFoundError, pytesseract.TesseractError, RuntimeError) as exc:
            raise ServiceError("Tesseract OCR unavailable or timed out") from exc
        lines: dict[tuple, list[str]] = {}
        words = []
        for i, text in enumerate(data["text"]):
            if not text.strip():
                continue
            word = {key: data[key][i] for key in ("left", "top", "width", "height", "conf")}
            word["text"] = text
            words.append(word)
            key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
            lines.setdefault(key, []).append(text)
        quality = float(np.mean([max(0, float(w["conf"])) for w in words]) / 100) if words else 0.0
        return OCRResult("\n".join(" ".join(v) for v in lines.values()), words, quality)
