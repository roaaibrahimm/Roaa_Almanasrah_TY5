from dataclasses import replace

import pytest

from app.config import Settings
from app.core import ClientConfig, ServiceError
from app.extraction.pipeline import Extractor
from app.extraction.validation import (assess_review, amount, date_iso, normalize_value,
                                       personal_value_supported, validate_fields)
from app.extraction.labelled import labelled_values


def test_arabic_numbers_and_dates():
    assert amount("١٬٢٥٠٫٥ JOD") == 1250.5
    assert amount("NaN") is None and amount(True) is None
    assert date_iso("٢٩/٠٦/٢٠٢٦") == "2026-06-29"
    assert date_iso("31/02/2026") is None


def test_missing_fields_remain_null_and_invalid():
    schema = ClientConfig.load(Settings()).schemas["form"]
    fields = {k: normalize_value(None, spec) for k, spec in schema["properties"].items()}
    invalid = validate_fields(fields, schema)
    assert fields["declared_value"] is None and "declared_value" in invalid
    assert "email" not in invalid


def test_receipt_total_consistency():
    schema = ClientConfig.load(Settings()).schemas["receipt"]
    fields = {"receipt_no": "SR-12345678", "receipt_date": "2026-10-01", "branch": "Branch",
              "waybill_number": "BSC123456789JO", "payment_method": "cash", "currency": "JOD",
              "items": [{"description": "Shipping", "amount": 10.0}], "tax_amount": 1.6, "total_amount": 11.6}
    assert validate_fields(fields, schema) == set()
    fields["total_amount"] = 13
    assert "total_amount" in validate_fields(fields, schema)


def test_invalid_identifier_email_and_extra_fields():
    schema = ClientConfig.load(Settings()).schemas["form"]
    errors = validate_fields({"waybill_number": "bad", "email": "person@invalid", "extra": 1}, schema)
    assert {"waybill_number", "email", "*"} <= errors


def test_upload_validation_does_not_invoke_models(tmp_path):
    ext = Extractor(replace(Settings(), state_dir=tmp_path), ClientConfig.load(Settings()), None)
    for content, name, kind in [(b"bad", "x.jpg", "form"), (b"%PDF", "x.pdf", "unknown"),
                                 (b"bad", "x.exe", "receipt")]:
        with pytest.raises(ServiceError) as exc:
            ext.extract(content, name, kind)
        assert exc.value.status == 422


def test_extract_endpoint_rejects_invalid_file(client):
    r = client.post("/extract", data={"doc_type": "form"}, files={"file": ("bad.jpg", b"bad", "image/jpeg")})
    assert r.status_code == 422 and "error" in r.json()


def test_currency_not_converted():
    schema = ClientConfig.load(Settings()).schemas["receipt"]
    assert normalize_value("USD", schema["properties"]["currency"]) == "USD"
    assert normalize_value("39.6", schema["properties"]["total_amount"]) == 39.6


def test_explicit_labels_override_model_arithmetic_and_date_guessing():
    source = "Waybill: XYZ123456789J0\nDeclared value: 125.000\nWeight (kg): 2.3\nDate: 18/10/2026\nEmail:\n"
    fields = labelled_values(source, "form")
    assert fields["declared_value"] == 125.0
    assert fields["incident_date"] == "2026-10-18"
    assert fields["waybill_number"] == "XYZ123456789JO"
    assert fields["email"] is None


def test_ambiguous_values_are_not_selected():
    source = "Declared value: 10.000\nDeclared value: 20.000\nDate 31/02/2026"
    assert "declared_value" not in labelled_values(source,"form")
    assert "incident_date" not in labelled_values(source,"form")


def test_incomplete_labelled_amount_cannot_become_its_numeric_prefix():
    fields = labelled_values("Declared value: 4 2) 000\nWeight (kg): 6.25", "form")
    assert fields["declared_value"] is None
    assert fields["weight_kg"] == 6.25
    assert labelled_values("Declared value: 42.000 JOD", "form")["declared_value"] == 42
    assert labelled_values("Declared value: 42.000. 1 8 i", "form")["declared_value"] == 42


