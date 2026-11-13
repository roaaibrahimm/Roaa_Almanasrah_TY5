from dataclasses import replace
from datetime import date

from app.config import Settings
from app.core import ClientConfig
from app.rag.answering import Answerer, validate_answer
from app.rag.retrieval import Retriever, active_files, lexical_rank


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


def test_citations_require_real_quote_and_source():
    chunks = [{"text": "Compensation is paid within 7 working days.", "file": "x.pdf", "page": 2}]
    data = {"answer": "Within 7 working days.", "abstained": False,
            "sources": [{"id": 1, "quote": chunks[0]["text"]}]}
    assert validate_answer("When?", data, chunks).citations[0].page == 2
    data["sources"][0]["id"] = 2
    assert validate_answer("When?", data, chunks).abstained
    data["sources"][0] = {"id": 1, "quote": "invented evidence"}
    assert validate_answer("When?", data, chunks).abstained


def test_unsupported_number_and_empty_citations_abstain():
    chunks = [{"text": "Fee 8 JOD", "file": "x.md", "page": None}]
    data = {"answer": "Fee 99 JOD", "abstained": False, "sources": [{"id": 1, "quote": "Fee 8 JOD"}]}
    assert validate_answer("Fee?", data, chunks).abstained
    data["sources"] = []
    assert validate_answer("Fee?", data, chunks).citations == []


def test_invalid_extra_quote_does_not_discard_verified_support():
    chunks = [{"text": "Pickup before 14:00 on the same day.", "file": "new.pdf", "page": 1}]
    data = {"answer": "14:00", "abstained": False, "sources": [
        {"id": 1, "quote": "Pickup before 14:00 on the same day."}, {"id": 8, "quote": "invented"}]}
    result = validate_answer("When?", data, chunks)
    assert not result.abstained and len(result.citations) == 1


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
