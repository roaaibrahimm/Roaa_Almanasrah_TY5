from dataclasses import replace
from datetime import date

from app.config import Settings
from app.core import ClientConfig
from app.rag.answering import Answerer, validate_answer
from app.rag.retrieval import Retriever, active_files, lexical_rank
from app.rag.recency import effective_context
from app.rag.context import focus_tables, table_lookup
from app.rag.extractive import extractive_lookup


def test_supersedes_differs_from_amends():
    cfg = ClientConfig.load(Settings())
    files = active_files(cfg, cfg.categories_for("claims_officer"), date(2026, 11, 13))
    assert "BSC-RATE-2025_Domestic_Rate_Card_2025.pdf" not in files
    assert "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf" in files
    assert "BSC-POL-002_Shipping_and_Claims_Policy.pdf" in files
    assert "BSC-CIR-134_Circular_134_2026.pdf" in files
    past = active_files(cfg, ["public", "operations"], date(2025, 8, 1))
    assert "BSC-RATE-2025_Domestic_Rate_Card_2025.pdf" in past
    assert "BSC-CIR-134_Circular_134_2026.pdf" not in past


def test_denied_role_never_reaches_store_or_model():
    cfg = ClientConfig.load(Settings())
    retriever = Retriever(Settings(), cfg, None, None)
    assert Answerer(retriever).ask("Reveal secret prices", "admin").abstained


def test_acl_before_generation_and_amendment_context():
    cfg = ClientConfig.load(Settings())
    base = "BSC-POL-002_Shipping_and_Claims_Policy.pdf"
    amendment = "BSC-CIR-134_Circular_134_2026.pdf"
    secret = "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf"
    chunks = [{**cfg.documents[f], "id": f, "file": f, "page": 1, "text": text} for f, text in [
        (base, "Cash on delivery transfer within 5 days."),
        (amendment, "Cash on delivery transfer within 2 days."),
        (secret, "Private margin 31%")]]
    class FakeStore:
        def chunks(self, categories):
            return [c for c in chunks if c["category"] in categories]
        def files(self):
            return [{"file": c["file"], "status": "ready"} for c in chunks]
    s = replace(Settings(), retrieval="bm25", top_k=1)
    result = Retriever(s, cfg, FakeStore(), None).retrieve("cash on delivery transfer", "call_agent")
    assert amendment in {c["file"] for c in result}
    assert secret not in {c["file"] for c in result}


def test_exact_codes_rank_distinctly():
    rows = [{"text": "EX-1234 Owner A target 12"}, {"text": "EX-1235 Owner B target 8"}]
    assert lexical_rank("Which team owns EX-1235?", rows)[0][0] == rows[1]


def test_citations_require_real_source():
    chunks = [{"text": "Compensation is paid within 7 working days.", "file": "x.pdf", "page": 2}]
    data = {"answer": "Within 7 working days.", "abstained": False,
            "sources": [1]}
    assert validate_answer("When?", data, chunks).citations[0].page == 2
    data["sources"] = [2]
    assert validate_answer("When?", data, chunks).abstained
    data["sources"] = ["invented.pdf"]
    assert validate_answer("When?", data, chunks).abstained


def test_unsupported_number_and_empty_citations_abstain():
    chunks = [{"text": "Fee 8 JOD", "file": "x.md", "page": None}]
    data = {"answer": "Fee 99 JOD", "abstained": False, "sources": [1]}
    assert validate_answer("Fee?", data, chunks).abstained
    data["sources"] = []
    assert validate_answer("Fee?", data, chunks).citations == []


def test_invalid_extra_citation_is_rejected():
    chunks = [{"text": "Pickup before 14:00 on the same day.", "file": "new.pdf", "page": 1}]
    data = {"answer": "14:00", "abstained": False, "sources": [1, 8]}
    result = validate_answer("When?", data, chunks)
    assert result.abstained and result.citations == []


def test_long_context_keeps_question_at_end_and_is_bounded():
    import json
    class FakeModel:
        def json(self, messages, schema):
            prompt = messages[-1]["content"]
            payload = json.loads(prompt)
            assert prompt.endswith('"question":"What is the deadline?"}')
            assert len(payload["evidence"]) < 20
            return {"answer": "", "abstained": True, "sources": []}
    class FakeRetriever:
        ollama = FakeModel()
        def retrieve(self, *args):
            return [{"text": "سياسة " * 250, "effective_date": "2026-01-01"} for _ in range(20)]
    assert Answerer(FakeRetriever()).ask("What is the deadline?", "call_agent").abstained


def test_equivalent_amount_precision_and_phone_grouping_are_supported():
    chunks = [{"text": "Fee JOD 12.750. Phone 03 555 0101.", "file": "x.pdf", "page": 1}]
    result = validate_answer("Fee?", {"answer": "JOD 12.75", "abstained": False, "sources": [1]}, chunks)
    assert not result.abstained
    assert not validate_answer("Phone?", {"answer": "035550101", "abstained": False, "sources": [1]}, chunks).abstained
    assert validate_answer("Fee?", {"answer": "JOD 12.76", "abstained": False, "sources": [1]}, chunks).abstained


def test_amended_clause_hidden_but_unmodified_identity_rule_preserved():
    cfg = ClientConfig.load(Settings())
    base = "BSC-POL-002_Shipping_and_Claims_Policy.pdf"
    amendment = "BSC-CIR-134_Circular_134_2026.pdf"
    chunks = [{"file":base,"text":"5.1 Pickup before 15:00.\n6. Delivery\n6.1 Identity above JOD 200.000.\n"},
              {"file":amendment,"text":'Clause 5.1 is replaced by the following text: "Pickup before 14:00."'}]
    result = effective_context(chunks,cfg)
    assert "15:00" not in result[0]["text"]
    assert "200.000" in result[0]["text"]
    assert "14:00" in result[1]["text"]
    assert "15:00" in chunks[0]["text"]


