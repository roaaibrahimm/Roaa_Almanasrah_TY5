"""Read labelled receipt rows and their amount column before model fallback.

Row geometry and printed labels determine association. No client values, filenames,
development labels, inferred totals or exchange rates are used.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

from app.extraction.form_layout import Reading
from app.extraction.labelled import labelled_values
from app.extraction.validation import amount, date_iso, digits
from app.ingestion.ocr import preprocess
from app.text import normalize


@dataclass
class ReceiptRow:
    text: Reading
    latin: Reading
    number: Reading
    description: Reading


def branch_from_words(words: list[dict]) -> Reading | None:
    """Read a spatially adjacent printed Branch value, excluding distant dust.

    A real short final word (e.g. a terminal letter) is retained. No branch
    directory, known place spelling or customer value is used to correct text.
    """
    readings = []
    for label in words:
        if str(label["text"]).strip(" .:;|‘’").casefold() != "branch":
            continue
        height = max(1, label["height"])
        line = sorted((word for word in words
            if word["left"] >= label["left"] + label["width"]
            and abs(word["top"] + word["height"] / 2 - label["top"] - height / 2) <= height),
            key=lambda word: word["left"])
        selected = []
        edge = label["left"] + label["width"]
        for word in line:
            text = str(word["text"]).strip(" .,:;|‘’")
            reference = max(height, selected[0]["height"]) if selected else height
            if word["left"] - edge > 2 * reference:
                break
            if not text or word["height"] < .4 * reference:
                continue
            selected.append({**word, "text": text})
            edge = word["left"] + word["width"]
        if 1 <= len(selected) <= 6:
            readings.append(Reading(" ".join(word["text"] for word in selected),
                                    min(max(0, float(word["conf"])) for word in selected) / 100))
    if len({reading.value for reading in readings}) != 1:
        return None
    return max(readings, key=lambda reading: reading.score)


def receipt_canvas(image: Image.Image) -> np.ndarray:
    """Flatten illumination after finding a photographed sheet, retaining gray ink."""
    gray = np.array(ImageOps.grayscale(ImageOps.exif_transpose(image)))
    _, paper = cv2.threshold(gray,150,255,cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(paper,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        contour = max(contours,key=cv2.contourArea)
        if .35 < cv2.contourArea(contour)/gray.size < .96:
            polygon = cv2.approxPolyDP(contour,.02*cv2.arcLength(contour,True),True)
            points = (polygon.reshape(4,2).astype(np.float32) if len(polygon)==4
                      else cv2.boxPoints(cv2.minAreaRect(contour)))
            sums, diffs = points.sum(axis=1), np.diff(points,axis=1).ravel()
            ordered = np.array([points[np.argmin(sums)],points[np.argmin(diffs)],
                                points[np.argmax(sums)],points[np.argmax(diffs)]])
            w = int(max(np.linalg.norm(ordered[1]-ordered[0]),np.linalg.norm(ordered[2]-ordered[3])))
            h = int(max(np.linalg.norm(ordered[3]-ordered[0]),np.linalg.norm(ordered[2]-ordered[1])))
            matrix = cv2.getPerspectiveTransform(ordered,np.array([[0,0],[w-1,0],[w-1,h-1],[0,h-1]],np.float32))
            gray = cv2.warpPerspective(gray,matrix,(w,h),borderValue=255)
    scale = min(2.5,1500/gray.shape[1]) if gray.shape[1]<1500 else min(1.,2400/gray.shape[1])
    if scale != 1:
        gray = cv2.resize(gray,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    kernel = max(25,gray.shape[1]//20)
    background = cv2.morphologyEx(gray,cv2.MORPH_CLOSE,
                                  cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kernel,kernel)))
    gray = cv2.divide(gray,np.maximum(background,1),scale=255)
    with preprocess(Image.fromarray(gray)) as prepared:
        return np.array(prepared)


def read_region(region: np.ndarray, lang: str = "eng", numeric: bool = False) -> Reading:
    if not region.size:
        return Reading(None,0.)
    region = cv2.copyMakeBorder(region,5,5,8,8,cv2.BORDER_CONSTANT,value=255)
    scale = min(3.,100/region.shape[0])
    region = cv2.resize(region,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    options = "--psm 7" + (" -c tessedit_char_whitelist=0123456789." if numeric else "")
    try:
        data = pytesseract.image_to_data(region,lang=lang,config=options,
                                        output_type=pytesseract.Output.DICT,timeout=8)
    except (pytesseract.TesseractError, RuntimeError):
        return Reading(None,0.)
    words = [(text,float(conf)) for text,conf in zip(data["text"],data["conf"])
             if text.strip() and not (len(text.strip(" .,:;|")) == 1 and float(conf)<35)]
    return Reading(" ".join(t for t,_ in words) or None,
                   float(np.mean([max(0,c) for _,c in words]))/100 if words else 0.)


def receipt_rows(image: Image.Image, rtl: bool) -> list[ReceiptRow]:
    if rtl:
        with preprocess(image) as prepared:
            gray = np.array(prepared)
    else:
        gray = receipt_canvas(image)
    _, ink = cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    h,w = gray.shape
    horizontal = cv2.morphologyEx(ink,cv2.MORPH_OPEN,
                                  cv2.getStructuringElement(cv2.MORPH_RECT,(max(20,w//3),1)))
    ink = cv2.subtract(ink,horizontal)
    active = np.sum(ink[:,int(w*.02):int(w*.98)]>0,axis=1)>max(10,w*.025)
    active = cv2.morphologyEx(active.astype(np.uint8).reshape(-1,1),cv2.MORPH_CLOSE,
                              np.ones((max(4,int(w*.006)),1),np.uint8)).ravel()>0
    transitions = np.diff(np.r_[False,active,False].astype(int))
    bands = [(a,b) for a,b in zip(np.where(transitions==1)[0],np.where(transitions==-1)[0]) if b-a>=5]
    if not 5 <= len(bands) <= 45:
        return []
    # Rules are only removed in this derived OCR view, never in the uploaded source.
    gray = gray.copy()
    gray[horizontal>0] = 255
    result = []
    for top,bottom in bands:
        margin = max(4,int(w*.008))
        region = gray[max(0,top-margin):min(h,bottom+margin),:]
        result.append(ReceiptRow(
            read_region(region,"ara" if rtl else "eng"),
            read_region(region[:,int(w*.015):int(w*.5)]) if rtl else Reading(None,0.),
            read_region(region[:,:int(w*.3)] if rtl else region[:,int(w*.74):],numeric=True),
            read_region(region[:,int(w*.32):] if rtl else region[:,:int(w*.73)],"ara" if rtl else "eng")))
    return result


def number_reading(reading: Reading) -> float | None:
    text = re.sub(r"\.{2,}",".",digits(str(reading.value or ""))).strip(" .,:;|")
    return amount(text)


def parse_rows(rows: list[ReceiptRow]) -> dict[str,Reading]:
    fields = {}
    items = []
    item_scores = []
    in_table = False
    for row in rows:
        text = str(row.text.value or "")
        desc = str(row.description.value or "")
        latin = str(row.latin.value or "")
        norm = normalize(text+" "+desc)
        all_text = text+" "+latin
        # Header values must occur on the same source row as their label/identifier.
        receipt = re.search(r"\bSR[- ]?(\d{8})\b",all_text,re.I)
        if receipt:
            fields["receipt_no"] = Reading("SR-"+receipt[1],max(row.text.score,row.latin.score))
        waybill = labelled_values(all_text,"receipt").get("waybill_number")
        if waybill:
            fields["waybill_number"] = Reading(waybill,max(row.text.score,row.latin.score))
        for printed in re.findall(r"\b\d{1,2}/\d{1,2}/20\d{2}\b",digits(all_text)):
            if value := date_iso(printed):
                fields["receipt_date"] = Reading(value,max(row.text.score,row.latin.score))
        branch = re.search(r"\bBranch\s*[:：]\s*(.+)",desc,re.I)
        if branch:
            value = re.sub(r"[^\w\s'-]","",branch[1]).strip()
            if value:
                fields["branch"] = Reading(value,row.description.score)
        for field,pattern,choices in [
            ("payment_method",r"payment|طريقه الدفع",{"cash":r"\bcash\b|نقد[اًا]","card":r"\bcard\b|بطاقه","account":r"\baccount\b|حساب"}),
            ("currency",r"currency|العمله",{"JOD":r"\bjod\b|دينار","USD":r"\busd\b|دولار"}),
        ]:
            if re.search(pattern,norm):
                matches=[key for key,alias in choices.items() if re.search(alias,norm)]
                if len(matches)==1:
                    fields[field]=Reading(matches[0],row.text.score)
        if re.search(r"\bitem\b|\bamount\b|الصن[فز]|المبل[غع]",norm):
            in_table=True
            continue
        tax = bool(re.search(r"sales tax|المبيعات|ضريب|ضريه",norm))
        subtotal = bool(re.search(r"subtotal|المجموع|الفرعي",norm))
        total = bool(re.search(r"\btotal\b|الاجمالي|الاجمال",norm)) and not subtotal
        if tax or subtotal or total:
            in_table=False
            full_numbers = re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])",digits(text))
            value = amount(full_numbers[-1]) if total and full_numbers else number_reading(row.number)
            total_score = row.text.score if full_numbers else row.number.score
            if total:
                # Resolve only between values actually read from the TOTAL row.
                # Never replace a printed total by the arithmetic sum of items.
                observed = [(value,total_score)] if full_numbers else []
                for reading in (row.number,row.latin):
                    found = re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])",digits(str(reading.value or "")))
                    parsed = amount(found[-1]) if found else number_reading(reading)
                    if parsed is not None:
                        observed.append((parsed,reading.score))
                observed = [(v,s) for v,s in observed if v is not None]
                if observed:
                    counts = Counter(v for v,_ in observed)
                    value = max(counts,key=lambda v:(counts[v],max(s for n,s in observed if n==v)))
                    total_score = max(s for v,s in observed if v==value)*counts[value]/len(observed)
            if value is not None:
                if tax:
                    fields["tax_amount"] = Reading(value,row.number.score)
                elif total:
                    fields["total_amount"] = Reading(value,total_score)
            continue
        if in_table and (value := number_reading(row.number)) is not None and desc.strip():
            description = re.sub(r"^[\W_]+|[\W_]+$","",desc).strip()
            if description and sum(c.isalpha() for c in description)>=3:
                items.append({"description":description,"amount":value})
                item_scores.append(min(row.description.score,row.number.score))
    if items:
        fields["items"] = Reading(items,min(item_scores))
    return fields


def read_receipt(image: Image.Image, text: str) -> tuple[dict[str,Reading],str]:
    rtl = sum("\u0600"<=c<="\u06ff" for c in text)/max(len(text),1)>.15
    rows = receipt_rows(image,rtl)
    observed = "\n".join(str(r.value or "") for row in rows
                          for r in (row.text,row.latin,row.number,row.description))
    return parse_rows(rows),observed
