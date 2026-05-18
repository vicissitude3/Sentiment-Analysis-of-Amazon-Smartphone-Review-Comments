from __future__ import annotations

import json
import pickle
from dataclasses import asdict, dataclass
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import (
    classification_report,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from sklearn.utils import shuffle

from app.core.config import settings
from app.utils.hybrid_text_vectorizer import HybridTextVectorizer


plt.switch_backend("Agg")
plt.rcParams["axes.unicode_minus"] = False


MODEL_LABELS = {
    "english_sgd": ["negative", "neutral", "positive"],
    "chinese_sgd": ["negative", "positive"],
}

MODEL_CONFIG = {
    "english_sgd": {
        "vectorizer_name": "HybridTextVectorizer",
        "word_max_features": 30_000,
        "char_max_features": 20_000,
        "neutral_margin_threshold": None,
        "neutral_min_confidence": None,
    },
    "chinese_sgd": {
        "vectorizer_name": "HybridTextVectorizer",
        "word_max_features": 20_000,
        "char_max_features": 25_000,
        "neutral_margin_threshold": 0.18,
        "neutral_min_confidence": 0.60,
    },
}


@dataclass
class EpochMetrics:
    epoch: int
    train_loss: float
    val_loss: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    duration_seconds: float
    best_model_saved: bool


class SentimentTrainingService:
    def __init__(self) -> None:
        self.model_dir = settings.model_dir
        self.log_dir = settings.log_dir
        self.figure_dir = settings.figure_dir
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.figure_dir.mkdir(parents=True, exist_ok=True)

    def train(
        self,
        dataframe: pd.DataFrame,
        epochs: int = 50,
        model_key: str = "english_sgd",
    ) -> dict[str, object]:
        labels = MODEL_LABELS[model_key]
        model_config = MODEL_CONFIG[model_key]
        dataset = dataframe[dataframe["clean_text"].astype(str).str.strip() != ""].copy()
        x_train, x_val, y_train, y_val = train_test_split(
            dataset["clean_text"],
            dataset["sentiment_label"],
            test_size=0.2,
            random_state=42,
            stratify=dataset["sentiment_label"],
        )

        vectorizer = HybridTextVectorizer()
        x_train_vec = vectorizer.fit_transform(x_train)
        x_val_vec = vectorizer.transform(x_val)
        class_weights = compute_class_weight(
            class_weight="balanced",
            classes=np.asarray(labels),
            y=y_train.to_numpy(),
        )
        class_weight_map = {
            label: float(weight)
            for label, weight in zip(labels, class_weights, strict=True)
        }

        classifier = SGDClassifier(
            loss="log_loss",
            random_state=42,
            alpha=5e-6,
            penalty="l2",
            class_weight=class_weight_map,
            learning_rate="optimal",
            average=True,
        )

        epoch_logs: list[EpochMetrics] = []
        best_f1 = -1.0
        best_epoch = 1
        best_predictions = None
        best_report = None

        for epoch in range(1, epochs + 1):
            epoch_start = perf_counter()
            shuffled_x, shuffled_y = shuffle(x_train_vec, y_train, random_state=42 + epoch)
            classifier.partial_fit(shuffled_x, shuffled_y, classes=labels)

            train_proba = classifier.predict_proba(x_train_vec)
            val_proba = classifier.predict_proba(x_val_vec)
            train_pred = classifier.predict(x_train_vec)
            val_pred = classifier.predict(x_val_vec)

            train_loss = self._multiclass_log_loss(y_train.tolist(), train_proba, labels)
            val_loss = self._multiclass_log_loss(y_val.tolist(), val_proba, labels)
            accuracy = accuracy_score(y_val, val_pred)
            precision = precision_score(y_val, val_pred, average="macro", zero_division=0)
            recall = recall_score(y_val, val_pred, average="macro", zero_division=0)
            f1 = f1_score(y_val, val_pred, average="macro", zero_division=0)

            best_model_saved = False
            if f1 > best_f1:
                best_f1 = f1
                best_epoch = epoch
                best_model_saved = True
                best_predictions = val_pred
                best_report = classification_report(
                    y_val,
                    val_pred,
                    labels=labels,
                    output_dict=True,
                    zero_division=0,
                )
                self._save_model(vectorizer, classifier, model_key)

            duration_seconds = perf_counter() - epoch_start
            metrics = EpochMetrics(
                epoch=epoch,
                train_loss=train_loss,
                val_loss=val_loss,
                accuracy=accuracy,
                precision=precision,
                recall=recall,
                f1=f1,
                duration_seconds=duration_seconds,
                best_model_saved=best_model_saved,
            )
            epoch_logs.append(metrics)
            print(
                f"model={model_key} epoch={epoch} train_loss={train_loss:.4f} val_loss={val_loss:.4f} "
                f"accuracy={accuracy:.4f} precision={precision:.4f} recall={recall:.4f} "
                f"f1={f1:.4f} duration={duration_seconds:.2f}s "
                f"{'best_model_saved=true' if best_model_saved else ''}",
                flush=True,
            )

        if best_predictions is None:
            best_predictions = classifier.predict(x_val_vec)
            self._save_model(vectorizer, classifier, model_key)

        metrics_payload = {
            "model_key": model_key,
            "train_size": int(len(x_train)),
            "val_size": int(len(x_val)),
            "labels": labels,
            "train_label_distribution": y_train.value_counts().reindex(labels, fill_value=0).to_dict(),
            "val_label_distribution": y_val.value_counts().reindex(labels, fill_value=0).to_dict(),
            "epochs": [asdict(item) for item in epoch_logs],
            "best_f1": best_f1,
            "best_epoch": best_epoch,
            "best_epoch_report": best_report,
            "feature_config": {
                "word_ngrams": [1, 2],
                "char_ngrams": [3, 5],
                "word_max_features": model_config["word_max_features"],
                "char_max_features": model_config["char_max_features"],
                "extra_dense_features": [
                    "log_token_count",
                    "unique_ratio",
                    "positive_count",
                    "negative_count",
                    "negation_count",
                    "contrast_count",
                    "aspect_hit_count",
                    "positive_ratio",
                    "negative_ratio",
                    "sentiment_balance",
                ],
                "classifier": "SGDClassifier(log_loss, class_weight=computed_balanced_weights, average=True)",
                "vectorizer_name": model_config["vectorizer_name"],
                "class_weight_map": class_weight_map,
            },
            "neutral_config": {
                "margin_threshold": model_config["neutral_margin_threshold"],
                "min_confidence": model_config["neutral_min_confidence"],
            },
        }
        figure_files = self._save_metric_curves(epoch_logs, model_key)
        figure_files["confusion_matrix"] = self._save_confusion_matrix(
            y_val.tolist(),
            list(best_predictions),
            labels,
            model_key,
        )
        metrics_payload["figure_files"] = figure_files
        self._save_metrics(metrics_payload, model_key)

        return metrics_payload

    def _save_model(
        self,
        vectorizer: HybridTextVectorizer,
        classifier: SGDClassifier,
        model_key: str,
    ) -> None:
        with (self.model_dir / f"{model_key}_vectorizer.pkl").open("wb") as file_obj:
            pickle.dump(vectorizer, file_obj)
        with (self.model_dir / f"{model_key}_classifier.pkl").open("wb") as file_obj:
            pickle.dump(classifier, file_obj)

    def _save_metrics(self, metrics_payload: dict[str, object], model_key: str) -> None:
        output_path = self.log_dir / f"{model_key}_train_metrics.json"
        output_path.write_text(json.dumps(metrics_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _save_metric_curves(self, epoch_logs: list[EpochMetrics], model_key: str) -> dict[str, str]:
        epochs = [log.epoch for log in epoch_logs]
        train_losses = [log.train_loss for log in epoch_logs]
        val_losses = [log.val_loss for log in epoch_logs]
        precisions = [log.precision for log in epoch_logs]
        recalls = [log.recall for log in epoch_logs]
        f1_scores = [log.f1 for log in epoch_logs]

        figure_files = {
            "precision": self._save_single_metric_curve(
                epochs=epochs,
                metric_values=precisions,
                ylabel="Precision",
                title=f"{model_key} Precision Curve",
                output_name=f"{model_key}_precision_curve.png",
            ),
            "recall": self._save_single_metric_curve(
                epochs=epochs,
                metric_values=recalls,
                ylabel="Recall",
                title=f"{model_key} Recall Curve",
                output_name=f"{model_key}_recall_curve.png",
            ),
            "f1": self._save_single_metric_curve(
                epochs=epochs,
                metric_values=f1_scores,
                ylabel="F1",
                title=f"{model_key} F1 Curve",
                output_name=f"{model_key}_f1_curve.png",
            ),
        }

        plt.figure(figsize=(10, 6))
        plt.plot(epochs, train_losses, label="Train Loss", linewidth=2)
        plt.plot(epochs, val_losses, label="Validation Loss", linewidth=2)
        plt.xlabel("Epoch")
        plt.ylabel("Loss")
        plt.title(f"{model_key} Loss Curve")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        loss_file = f"{model_key}_loss_curve.png"
        plt.savefig(self.figure_dir / loss_file, dpi=200)
        plt.close()
        figure_files["loss"] = loss_file
        return figure_files

    def _save_single_metric_curve(
        self,
        epochs: list[int],
        metric_values: list[float],
        ylabel: str,
        title: str,
        output_name: str,
    ) -> str:
        plt.figure(figsize=(10, 6))
        plt.plot(epochs, metric_values, linewidth=2)
        plt.xlabel("Epoch")
        plt.ylabel(ylabel)
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.figure_dir / output_name, dpi=200)
        plt.close()
        return output_name

    def _save_confusion_matrix(
        self,
        y_true: list[str],
        y_pred: list[str],
        labels: list[str],
        model_key: str,
    ) -> str:
        matrix = confusion_matrix(y_true, y_pred, labels=labels)
        plt.figure(figsize=(8, 6))
        sns.heatmap(
            matrix,
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=labels,
            yticklabels=labels,
        )
        plt.xlabel("Predicted Label")
        plt.ylabel("True Label")
        plt.title(f"{model_key} Confusion Matrix")
        plt.tight_layout()
        output_name = f"{model_key}_confusion_matrix.png"
        plt.savefig(self.figure_dir / output_name, dpi=200)
        plt.close()
        return output_name

    @staticmethod
    def _multiclass_log_loss(y_true: list[str], probabilities, labels: list[str]) -> float:
        label_index = {label: index for index, label in enumerate(labels)}
        total_loss = 0.0
        epsilon = 1e-15

        for row_index, label in enumerate(y_true):
            probability = max(min(probabilities[row_index][label_index[label]], 1 - epsilon), epsilon)
            total_loss += -float(np.log(probability))

        return total_loss / max(len(y_true), 1)
