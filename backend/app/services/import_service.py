from dataclasses import dataclass
from pathlib import Path
import re

import pandas as pd
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.comment import PhoneComment
from app.models.phone import PhoneDetail
from app.services.text_preprocess_service import TextPreprocessService
from app.utils.aspect_keywords import ASPECT_KEYWORDS
from app.utils.excel_reader import ExcelReader


@dataclass
class ImportSummary:
    brand_count: int
    comment_count: int


class ImportService:
    def __init__(self, db: Session, dataset_path: Path):
        self.db = db
        self.dataset_path = dataset_path

    def import_amazon_reviews(self) -> ImportSummary:
        dataframe = ExcelReader(self.dataset_path).read_reviews()
        dataframe = dataframe.dropna(subset=["brand_name", "review_text"])
        dataframe["brand_name"] = dataframe["brand_name"].astype(str).str.strip()
        dataframe["review_text"] = dataframe["review_text"].astype(str).str.strip()
        dataframe = dataframe[
            (dataframe["brand_name"] != "")
            & (dataframe["review_text"] != "")
        ].copy()
        dataframe["clean_text"] = dataframe["review_text"].map(TextPreprocessService.clean_text)
        dataframe = dataframe[dataframe["clean_text"] != ""].copy()

        self.db.execute(delete(PhoneComment))
        self.db.execute(delete(PhoneDetail))
        self.db.commit()

        grouped = dataframe.groupby("brand_name", sort=True)
        phone_map: dict[str, PhoneDetail] = {}

        for index, (brand_name, group) in enumerate(grouped, start=1):
            avg_rating = float(group["rating"].dropna().mean()) if not group["rating"].dropna().empty else None
            normalized_brand, normalized_model = self._build_phone_identity(brand_name)
            phone = PhoneDetail(
                phone_id=index,
                brand=normalized_brand,
                model=normalized_model,
                review_count=len(group),
                total_score=avg_rating,
            )
            self.db.add(phone)
            self.db.flush()
            phone_map[brand_name] = phone

        comment_count = 0
        for row in dataframe.itertuples(index=False):
            phone = phone_map[row.brand_name]
            comment = PhoneComment(
                phone_id=phone.id,
                username="amazon_user",
                score=float(row.rating) if row.rating is not None else None,
                pros="",
                cons="",
                content=row.review_text,
            )
            self.db.add(comment)
            comment_count += 1

        self.db.commit()
        return ImportSummary(brand_count=len(phone_map), comment_count=comment_count)

    def build_training_summary(self) -> dict[str, object]:
        dataframe = self.build_training_dataframe()

        label_counts = dataframe["sentiment_label"].value_counts().to_dict()
        brand_counts = (
            dataframe["brand_name"].value_counts().head(10).sort_values(ascending=False).to_dict()
        )

        return {
            "dataset_path": str(self.dataset_path),
            "total_rows": int(len(dataframe)),
            "brand_count": int(dataframe["brand_name"].nunique()),
            "sentiment_distribution": label_counts,
            "top_brands": brand_counts,
            "sample_clean_reviews": dataframe[
                [
                    "brand_name",
                    "rating",
                    "sentiment_label",
                    "clean_text",
                    "aspect_performance",
                    "aspect_camera",
                    "aspect_battery",
                    "aspect_system",
                    "aspect_price",
                    "aspect_after_sales",
                ]
            ]
            .head(5)
            .to_dict(orient="records"),
        }

    def build_training_dataframe(self) -> pd.DataFrame:
        dataframe = ExcelReader(self.dataset_path).read_reviews()
        dataframe = dataframe.dropna(subset=["brand_name", "review_text", "rating"]).copy()
        dataframe["brand_name"] = dataframe["brand_name"].astype(str).str.strip()
        dataframe["review_text"] = dataframe["review_text"].astype(str).str.strip()
        dataframe["clean_text"] = dataframe["review_text"].map(TextPreprocessService.clean_text)
        dataframe = dataframe[dataframe["clean_text"] != ""].copy()
        dataframe["sentiment_label"] = dataframe["rating"].map(self.map_rating_to_sentiment)

        for aspect_name, keywords in ASPECT_KEYWORDS.items():
            dataframe[f"aspect_{aspect_name}"] = dataframe.apply(
                lambda row, aspect_keywords=keywords: self._infer_aspect_label(
                    text=row["clean_text"],
                    keywords=aspect_keywords,
                    sentiment_label=row["sentiment_label"],
                ),
                axis=1,
            )

        return dataframe

    @staticmethod
    def map_rating_to_sentiment(rating: float) -> str:
        if rating >= 4:
            return "positive"
        if rating <= 2:
            return "negative"
        return "neutral"

    @staticmethod
    def _build_phone_identity(raw_brand_name: str) -> tuple[str, str]:
        normalized = re.sub(r"\s+", " ", str(raw_brand_name)).strip()
        if not normalized:
            return "Unknown", "Unknown Mobile Reviews"

        primary_token = normalized.split(" ", 1)[0].strip(" -_/|,;:")
        fallback_brand = primary_token[:120] if primary_token else normalized[:120]

        known_brand_aliases = {
            "apple": "Apple",
            "samsung": "Samsung",
            "blackberry": "BlackBerry",
            "motorola": "Motorola",
            "nokia": "Nokia",
            "htc": "HTC",
            "lg": "LG",
            "sony": "Sony",
            "huawei": "Huawei",
            "xiaomi": "Xiaomi",
            "oneplus": "OnePlus",
            "google": "Google",
            "asus": "ASUS",
            "blu": "BLU",
            "alcatel": "Alcatel",
            "zte": "ZTE",
            "lenovo": "Lenovo",
        }

        brand = known_brand_aliases.get(primary_token.lower(), fallback_brand)
        model = normalized[:240]
        if len(normalized) > 240:
            model = f"{normalized[:237]}..."
        if "mobile reviews" not in model.lower():
            model = f"{model} Mobile Reviews"
        return brand[:120], model[:255]

    @staticmethod
    def _infer_aspect_label(text: str, keywords: list[str], sentiment_label: str) -> str:
        if any(keyword in text for keyword in keywords):
            return sentiment_label
        return "not_mentioned"
