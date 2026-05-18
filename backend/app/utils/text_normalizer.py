import re

from app.utils.slang_dict import CONTRACTION_MAP, SLANG_MAP


WHITESPACE_RE = re.compile(r"\s+")
HTML_RE = re.compile(r"<[^>]+>")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
NON_TEXT_RE = re.compile(r"[^a-z0-9\s.!?'-]")
REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")
CHINESE_TEXT_RE = re.compile(r"[^0-9a-zA-Z\u4e00-\u9fff\s，。！？、；：,.!?'\-]")


def contains_cjk(text: str) -> bool:
    return any("\u4e00" <= char <= "\u9fff" for char in text)


def normalize_review_text(text: str) -> str:
    normalized = text.lower().strip()
    normalized = HTML_RE.sub(" ", normalized)
    normalized = URL_RE.sub(" ", normalized)

    if contains_cjk(normalized):
        normalized = CHINESE_TEXT_RE.sub(" ", normalized)
        normalized = normalized.replace("&hellip", " ")
        normalized = normalized.replace("nbsp", " ")
        return WHITESPACE_RE.sub(" ", normalized).strip()

    for source, target in CONTRACTION_MAP.items():
        normalized = normalized.replace(source, target)

    words = []
    for token in normalized.split():
        cleaned_token = NON_TEXT_RE.sub("", token)
        cleaned_token = REPEATED_CHAR_RE.sub(r"\1\1", cleaned_token)
        cleaned_token = SLANG_MAP.get(cleaned_token, cleaned_token)
        if cleaned_token:
            words.append(cleaned_token)

    return WHITESPACE_RE.sub(" ", " ".join(words)).strip()
