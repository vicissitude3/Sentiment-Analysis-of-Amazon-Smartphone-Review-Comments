from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from app.services.text_preprocess_service import TextPreprocessService


@dataclass
class ChineseDatasetSummary:
    train_size: int
    test_size: int
    train_distribution: dict[str, int]
    test_distribution: dict[str, int]


class ChineseDatasetService:
    def __init__(self, dataset_dir: Path) -> None:
        self.dataset_dir = dataset_dir
        self.train_path = dataset_dir / "train.csv"
        self.test_path = dataset_dir / "test.csv"

    def build_training_dataframe(self) -> pd.DataFrame:
        train_frame = self._read_split(self.train_path, dataset_split="train")
        test_frame = self._read_split(self.test_path, dataset_split="test")
        return pd.concat([train_frame, test_frame], ignore_index=True)

    def build_summary(self) -> ChineseDatasetSummary:
        train_frame = self._read_split(self.train_path, dataset_split="train")
        test_frame = self._read_split(self.test_path, dataset_split="test")
        return ChineseDatasetSummary(
            train_size=int(len(train_frame)),
            test_size=int(len(test_frame)),
            train_distribution=train_frame["sentiment_label"].value_counts().to_dict(),
            test_distribution=test_frame["sentiment_label"].value_counts().to_dict(),
        )

    def _read_split(self, path: Path, dataset_split: str) -> pd.DataFrame:
        dataframe = pd.read_csv(
            path,
            header=None,
            names=["raw_label", "review_text"],
            encoding="utf-8-sig",
        )
        dataframe = dataframe.dropna(subset=["raw_label", "review_text"]).copy()
        dataframe["review_text"] = dataframe["review_text"].astype(str).str.strip()
        dataframe = dataframe[dataframe["review_text"] != ""].copy()
        dataframe["clean_text"] = dataframe["review_text"].map(TextPreprocessService.clean_text)
        dataframe = dataframe[dataframe["clean_text"] != ""].copy()
        dataframe["raw_label"] = dataframe["raw_label"].astype(int)
        dataframe = dataframe[dataframe["raw_label"].isin([-1, 1])].copy()
        dataframe["sentiment_label"] = dataframe["raw_label"].map(self.map_raw_label)
        dataframe["dataset_split"] = dataset_split
        return dataframe.reset_index(drop=True)

    @staticmethod
    def map_raw_label(raw_label: int) -> str:
        return "positive" if int(raw_label) == 1 else "negative"
