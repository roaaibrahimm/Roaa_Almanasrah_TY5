"""Conservative typed readings from explicit labels, independent of model output."""
import re

from app.extraction.validation import amount, date_iso, digits
from app.text import normalize


def labelled_values(text: str, kind: str) -> dict:
    raw = digits(text)
    result = {}
    waybills = re.findall(r"(?<![A-Z0-9])([A-Z]{3})\s*([0-9](?:\s*[0-9]){8})\s*[JI3)][O0](?![A-Z0-9])", raw, re.I)
    candidates = {a.upper()+re.sub(r"\s", "", b)+"JO" for a,b in waybills}
    if len(candidates) == 1:
        result["waybill_number"] = candidates.pop()
    dates = set()
    for d,m,y in re.findall(r"(?<!\d)(\d{1,2})[^\d\n]{1,5}(\d{1,2})[^\d\n]{1,5}(20\d{2})(?!\d)", raw):
        value = date_iso(f"{d}/{m}/{y}")
        if value:
            dates.add(value)
    if len(dates) == 1:
        result["incident_date" if kind == "form" else "receipt_date"] = dates.pop()
    if kind == "receipt":
        normalized = normalize(raw)
        branch = re.findall(r"(?:الفرع|\bbranch)\s*[:：]\s*([^\n]+)",raw,re.I)
        if len(set(branch)) == 1:
            result["branch"] = branch[0].strip()
        totals = set()
        for line in raw.splitlines():
            norm = normalize(line)
            if re.search(r"\btotal\b|الاجمالي", norm) and not re.search(r"subtotal|الفرعي|المجموع", norm):
                values = re.findall(r"(?<![\d.])\d+\.\d{2,3}(?![\d.])", norm)
                if len(values) == 1:
                    totals.add(float(values[0]))
        if len(totals) == 1:
            result["total_amount"] = totals.pop()
        aliases = {
            "payment_method": (r"payment|طريقه الدفع",{"cash":r"\bcash\b|نقد[اًا]","card":r"\bcard\b|بطاقه","account":r"\baccount\b|حساب"}),
            "currency": (r"currency|العمله",{"JOD":r"\bjod\b|دينار","USD":r"\busd\b|دولار"})}
        for field,(label,options) in aliases.items():
            if re.search(label,normalized):
                matches = [key for key,pattern in options.items() if re.search(pattern,normalized)]
                if len(matches) == 1:
                    result[field] = matches[0]
    if kind == "form":
        phones = set(re.findall(r"(?<!\d)07[789]\d{7}(?!\d)", raw))
        if len(phones) == 1:
            result["mobile"] = phones.pop()
        # Missing email has an explicit null representation; never fill with a name/row number.
        email_text = re.sub(r"\s*([.@])\s*", r"\1", raw)
        emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email_text))
        if len(emails) == 1:
            result["email"] = emails.pop().lower()
        elif "@" not in raw:
            result["email"] = None
        patterns = {
            "declared_value": r"(?:declared val[ui]e|القيمه المصرح بها)\s*[:：]?\s*(.*)$",
            "weight_kg": r"(?:weight\s*\(kg\)|الوزن\s*\(كغم\))\s*[:：]?\s*(.*)$"}
        for field, pattern in patterns.items():
            # Keep the source line boundary. A numeric prefix of a broken value
            # such as '4 2) 000' is not a reading of the complete labelled amount.
            observed = [match[1] for line in raw.splitlines()
                        if (match := re.search(pattern, normalize(line)))]
            values = set()
            for text in observed:
                value = amount(text)
                if value is None:
                    # A complete printed decimal may be followed by isolated
                    # OCR specks. Never turn separate integer fragments into it.
                    decimals = re.findall(r"(?<![\d.])\d+\.\d+(?!\d)", text)
                    if len(decimals) == 1:
                        value = amount(decimals[0])
                if value is not None:
                    values.add(value)
            if len(values) == 1:
                result[field] = values.pop()
            elif observed and not values:
                result[field] = None
    return result
