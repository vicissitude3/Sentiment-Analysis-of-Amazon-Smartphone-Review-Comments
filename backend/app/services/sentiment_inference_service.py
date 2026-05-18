from __future__ import annotations

from dataclasses import dataclass
import json
import pickle

from app.core.config import settings
from app.services.text_preprocess_service import TextPreprocessService
from app.utils.text_scoring import score_sentiment_text


@dataclass
class SentimentPrediction:
    cleaned_text: str
    label: str
    confidence: float
    probabilities: list[dict[str, float | str]]
    model_type: str
    model_name: str
    figure_urls: dict[str, str]


class SentimentInferenceService:
    def __init__(self) -> None:
        self._model_cache: dict[str, tuple[object | None, object | None]] = {}
        self._metrics_cache: dict[str, dict[str, object]] = {}
        self._model_registry = {
            "english_sgd": {
                "name": "English SGDClassifier",
                "vectorizer_path": settings.model_dir / "english_sgd_vectorizer.pkl",
                "classifier_path": settings.model_dir / "english_sgd_classifier.pkl",
                "metrics_path": settings.log_dir / "english_sgd_train_metrics.json",
                "labels": ["negative", "neutral", "positive"],
            },
            "chinese_sgd": {
                "name": "Chinese SGDClassifier",
                "vectorizer_path": settings.model_dir / "chinese_sgd_vectorizer.pkl",
                "classifier_path": settings.model_dir / "chinese_sgd_classifier.pkl",
                "metrics_path": settings.log_dir / "chinese_sgd_train_metrics.json",
                "labels": ["negative", "neutral", "positive"],
            },
        }

    def predict(self, text: str, model_type: str) -> SentimentPrediction:
        model_config = self._model_registry[model_type]
        cleaned_text = TextPreprocessService.clean_text(text)
        if not cleaned_text:
            return SentimentPrediction(
                cleaned_text="",
                label="neutral",
                confidence=0.0,
                probabilities=self._build_probability_list(
                    {"negative": 0.2, "neutral": 0.6, "positive": 0.2}
                ),
                model_type=model_type,
                model_name=str(model_config["name"]),
                figure_urls=self._build_figure_urls(model_type),
            )

        vectorizer, classifier = self._lazy_load_model(model_type)
        if vectorizer is None or classifier is None:
            return self._predict_with_rules(cleaned_text, model_type)

        vector = vectorizer.transform([cleaned_text])
        probabilities = classifier.predict_proba(vector)[0]
        classifier_labels = list(classifier.classes_)
        probability_map = {
            label: round(float(probability), 4)
            for label, probability in zip(classifier_labels, probabilities, strict=True)
        }
        if model_type == "chinese_sgd":
            probability_map = self._convert_chinese_binary_to_three_class(probability_map, model_type)
        predicted_label = max(probability_map, key=probability_map.get)
        return SentimentPrediction(
            cleaned_text=cleaned_text,
            label=predicted_label,
            confidence=probability_map[predicted_label],
            probabilities=self._build_probability_list(probability_map),
            model_type=model_type,
            model_name=str(model_config["name"]),
            figure_urls=self._build_figure_urls(model_type),
        )

    def _lazy_load_model(self, model_type: str) -> tuple[object | None, object | None]:
        if model_type in self._model_cache:
            return self._model_cache[model_type]

        model_config = self._model_registry[model_type]
        vectorizer_path = model_config["vectorizer_path"]
        classifier_path = model_config["classifier_path"]
        if not vectorizer_path.exists() or not classifier_path.exists():
            self._model_cache[model_type] = (None, None)
            return self._model_cache[model_type]

        with vectorizer_path.open("rb") as file_obj:
            vectorizer = pickle.load(file_obj)
        with classifier_path.open("rb") as file_obj:
            classifier = pickle.load(file_obj)
        self._model_cache[model_type] = (vectorizer, classifier)
        return self._model_cache[model_type]

    def _predict_with_rules(self, cleaned_text: str, model_type: str) -> SentimentPrediction:
        model_config = self._model_registry[model_type]
        score = score_sentiment_text(cleaned_text)
        if score > 0:
            probability_map = {"negative": 0.12, "neutral": 0.18, "positive": 0.70}
            label = "positive"
        elif score < 0:
            probability_map = {"negative": 0.70, "neutral": 0.18, "positive": 0.12}
            label = "negative"
        else:
            probability_map = {"negative": 0.20, "neutral": 0.60, "positive": 0.20}
            label = "neutral"

        return SentimentPrediction(
            cleaned_text=cleaned_text,
            label=label,
            confidence=probability_map[label],
            probabilities=self._build_probability_list(probability_map),
            model_type=model_type,
            model_name=str(model_config["name"]),
            figure_urls=self._build_figure_urls(model_type),
        )

    @staticmethod
    def _build_probability_list(probability_map: dict[str, float]) -> list[dict[str, float | str]]:
        label_order = ["negative", "neutral", "positive"]
        return [
            {"label": label, "probability": round(float(probability_map.get(label, 0.0)), 4)}
            for label in label_order
        ]

    def _build_figure_urls(self, model_type: str) -> dict[str, str]:
        metrics_payload = self._load_metrics(model_type)
        figure_files = metrics_payload.get("figure_files", {}) if metrics_payload else {}
        return {
            key: f"/figures/{filename}"
            for key, filename in figure_files.items()
            if isinstance(filename, str) and filename
        }

    def _load_metrics(self, model_type: str) -> dict[str, object]:
        if model_type in self._metrics_cache:
            return self._metrics_cache[model_type]

        metrics_path = self._model_registry[model_type]["metrics_path"]
        if not metrics_path.exists():
            self._metrics_cache[model_type] = {}
            return self._metrics_cache[model_type]

        self._metrics_cache[model_type] = json.loads(metrics_path.read_text(encoding="utf-8"))
        return self._metrics_cache[model_type]

    def _convert_chinese_binary_to_three_class(
        self,
        probability_map: dict[str, float],
        model_type: str,
    ) -> dict[str, float]:
        metrics_payload = self._load_metrics(model_type)
        neutral_config = metrics_payload.get("neutral_config", {}) if metrics_payload else {}
        margin_threshold = float(neutral_config.get("margin_threshold") or 0.18)
        min_confidence = float(neutral_config.get("min_confidence") or 0.60)
        positive_probability = float(probability_map.get("positive", 0.5))
        negative_probability = float(probability_map.get("negative", 0.5))
        margin = abs(positive_probability - negative_probability)
        max_probability = max(positive_probability, negative_probability)

        if margin < margin_threshold or max_probability < min_confidence:
            neutral_probability = round(max(0.34, 1.0 - max_probability), 4)
            shared_probability = round(max((1.0 - neutral_probability) / 2, 0.0), 4)
            return {
                "negative": shared_probability,
                "neutral": neutral_probability,
                "positive": shared_probability,
            }

        return {
            "negative": round(negative_probability, 4),
            "neutral": round(max(0.0, 1.0 - negative_probability - positive_probability), 4),
            "positive": round(positive_probability, 4),
        }
