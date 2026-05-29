"""언어 감지"""

import logging
from langdetect import detect, detect_langs, LangDetectException
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class LanguageDetector:
    def __init__(self, config: Dict):
        self.config = config
        self.supported_languages = set(config["supported_languages"])
        self.min_confidence = config["min_confidence"]

        # 언어 코드 매핑
        self.lang_names = {
            "ko": "Korean",
            "en": "English",
            "ja": "Japanese",
            "zh-cn": "Chinese (Simplified)",
            "zh-tw": "Chinese (Traditional)",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "ru": "Russian",
            "pt": "Portuguese",
            "it": "Italian",
            "nl": "Dutch",
            "tr": "Turkish",
            "ar": "Arabic",
            "hi": "Hindi",
        }

    def detect_language(self, text: str) -> Tuple[str, float]:
        """텍스트 언어 감지"""
        if not text or len(text.strip()) < 10:
            return "unknown", 0.0

        try:
            # 우선 순위: detect > detect_langs
            lang = detect(text)
            probs = detect_langs(text)

            # 신뢰도 추출
            confidence = 0.0
            for prob in probs:
                if prob.lang == lang:
                    confidence = prob.prob
                    break

            return lang, confidence
        except LangDetectException as e:
            logger.warning(f"Language detection failed: {e}")
            return "unknown", 0.0

    def is_supported(self, lang: str) -> bool:
        """지원 언어 확인"""
        # 언어 코드 정규화 (zh-cn -> zh)
        base_lang = lang.split("-")[0].lower()
        return base_lang in self.supported_languages

    def detect_and_validate(self, text: str) -> Dict:
        """언어 감지 및 검증"""
        lang, confidence = self.detect_language(text)

        result = {
            "language_code": lang,
            "language_name": self.lang_names.get(lang, "Unknown"),
            "confidence": confidence,
            "is_supported": self.is_supported(lang),
            "meets_threshold": confidence >= self.min_confidence,
        }

        return result

    def detect_multi_language(self, text: str) -> List[Dict]:
        """다중 언어 감지"""
        if not text or len(text.strip()) < 10:
            return []

        try:
            probs = detect_langs(text)
            results = []
            for prob in probs:
                if prob.prob >= self.min_confidence:
                    results.append({
                        "language_code": prob.lang,
                        "language_name": self.lang_names.get(prob.lang, "Unknown"),
                        "confidence": prob.prob,
                        "is_supported": self.is_supported(prob.lang),
                    })
            return results
        except LangDetectException:
            return []

    def get_language_stats(self, texts: List[str]) -> Dict:
        """텍스트 리스트의 언어 통계"""
        lang_counts = {}
        total = len(texts)

        for text in texts:
            lang, confidence = self.detect_language(text)
            if confidence >= self.min_confidence:
                lang_counts[lang] = lang_counts.get(lang, 0) + 1

        return {
            "total_documents": total,
            "languages": {
                lang: {
                    "count": count,
                    "percentage": (count / total) * 100,
                    "name": self.lang_names.get(lang, "Unknown"),
                }
                for lang, count in sorted(
                    lang_counts.items(), key=lambda x: x[1], reverse=True
                )
            },
        }
