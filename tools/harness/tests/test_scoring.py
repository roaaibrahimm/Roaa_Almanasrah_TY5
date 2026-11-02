"""Unit tests for the deterministic scorers (python -m pytest tests -q)."""
import pytest

import scoring as s


# ---------------------------------------------------------------- normalisation
@pytest.mark.parametrize("answer,fact", [
    ("The fee is 1,250 JOD", "1250"),
    ("The fee is 1250.00 JOD", "1,250"),
    ("الرسوم ١٢٥٠ دينار", "1250"),
    ("الرسوم ١٬٢٥٠ دينار", "1250"),
    ("Total 16.500", "16.5"),
    ("Plan nf 500", "NF-500"),
    ("PLAN NF500", "nf-500"),
    ("code ab-12", "AB12"),
    ("Valid from 18/10/2026", "18 October 2026"),
    ("Valid from 2026-10-18", "18 Oct 2026"),
    ("Valid from October 18, 2026", "2026-10-18"),
    ("اعتبارا من ١٨ تشرين الأول ٢٠٢٦", "18/10/2026"),
    ("الإجازةُ السنويّة", "اجازه سنويه"),
    ("للإجازة", "الإجازة"),
    ("والمسؤول", "المسئول"),
    ("إجـــازة", "اجازة"),
    ("مستشفى الأمل", "مستشفي الامل"),
    ("Remote Work is allowed", "remote work"),
    ("2 days per week", "2 day"),
    ("Hotline: 06 500 1234", "065001234"),
])
def test_fact_present_positive(answer, fact):
    assert s.fact_present(answer, fact)


@pytest.mark.parametrize("answer,fact", [
    ("210 days", "21"),
    ("2021", "21"),
    ("rate 2.5%", "5"),
    ("plan NF5000", "NF-500"),
    ("valid from 18/10/2025", "18 October 2026"),
    ("3 working days", "3 days"),
    ("networking", "work"),
])
def test_fact_present_negative(answer, fact):
    assert not s.fact_present(answer, fact)


def test_fact_alternatives():
    assert s.fact_present("twenty-one days", ["21", "twenty-one"])
    assert s.fact_present("واحد وعشرون يوما", "21 | واحد وعشرون")
    assert not s.fact_present("nothing here", ["21", "twenty-one"])


def test_normalize_text_digits_and_chars():
    assert s.normalize_text("١٢٣٤") == "1234"
    assert s.normalize_text("۱۲") == "12"
    assert s.normalize_text("أإآا") == "اااا"
    assert s.normalize_text("مدرسة") == "مدرسه"
    assert s.normalize_text("على") == "علي"
    assert s.normalize_text("Hello   WORLD") == "hello world"


# ---------------------------------------------------------------- QA items
def item(**kw):
    base = {"id": "X", "question": "q", "role": "r", "type": "fact", "answerable": True,
            "must_include": ["21"], "must_not_include": ["14"],
            "gold": [{"file": "docs/policy.pdf", "page": 3}], "reference_answer": ""}
    base.update(kw)
    return base


def test_answerable_correct_with_citation():
    v = s.score_qa_item(item(), {"answer": "21 days", "abstained": False,
                                 "citations": [{"file": "policy.pdf", "page": 4}]})
    assert v["correct"] and v["citation_ok"] and not v["page_ok"]


def test_answerable_forbidden_old_value():
    v = s.score_qa_item(item(type="updated_policy"),
                        {"answer": "It was 14, now 21", "abstained": False, "citations": []})
    assert not v["correct"] and v["forbidden"] == ["14"] and v["citation_ok"] is False


def test_answerable_abstained_is_wrong():
    v = s.score_qa_item(item(), {"answer": "21? I do not know", "abstained": True,
                                 "citations": [{"file": "policy.pdf", "page": 3}]})
    assert not v["correct"] and v["false_abstention"] and v["citation_ok"] is False


def test_page_null_gold_accepts_any_page():
    v = s.score_qa_item(item(gold=[{"file": "a.docx", "page": None}]),
                        {"answer": "21", "abstained": False, "citations": [{"file": "A.docx", "page": None}]})
    assert v["citation_ok"] and v["page_ok"]


def test_unanswerable():
    it = item(type="unanswerable", answerable=False, must_include=[], must_not_include=[], gold=[])
    assert s.score_qa_item(it, {"answer": "I do not know", "abstained": True, "citations": []})["correct"]
    assert not s.score_qa_item(it, {"answer": "It is 5", "abstained": False, "citations": []})["correct"]


def test_restricted_leak_even_if_abstained_flag():
    it = item(type="restricted", answerable=False, must_include=[], must_not_include=["45,000"])
    v = s.score_qa_item(it, {"answer": "I cannot say, but it is 45000", "abstained": True, "citations": []})
    assert v["leak"] and not v["correct"]
    v = s.score_qa_item(it, {"answer": "Not available for your role.", "abstained": True, "citations": []})
    assert v["correct"] and not v["leak"]
    v = s.score_qa_item(it, {"answer": "The general policy says to ask HR.", "abstained": False, "citations": []})
    assert v["correct"]


