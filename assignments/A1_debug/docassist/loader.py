"""Load the Markdown and text documents plus their catalog entry (category, dates)."""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import config

_ARABIC = re.compile(r"[\u0600-\u06FF\uFB50-\uFDFF\uFE70-\uFEFF]")   # incl. presentation forms
_LATIN = re.compile(r"[A-Za-z]")


@dataclass
class Document:
    file: str
    title: str
    text: str
    lang: str
    category: str
    effective_date: str = ""
    supersedes: list = field(default_factory=list)


def detect_lang(text: str) -> str:
    ar, la = len(_ARABIC.findall(text)), len(_LATIN.findall(text))
    return "ar" if ar > 0 and ar >= 0.3 * (ar + la) else "en"


def load_catalog(path: Path = None) -> dict:
    path = path or config.CATALOG_FILE
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_roles(path: Path = None) -> dict:
    """role -> list of document categories the role may read."""
    path = path or config.ROLES_FILE
    return json.loads(Path(path).read_text(encoding="utf-8"))["roles"]


def load_documents(folder: Path = None, catalog: dict = None) -> list[Document]:
    folder = Path(folder or config.DOCS_DIR)
    catalog = catalog if catalog is not None else load_catalog()
    docs = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in (".md", ".txt"):
            continue
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n").strip()
        entry = catalog.get(path.name)
        if entry is None:
            # Unknown documents are treated as the most restricted category.
            print(f"[load] {path.name} is not in the catalog: indexed as 'restricted'")
            entry = {"category": "restricted"}
        first = text.splitlines()[0] if text else path.stem
        docs.append(Document(
            file=path.name,
            title=entry.get("title") or first.lstrip("# ").strip(),
            text=text,
            lang=detect_lang(text),
            category=entry["category"],
            effective_date=entry.get("effective_date", ""),
            supersedes=entry.get("supersedes", []),
        ))
    return docs
