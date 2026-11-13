from dataclasses import replace

import pytest

from app.config import Settings
from app.core import ClientConfig, ServiceError
from app.extraction.pipeline import Extractor
from app.extraction.validation import amount, date_iso, normalize_value, validate_fields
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
