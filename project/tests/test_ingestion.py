from dataclasses import replace

from PIL import Image

from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.store import Store
from app.ingestion.chunking import chunk_pages, split_text
from app.ingestion.loaders import Page, load, needs_ocr, page_needs_ocr
from app.ingestion.ocr import OCRResult, preprocess
from app.ingestion.pipeline import Ingestion
from app.text import normalize
from app.ingestion.tables import linearize_tables


class FakeModels:
    def embed(self, texts):
        return [[1., 0., 0.] for _ in texts]


def test_normalization_keeps_source_digits():
    assert normalize("إجــازَة ١٢۳") == "اجازه 123"


def test_mixed_pdf_banner_does_not_hide_scanned_body():
    banner = "Digitally added document header for scanned signed policy."
    assert not needs_ocr(banner)
    assert page_needs_ocr(banner,True)
    assert not page_needs_ocr(banner,False)
    assert not page_needs_ocr("Substantial digital policy text. "*30,True)


def test_deskew_accepts_opencv_line_shapes(monkeypatch):
    import cv2
    import numpy as np
    for shape in ((1, 4), (1, 1, 4)):
        lines = np.array([0, 3, 80, 3], dtype=np.int32).reshape(shape)
        monkeypatch.setattr(cv2, "HoughLinesP", lambda *a, **kw: lines)
        with Image.new("RGB", (100, 100), "white") as source:
            with preprocess(source) as result:
                assert result.size == (100, 100)


def test_clean_preprocessing_retains_content_and_upscales():
    from PIL import ImageDraw
    with Image.new("RGB", (400, 500), "white") as source:
        draw = ImageDraw.Draw(source)
        draw.text((50, 100), "Policy 180", fill="black")
        with preprocess(source, clean=True) as result:
            assert result.width == 1500
            assert result.getextrema() == (0, 255)


def test_table_rows_keep_column_labels_and_wrapped_cells():
    source = "Table 1: Rates\n\n Code        Service        Base price    Additional kg\n ZX-001      Small parcel   3.000         0.750\n             up to 5 kg\n ZX-002      Large parcel   5.000         1.000\n\n3. Conditions\nUnchanged rule"
    text = linearize_tables(source)
    assert "Base price: 3.000" in text
    assert "Additional kg: 0.750" in text
    assert "Small parcel up to 5 kg" in text
    assert "Unchanged rule" in text and "ZX-002" in text


def test_chunks_preserve_pages_and_stable_ids():
    s = replace(Settings(), chunk_size=100, chunk_overlap=10)
    pages = [Page(1, "A" * 180, "text"), Page(2, "B" * 120, "ocr")]
    chunks = chunk_pages("x.pdf", pages, {"category": "public"}, s)
    assert {c["page"] for c in chunks} == {1, 2}
    assert all(not ("A" in c["text"] and "B" in c["text"]) for c in chunks)
    assert chunks == chunk_pages("x.pdf", pages, {"category": "public"}, s)
    assert "".join(split_text("xyz", 100, 10, "structure")) == "xyz"


def test_ocr_routing_and_image_null_page(tmp_path):
    assert needs_ocr("") and not needs_ocr("A readable sentence. " * 5)
    p = tmp_path / "scan.png"
    Image.new("RGB", (30, 30), "white").save(p)
    class FakeOCR:
        def read(self, image):
            return OCRResult("Recovered Arabic ١٨٠", [], .8)
    pages = load(p, Settings(), FakeOCR())
    assert pages[0].number is None and pages[0].route == "ocr"


def test_html_excludes_scripts(tmp_path):
    p = tmp_path / "x.html"
    p.write_text("<h1>Policy</h1><script>secret()</script><p>Rule</p>")
    text = load(p, Settings(), None)[0].text
    assert "Rule" in text and "secret" not in text


def test_reingestion_and_permissions(tmp_path):
    s = replace(Settings(), state_dir=tmp_path, qdrant_url=":memory:")
    cfg = ClientConfig.load(s)
    cfg.documents["x.txt"] = {"category": "commercial_confidential", "lang": "en", "effective_date": "2026-01-01"}
    p = tmp_path / "x.txt"
    p.write_text("Private commercial policy " * 15)
    store = Store(s)
    pipeline = Ingestion(s, cfg, store, FakeModels())
    pipeline.process(p, "x.txt")
    n = len(store.chunks(["commercial_confidential"]))
    pipeline.process(p, "x.txt")
    assert n > 0 and len(store.chunks(["commercial_confidential"])) == n
    assert store.search([1., 0., 0.], ["public"], 5) == []
    assert store.chunks(["public"]) == []
    p.write_text("Changed " * 30)
    pipeline.process(p, "x.txt")
    assert all("Private" not in c["text"] for c in store.chunks(["commercial_confidential"]))
    store.close()


def test_unregistered_file_fails_closed(tmp_path):
    s = replace(Settings(), state_dir=tmp_path, qdrant_url=":memory:")
    store = Store(s)
    p = tmp_path / "unknown.txt"
    p.write_text("Unregistered content")
    Ingestion(s, ClientConfig.load(s), store, FakeModels()).process(p, p.name)
    assert store.files()[0]["status"] == "failed"
    assert store.chunks(["public"]) == []
    store.close()