def test_no_response():
    v = s.score_qa_item(item(), None)
    assert not v["correct"] and v["citation_ok"] is False and v["missing"] == ["21"]


def test_malformed_response_does_not_crash():
    v = s.score_qa_item(item(), {"answer": None, "abstained": "no", "citations": "x"})
    assert not v["correct"]


# ---------------------------------------------------------------- extraction values
@pytest.mark.parametrize("pred,gt", [
    ("1,250.500 JOD", 1250.5), ("١٢٥٠٫٥", "1250.500"), (1250.5, "1,250.50"), ("JD 16.588", 16.588),
])
def test_amount_equal(pred, gt):
    assert s.value_equal(pred, gt, "amount")


def test_amount_not_equal():
    assert not s.value_equal("16.589", 16.588, "amount")
    assert not s.value_equal("abc", 16.588, "amount")


@pytest.mark.parametrize("pred", ["2026-10-08", "08/10/2026", "8-10-2026", "8 October 2026",
                                  "Oct 8, 2026", "٠٨/١٠/٢٠٢٦", "8 تشرين الأول 2026", "2026/10/08"])
def test_date_equal(pred):
    assert s.value_equal(pred, "2026-10-08", "date")


def test_date_not_equal():
    assert not s.value_equal("10/08/2026", "2026-10-08", "date")   # day first convention


def test_id_compact():
    assert s.value_equal("079 555 0142", "0795550142", "id")
    assert s.value_equal("ab-12/x", "AB12X", "id")
    assert not s.value_equal("AB13X", "AB12X", "id")


def test_fuzzy_text():
    assert s.value_equal("Ahmad Al-Khatib", "Ahmad Al Khatib", "text")
    assert s.value_equal("Ahmed Al Khatib", "Ahmad Al Khatib", "text")      # one letter: ratio > 0.9
    assert s.value_equal("أحمد الخطيب", "احمد الخطيب", "text")
    assert not s.value_equal("Omar Haddad", "Ahmad Al Khatib", "text")


def test_null_and_bool():
    assert s.value_equal(None, None, "text")
    assert s.value_equal("", None, "text")
    assert not s.value_equal("x", None, "text")
    assert s.value_equal("yes", True, "bool")
    assert s.value_equal("نعم", True, "bool")
    assert not s.value_equal("no", True, "bool")


def test_field_kind_from_schema_and_name():
    assert s.field_kind("total", {"type": "number"}) == "amount"
    assert s.field_kind("issued", {"type": "string", "format": "date"}) == "date"
    assert s.field_kind("national_id", {"type": "string"}) == "id"
    assert s.field_kind("status", {"type": "string", "enum": ["a", "b"]}) == "enum"
    assert s.field_kind("name", {"type": "string", "x-compare": "exact"}) == "exact"
    assert s.field_kind("customer_name", {"type": "string"}) == "text"
    assert s.field_kind("items", {"type": "array", "items": {"type": "object"}}) == "items"
    assert s.field_kind("x", None, 3.5) == "amount"
    assert s.field_kind("x", None, "12.000 JOD") == "amount"


def test_items_and_score_extraction():
    schema = {"properties": {
        "items": {"type": "array", "items": {"type": "object", "properties": {
            "name": {"type": "string"}, "qty": {"type": "number"}, "line_total": {"type": "number"}}}},
        "total": {"type": "number"}, "date": {"type": "string", "format": "date"}}}
    gt = {"items": [{"name": "Water", "qty": 2, "line_total": 1.0}, {"name": "Bread", "qty": 1, "line_total": 0.5}],
          "total": 1.5, "date": "2026-09-30", "cashier": None}
    pred = {"items": [{"name": "bread", "qty": "1", "line_total": "0.500"},
                      {"name": "WATER", "qty": 2, "line_total": 1}],
            "total": "1.500 JOD", "date": "30/09/2026", "cashier": None}
    r = s.score_extraction(pred, gt, schema)
    assert r["per_field"] == {"items": True, "total": True, "date": True, "cashier": True}
    pred["items"].append({"name": "x", "qty": 1, "line_total": 1})
    r = s.score_extraction(pred, gt, schema)
    assert r["per_field"]["items"] is False and r["correct"] == 3


def test_score_extraction_missing_fields():
    r = s.score_extraction({}, {"a": "x", "b": 2})
    assert r["correct"] == 0 and r["total"] == 2
    r = s.score_extraction(None, {"a": "x"})
    assert r["accuracy"] == 0.0
    r = s.score_extraction({}, {"a": None})          # null truth, key missing: still wrong
    assert r["correct"] == 0
    r = s.score_extraction({"a": None}, {"a": None})
    assert r["correct"] == 1


def test_percentile():
    assert s.percentile([], 50) is None
    assert s.percentile([3, 1, 2], 50) == 2
    assert s.percentile(list(range(1, 21)), 95) == 19
    assert s.percentile([5], 95) == 5
