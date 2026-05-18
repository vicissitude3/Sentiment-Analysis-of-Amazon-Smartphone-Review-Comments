from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.schemas.analyze import AnalyzeTextRequest, AnalyzeTextResponse
from app.services.aspect_service import AspectService
from app.services.sentiment_inference_service import SentimentInferenceService
from app.services.translation_service import TranslationService

router = APIRouter()


def _contains_cjk(text: str) -> bool:
    return any("\u4e00" <= char <= "\u9fff" for char in text)


@router.post("", response_model=AnalyzeTextResponse)
def analyze_text(
    payload: AnalyzeTextRequest,
    current_user=Depends(get_current_user),
) -> AnalyzeTextResponse:
    translation_service = TranslationService()
    sentiment_input_text = payload.text
    if payload.model_type == "english_sgd" and _contains_cjk(payload.text):
        translated_english = translation_service.translate_to_english(payload.text)
        if translated_english:
            sentiment_input_text = translated_english

    sentiment_service = SentimentInferenceService()
    sentiment_result = sentiment_service.predict(sentiment_input_text, model_type=payload.model_type)
    aspect_results = AspectService.analyze_text(
        text=payload.text,
        overall_sentiment=sentiment_result.label,
    )
    translation = None
    if payload.include_translation and not _contains_cjk(payload.text):
        translation = translation_service.translate_to_chinese(payload.text)
    return AnalyzeTextResponse(
        original_text=payload.text,
        cleaned_text=sentiment_result.cleaned_text,
        overall_sentiment=sentiment_result.label,
        confidence=sentiment_result.confidence,
        probabilities=sentiment_result.probabilities,
        aspects=aspect_results,
        model_type=sentiment_result.model_type,
        model_name=sentiment_result.model_name,
        figure_urls=sentiment_result.figure_urls,
        translation=translation,
    )
