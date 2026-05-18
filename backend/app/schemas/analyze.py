from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeTextRequest(BaseModel):
    text: str = Field(min_length=3, max_length=5000)
    model_type: Literal["english_sgd", "chinese_sgd"] = "english_sgd"
    include_translation: bool = False


class SentimentProbabilityResponse(BaseModel):
    label: str
    probability: float


class AspectSentimentResponse(BaseModel):
    aspect: str
    sentiment: str
    confidence: float
    evidence: str | None = None


class AnalyzeTextResponse(BaseModel):
    original_text: str
    cleaned_text: str
    overall_sentiment: str
    confidence: float
    probabilities: list[SentimentProbabilityResponse]
    aspects: list[AspectSentimentResponse]
    model_type: str
    model_name: str
    figure_urls: dict[str, str]
    translation: str | None = None
