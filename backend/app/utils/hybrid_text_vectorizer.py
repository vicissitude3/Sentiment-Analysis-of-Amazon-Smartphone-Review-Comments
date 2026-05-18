from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer

from app.utils.aspect_keywords import ASPECT_KEYWORDS
from app.utils.sentiment_lexicon import NEGATION_WORDS, NEGATIVE_WORDS, POSITIVE_WORDS
from app.utils.text_scoring import tokenize_text


CONTRAST_WORDS = {"but", "however", "though", "although", "yet"}


@dataclass
class HybridTextVectorizer:
    word_vectorizer: TfidfVectorizer = field(
        default_factory=lambda: TfidfVectorizer(
            max_features=30_000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.97,
            sublinear_tf=True,
        )
    )
    char_vectorizer: TfidfVectorizer = field(
        default_factory=lambda: TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=2,
            max_features=20_000,
            sublinear_tf=True,
        )
    )

    def fit(self, texts) -> "HybridTextVectorizer":
        text_list = self._to_text_list(texts)
        self.word_vectorizer.fit(text_list)
        self.char_vectorizer.fit(text_list)
        return self

    def transform(self, texts) -> csr_matrix:
        text_list = self._to_text_list(texts)
        word_features = self.word_vectorizer.transform(text_list)
        char_features = self.char_vectorizer.transform(text_list)
        stats_features = self._build_stat_matrix(text_list)
        return hstack([word_features, char_features, stats_features], format="csr")

    def fit_transform(self, texts) -> csr_matrix:
        text_list = self._to_text_list(texts)
        self.fit(text_list)
        return self.transform(text_list)

    @staticmethod
    def _to_text_list(texts) -> list[str]:
        if hasattr(texts, "fillna"):
            return texts.fillna("").astype(str).tolist()
        return [str(text) for text in texts]

    def _build_stat_matrix(self, texts: list[str]) -> csr_matrix:
        rows: list[list[float]] = []

        for text in texts:
            tokens = tokenize_text(text)
            token_count = len(tokens)
            unique_token_count = len(set(tokens))
            positive_count = sum(1 for token in tokens if token in POSITIVE_WORDS)
            negative_count = sum(1 for token in tokens if token in NEGATIVE_WORDS)
            negation_count = sum(1 for token in tokens if token in NEGATION_WORDS)
            contrast_count = sum(1 for token in tokens if token in CONTRAST_WORDS)

            aspect_hit_count = 0
            for keywords in ASPECT_KEYWORDS.values():
                if any(keyword in text for keyword in keywords):
                    aspect_hit_count += 1

            normalized_length = math.log1p(token_count)
            unique_ratio = unique_token_count / max(token_count, 1)
            positive_ratio = positive_count / max(token_count, 1)
            negative_ratio = negative_count / max(token_count, 1)
            sentiment_balance = (positive_count - negative_count) / max(token_count, 1)

            rows.append(
                [
                    normalized_length,
                    unique_ratio,
                    positive_count,
                    negative_count,
                    negation_count,
                    contrast_count,
                    aspect_hit_count,
                    positive_ratio,
                    negative_ratio,
                    sentiment_balance,
                ]
            )

        return csr_matrix(np.asarray(rows, dtype=np.float32))
