from __future__ import annotations

import json
import logging
from urllib import error, request

from app.core.config import settings


logger = logging.getLogger(__name__)


class TranslationService:
    def translate_to_english(self, text: str) -> str | None:
        if not settings.deepseek_api_key:
            return None

        endpoint = settings.deepseek_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": settings.deepseek_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a translation assistant. Translate user product review text into concise "
                        "natural English. Only return the translated English text."
                    ),
                },
                {"role": "user", "content": text},
            ],
            "temperature": 0.2,
        }
        return self._post_chat_completion(endpoint=endpoint, payload=payload)

    def translate_to_chinese(self, text: str) -> str | None:
        if not settings.deepseek_api_key:
            return None

        endpoint = settings.deepseek_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": settings.deepseek_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a translation assistant. Translate English product reviews "
                        "into concise natural Chinese. Only return the translated Chinese text."
                    ),
                },
                {"role": "user", "content": text},
            ],
            "temperature": 0.2,
        }
        return self._post_chat_completion(endpoint=endpoint, payload=payload)

    @staticmethod
    def _post_chat_completion(endpoint: str, payload: dict[str, object]) -> str | None:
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
            with request.urlopen(http_request, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            logger.warning("DeepSeek translation HTTP error: status=%s body=%s", exc.code, body[:500])
            return None
        except error.URLError as exc:
            logger.warning("DeepSeek translation URL error: %s", exc)
            return None
        except TimeoutError:
            logger.warning("DeepSeek translation timed out.")
            return None
        except json.JSONDecodeError as exc:
            logger.warning("DeepSeek translation JSON decode error: %s", exc)
            return None

        try:
            return payload["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError):
            logger.warning("DeepSeek translation returned unexpected payload: %s", str(payload)[:500])
            return None