def test_printed_total_can_be_read_in_either_direction_but_is_never_recomputed():
    assert labelled_values("TOTAL USD 43.170", "receipt")["total_amount"] == 43.17
    assert labelled_values("43.170 الإجمالي (دينار)", "receipt")["total_amount"] == 43.17
    assert "total_amount" not in labelled_values("Subtotal 43.170\nTax 6.907", "receipt")
    assert "total_amount" not in labelled_values("TOTAL JOD 43.170\nTOTAL JOD 44.170", "receipt")


def test_review_reasons_separate_policy_schema_arithmetic_and_uncertainty():
    schema = ClientConfig.load(Settings()).schemas["receipt"]
    fields = {"receipt_no": "SR-12345678", "receipt_date": "2026-10-01", "branch": "North Gate A",
              "waybill_number": "XYZ987654321JO", "payment_method": "cash", "currency": "JOD",
              "items": [{"description": "Archive copy", "amount": 10}], "tax_amount": 1.6, "total_amount": 11.6}
    confidence = dict.fromkeys(fields, .9)
    assert not assess_review(fields, schema, confidence).needs_review
    usd = assess_review({**fields, "currency": "USD"}, schema, confidence)
    assert usd.needs_review and usd.currency_policy and not usd.weak_evidence
    wrong = assess_review({**fields, "total_amount": 12.6}, schema, confidence)
    assert wrong.needs_review and "total_amount" in wrong.inconsistent_arithmetic
    missing = assess_review({**fields, "waybill_number": None}, schema, confidence)
    assert missing.missing_required == ("waybill_number",) and missing.invalid_schema
    weak = assess_review(fields, schema, {**confidence, "branch": .64})
    assert weak.needs_review and weak.weak_evidence == ("branch",)
    conflict = assess_review(fields, schema, confidence, ["total_amount"])
    assert conflict.needs_review and conflict.conflicting_candidates == ("total_amount",)


def test_personal_values_need_literal_support_without_spelling_or_digit_guesses():
    text = "اسم المطالب: نور رامي حسن\nEmail: nora.rami17@example.com\nPhone: 079 123 4567"
    assert personal_value_supported("claimant_name", "نور رامي حسن", text)
    assert not personal_value_supported("claimant_name", "Nora Rami", text)
    assert personal_value_supported("email", "nora.rami17@example.com", text)
    assert not personal_value_supported("email", "nora.rami@example.com", text)
    assert personal_value_supported("mobile", "0791234567", text)
    assert not personal_value_supported("mobile", "0791234568", text)


def test_sparse_arabic_receipt_labels_require_unique_printed_values():
    source = "الفرع: مركز الميناء\nنقدا\nالعملة\nطريقة الدفع\nدينار"
    fields = labelled_values(source,"receipt")
    assert fields["branch"] == "مركز الميناء"
    assert fields["payment_method"] == "cash"
    assert fields["currency"] == "JOD"
    assert "currency" not in labelled_values(source+"\nدولار","receipt")
    assert "payment_method" not in labelled_values(source+"\nبطاقة","receipt")


def test_weak_regional_consensus_cannot_replace_a_printed_label(monkeypatch,tmp_path):
    import io
    from PIL import Image
    from app.extraction.form_layout import Reading
    from app.ingestion.loaders import Page
    import app.extraction.pipeline as pipeline
    source = "Declared value: 144.000\nCurrency: JOD\nWeight (kg): 2.5"
    class Model:
        def json(self,*args,**kwargs):
            return {"declared_value":144,"currency":"JOD","weight_kg":2.5}
    monkeypatch.setattr(pipeline,"load",lambda *a:[Page(None,source,"ocr",.8)])
    monkeypatch.setattr(pipeline,"read_form",lambda *a:{"declared_value":Reading("14.000",.2,2)})
    buffer = io.BytesIO()
    with Image.new("RGB",(20,20),"white") as image:
        image.save(buffer,format="PNG")
    settings = replace(Settings(),state_dir=tmp_path,ocr_langs="eng")
    result = Extractor(settings,ClientConfig.load(settings),Model()).extract(buffer.getvalue(),"test.png","form")
    assert result.fields["declared_value"] == 144
