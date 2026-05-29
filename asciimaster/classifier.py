"""콘텐츠 카테고리 분류"""

import logging
import re
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class ContentClassifier:
    def __init__(self, config: Dict):
        self.config = config
        self.categories = config["categories"]
        self.min_confidence = config["min_confidence"]

        # 카테고리별 키워드
        self.category_keywords = {
            "뉴스/기사": {
                "keywords": [
                    "뉴스", "기사", "보도", "속보", "시사", "현황",
                    "news", "article", "report", "breaking",
                ],
                "weight": 1.0,
            },
            "블로그/의견": {
                "keywords": [
                    "블로그", "생각", "의견", "리뷰", "후기", "칼럼",
                    "blog", "opinion", "review", "commentary",
                ],
                "weight": 0.9,
            },
            "학술/교육": {
                "keywords": [
                    "논문", "연구", "학술", "교육", "강의", "학습",
                    "paper", "research", "academic", "education", "lecture",
                ],
                "weight": 1.0,
            },
            "기술/프로그래밍": {
                "keywords": [
                    "프로그래밍", "코드", "개발", "소프트웨어", "기술",
                    "programming", "code", "development", "software", "api",
                ],
                "weight": 1.0,
            },
            "소설/문학": {
                "keywords": [
                    "소설", "이야기", "문학", "시", "창작",
                    "fiction", "story", "literature", "poem", "novel",
                ],
                "weight": 0.95,
            },
            "법률/정책": {
                "keywords": [
                    "법률", "법", "정책", "규정", "조항", "법안",
                    "law", "legal", "policy", "regulation", "statute",
                ],
                "weight": 0.9,
            },
            "과학/연구": {
                "keywords": [
                    "과학", "과학적", "연구", "실험", "발견",
                    "science", "scientific", "research", "experiment",
                ],
                "weight": 1.0,
            },
            "일상/기타": {
                "keywords": [
                    "일상", "생활", "취미", "잡담",
                    "daily", "life", "hobby", "casual",
                ],
                "weight": 0.5,
            },
        }

    def _calculate_keyword_score(
        self, text: str, category: str
    ) -> Tuple[float, int]:
        """카테고리의 키워드 점수 계산"""
        if not text:
            return 0.0, 0

        text_lower = text.lower()
        keywords = self.category_keywords[category]["keywords"]
        weight = self.category_keywords[category]["weight"]

        matches = 0
        for keyword in keywords:
            # 단어 경계로 매칭
            pattern = r"\b" + re.escape(keyword) + r"\b"
            matches += len(re.findall(pattern, text_lower))

        # 점수 = (매칭 수 / 단어 수) * 가중치
        words = len(text.split())
        score = (matches / max(words, 1)) * weight if words > 0 else 0

        return score, matches

    def _analyze_structure(self, text: str) -> Dict[str, float]:
        """텍스트 구조 분석"""
        scores = {}

        # 제목/헤더 비율
        title_ratio = len(re.findall(r"^#.*$", text, re.MULTILINE)) / max(
            len(text.split("\n")), 1
        )

        # 코드 블록 비율
        code_ratio = len(re.findall(r"```", text)) / max(len(text.split("\n")), 1)

        # 링크 비율
        link_ratio = len(re.findall(r"https?://", text)) / max(
            len(text.split()), 1
        )

        scores["title_ratio"] = title_ratio
        scores["code_ratio"] = code_ratio
        scores["link_ratio"] = link_ratio

        return scores

    def classify(self, text: str, metadata: Dict = None) -> Dict:
        """텍스트 분류"""
        if not text:
            return {
                "category": "일상/기타",
                "confidence": 0.0,
                "scores": {},
                "reason": "No text provided",
            }

        # 카테고리별 점수 계산
        scores = {}
        match_counts = {}

        for category in self.categories:
            score, matches = self._calculate_keyword_score(text, category)
            scores[category] = score
            match_counts[category] = matches

        # 구조 분석
        structure = self._analyze_structure(text)

        # 특별 규칙 적용
        if structure["code_ratio"] > 0.1:
            scores["기술/프로그래밍"] += 0.3

        if structure["title_ratio"] > 0.1:
            scores["뉴스/기사"] += 0.15
            scores["블로그/의견"] += 0.1

        # 상위 카테고리 선택
        best_category = max(scores.items(), key=lambda x: x[1])
        category_name = best_category[0]
        confidence = min(best_category[1], 1.0)

        result = {
            "category": category_name,
            "confidence": confidence,
            "meets_threshold": confidence >= self.min_confidence,
            "top_3": sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3],
            "match_counts": match_counts,
            "structure_analysis": structure,
        }

        return result

    def classify_batch(self, texts: List[str]) -> List[Dict]:
        """배치 분류"""
        results = []
        for text in texts:
            results.append(self.classify(text))
        return results

    def get_category_distribution(self, classifications: List[Dict]) -> Dict:
        """카테고리 분포 통계"""
        distribution = {cat: 0 for cat in self.categories}
        high_confidence = {cat: 0 for cat in self.categories}

        for clf in classifications:
            category = clf["category"]
            distribution[category] += 1
            if clf["confidence"] >= self.min_confidence:
                high_confidence[category] += 1

        total = len(classifications)
        return {
            "total": total,
            "distribution": {
                cat: {
                    "count": count,
                    "percentage": (count / total) * 100,
                    "high_confidence": high_confidence[cat],
                }
                for cat, count in distribution.items()
                if count > 0
            },
        }
