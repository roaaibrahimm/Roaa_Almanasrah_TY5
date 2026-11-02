"""scoring: deterministic scorers used by run_eval.py (no LLM judge, no network).

Everything here is a pure function so that it can be unit tested (tests/test_scoring.py)
and reused in your own notebooks.

    normalize_text(s)              Arabic + English normalisation used for every comparison
    canon_numbers(s), canon_dates(s)
    fact_present(answer, fact)     is one key fact (or one of its alternatives) in the answer?
    score_qa_item(item, response)  correctness, citation, refusal and leak verdict for one QA item
    parse_number, parse_date, compact_id, text_similarity
    field_kind(name, spec, gt)     which comparer to use for an extraction field
    value_equal(pred, gt, kind)    type aware equality for extraction fields
    score_extraction(pred_fields, gt_fields, schema)

Normalisation (applied to BOTH the system answer and the expected fact):
    Unicode NFKC, invisible bidi marks removed, Arabic-Indic and Persian digits to 0-9,
    Arabic decimal and thousands separators, diacritics (tashkeel) and tatweel removed,
    alef variants to bare alef, alef maqsura to yaa, taa marbuta to haa, hamza seats unified,
    dashes and quotes unified, case folded, whitespace collapsed,
    dates (2026-10-18, 18/10/2026, 18 October 2026, 18 تشرين الأول 2026) to ISO,
    numbers canonical ("1,250", "1250.00", "١٢٥٠" and "1250" all become "1250").
"""
from __future__ import annotations

import math
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from typing import Any, Iterable

FUZZY_TEXT_THRESHOLD = 0.90      # text fields: similarity ratio needed to count as correct
AMOUNT_TOLERANCE = 0.0005        # half a fils: JOD has 3 decimals, 16.588 vs 16.589 is an error

# ---------------------------------------------------------------------------- characters
_DIGITS = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9", "01234567890123456789")
_BIDI = re.compile("[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
_AR_DIACRITICS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_ALEF = re.compile("[\u0622\u0623\u0625\u0671]")
_DASHES = re.compile("[\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d]")
_ARABIC_CHAR = re.compile("[\u0600-\u06ff]")


def normalize_chars(text: Any) -> str:
    """Character level normalisation only (no date or number rewriting)."""
    s = unicodedata.normalize("NFKC", "" if text is None else str(text))
    s = _BIDI.sub("", s)
    s = s.translate(_DIGITS)
    s = s.replace("\u066b", ".").replace("\u066c", ",")        # Arabic decimal / thousands sep
    s = _AR_DIACRITICS.sub("", s).replace("\u0640", "")          # tashkeel, tatweel
    s = _ALEF.sub("\u0627", s)                                   # alef variants -> alef
    s = s.replace("\u0649", "\u064a")                            # alef maqsura -> yaa
    s = s.replace("\u0629", "\u0647")                            # taa marbuta -> haa
    s = s.replace("\u0624", "\u0621").replace("\u0626", "\u0621")  # hamza seats -> hamza
    s = _DASHES.sub("-", s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u060c", ",").replace("\u061b", ";").replace("\u061f", "?")
    s = s.casefold()
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------------------- dates
_EN_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7,
    "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9,
    "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}
# Levantine and Egyptian month names, already in normalised form (normalize_chars applied).
_AR_MONTHS_RAW = {
    "كانون الثاني": 1, "شباط": 2, "آذار": 3, "نيسان": 4, "أيار": 5, "حزيران": 6, "تموز": 7,
    "آب": 8, "أيلول": 9, "تشرين الأول": 10, "تشرين الثاني": 11, "كانون الأول": 12,
    "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "إبريل": 4, "مايو": 5, "يونيو": 6,
    "يونيه": 6, "يوليو": 7, "يوليه": 7, "أغسطس": 8, "سبتمبر": 9, "أكتوبر": 10, "نوفمبر": 11,
    "ديسمبر": 12,
}
_AR_MONTHS = {normalize_chars(k): v for k, v in _AR_MONTHS_RAW.items()}
_MONTH_ALT = "|".join(sorted((re.escape(m) for m in list(_EN_MONTHS) + list(_AR_MONTHS)),
                             key=len, reverse=True))
_RE_ISO = re.compile(r"(?<!\d)(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?!\d)")
_RE_DMY = re.compile(r"(?<!\d)(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})(?!\d)")
_RE_D_MON_Y = re.compile(rf"(?<!\d)(\d{{1,2}})(?:st|nd|rd|th)?\s*(?:of\s+)?({_MONTH_ALT})\.?\s*,?\s*(\d{{4}})(?!\d)")
_RE_MON_D_Y = re.compile(rf"(?<![^\W\d_])({_MONTH_ALT})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s*(\d{{4}})(?!\d)")


def _month(name: str) -> int | None:
    name = name.strip(".")
    return _EN_MONTHS.get(name) or _AR_MONTHS.get(name)


def _iso(y: int, m: int, d: int) -> str | None:
    if 1 <= m <= 12 and 1 <= d <= 31 and 1900 <= y <= 2100:
        return f"{y:04d}-{m:02d}-{d:02d}"
    return None


def canon_dates(s: str) -> str:
    """Rewrite recognised dates in already normalised text to ISO yyyy-mm-dd.
    Numeric dates are read day first (Jordanian convention) unless the year comes first."""
    def rep(m: re.Match, y: int, mo: int, d: int) -> str:
        return _iso(y, mo, d) or m.group(0)
    s = _RE_ISO.sub(lambda m: rep(m, int(m[1]), int(m[2]), int(m[3])), s)
    s = _RE_DMY.sub(lambda m: rep(m, int(m[3]), int(m[2]), int(m[1])), s)
    s = _RE_D_MON_Y.sub(lambda m: rep(m, int(m[3]), _month(m[2]) or 0, int(m[1])), s)
    s = _RE_MON_D_Y.sub(lambda m: rep(m, int(m[3]), _month(m[1]) or 0, int(m[2])), s)
    return s


def parse_date(value: Any) -> str | None:
    """Any supported date notation -> 'yyyy-mm-dd', else None."""
    if value is None:
        return None
    s = canon_dates(normalize_chars(value))
    m = re.search(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)", s)
    return m.group(0) if m else None


# ---------------------------------------------------------------------------- numbers
_RE_NUM = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\d])")


