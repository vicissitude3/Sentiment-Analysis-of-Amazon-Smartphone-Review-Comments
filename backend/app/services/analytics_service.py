from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.comment import PhoneComment
from app.models.phone import PhoneDetail
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    AspectDistributionItem,
    BrandOptionItem,
    DistributionItem,
    ReviewSampleItem,
)
from app.services.aspect_service import AspectService
from app.services.import_service import ImportService


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def list_brands(self) -> list[BrandOptionItem]:
        rows = self.db.execute(
            select(PhoneDetail.brand, func.count(PhoneComment.id))
            .join(PhoneComment, PhoneComment.phone_id == PhoneDetail.id)
            .group_by(PhoneDetail.brand)
            .order_by(func.count(PhoneComment.id).desc(), PhoneDetail.brand.asc())
        ).all()
        return [
            BrandOptionItem(brand=brand, review_count=review_count)
            for brand, review_count in rows
        ]

    def get_brand_summary(self, brand: str, max_comments: int = 2000) -> AnalyticsSummaryResponse:
        comments = self.db.scalars(
            select(PhoneComment)
            .join(PhoneDetail, PhoneComment.phone_id == PhoneDetail.id)
            .where(PhoneDetail.brand == brand)
            .order_by(PhoneComment.id.asc())
            .limit(max_comments)
        ).all()
        return self._build_summary(
            comments=comments,
            target_type="brand",
            target_value=brand,
        )

    def get_phone_summary(self, phone_id: int, max_comments: int = 2000) -> AnalyticsSummaryResponse:
        phone = self.db.get(PhoneDetail, phone_id)
        if phone is None:
            raise ValueError("Phone not found.")
        comments = self.db.scalars(
            select(PhoneComment)
            .where(PhoneComment.phone_id == phone_id)
            .order_by(PhoneComment.id.asc())
            .limit(max_comments)
        ).all()
        return self._build_summary(
            comments=comments,
            target_type="phone",
            target_value=phone.model,
        )

    def _build_summary(
        self,
        comments: list[PhoneComment],
        target_type: str,
        target_value: str,
    ) -> AnalyticsSummaryResponse:
        overall_counts = {"positive": 0, "neutral": 0, "negative": 0}
        aspect_counts = {
            "performance": {"positive": 0, "negative": 0, "not mentioned": 0},
            "camera": {"positive": 0, "negative": 0, "not mentioned": 0},
            "battery": {"positive": 0, "negative": 0, "not mentioned": 0},
            "system": {"positive": 0, "negative": 0, "not mentioned": 0},
            "price": {"positive": 0, "negative": 0, "not mentioned": 0},
            "after-sales": {"positive": 0, "negative": 0, "not mentioned": 0},
        }
        samples: list[ReviewSampleItem] = []

        for comment in comments:
            content = comment.content or ""
            if not content.strip():
                continue

            overall_sentiment = ImportService.map_rating_to_sentiment(
                float(comment.score) if comment.score is not None else 3.0
            )
            overall_counts[overall_sentiment] += 1

            aspect_results = AspectService.analyze_text(
                content,
                overall_sentiment,
                prefer_llm=False,
            )
            for item in aspect_results:
                aspect_counts[item.aspect][item.sentiment] += 1

            if len(samples) < 20:
                samples.append(
                    ReviewSampleItem(
                        comment_id=comment.id,
                        username=comment.username,
                        content=content,
                        overall_sentiment=overall_sentiment,
                        score=float(comment.score) if comment.score is not None else None,
                        aspects=aspect_results,
                    )
                )

        overall_distribution = [
            DistributionItem(label=label, count=count)
            for label, count in overall_counts.items()
        ]
        aspect_distribution = [
            AspectDistributionItem(
                aspect=aspect,
                positive=counts["positive"],
                negative=counts["negative"],
                not_mentioned=counts["not mentioned"],
            )
            for aspect, counts in aspect_counts.items()
        ]

        return AnalyticsSummaryResponse(
            target_type=target_type,
            target_value=target_value,
            total_comments=sum(overall_counts.values()),
            overall_distribution=overall_distribution,
            aspect_distribution=aspect_distribution,
            samples=samples,
        )
