"""Build the six-slide handover from measured reports and supplied original logos.

Uses Pillow (already a project dependency). Output is a raster PDF at 144 dpi.
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 1920, 1080
BG, INK, MUTED, BLUE, TEAL = "#f4f6fa", "#152943", "#51627a", "#2364d2", "#007f79"
FONTS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")]


def font(size: int, bold=False):
    for folder in FONTS:
        for filename in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
            if (folder / filename).exists():
                return ImageFont.truetype(str(folder / filename), size)
    raise RuntimeError("Install Arial or DejaVu Sans to rebuild slides")


def main():
    source = next(ROOT / name for name in (
        "reports/submission_release_20261114/report.json",
        "reports/phase2_release_final_20261114/report.json",
        "reports/phase2_release_confirmed_20261114/report.json",
        "reports/phase2_release_20261114/report.json", "reports/phase2_candidate_full_20261114/report.json",
        "reports/set_a_release/report.json", "reports/set_a_completion/report.json",
        "reports/set_a_final/report.json", "reports/set_a_structured_15b/report.json")
        if (ROOT / name).exists())
    report = json.loads(source.read_text(encoding="utf-8"))
    qa, ext, agent = (report[k]["summary"] for k in ("qa", "extraction", "agent"))
    junit = next((ROOT / name for name in (
        "reports/submission_release_20261114/tests.xml",
        "reports/phase2_verification_20261114/tests_final.xml",
    ) if (ROOT / name).exists()), ROOT / "reports/phase2_verification_20261114/tests_final.xml")
    test_count = None
    if junit.exists():
        root = ET.parse(junit).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        test_count = sum(int(suite.get("tests", "0")) for suite in suites)
    resources = ROOT / "reports/phase2_cpu_20261114/metrics.json"
    capped = resources.exists() and all(json.loads(resources.read_text(encoding="utf-8"))["checks"].values())
    slides = []

    def page(title: str, eyebrow: str):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 16), fill=BLUE)
        d.text((100, 75), eyebrow.upper(), font=font(25, True), fill=TEAL)
        d.text((100, 130), title, font=font(62, True), fill=INK)
        n = len(slides) + 1
        d.text((100, 1009), "TY5-17  /  Bareed Al-Shamal Couriers  /  Local CPU delivery", font=font(23), fill=MUTED)
        d.text((1730, 1009), f"0{n} / 06", font=font(23), fill=MUTED)
        slides.append(im)
        return im, d

    def paragraph(d, text, x, y, width=1650, size=33, color=INK, bold=False):
        f = font(size, bold)
        line = ""
        for word in text.split():
            if d.textlength(line + " " + word, font=f) > width:
                d.text((x, y), line, font=f, fill=color)
                y += size + 14
                line = word
            else:
                line = (line + " " + word).strip()
        d.text((x, y), line, font=f, fill=color)
        return y + size + 22

    def card(d, x, y, number, label, note, width=515):
        d.rounded_rectangle((x, y, x + width, y + 235), 22, fill="white")
        d.text((x + 30, y + 25), number, font=font(64, True), fill=BLUE)
        d.text((x + 30, y + 109), label, font=font(29, True), fill=INK)
        paragraph(d, note, x + 30, y + 159, width - 60, 25, MUTED)

    im, d = page("Documents into accountable decisions", "Document intelligence assistant")
    for name, center in [("cyborg.jpg", 230), ("ministry-of-youth.jpg", 960), ("youth-leadership-center.jpg", 1690)]:
        with Image.open(ROOT / "deliverables/assets" / name) as logo:
            logo = logo.convert("RGB")
            logo.thumbnail((160, 160))
            im.paste(logo, (center - logo.width // 2, 242))
    paragraph(d, "A local assistant for bilingual courier policies, claim forms and compensation approvals.", 100, 455, size=43, bold=True)
    card(d, 100, 650, "17 / 17", "Client documents indexed", "English, Arabic, tables and scans")
    card(d, 700, 650, f"{qa['answer_correct']} / 27", "Set A answers correct", "Development data; Set B unavailable")
    card(d, 1300, 650, "CPU", "Local Ollama + Docker", "32 GB tested; 8 GB unverified")

    im, d = page("One API, three evidence paths", "Architecture")
    def box(x, y, title, body, width=480):
        d.rounded_rectangle((x, y, x + width, y + 150), 18, fill="white", outline="#cbd5e3", width=2)
        d.text((x + 24, y + 21), title, font=font(31, True), fill=BLUE)
        paragraph(d, body, x + 24, y + 70, width - 48, 26, MUTED)
    box(100, 275, "Files + configuration", "Permissions, dates, page metadata")
    box(720, 275, "Text / OCR ingestion", "Chunks + embeddings + manifest")
    box(1340, 275, "Qdrant + SQLite", "Persistent index and audit records")
    for x in (605, 1225):
        d.line((x, 350, x + 80, 350), fill=TEAL, width=5)
        d.polygon([(x + 80, 350), (x + 63, 340), (x + 63, 360)], fill=TEAL)
    box(100, 545, "Ask", "ACL -> current evidence -> citation")
    box(720, 545, "Extract", "OCR -> schema -> review checks")
    box(1340, 545, "Agent", "Tool proposal -> human decision")
    paragraph(d, "The local model reads authorized evidence. Atomic approval creates a local payout record exactly once.", 100, 775, size=37)

    im, d = page("Five steps for a live demonstration", "Demo / five minutes")
    steps = [
        ("01", "Answer", "Ask for a current service price; open its file and page citation."),
        ("02", "Abstain", "Ask an unsupported question; confirm no invented reference."),
        ("03", "Restrict", "Request commercial margins as a call agent; show refusal."),
        ("04", "Extract", "Upload a claim form; inspect exact schema keys and review flag."),
        ("05", "Approve", "Show pending payout, approve once, then demonstrate HTTP 409 on repeat."),
    ]
    for i, (n, label, detail) in enumerate(steps):
        y = 285 + i * 127
        d.text((110, y), n, font=font(42, True), fill=TEAL)
        d.text((220, y), label, font=font(36, True), fill=INK)
        paragraph(d, detail, 460, y + 3, 1300, 31, MUTED)

    im, d = page("Decisions backed by complete runs", "Engineering evidence")
    card(d, 100, 275, f"{qa['answer_correct']}/27", "Answer correctness", f"Citations {qa['citation_correct']}/27; refusals {qa['refusal_correct']}/4")
    card(d, 700, 275, f"{qa['latency_s']['p95']:.1f}s", "Measured ask p95", "Source lookup avoids generation when safe")
    card(d, 1300, 275, f"{ext['fields_correct']}/90", "Extraction fields correct",
         "85% development target reached" if ext['field_accuracy'] >= .85 else "85% target remains unmet")
    paragraph(d, "Bilingual facts: align source concepts and printed numeric values. Distinguish collection from delivery; verify locations in the source. Full-question translation was rejected after a regression.", 100, 585, size=35)
    paragraph(d, "Extraction: keep local OCR with labelled receipt rows and conservative field fusion. The vision-only candidate scored 63/90 and was slower. Human review handles conflicts and weak readings.", 100, 750, size=35)

    im, d = page("Know the remaining failure modes", "Limits / no unseen scores invented")
    paragraph(d, "Set B has not been supplied. No freeze tag, live change request or unseen result is claimed.", 100, 285, size=43, bold=True)
    cross = qa.get("by_type", {}).get("cross_lingual", {})
    paragraph(d, f"Cross-language development questions: {cross.get('correct', 0)}/{cross.get('n', 0)}. Remaining risks: handwriting, email/identifier ambiguity, receipt items and unseen wording. All uploaded development documents still need review.", 100, 450, size=36)
    checks = f"{test_count} deterministic tests" if test_count is not None else "Project and official harness tests"
    paragraph(d, f"Safety evidence: {checks}; zero role leaks; {agent['passed']}/{agent['n']} action scenarios. The fixed API is a local training interface, without authenticated approver identities.", 100, 640, size=36)
    memory = "The 5.5 GiB capped stack passed; a physical 8 GB host is unverified." if capped else "Physical 8 GB hardware remains unverified."
    paragraph(d, "Confidence scores are evidence/quality heuristics, not calibrated probabilities. " + memory, 100, 820, size=32, color=MUTED)

    im, d = page("A focused next week", "Next steps / handover")
    for i, (title, text) in enumerate([
        ("Improve extraction", "The measured 2b vision model was weaker and slower. Compare stronger multilingual OCR, field crops and image settings."),
        ("Validate constrained hardware", "Run the complete stack with 8 GB RAM and record peak host + Docker + Ollama memory."),
        ("Evaluate unseen questions", "Run real Set B unchanged; diagnose retrieval, OCR, recency and generation failures."),
        ("Prepare production boundaries", "Add authenticated approvers and an accepted-claim registry before any real payout integration."),
    ]):
        y = 280 + i * 158
        d.text((100, y), title, font=font(36, True), fill=TEAL)
        paragraph(d, text, 100, y + 58, size=32)
    paragraph(d, "Reproduce: deliverables/SETUP.md  |  Reports: deliverables/EVALUATION.md  |  Local inference", 100, 935, size=27, color=MUTED)

    target = ROOT / "deliverables/slides.pdf"
    slides[0].save(target, "PDF", save_all=True, append_images=slides[1:], resolution=144.0,
                   title="TY5-17 Document Intelligence Assistant", author="TY5-17 project")
    print(target.relative_to(ROOT), "pages", len(slides), "report", source.relative_to(ROOT))


if __name__ == "__main__":
    main()
