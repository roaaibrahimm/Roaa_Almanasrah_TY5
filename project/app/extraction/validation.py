"""Normalization and review checks; never invent values or exchange rates."""
from __future__ import annotations

import math
import re
import unicodedata
from datetime import datetime
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from app.text import normalize, tokens

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "01234567890123456789.,")


def digits(value: str) -> str:
    return unicodedata.normalize("NFKC", value).translate(_DIGITS)


def amount(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    text = digits(str(value)).strip()
    text = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", text)
    text = re.sub(r"\b(?:JOD|USD|JD)\b|دينار|دولار", "", text, flags=re.I).strip()
    if not re.fullmatch(r"-?\d+(?:\.\d+)?", text):
        return None
    number = float(text)
    return number if math.isfinite(number) else None


def date_iso(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = digits(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def normalize_value(value: Any, spec: dict) -> Any:
    if value is None or value == "":
        return None
    kind = spec.get("type")
    types = kind if isinstance(kind, list) else [kind]
    if "number" in types or "integer" in types:
        return amount(value)
    if "array" in types:
        if not isinstance(value, list):
            return None
        return [normalize_value(v, spec["items"]) for v in value]
    if "object" in types:
        if not isinstance(value, dict):
            return None
        return {k: normalize_value(value.get(k), s) for k, s in spec.get("properties", {}).items()}
    if not isinstance(value, str):
        return None
    value = digits(value).strip()
    if spec.get("format") == "date":
        return date_iso(value)
    if spec.get("format") == "email":
        return re.sub(r"\s+", "", value).lower()
    if spec.get("pattern"):
        value = re.sub(r"\s+", "", value)
    if spec.get("enum"):
        value = value.upper() if value.upper() in spec["enum"] else value.lower()
    return value


def personal_value_supported(key: str, value: str, text: str) -> bool:
    """Do not authorize a full name from a token inside an email or an ID fragment.

    Only whitespace/Unicode/digit normalization is allowed here. This never
    repairs guessed letters/digits or transliterates a customer's identity.
    Schema-fixed identifier glyph recovery remains in labelled_values.
    """
    source, target = normalize(digits(text)), normalize(digits(str(value)))
    if key != "claimant_name":
        source, target = re.sub(r"\s+", "", source), re.sub(r"\s+", "", target)
    return bool(target) and target in source


def schema_invalid(fields: dict, schema: dict) -> set[str]:
    invalid = set()
    for err in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(fields):
        invalid.add(str(next(iter(err.path), "*")))
    for key, spec in schema["properties"].items():
        value = fields.get(key)
        if spec.get("format") == "email" and value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", str(value)):
            invalid.add(key)
        if isinstance(value, str) and not value.strip():
            invalid.add(key)
    return invalid


def arithmetic_invalid(fields: dict) -> set[str]:
    invalid = set()
    if "items" in fields and isinstance(fields["items"], list):
        try:
            total = sum(Decimal(str(i["amount"])) for i in fields["items"])
            total += Decimal(str(fields["tax_amount"]))
            if abs(total - Decimal(str(fields["total_amount"]))) > Decimal("0.0005"):
                invalid.update({"items", "tax_amount", "total_amount"})
        except (TypeError, KeyError, ValueError, ArithmeticError):
            invalid.update({"items", "tax_amount", "total_amount"})
    return invalid


def validate_fields(fields: dict, schema: dict) -> set[str]:
    return schema_invalid(fields, schema) | arithmetic_invalid(fields)


@dataclass(frozen=True)
class ReviewReasons:
    missing_required: tuple[str, ...]
    invalid_schema: tuple[str, ...]
    inconsistent_arithmetic: tuple[str, ...]
    weak_evidence: tuple[str, ...]
    currency_policy: tuple[str, ...]
    conflicting_candidates: tuple[str, ...]

    @property
    def needs_review(self) -> bool:
        return any((self.missing_required, self.invalid_schema, self.inconsistent_arithmetic,
                    self.weak_evidence, self.currency_policy, self.conflicting_candidates))


def assess_review(fields: dict, schema: dict, confidence: dict,
                  conflicts=()) -> ReviewReasons:
    """Explain existing conservative gates; scores remain uncalibrated support.

    This internal structure is available to explicit private diagnostics, never
    added to the fixed public response or ordinary logs. USD policy is unchanged.
    """
    invalid = schema_invalid(fields, schema)
    missing = {key for key in schema.get("required", [])
               if fields.get(key) is None and key in invalid}
    weak = {key for key, score in confidence.items() if score < .65
            and not (key == "email" and fields.get(key) is None and key not in invalid)}
    return ReviewReasons(tuple(sorted(missing)), tuple(sorted(invalid)),
                         tuple(sorted(arithmetic_invalid(fields))), tuple(sorted(weak)),
                         ("USD requires policy review",) if fields.get("currency") == "USD" else (),
                         tuple(sorted(set(conflicts))))


def evidence_score(value: Any, text: str, ocr_quality: float) -> float:
    """Uncalibrated support score: token recovery times mean Tesseract word score."""
    if value is None:
        return 0.0
    if isinstance(value, (dict, list)):
        values = list(value.values()) if isinstance(value, dict) else value
        return min((evidence_score(v, text, ocr_quality) for v in values), default=0.)
    source = normalize(digits(text))
    target = normalize(str(value))
    aliases = {"JOD": ["دينار", "JOD", "JD"], "USD": ["دولار", "USD"],
               "damage": ["damage", "تلف"], "loss": ["loss", "فقدان"],
               "delay": ["delay", "تأخير"], "missing_items": ["missing items", "نقص محتويات"],
               "cash": ["cash", "نقدا", "نقدي"], "card": ["card", "بطاقة"], "account": ["account", "حساب"]}
    if str(value) in aliases:
        return ocr_quality if any(normalize(a) in source for a in aliases[str(value)]) else 0.
    if isinstance(value, (int, float)):
        found = [amount(n) for n in re.findall(r"\d+(?:[.,]\d+)?", digits(text))]
        return ocr_quality if any(n is not None and abs(n - value) < .0005 for n in found) else 0.
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)):
        candidates = re.findall(r"\d{1,4}[/-]\d{1,2}[/-]\d{1,4}", digits(text))
        return ocr_quality if value in [date_iso(n) for n in candidates] else 0.
    target_tokens = tokens(target)
    source_tokens = set(tokens(source))
    coverage = sum(t in source_tokens for t in target_tokens) / max(len(target_tokens), 1)
    return round(coverage * ocr_quality, 4)
