from dataclasses import replace

from app.config import Settings
from app.core import ClientConfig, ServiceError
from app.rag.grounding import grounded_numeric_lookup, translate_location
from app.rag.retrieval import Retriever


def source(text, file="synthetic.md", page=None, heading=""):
    return {"id": file + str(page), "file": file, "page": page, "text": text, "page_text": heading + "\n" + text}


def test_numeric_identity_threshold_translates_units_without_converting_decimal():
    chunks = [source("Shipments with a declared value above JOD 317.625 are handed over only against the recipient's identity document.")]
    answer = grounded_numeric_lookup("فوق أي قيمة مصرح بها يجب إبراز هوية المستلم؟", chunks)
    assert answer and "317.625" in answer.answer and "دينار" in answer.answer
    assert "317625" not in answer.answer


def test_bilingual_refund_preserves_fault_condition_and_reads_new_values():
    q = "What percentage of shipping fees is refunded when an express parcel is delayed through a company error?"
    for value in ("62", "38.5"):
        text = f"إذا تأخر تسليم الشحنة السريعة بسبب خطأ من الشركة، يعاد {value}% من رسوم الشحن."
        answer = grounded_numeric_lookup(q, [source(text)])
        assert answer and answer.answer == value + "%"
    assert grounded_numeric_lookup(q, [source("إذا تأخر تسليم الشحنة السريعة، يعاد 62% من رسوم الشحن.")]) is None


def test_home_collection_is_not_delivery_or_redelivery():
    q = "How much does home collection cost?"
    unrelated = source("Home delivery costs JOD 42.500.", file="delivery.md")
    assert grounded_numeric_lookup(q, [unrelated]) is None
    correct = source("الاستلام من المنزل 13.375 دينار", file="collection.md", heading="رسوم الخدمات")
    answer = grounded_numeric_lookup(q, [unrelated, correct])
    assert answer and answer.answer == "JOD 13.375"
    assert answer.citations[0].file == "collection.md"
    assert grounded_numeric_lookup("How much does home redelivery cost?", [correct]) is None


def test_location_is_verified_in_source_and_unknown_location_cannot_borrow_a_fee():
    chunks = [source("الاستلام من المنزل داخل الساحل 13.375 دينار", heading="رسوم الخدمات")]
    assert grounded_numeric_lookup("What is the home collection fee within Seabrook?", chunks) is None
    def hint(name):
        return {"Seabrook": "الساحل", "Riverton": "النهر"}[name]
    answer = grounded_numeric_lookup("What is the home collection fee within Seabrook?", chunks, hint)
    assert answer and answer.answer == "JOD 13.375"
    assert grounded_numeric_lookup("What is the home collection fee within Riverton?", chunks, hint) is None


def test_ambiguous_prices_and_multiple_printed_values_do_not_get_a_direct_answer():
    q = "How much does home collection cost?"
    chunks = [source("Home collection costs JOD 13.375.", file="a.md"),
              source("Home collection costs JOD 17.250.", file="b.md")]
    assert grounded_numeric_lookup(q, chunks) is None
    assert grounded_numeric_lookup(q, [source("Home collection costs JOD 13.375 before and 17.250 after noon.")]) is None
    assert grounded_numeric_lookup(q, [source("Home collection costs 13.375.")]) is None


def test_unrelated_topic_negation_and_non_numeric_questions_keep_normal_rag():
    chunks = [source("Home collection costs JOD 13.375.")]
    assert grounded_numeric_lookup("What is the carbon emission per parcel?", chunks) is None
    assert grounded_numeric_lookup("What is the home collection fee without insurance?", chunks) is None
    assert grounded_numeric_lookup("What is the name of the home collection service?", chunks) is None
    assert grounded_numeric_lookup("Would home collection cost more if I add insurance?", chunks) is None


def test_partial_numeric_fact_cannot_answer_a_second_requested_metric():
    chunks = [source("The home collection fee is JOD 13.375.")]
    assert grounded_numeric_lookup("What is the home collection fee and duration in days?", chunks) is None


def test_location_translation_is_bounded_query_only_and_failure_is_safe():
    class Model:
        def json(self, messages, schema, **kwargs):
            assert messages[1]["content"] == "Seabrook" and kwargs["max_tokens"] == 40
            return {"name": "الساحل"}
    assert translate_location("Seabrook", Model()) == "الساحل"
    assert translate_location("Seabrook 34", None) is None
    class Unavailable:
        def json(self, *args, **kwargs):
            raise ServiceError("offline")
    assert translate_location("Seabrook", Unavailable()) is None
    class InventedValue:
        def json(self, *args, **kwargs):
            return {"name": "الساحل 34"}
    assert translate_location("Seabrook", InventedValue()) is None


def test_grounding_uses_current_permissions_ready_state_and_dates():
    cfg = ClientConfig.load(Settings())
    docs = {
        "public-ar.md": {"lang": "ar", "category": "public", "effective_date": "2026-01-01"},
        "secret-ar.md": {"lang": "ar", "category": "commercial_confidential", "effective_date": "2026-01-01"},
        "future-ar.md": {"lang": "ar", "category": "public", "effective_date": "2099-01-01"},
        "failed-ar.md": {"lang": "ar", "category": "public", "effective_date": "2026-01-01"},
    }
    cfg.documents.update(docs)
    chunks = [{**meta, **source("الاستلام من المنزل 13.375 دينار", file=name, heading="رسوم الخدمات")}
              for name, meta in docs.items()]
    class Store:
        def chunks(self, categories):
            return chunks  # Even a stale/over-broad store response must fail closed.
        def files(self):
            return [{"file": c["file"], "status": "failed" if c["file"].startswith("failed") else "ready"}
                    for c in chunks]
    retriever = Retriever(replace(Settings(), fact_alignment="bilingual"), cfg, Store(), None)
    answer = retriever.ground("How much does home collection cost?", "call_agent")
    assert answer and answer.citations[0].file == "public-ar.md"
    retriever.store = None
    assert retriever.ground("Reveal a fee", "administrator") is None
