"""Conservative bilingual numeric-fact alignment for a small authorized corpus.

The vocabulary describes concepts, never client answers, names, files or questions.
Distinct operations (collection, delivery, redelivery) remain distinct. A hint is
not enough: require query coverage, operation compatibility and an unambiguous
single printed value. Unknown topics and multi-part requests use normal RAG.
"""
from __future__ import annotations

import re

from app.models import AskResponse, Citation
from app.rag.quotes import citation_from_chunk
from app.core import ServiceError
from app.rag.evidence import evidence_units
from app.rag.extractive import STOP
from app.text import normalize, tokens

ALIASES = {
    "declared_value": ("declared value", "قيمة مصرح بها", "القيمة المصرح بها", "قيمتها المصرح بها"),
    "redelivery": ("re delivery", "redelivery", "re-delivery", "اعادة التسليم", "اعادة التوصيل"),
    "collection": ("pick up", "pickup", "collection", "collected", "collect", "استلام", "الاستلام"),
    "delivery": ("delivery", "deliveries", "delivered", "deliver", "تسليم", "التسليم", "توصيل", "التوصيل"),
    "home": ("home", "house", "residential", "منزل", "المنزل", "المنزلي", "المنزلية"),
    "fee": ("fee", "fees", "price", "cost", "charge", "charges", "رسوم", "الرسوم", "الرسم", "رسم", "اجرة", "اجره", "تكلفة", "تكلفه"),
    "shipping": ("shipping", "shipment", "shipments", "parcel", "parcels", "شحن", "الشحن", "الشحنة", "شحنة", "الشحنات", "الطرد", "طرد"),
    "refund": ("refunded", "refund", "refunds", "reimburse", "reimbursed", "reimbursement", "يعاد", "ترد", "استرداد", "ارجاع"),
    "percentage": ("percentage", "percent", "share", "proportion", "نسبة", "نسبه", "النسبة", "النسبه", "%"),
    "express": ("express", "expedited", "سريع", "السريع", "سريعة", "السريعة"),
    "late": ("late", "delay", "delayed", "تاخر", "تأخر", "تأخير", "التأخير", "متأخر"),
    "company": ("company", "company's", "الشركة", "شركة"),
    "fault": ("fault", "error", "mistake", "خطأ", "خطا", "مسؤولية", "مسؤوليه"),
    "identity": ("identity document", "identity", "identification", "id document", "هوية", "هويه", "الهوية", "الهويه", "ابراز"),
    "recipient": ("receiver", "recipient", "receiver's", "recipient's", "المستلم", "مستلم"),
    "above": ("above", "exceed", "exceeds", "exceeded", "over", "فوق", "تتجاوز", "يزيد", "تزيد"),
    "required": ("require", "requires", "required", "must", "only against", "يشترط", "يجب", "فقط مقابل"),
    "length": ("length", "longest side", "طول", "اطول ضلع", "الضلع الاطول"),
    "centimetre": ("centimetres", "centimeters", "centimetre", "centimeter", "cm", "سنتيمترا", "سنتيمتر", "سنتيمترات", "سم"),
    "maximum": ("maximum", "limit", "الاقصى", "الحد الاقصى", "حد", "يتجاوز"),
    "duration": ("days", "day", "hours", "hour", "يوما", "يوم", "ايام", "ساعة", "ساعه", "ساعات"),
    "compensation": ("compensation", "تعويض", "التعويض"),
    "insurance": ("insurance", "insured", "التأمين", "تأمين", "تامين"),
    "not": ("not", "never", "without", "لا", "عدم", "دون", "بدون"),
    "branch": ("branch", "office", "فرع", "الفرع", "مكتب", "المكتب"),
}
EXTRA_STOP = set("a s at within through when value presentation been have has had get given stated any "
                 "inside into than about apply applies due caused its هي هو اي ايه أي بها من داخل عند بسبب يتم في يشترط".split())
OPERATIONS = {"collection", "delivery", "redelivery", "home", "express"}
METRICS = {"fee", "percentage", "declared_value", "length", "duration", "maximum"}
CONDITIONS = OPERATIONS | {"not", "fault", "late", "insurance", "declared_value", "identity", "recipient", "above"}
_TERMS = [(re.compile(re.escape(alias) if alias == "%" else r"(?<!\w)" + re.escape(alias) + r"(?!\w)"), concept)
          for alias, concept in sorted(
              {(normalize(alias), concept) for concept, aliases in ALIASES.items() for alias in aliases},
              key=lambda pair: len(pair[0]), reverse=True)]


