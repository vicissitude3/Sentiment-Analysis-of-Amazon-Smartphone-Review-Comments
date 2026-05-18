from pydantic import BaseModel

from app.schemas.analyze import AspectSentimentResponse


class DistributionItem(BaseModel):
    label: str
    count: int


class AspectDistributionItem(BaseModel):
    aspect: str
    positive: int
    negative: int
    not_mentioned: int


class ReviewSampleItem(BaseModel):
    comment_id: int
    username: str
    content: str
    overall_sentiment: str
    score: float | None
    aspects: list[AspectSentimentResponse]


class BrandOptionItem(BaseModel):
    brand: str
    review_count: int


class AnalyticsSummaryResponse(BaseModel):
    target_type: str
    target_value: str
    total_comments: int
    overall_distribution: list[DistributionItem]
    aspect_distribution: list[AspectDistributionItem]
    samples: list[ReviewSampleItem]
