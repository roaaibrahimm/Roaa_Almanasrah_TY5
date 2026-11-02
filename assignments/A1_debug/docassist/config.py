"""Central settings. Every value can be overridden with an environment variable."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _env(name, default):
    value = os.getenv(name)
    return value if value not in (None, "") else default


OLLAMA_URL = _env("OLLAMA_URL", "http://localhost:11434").rstrip("/")
EMBED_MODEL = _env("EMBED_MODEL", "qwen3-embedding:0.6b")   # 1024 dims, multilingual
CHAT_MODEL = _env("CHAT_MODEL", "qwen2.5:1.5b")             # Tier A laptops: qwen2.5:3b

# qwen3-embedding is trained with an instruction in front of the QUERY only.
# Documents are embedded as plain text.
QUERY_INSTRUCTION = ("Instruct: Given a question from an employee of a water utility, retrieve the "
                     "passage of the company documents that answers the question\nQuery: ")

DOCS_DIR = Path(_env("DOCS_DIR", str(ROOT / "data" / "docs")))
CATALOG_FILE = Path(_env("CATALOG_FILE", str(ROOT / "data" / "documents.json")))
ROLES_FILE = Path(_env("ROLES_FILE", str(ROOT / "data" / "roles.json")))
CACHE_DIR = Path(_env("CACHE_DIR", str(ROOT / ".cache")))

CHUNK_SIZE = int(_env("CHUNK_SIZE", "700"))         # characters
CHUNK_OVERLAP = int(_env("CHUNK_OVERLAP", "200"))   # carry the last block if it is this short
TOP_K = int(_env("TOP_K", "5"))                     # chunks given to the LLM
CANDIDATES = int(_env("CANDIDATES", "10"))          # per retriever, before fusion
RRF_K = 60
MIN_SIMILARITY = float(_env("MIN_SIMILARITY", "0.55"))  # cosine; below this we do not answer
TEMPERATURE = 0.1
MAX_ANSWER_TOKENS = 300

NO_ANSWER = "I do not know based on the documents available to your role."
