"""Conservative typed readings from explicit labels, independent of model output."""
import re

from app.extraction.validation import date_iso, digits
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
        normalized = normalize(raw)
        patterns = {
            "declared_value": r"(?:declared val[ui]e|القيمه المصرح بها)\s*[:：]?\s*(\d+(?:\.\d+)?)",
            "weight_kg": r"(?:weight\s*\(kg\)|الوزن\s*\(كغم\))\s*[:：]?\s*(\d+(?:\.\d+)?)"}
        for field, pattern in patterns.items():
            values = set(re.findall(pattern, normalized))
            if len(values) == 1:
                result[field] = float(values.pop())
    return result
