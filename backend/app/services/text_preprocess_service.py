from app.utils.text_normalizer import normalize_review_text


class TextPreprocessService:
    @staticmethod
    def clean_text(text: str | None) -> str:
        if text is None:
            return ""
        return normalize_review_text(text)