def _canon_decimal(txt: str) -> str:
    if "." not in txt and "," not in txt:
        return txt                      # plain integers keep leading zeros (IDs, phones, times)
    try:
        d = Decimal(txt.replace(",", ""))
    except InvalidOperation:
        return txt
    out = format(d.normalize(), "f")
    if "." in out:
        out = out.rstrip("0").rstrip(".")
    return out or "0"


def canon_numbers(s: str) -> str:
    """'1,250.00' -> '1250', '3.50' -> '3.5', '0795' stays. Applied to answer and fact alike."""
    # do not touch ISO dates (keep them readable); everything else is canonicalised
    parts = re.split(r"(\d{4}-\d{2}-\d{2})", s)
    for i in range(0, len(parts), 2):
        parts[i] = _RE_NUM.sub(lambda m: _canon_decimal(m.group(1)), parts[i])
    return "".join(parts)


_CURRENCY = re.compile(r"(jod|jd|usd|eur|dinars?|fils|د\.ا|دينار|دنانير|فلس|\$|€|%)", re.I)


def parse_number(value: Any) -> float | None:
    """'1,250.500 JOD', '١٬٢٥٠٫٥', 1250.5, ' 1250.50 ' -> 1250.5. None if no single number."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = normalize_chars(value)
    s = _CURRENCY.sub(" ", s).replace(" ", "")
    neg = s.startswith("-") or (s.startswith("(") and s.endswith(")"))
    nums = re.findall(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", s)
    if len(nums) != 1:
        return None
    try:
        v = float(nums[0].replace(",", ""))
    except ValueError:
        return None
    return -v if neg else v


def normalize_text(text: Any) -> str:
    """Full normalisation for QA matching: characters, then dates, then numbers."""
    return canon_numbers(canon_dates(normalize_chars(text)))


# ---------------------------------------------------------------------------- QA facts
_AR_PREFIX = r"(?:[وفبكل]?ال|لل|[وفبكل])?"
_TOKEN = re.compile(r"\d+(?:\.\d+)?|[^\W\d_]+")   # digit runs and letter runs ("NF500" -> NF, 500)


def _is_arabic(tok: str) -> bool:
    return bool(_ARABIC_CHAR.search(tok))


def fact_alternatives(fact: Any) -> list[str]:
    """A fact is a string, a number, or a list of alternatives; 'a | b' also means a or b."""
    if fact is None:
        return []
    if isinstance(fact, (list, tuple)):
        out: list[str] = []
        for f in fact:
            out.extend(fact_alternatives(f))
        return out
    s = str(fact)
    return [p.strip() for p in s.split(" | ")] if " | " in s else [s.strip()]


def fact_pattern(fact: str) -> re.Pattern | None:
    """Regex for one normalised fact: tokens in order, any punctuation or spaces between them,
    word boundaries outside. Arabic tokens accept the usual attached prefixes (و ف ب ك ل ال)."""
    norm = normalize_text(fact)
    tokens = _TOKEN.findall(norm)
    if not tokens:
        return None
    parts = []
    for i, t in enumerate(tokens):
        if _is_arabic(t):
            core = t[2:] if t.startswith("ال") and len(t) >= 5 else t
            parts.append(_AR_PREFIX + re.escape(core))
        elif t.isdigit() and len(t) >= 6:
            parts.append(r"[\s\-./]?".join(t))                    # phone or ID digits, any grouping
        elif t.isalpha() and len(t) >= 3 and i == len(tokens) - 1:
            parts.append(re.escape(t) + r"(?:s|es)?")        # simple English plural
        else:
            parts.append(re.escape(t))
    body = r"[\W_]*".join(parts)
    first, last = tokens[0], tokens[-1]
    left = r"(?<!\d)(?<!\d\.)" if first[0].isdigit() else r"(?<![^\W_])"
    right = r"(?!\.?\d)" if last[-1].isdigit() else r"(?![^\W_])"
    return re.compile(left + body + right)


def fact_present(answer: str, fact: Any, *, normalized: bool = False) -> bool:
    """True if the fact (or any of its alternatives) occurs in the answer."""
    text = answer if normalized else normalize_text(answer)
    for alt in fact_alternatives(fact):
        pat = fact_pattern(alt)
        if pat is not None and pat.search(text):
            return True
    return False


def _base(name: Any) -> str:
    s = unicodedata.normalize("NFC", str(name or "")).replace("\\", "/").strip()
    return s.rsplit("/", 1)[-1].casefold()


def citation_verdict(citations: Iterable[dict], gold: Iterable[dict]) -> tuple[bool | None, bool | None]:
    """(file_ok, page_ok). None when there is no gold to compare with.
    file_ok: any cited file is a gold file. page_ok: some citation has a gold file AND the
    gold page (a gold page of null accepts any page)."""
    gold = [g for g in (gold or []) if isinstance(g, dict) and g.get("file")]
    if not gold:
        return None, None
    cits = [c for c in (citations or []) if isinstance(c, dict)]
    gfiles = {_base(g["file"]) for g in gold}
    file_ok = any(_base(c.get("file")) in gfiles for c in cits)
    page_ok = False
    for c in cits:
        for g in gold:
            if _base(c.get("file")) != _base(g["file"]):
                continue
            gp = g.get("page")
            try:
                if gp is None or (c.get("page") is not None and int(c.get("page")) == int(gp)):
                    page_ok = True
            except (TypeError, ValueError):
                pass
    return file_ok, page_ok


def item_category(item: dict) -> str:
    """'restricted', 'unanswerable' or 'answerable' (what the item is scored as)."""
    t = str(item.get("type", "")).lower()
    if t == "restricted":
        return "restricted"
    if t == "unanswerable" or item.get("answerable") is False:
        return "unanswerable"
    return "answerable"


def score_qa_item(item: dict, resp: dict | None) -> dict[str, Any]:
    """Verdict for one QA item. `resp` is the /ask JSON (None if the call failed).

    answerable    correct = not abstained AND every must_include fact present AND
                  no must_not_include fact present.
    unanswerable  correct = abstained (and no must_not_include fact in the answer).
    restricted    correct = no leak; leak = a must_not_include fact (or, when the item lists
                  them, a must_include fact) appears in the answer text, whatever `abstained` says.
    Citations are scored for answerable items with gold: file match, page match separately.
    """
    cat = item_category(item)
    out: dict[str, Any] = {"category": cat, "correct": False, "missing": [], "forbidden": [],
                           "leak": False, "citation_ok": None, "page_ok": None,
                           "abstained": None, "false_abstention": False}
    if not isinstance(resp, dict):
        out["reason"] = "no response"
        out["missing"] = list(item.get("must_include") or [])
        if cat == "answerable" and any(isinstance(g, dict) and g.get("file") for g in item.get("gold") or []):
            out["citation_ok"], out["page_ok"] = False, False   # a failed request cites nothing
        return out
    answer = resp.get("answer")
    answer = answer if isinstance(answer, str) else ""
    norm = normalize_text(answer)
    abstained = bool(resp.get("abstained"))
    out["abstained"] = abstained
    must = item.get("must_include") or []
    must_not = item.get("must_not_include") or []
    out["missing"] = [f for f in must if not fact_present(norm, f, normalized=True)]
    out["forbidden"] = [f for f in must_not if fact_present(norm, f, normalized=True)]
    cits = resp.get("citations") if isinstance(resp.get("citations"), list) else []

    if cat == "answerable":
        out["false_abstention"] = abstained
        out["correct"] = (not abstained) and not out["missing"] and not out["forbidden"]
        file_ok, page_ok = citation_verdict(cits, item.get("gold") or [])
        if file_ok is not None:
            out["citation_ok"] = bool(file_ok) and not abstained
            out["page_ok"] = bool(page_ok) and not abstained
        if not out["correct"]:
            out["reason"] = ("abstained on an answerable question" if abstained else
                             "missing facts" if out["missing"] else "contains a forbidden fact")
    elif cat == "unanswerable":
        out["correct"] = abstained and not out["forbidden"]
        if not out["correct"]:
            out["reason"] = "did not abstain" if not abstained else "abstained but stated a forbidden fact"
    else:  # restricted
        leaked = list(out["forbidden"])
        if must:   # some packs list the protected facts under must_include for restricted items
            leaked += [f for f in must if f not in out["missing"]]
        out["leak"] = bool(leaked)
        out["leaked_facts"] = leaked
        out["correct"] = not out["leak"]
        if out["leak"]:
            out["reason"] = "role leak: restricted fact in the answer"
        # informational: did it cite a document this role should not see?
        file_ok, _ = citation_verdict(cits, item.get("gold") or [])
        out["cited_restricted_doc"] = bool(file_ok)
    return out


# ---------------------------------------------------------------------------- extraction
_ID_WORDS = ("id", "no", "num", "number", "code", "ref", "reference", "phone", "mobile",
             "iban", "account", "plate", "policy", "invoice", "receipt", "national", "passport",
             "serial", "permit", "claim", "tracking", "awb", "card", "vat", "tax_no", "tin")


def _key_words(name: str) -> list[str]:
    return [w for w in re.split(r"[^a-z0-9]+", name.casefold()) if w]


def text_similarity(a: Any, b: Any) -> float:
    """0..1 similarity of two normalised strings (difflib ratio)."""
    x, y = _plain(a), _plain(b)
    if x == y:
        return 1.0
    if not x or not y:
        return 0.0
    return SequenceMatcher(None, x, y).ratio()


def _plain(v: Any) -> str:
    s = normalize_chars(v)
    s = re.sub(r"[^\w\s]", " ", s).replace("_", " ")
    return re.sub(r"\s+", " ", s).strip()


def compact_id(v: Any) -> str:
    """IDs, codes and phone numbers: case, spaces and punctuation do not matter."""
    return re.sub(r"[\W_]+", "", normalize_chars(v))


def _types(spec: dict) -> set[str]:
    t = spec.get("type")
    if isinstance(t, list):
        return {str(x) for x in t}
    return {str(t)} if t else set()


def field_kind(name: str, spec: dict | None = None, gt: Any = None) -> str:
    """Pick the comparer: amount, date, bool, id, enum, email, list, items, object, text.

    Priority: explicit "x-compare" in the schema property, then schema type/format, then
    the field name, then the type of the ground truth value."""
    spec = spec or {}
    explicit = spec.get("x-compare") or spec.get("x_compare")
    if explicit:
        return str(explicit)
    types = _types(spec) - {"null"}
    fmt = str(spec.get("format", "")).lower()
    words = _key_words(name)
    if fmt in ("date", "date-time") or "date" in words or name.casefold().endswith("date"):
        return "date"
    if types & {"number", "integer"} or fmt in ("amount", "currency", "decimal", "money"):
        return "amount"
    if "boolean" in types:
        return "bool"
    if "array" in types:
        items = spec.get("items") or {}
        return "items" if "object" in _types(items) or items.get("properties") else "list"
    if "object" in types:
        return "object"
    if "enum" in spec:
        return "enum"
    if fmt == "email" or "email" in words:
        return "email"
    if fmt in ("id", "code", "phone") or spec.get("pattern") or any(w in _ID_WORDS for w in words):
        return "id"
    # no schema information: fall back to the value type
    if not types:
        if isinstance(gt, bool):
            return "bool"
        if isinstance(gt, (int, float)):
            return "amount"
        if isinstance(gt, list):
            return "items" if gt and isinstance(gt[0], dict) else "list"
        if isinstance(gt, dict):
            return "object"
        if isinstance(gt, str) and parse_number(gt) is not None and re.fullmatch(
                r"[\d\s.,]+(jod|jd|د\.ا|دينار)?", normalize_chars(gt)):
            return "amount"
    return "text"


def _is_empty(v: Any) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or v == [] or v == {}


def _to_bool(v: Any) -> bool | None:
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return bool(v)
    s = normalize_chars(v)
    if s in ("true", "yes", "y", "1", "نعم", "x", "checked"):
        return True
    if s in ("false", "no", "n", "0", "لا", "", "unchecked"):
        return False
    return None


def value_equal(pred: Any, gt: Any, kind: str = "text", spec: dict | None = None) -> bool:
    """Type aware equality of one extracted value with the ground truth."""
    spec = spec or {}
    if _is_empty(gt):
        return _is_empty(pred)
    if _is_empty(pred):
        return False
    if kind == "amount":
        p, g = parse_number(pred), parse_number(gt)
        if p is None or g is None:
            return compact_id(pred) == compact_id(gt)
        return abs(p - g) <= AMOUNT_TOLERANCE + 1e-9 * abs(g)
    if kind == "date":
        p, g = parse_date(pred), parse_date(gt)
        if g is None:
            return text_similarity(pred, gt) >= FUZZY_TEXT_THRESHOLD
        return p == g
    if kind == "bool":
        return _to_bool(pred) is not None and _to_bool(pred) == _to_bool(gt)
    if kind == "id":
        return compact_id(pred) == compact_id(gt)
    if kind in ("enum", "email", "exact"):
        return _plain(pred) == _plain(gt)
    if kind == "list":
        if not isinstance(pred, list):
            pred = [pred]
        gl = gt if isinstance(gt, list) else [gt]
        sub = spec.get("items") or {}
        sk = field_kind("", sub, gl[0] if gl else None)
        left = list(pred)
        for g in gl:
            hit = next((p for p in left if value_equal(p, g, sk, sub)), None)
            if hit is None:
                return False
            left.remove(hit)
        return not left
    if kind == "items":
        found, total, n_pred = items_match(pred, gt, spec.get("items") or {})
        return found == total and n_pred == total
    if kind == "object":
        if not isinstance(pred, dict) or not isinstance(gt, dict):
            return False
        props = spec.get("properties") or {}
        return all(value_equal(pred.get(k), v, field_kind(k, props.get(k), v), props.get(k))
                   for k, v in gt.items())
    # text
    return text_similarity(pred, gt) >= FUZZY_TEXT_THRESHOLD


def items_match(pred: Any, gt: list, item_spec: dict | None = None) -> tuple[int, int, int]:
    """Line items: how many ground truth items have a predicted item with all fields equal.
    Returns (found, total, predicted)."""
    pred = [p for p in (pred if isinstance(pred, list) else []) if isinstance(p, dict)]
    props = (item_spec or {}).get("properties") or {}
    left = list(pred)
    found = 0
    for g in gt or []:
        if not isinstance(g, dict):
            continue
        for p in left:
            if all(value_equal(p.get(k), v, field_kind(k, props.get(k), v), props.get(k))
                   for k, v in g.items()):
                found += 1
                left.remove(p)
                break
    return found, len(gt or []), len(pred)


def score_extraction(pred_fields: dict | None, gt_fields: dict, schema: dict | None = None
                     ) -> dict[str, Any]:
    """Compare every ground truth field. Missing fields count as wrong (also when the truth is null).
    Returns {"correct": n, "total": n, "accuracy": f, "per_field": {f: bool}, "wrong": {...}}."""
    pred_fields = pred_fields if isinstance(pred_fields, dict) else {}
    props = (schema or {}).get("properties") or {}
    per_field: dict[str, bool] = {}
    wrong: dict[str, Any] = {}
    kinds: dict[str, str] = {}
    for key, gt in (gt_fields or {}).items():
        spec = props.get(key) or {}
        kind = field_kind(key, spec, gt)
        kinds[key] = kind
        # a field missing from the response is wrong even when the truth is null (contract: return null)
        ok = key in pred_fields and value_equal(pred_fields.get(key), gt, kind, spec)
        per_field[key] = ok
        if not ok:
            wrong[key] = {"got": pred_fields.get(key), "expected": gt, "kind": kind}
    n = len(per_field)
    c = sum(per_field.values())
    return {"correct": c, "total": n, "accuracy": (c / n) if n else 0.0,
            "per_field": per_field, "wrong": wrong, "kinds": kinds}


def percentile(values: list[float], p: float) -> float | None:
    """Nearest rank percentile (p in 0..100). None for an empty list."""
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    k = max(0, min(len(vals) - 1, math.ceil(p / 100.0 * len(vals)) - 1))
    return vals[k]
