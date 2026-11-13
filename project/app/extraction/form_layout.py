"""Read the client's numbered claim layout when checkbox rows are detected.

No filename, customer value or development label is used. Unrecognized layouts
fall back to schema extraction. Checkbox geometry comes from the uploaded image.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np
import pytesseract
from PIL import Image

from app.config import Settings
from app.ingestion.ocr import preprocess
from app.extraction.validation import amount


@dataclass
class Reading:
    value: Any
    score: float
    confirmations: int = 1


def checkbox_rows(gray: np.ndarray) -> list[list[tuple[int, int, int, int]]]:
    ink = cv2.threshold(gray, 140, 255, cv2.THRESH_BINARY_INV)[1]
    contours, _ = cv2.findContours(ink, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if not max(14, gray.shape[1] * .014) <= w <= gray.shape[1] * .05 or not .75 < w / max(h, 1) < 1.3:
            continue
        polygon = cv2.approxPolyDP(contour, .04 * cv2.arcLength(contour, True), True)
        if len(polygon) != 4 or cv2.contourArea(contour) / (w*h) < .65:
            continue
        if not any(abs(x-a) < w*.3 and abs(y-b) < h*.3 for a,b,_,_ in boxes):
            boxes.append((x,y,w,h))
    rows: list[list[tuple[int,int,int,int]]] = []
    for box in sorted(boxes, key=lambda b: b[1]):
        for row in rows:
            if abs(box[1] - np.median([b[1] for b in row])) < box[3] * .6:
                row.append(box)
                break
        else:
            rows.append([box])
    return rows


def selected_option(gray: np.ndarray, boxes: list[tuple], options: list[str], rtl: bool) -> Reading:
    densities = []
    for x,y,w,h in sorted(boxes, reverse=rtl):
        margin = max(3, int(min(w,h)*.22))
        inner = gray[y+margin:y+h-margin, x+margin:x+w-margin]
        densities.append(float(np.mean(inner < 140)))
    order = np.argsort(densities)[::-1]
    gap = densities[order[0]] - densities[order[1]]
    if densities[order[0]] < .12 or gap < .08:
        return Reading(None, 0.)
    return Reading(options[order[0]], gap)


def read_line(gray: np.ndarray, settings: Settings, key: str, lang: str) -> Reading:
    ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    horizontal = cv2.morphologyEx(ink, cv2.MORPH_OPEN,
                                  cv2.getStructuringElement(cv2.MORPH_RECT, (max(20, gray.shape[1]//3), 1)))
    ink = cv2.subtract(ink, horizontal)
    image = Image.fromarray(255 - ink)
    config = "--psm 7"
    whitelist = {"waybill_number": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
                 "mobile": "0123456789", "declared_value": "0123456789.",
                 "weight_kg": "0123456789.", "incident_date": "0123456789/.-"}
    if key in whitelist:
        config += " -c tessedit_char_whitelist=" + whitelist[key]
    def recognize(source, options):
        data = pytesseract.image_to_data(source, lang=lang, config=options,
                                        output_type=pytesseract.Output.DICT, timeout=8)
        words = [(t, float(c)) for t,c in zip(data["text"],data["conf"]) if t.strip()]
        return Reading(" ".join(t for t,_ in words).strip(" .,:;|_") or None,
                       float(np.mean([max(0,c) for _,c in words])) / 100 if words else 0.)
    try:
        reading = recognize(image, config)
    finally:
        image.close()
    if key in {"declared_value", "weight_kg"}:
        count, components, stats, _ = cv2.connectedComponentsWithStats(ink,8)
        for i in range(1,count):
            if stats[i,cv2.CC_STAT_AREA] < 3:
                ink[components==i] = 0
        yy, xx = np.where(ink > 0)
        if len(xx) >= 30:
            cropped = 255 - ink[max(0,yy.min()-3):yy.max()+4,max(0,xx.min()-3):xx.max()+4]
            cropped = cv2.copyMakeBorder(cropped,12,12,12,12,cv2.BORDER_CONSTANT,value=255)
            scale = min(3.,120/cropped.shape[0])
            cropped = cv2.resize(cropped,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
            choices = [reading, recognize(cropped,config), recognize(cropped,config.replace("--psm 7","--psm 13"))]
            counts = Counter(amount(r.value) for r in choices if amount(r.value) is not None)
            if counts:
                winner = max(counts,key=lambda v:(counts[v],max(r.score for r in choices if amount(r.value)==v)))
                best = max((r for r in choices if amount(r.value)==winner),key=lambda r:r.score)
                reading = Reading(best.value,best.score,counts[winner])
    text, score = reading.value, reading.score
    if key == "email":
        text = re.sub(r"\s+", "", text or "")
        if "@" not in text:
            text = ""
    return Reading(text or None, score, reading.confirmations)


def read_form(image: Image.Image, settings: Settings, source_text: str) -> dict[str, Reading]:
    with preprocess(image) as prepared:
        gray = np.array(prepared)
    rows = checkbox_rows(gray)
    pairs = [(a,b) for a in rows for b in rows if len(a) == 4 and len(b) == 2
             and 35 < np.mean([v[1] for v in b]) - np.mean([v[1] for v in a]) < gray.shape[0]*.22]
    if len(pairs) != 1:
        return {}
    claim, currency = pairs[0]
    y4 = float(np.mean([y+h/2 for _,y,_,h in claim]))
    y6 = float(np.mean([y+h/2 for _,y,_,h in currency]))
    step = (y6-y4)/2
    rtl = sum("\u0600" <= c <= "\u06ff" for c in source_text) / max(len(source_text),1) > .15
    result = {"claim_type": selected_option(gray, claim, ["damage","loss","delay","missing_items"], rtl),
              "currency": selected_option(gray, currency, ["JOD","USD"], rtl)}
    w = gray.shape[1]
    left = int(w*.035) if rtl else max(0, min(b[0] for b in claim)-int(step*.3))
    right = min(w, max(x+bw for x,_,bw,_ in claim)+int(step*.6)) if rtl else int(w*.97)
    for row, key in [(1,"waybill_number"),(2,"claimant_name"),(3,"mobile"),(5,"declared_value"),
                     (7,"weight_kg"),(8,"incident_date"),(9,"email")]:
        center = y4 + (row-4)*step
        top, bottom = max(0,int(center-step*.48)), min(gray.shape[0],int(center+step*.32))
        if bottom <= top or right <= left:
            continue
        lang = "ara" if rtl and key == "claimant_name" else "eng"
        result[key] = read_line(gray[top:bottom,left:right], settings, key, lang)
    return result
