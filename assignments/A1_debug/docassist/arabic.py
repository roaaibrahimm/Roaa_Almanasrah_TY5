"""Arabic text normalisation and tokenisation for keyword search.

The same Arabic word can be written in several ways (with or without hamza,
taa marbuta or haa, with or without diacritics). Keyword search only matches
identical tokens, so documents and queries must go through the SAME function.
The text shown to the user and to the LLM is never normalised.
"""
import re
import unicodedata

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670]")
_ALEF = re.compile(r"[\u0622\u0623\u0625\u0671]")
_TOKEN = re.compile(r"[\w]+", re.UNICODE)
_AR_LETTER = re.compile(r"[\u0621-\u064A]")
_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")

STOPWORDS = {
    # English
    "the", "a", "an", "of", "to", "in", "on", "for", "is", "are", "and", "or", "be", "by",
    "what", "how", "many", "much", "which", "who", "when", "can", "do", "does", "i", "my",
    "it", "at", "with", "from", "as", "this", "that", "per", "there", "if", "we", "our",
    # Arabic (already normalised)
    "في", "من", "علي", "الي", "عن", "مع", "او", "و", "ثم", "هذا", "هذه", "ما", "هو", "هي",
    "هل", "كم", "التي", "الذي", "ان", "قد", "لا", "كل", "اي", "يجب", "خلال",
}


def normalize_arabic(text: str) -> str:
    """Character level normalisation. Safe for English text (it is left unchanged)."""
    text = unicodedata.normalize("NFKC", text)        # presentation forms and ligatures -> letters
    text = text.translate(_DIGITS)
    text = _DIACRITICS.sub("", text)
    text = text.replace("\u0640", "")                  # tatweel
    text = _ALEF.sub("\u0627", text)                    # alef variants -> bare alef
    text = text.replace("\u0649", "\u064A")             # alef maqsura -> yaa
    text = text.replace("\u0629", "\u0647")             # taa marbuta -> haa
    return text


def _stem(token: str) -> str:
    for p in _PREFIXES:
        if token.startswith(p) and len(token) - len(p) >= 3:
            return token[len(p):]
    return token


def tokenize(text: str) -> list[str]:
    """Lower case tokens for BM25. Expects text that is already normalised."""
    out = []
    for tok in _TOKEN.findall(text.lower()):
        if tok in STOPWORDS:
            continue
        if _AR_LETTER.search(tok):
            tok = _stem(tok)
        out.append(tok)
    return out
