"""Search normalization; source text is always retained separately."""
import re
import unicodedata

_FOLD = str.maketrans("أإآٱىةؤئ٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬", "اااايهوي01234567890123456789.,")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(_FOLD).casefold()
    text = re.sub(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06edـ]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z]+[a-z0-9-]*|[0-9]+(?:\.[0-9]+)?|[\u0621-\u064a]+", normalize(text))
    return [w[2:] if w.startswith("ال") and len(w) > 4 else w for w in words]