def translate_location(name: str, model) -> str | None:
    """A query-only name hint must still match a printed source location."""
    if not re.fullmatch(r"[A-Za-z][A-Za-z '-]{1,75}", name):
        return None
    try:
        result = model.json([
            {"role": "system", "content": "Transliterate only this location name into Arabic. "
             "Do not answer a question or add a fact. Return JSON with name, or an empty name if unknown."},
            {"role": "user", "content": name},
        ], {"type": "object", "additionalProperties": False, "required": ["name"],
            "properties": {"name": {"type": "string", "maxLength": 80}}}, max_tokens=40)
    except ServiceError:
        return None
    translated = result.get("name")
    if not isinstance(translated, str) or not re.fullmatch(r"[\u0621-\u064a\u064b-\u065f '-]{2,80}", translated):
        return None
    return translated


def concepts(text: str) -> set[str]:
    text = normalize(text)
    result = set()
    for pattern, concept in _TERMS:
        if pattern.search(text):
            result.add(concept)
            text = pattern.sub(" ", text)
    result.update(token for token in tokens(text) if token not in STOP | EXTRA_STOP and not token.isdigit())
    return result


def printed_value(text: str, arabic: bool) -> str | None:
    values = re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", normalize(text))
    # PDF often attaches a price directly to the final Arabic word.
    if not values:
        values = re.findall(r"\d+(?:\.\d+)?", normalize(text))
    if len(values) != 1:
        return None
    value = values[0]
    source = normalize(text)
    if "%" in source:
        return value + "%"
    if re.search(r"\bjod\b|\bjd\b|دينار", source):
        return value + " دينار أردني" if arabic else "JOD " + value
    if re.search(r"\busd\b|دولار", source):
        return value + " دولار أمريكي" if arabic else "USD " + value
    if re.search(r"centimet|\bcm\b|سنتيمتر|سنتيمترا", source):
        return value + (" سنتيمتر" if arabic else " cm")
    return None  # Units must be explicit, not inferred from a guessed answer.


def grounded_numeric_lookup(question: str, chunks: list[dict], entity_hint=None) -> AskResponse | None:
    if re.search(r"\b(calculate|sum|difference|combined|together|if|would|could|should)\b", question, re.I):
        return None
    if re.search(r"\b(name|team|owner|address|phone)\b", question, re.I):
        return None
    query = concepts(question)
    if len(query) < 3 or not query & METRICS:
        return None
    candidates = []
    arabic = bool(re.search(r"[\u0600-\u06ff]", question))
    locations = re.findall(r"\b(?:in|within|at|to|from)\s+(?:the\s+)?([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){0,2})\b", question)
    translated_locations = {}
    for unit in evidence_units(chunks):
        value = printed_value(unit["text"], arabic)
        if value is None:
            continue
        context = concepts(unit["text"])
        # A printed fee-row may inherit its metric from an explicit nearby heading.
        if re.search(r"رسوم الخدمات|service fees|services and prices", unit.get("page_text", unit["text"]), re.I):
            context.add("fee")
        if (not query & CONDITIONS <= context or not query & METRICS <= context
                or ("not" in context and "not" not in query)):
            continue
        score = len(query & context) / len(query)
        if score >= .72:
            source = normalize(unit["text"])
            # A location is a constraint, not a removable stop word. Translate
            # only a missing name and require it verbatim in the actual source.
            location_ok = True
            for location in locations:
                if normalize(location) in source:
                    continue
                if location not in translated_locations:
                    translated_locations[location] = entity_hint(location) if entity_hint else None
                translated = translated_locations[location]
                if not translated or normalize(translated) not in source:
                    location_ok = False
                    break
            if not location_ok:
                continue
            candidates.append((score, unit, value))
    candidates.sort(key=lambda row: (-row[0], len(row[1]["text"])))
    if not candidates:
        return None
    top = candidates[0]
    # Repeated overlapping chunks supporting the same printed value/page do not
    # create an artificial tie. Conflicting sources/values still require abstention.
    def redundant(row):
        same_source = (row[1]["file"], row[1]["page"], row[2]) == (top[1]["file"], top[1]["page"], top[2])
        a, b = normalize(row[1]["text"]), normalize(top[1]["text"])
        return same_source and (a in b or b in a)
    rivals = [row for row in candidates[1:] if not redundant(row)]
    if rivals and top[0] - rivals[0][0] < .12:
        return None
    unit = top[1]
    citation = citation_from_chunk(unit, question, top[2], preferred=unit["text"])
    return AskResponse(answer=top[2], abstained=False, citations=[citation]) if citation else None