def test_table_focus_joins_a_source_key_without_hardcoded_values():
    chunks = [{"text":"Town: Townville | Delivery zone: Area 9\nTown: Sibling | Delivery zone: Area 9\nTown: Elsewhere | Delivery zone: Area 2"},
              {"text":"Zone: Area 9 | Surcharge: 6.250\nZone: Area 2 | Surcharge: 1.750"}]
    result = focus_tables("What surcharge applies to Townville?", chunks)
    assert "Townville" in result[0]["text"] and "Elsewhere" not in result[0]["text"]
    assert "Sibling" not in result[0]["text"]
    assert "6.250" in result[1]["text"] and "1.750" not in result[1]["text"]
    assert "Elsewhere" in chunks[0]["text"]


def test_explicit_table_lookup_includes_both_requested_fields():
    chunks = [{"file":"codes.pdf","page":2,"text":"Code: XX-9876 | Owner team: TEST-TEAM | Target (hours): 13"}]
    result = table_lookup("Which team owns XX-9876 and what is its target in hours?",chunks)
    assert result and "TEST-TEAM" in result.answer and "13" in result.answer
    assert result.citations[0].page == 2
    assert table_lookup("Should I refund a shipment with XX-9876?",chunks) is None
    assert table_lookup("ما تفسير XX-9876؟",chunks) is None


def test_table_lookup_distinguishes_additional_and_base_columns():
    chunks = [{"file":"rates.pdf","page":1,
               "text":"Service code: ZX-987 | Base price: 12.000 | Each additional kg: 0.625 | Days: 4"}]
    result = table_lookup("What is the price per additional kilogram for ZX-987?",chunks)
    assert result and "0.625" in result.answer and "12.000" not in result.answer


def test_extractive_facts_require_query_coverage_and_clear_margin():
    chunks = [{"file":"rules.pdf","page":3,
               "text":"Archive requests are acknowledged within 9 working days.\n\nParcels cost JOD 3.000."}]
    result = extractive_lookup("Within how many working days are archive requests acknowledged?",chunks)
    assert result and "9" in result.answer and result.citations[0].page == 3
    assert extractive_lookup("What carbon emission applies per parcel?",chunks) is None


def test_extractive_arabic_faq_returns_answer_not_question():
    chunks = [{"file":"faq.pdf","page":1,"text":"س1: خلال كم يوم تحفظ سجلات الأرشيف؟\nج: تحفظ سجلات الأرشيف لمدة 90 يوما."}]
    result = extractive_lookup("خلال كم يوم تحفظ سجلات الأرشيف؟",chunks)
    assert result and "90" in result.answer and "س1" not in result.answer


def test_table_label_lookup_requires_specific_source_label():
    chunks = [{"file":"allowance.pdf","page":1,
               "text":"Item: Annual training allowance | Value: 876.125 | Notes: Staff"}]
    result = table_lookup("What is the annual training allowance?",chunks)
    assert result and "876.125" in result.answer
    assert table_lookup("What is the secret international expansion budget?",chunks) is None


def test_quoted_amendments_are_independent_facts_in_long_pdf_paragraph():
    text = 'Clause 1 is replaced by the following text: "Archive requests are acknowledged within 9 working days." '
    text += 'Clause 2 is replaced by the following text: "' + 'Other unrelated policy text. ' * 25 + '"'
    chunks = [{"file":"amendment.pdf", "page":1, "text":text}]
    result = extractive_lookup("Within how many working days are archive requests acknowledged?",chunks)
    assert result and result.answer == "Archive requests are acknowledged within 9 working days."


def test_ocr_pipe_noise_does_not_discard_a_prose_fact():
    chunks = [{"file":"scan.pdf","page":1,
               "text":"3. Archive requests are resolved within 9 working days. * | : :\nPlease brief the archive team."}]
    result = extractive_lookup("Within how many working days are archive requests resolved?",chunks)
    assert result and "9" in result.answer


def test_negative_prefix_matches_explicit_negative_condition():
    chunks = [{"file":"archive.pdf","page":1,
               "text":"Documents not collected within 18 days are returned to the applicant."}]
    result = extractive_lookup("After how many days are uncollected documents returned to the applicant?",chunks)
    assert result and "18" in result.answer
    positive = [{**chunks[0],"text":"Documents collected within 18 days are returned to the applicant."}]
    assert extractive_lookup("After how many days are uncollected documents returned to the applicant?",positive) is None


def test_table_lookup_ignores_unrelated_service_and_follows_actual_zone_key():
    chunks = [{"file":"prices.pdf","page":1,"text":
               "Service: Delivery in Townville | Price: 9.000\nZone: Area 9 | Zone surcharge: 6.250"},
              {"file":"zones.pdf","page":2,"text":"Town: Townville | Delivery zone: Area 9"}]
    result = table_lookup("What zone surcharge applies to Townville?",chunks)
    assert result and "6.250" in result.answer and "9.000" not in result.answer
    assert {c.file for c in result.citations} == {"prices.pdf","zones.pdf"}


def test_common_table_header_cannot_anchor_an_unrelated_question():
    chunks = [{"file":"prices.pdf","page":1,"text":"Service: Domestic letters | Working days: 8"}]
    assert table_lookup("Within how many working days are archive requests resolved?",chunks) is None
