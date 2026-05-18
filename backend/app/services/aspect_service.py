from dataclasses import dataclass
import json
import logging
import re
from urllib import error, request

from app.core.config import settings
from app.schemas.analyze import AspectSentimentResponse
from app.utils.aspect_keywords import ASPECT_KEYWORDS
from app.utils.text_scoring import score_sentiment_text, split_sentences
from app.utils.text_normalizer import contains_cjk


logger = logging.getLogger(__name__)


@dataclass
class AspectAnalysisResult:
    aspect: str
    sentiment: str
    confidence: float
    evidence: str | None = None


class AspectService:
    @staticmethod
    def analyze_text(
        text: str,
        overall_sentiment: str,
        prefer_llm: bool = True,
    ) -> list[AspectSentimentResponse]:
        if prefer_llm:
            llm_results = AspectService._analyze_text_with_deepseek(text=text, overall_sentiment=overall_sentiment)
            if llm_results is not None:
                return llm_results
        return AspectService._analyze_text_with_rules(text=text, overall_sentiment=overall_sentiment)

    @staticmethod
    def _analyze_text_with_deepseek(text: str, overall_sentiment: str) -> list[AspectSentimentResponse] | None:
        if not settings.deepseek_api_key:
            return None

        endpoint = settings.deepseek_base_url.rstrip("/") + "/chat/completions"
        aspects = ", ".join(AspectService._format_aspect_name(name) for name in ASPECT_KEYWORDS)
        payload = {
            "model": settings.deepseek_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You analyze phone reviews and return aspect sentiment in strict JSON. "
                        "Return a JSON array with exactly 6 items for these aspects: "
                        f"{aspects}. "
                        "Each item must contain aspect, sentiment, confidence, evidence. "
                        "sentiment must be one of: positive, negative, not mentioned. "
                        "confidence must be a float between 0 and 1. "
                        "evidence should be null when the aspect is not mentioned. "
                        "Do not include markdown or extra explanation."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Overall sentiment reference: {overall_sentiment}\n"
                        f"Review text:\n{text}"
                    ),
                },
            ],
            "temperature": 0.1,
        }
        data = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            endpoint,
            data=data,
            headers={
                "Authorization": f"Bearer {settings.deepseek_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with request.urlopen(http_request, timeout=30) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            logger.warning("DeepSeek aspect HTTP error: status=%s body=%s", exc.code, body[:500])
            return None
        except error.URLError as exc:
            logger.warning("DeepSeek aspect URL error: %s", exc)
            return None
        except TimeoutError:
            logger.warning("DeepSeek aspect timed out.")
            return None
        except json.JSONDecodeError as exc:
            logger.warning("DeepSeek aspect JSON decode error: %s", exc)
            return None

        try:
            content = response_payload["choices"][0]["message"]["content"].strip()
            parsed_content = AspectService._parse_json_content(content)
        except (KeyError, IndexError, TypeError, AttributeError, json.JSONDecodeError):
            logger.warning(
                "DeepSeek aspect returned non-JSON content: %s",
                str(response_payload)[:500],
            )
            return None

        if isinstance(parsed_content, dict):
            items = parsed_content.get("aspects", parsed_content)
        else:
            items = parsed_content
        if not isinstance(items, list):
            return None

        expected_aspects = [AspectService._format_aspect_name(name) for name in ASPECT_KEYWORDS]
        result_map: dict[str, AspectSentimentResponse] = {}
        for item in items:
            if not isinstance(item, dict):
                continue
            aspect_name = str(item.get("aspect", "")).strip().lower()
            normalized_aspect = "after-sales" if aspect_name == "after_sales" else aspect_name
            if normalized_aspect not in expected_aspects:
                continue

            raw_sentiment = str(item.get("sentiment", "not mentioned")).strip().lower()
            if raw_sentiment not in {"positive", "negative", "not mentioned"}:
                raw_sentiment = "not mentioned"

            try:
                confidence = float(item.get("confidence", 0.0))
            except (TypeError, ValueError):
                confidence = 0.0
            confidence = max(0.0, min(confidence, 1.0))

            evidence = item.get("evidence")
            if evidence is not None:
                evidence = str(evidence).strip()[:220] or None

            result_map[normalized_aspect] = AspectSentimentResponse(
                aspect=normalized_aspect,
                sentiment=raw_sentiment,
                confidence=confidence if raw_sentiment != "not mentioned" else 0.0,
                evidence=evidence if raw_sentiment != "not mentioned" else None,
            )

        if len(result_map) == 0:
            logger.warning("DeepSeek aspect returned JSON but no valid aspect items: %s", str(parsed_content)[:500])
            return None

        return [
            result_map.get(
                aspect_name,
                AspectSentimentResponse(
                    aspect=aspect_name,
                    sentiment="not mentioned",
                    confidence=0.0,
                    evidence=None,
                ),
            )
            for aspect_name in expected_aspects
        ]

    @staticmethod
    def _analyze_text_with_rules(text: str, overall_sentiment: str) -> list[AspectSentimentResponse]:
        sentence_candidates = split_sentences(text)
        is_cjk_text = contains_cjk(text)
        results: list[AspectSentimentResponse] = []

        for aspect_name, keywords in ASPECT_KEYWORDS.items():
            matched_sentence = next(
                (
                    sentence
                    for sentence in sentence_candidates
                    if any(keyword in sentence.lower() for keyword in keywords)
                ),
                None,
            )
            if matched_sentence is None:
                results.append(
                    AspectSentimentResponse(
                        aspect=AspectService._format_aspect_name(aspect_name),
                        sentiment="not mentioned",
                        confidence=0.0,
                        evidence=None,
                    )
                )
                continue

            sentence_score = score_sentiment_text(matched_sentence)
            if sentence_score > 0:
                sentiment = "positive"
                confidence = 0.75
            elif sentence_score < 0:
                sentiment = "negative"
                confidence = 0.75
            elif is_cjk_text and overall_sentiment in {"positive", "negative"}:
                sentiment = overall_sentiment
                confidence = 0.62
            elif overall_sentiment in {"positive", "negative"}:
                sentiment = overall_sentiment
                confidence = 0.55
            else:
                sentiment = "not mentioned"
                confidence = 0.25

            results.append(
                AspectSentimentResponse(
                    aspect=AspectService._format_aspect_name(aspect_name),
                    sentiment=sentiment,
                    confidence=confidence,
                    evidence=matched_sentence[:220],
                )
            )

        return results

    @staticmethod
    def _format_aspect_name(aspect_name: str) -> str:
        if aspect_name == "after_sales":
            return "after-sales"
        return aspect_name

    @staticmethod
    def _parse_json_content(content: str) -> dict[str, object] | list[object]:
        stripped = content.strip()
        if stripped.startswith("```"):
            stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
            stripped = re.sub(r"\s*```$", "", stripped)
            stripped = stripped.strip()

        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            match = re.search(r"(\{.*\}|\[.*\])", stripped, re.DOTALL)
            if not match:
                raise
            return json.loads(match.group(1))
