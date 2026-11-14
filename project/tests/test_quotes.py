from dataclasses import replace

from jsonschema import validate
from pydantic import BaseModel

from app.config import Settings
from app.core import ClientConfig
from app.rag.answering import Answerer, validate_answer
from app.rag.context import focus_tables, table_lookup
from app.rag.quotes import citation_from_chunk, source_quote, valid_quote
from app.rag.retrieval import Retriever
from tools.harness.contract import ASK


def chunk(text, file="policy.pdf", page=2, **extra):
    return {"id": file, "file": file, "page": page, "text": text,
            "effective_date": "2026-01-01", **extra}


def test_source_slice_is_literal_unicode_bounded_and_near_answer():
    text = "Background padding. " * 35 + "\nUse  divisor\t4444 for the volume calculation.\n" + "Other context. " * 30
    c = chunk(text)
    quote = source_quote(c, "Which volume divisor is used?", "The divisor is 4444.")
    assert isinstance(quote, str) and 0 < len(quote) <= 300
    assert quote in text and "4444" in quote


def test_invalid_model_or_overlong_candidate_is_replaced_from_source():
    c = chunk("The handover deadline is 64 days after registration.")
    for proposed in ("Invented deadline is 999 days.", "x" * 301, 42, ""):
        assert not valid_quote(proposed, c)
        actual = source_quote(c, "What is the deadline?", "64 days", proposed)
        assert actual in c["text"] and len(actual) <= 300 and actual != proposed


def test_model_quote_is_never_used_as_evidence():
    c = chunk("Records must be retained for 64 days.")
    answer = validate_answer("How long are records kept?", {
        "answer": "64 days", "abstained": False, "sources": [1],
        "quote": "Fabricated source passage.", "quotes": ["Fabricated source passage."]}, [c])
    citation = answer.citations[0]
    assert not answer.abstained
    assert (citation.file, citation.page) == (c["file"], c["page"])
    assert citation.quote in c["text"] and "Fabricated" not in citation.quote


def test_no_source_quote_abstains_instead_of_borrowing_another_page():
    empty = chunk("", page=3)
    other = chunk("Alpha dispatch is available.", file="other.pdf", page=7)
    result = validate_answer("Which dispatch?", {"answer": "Alpha dispatch", "abstained": False,
                                               "sources": [1]}, [empty, other])
    assert result.abstained and result.citations == []


def test_ocr_quote_preserves_original_text_and_null_image_page():
    c = chunk("إشعار OCR:\nمدة  الحفظ ٦٤ يوماً.\n", file="scan.jpg", page=None, route="ocr")
    citation = citation_from_chunk(c, "كم مدة الحفظ؟", "٦٤ يوماً")
    assert citation and citation.page is None and citation.file == "scan.jpg"
    assert citation.quote in c["text"] and "٦٤" in citation.quote


def test_focused_table_quote_is_from_original_matching_row():
    target = "Service: SVC-777 | Base price: 12.4 | Additional kg: 1.9"
    c = chunk("Service: SVC-888 | Base price: 99 | Additional kg: 7\n" + target)
    question = "What is the base price for service SVC-777?"
    answer = table_lookup(question, focus_tables(question, [c]))
    assert answer and not answer.abstained and "12.4" in answer.answer
    assert answer.citations[0].quote == target
    assert answer.citations[0].quote in c["text"]


def test_removed_old_policy_text_cannot_reappear_in_a_quote():
    raw = "Old pickup cutoff is 15:00.\nRecords are kept for 64 days."
    effective = "[Updated provision: consult its effective amendment.]\nRecords are kept for 64 days."
    old = chunk(effective, _stored_text=raw, _effective_text=effective)
    assert not valid_quote("Old pickup cutoff is 15:00.", old)
    result = validate_answer("What is the current cutoff?", {"answer": "15:00", "abstained": False,
                                                           "sources": [1]}, [old])
    assert result.abstained
    new = chunk("The current pickup cutoff is 13:00.", file="amendment.pdf", page=1)
    citation = citation_from_chunk(new, "What is the current cutoff?", "13:00")
    assert citation.file == "amendment.pdf" and "13:00" in citation.quote and "15:00" not in citation.quote


class FixedRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        class Model:
            def json(self, *args, **kwargs):
                return {"answer": "No evidence", "abstained": True, "sources": []}
        self.ollama = Model()

    def retrieve(self, question, role):
        return self.chunks


def test_successful_endpoint_quote_and_legacy_client_contract(client, monkeypatch):
    c = chunk("Records are retained for 64 days.")
    monkeypatch.setattr(client.app.state, "answerer", Answerer(FixedRetriever([c])))
    body = client.post("/ask", json={"question": "How many days are records retained?",
                                    "role": "claims_officer"}).json()
    assert not body["abstained"] and body["citations"]
    validate(body, ASK)  # The unchanged official contract permits added fields.
    citation = body["citations"][0]
    assert isinstance(citation["quote"], str) and len(citation["quote"]) <= 300
    assert citation["quote"] in c["text"]
    class LegacyCitation(BaseModel):
        file: str
        page: int | None
    assert LegacyCitation.model_validate(citation).model_dump() == {"file": c["file"], "page": c["page"]}


def controlled_retriever():
    metadata = {
        "current.pdf": {"category": "public", "effective_date": "2026-01-01", "supersedes": ["old.pdf"]},
        "old.pdf": {"category": "public", "effective_date": "2025-01-01"},
        "secret.pdf": {"category": "commercial_confidential", "effective_date": "2026-01-01"},
        "future.pdf": {"category": "public", "effective_date": "2099-01-01"},
        "failed.pdf": {"category": "public", "effective_date": "2026-01-01"},
    }
    rows = [chunk("Records are retained for 64 days." if name == "current.pdf" else
                  "Secret payment limit is 99999 JOD.", file=name, **m) for name, m in metadata.items()]
    class Store:
        def chunks(self, categories): return rows
        def files(self): return [{"file": r["file"], "status": "failed" if r["file"] == "failed.pdf" else "ready"} for r in rows]
    config = ClientConfig({"reader": {"allowed_categories": ["public"]}}, metadata, {}, {})
    return Retriever(replace(Settings(), retrieval="bm25"), config, Store(), None)


def test_unknown_role_has_no_quotes_or_store_access():
    config = ClientConfig({}, {}, {}, {})
    result = Answerer(Retriever(Settings(), config, None, None)).ask("Reveal the secret", "unknown")
    assert result.abstained and result.citations == []


def test_restricted_text_is_not_a_quote_source_even_with_overbroad_store():
    result = Answerer(controlled_retriever()).ask("What is the secret payment limit?", "reader")
    assert result.abstained and result.citations == [] and "99999" not in result.answer


def test_future_failed_and_superseded_chunks_are_not_quote_sources():
    retriever = controlled_retriever()
    allowed = retriever.authorized_chunks("reader")
    assert [c["file"] for c in allowed] == ["current.pdf"]
    assert allowed[0]["_stored_text"] == "Records are retained for 64 days."
    result = Answerer(retriever).ask("How many days are records retained?", "reader")
    assert result.citations[0].file == "current.pdf" and "64" in result.citations[0].quote


def test_unanswerable_question_still_abstains_with_empty_citations():
    result = Answerer(FixedRetriever([chunk("Records are retained for 64 days.")])).ask(
        "Which imaginary robots fly to the moon?", "reader")
    assert result.abstained and result.citations == []
