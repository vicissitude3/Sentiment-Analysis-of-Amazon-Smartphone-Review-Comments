import re

from app.utils.sentiment_lexicon import NEGATION_WORDS, NEGATIVE_WORDS, POSITIVE_WORDS


TOKEN_RE = re.compile(r"[a-z0-9']+|[\u4e00-\u9fff]+")
SENTENCE_RE = re.compile(r"[.!?。！？；;]+")


def tokenize_text(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def split_sentences(text: str) -> list[str]:
    sentences = [sentence.strip() for sentence in SENTENCE_RE.split(text) if sentence.strip()]
    return sentences or [text]


def score_sentiment_tokens(tokens: list[str]) -> int:
    score = 0
    negation_window = 0

    for token in tokens:
        if token in NEGATION_WORDS:
            negation_window = 3
            continue

        token_score = 0
        if token in POSITIVE_WORDS:
            token_score = 1
        elif token in NEGATIVE_WORDS:
            token_score = -1

        if token_score != 0 and negation_window > 0:
            token_score *= -1

        score += token_score
        if negation_window > 0:
            negation_window -= 1

    return score


def score_sentiment_text(text: str) -> int:
    return score_sentiment_tokens(tokenize_text(text))
