#!/usr/bin/env python3
"""ASCIIMASTER 모듈 테스트"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from asciimaster import (
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
)


def test_copyright_checker():
    """저작권 체커 테스트"""
    print("\n=== Copyright Checker Test ===")

    config = {
        "allowed_licenses": ["CC0", "CC-BY", "MIT"],
        "suspicious_keywords": ["All rights reserved", "Proprietary"],
    }
    checker = CopyrightChecker(config)

    # 테스트 1: 안전한 콘텐츠
    metadata = {"title": "Test Article"}
    text = "This is a creative commons licensed article."
    result = checker.check(metadata, text, "https://example.com")
    print(f"Test 1 (Safe): {result['is_safe']} (confidence: {result['confidence']:.2f})")

    # 테스트 2: 저작권이 있는 콘텐츠
    text = "Copyright © 2024. All rights reserved."
    result = checker.check(metadata, text, "https://example.com")
    print(f"Test 2 (Protected): {result['is_safe']} (confidence: {result['confidence']:.2f})")

    # 테스트 3: Wikipedia (화이트리스트)
    result = checker.check(metadata, text, "https://en.wikipedia.org/wiki/Test")
    print(f"Test 3 (Wikipedia): {result['is_safe']} (confidence: {result['confidence']:.2f})")


def test_language_detector():
    """언어 감지기 테스트"""
    print("\n=== Language Detector Test ===")

    config = {
        "supported_languages": ["ko", "en", "ja"],
        "min_confidence": 0.7,
    }
    detector = LanguageDetector(config)

    # 테스트 1: 영문
    text = "This is an English text about machine learning and artificial intelligence."
    result = detector.detect_and_validate(text)
    print(f"Test 1 (English): {result['language_name']} "
          f"({result['confidence']:.3f}, supported: {result['is_supported']})")

    # 테스트 2: 한국어
    text = "이것은 기계학습과 인공지능에 관한 한국어 텍스트입니다."
    result = detector.detect_and_validate(text)
    print(f"Test 2 (Korean): {result['language_name']} "
          f"({result['confidence']:.3f}, supported: {result['is_supported']})")

    # 테스트 3: 다중 언어
    text = "This is 영어와 한국어 mixed language test"
    results = detector.detect_multi_language(text)
    print(f"Test 3 (Multi-language): {len(results)} languages detected")
    for r in results[:3]:
        print(f"  - {r['language_name']}: {r['confidence']:.3f}")


def test_content_classifier():
    """콘텐츠 분류기 테스트"""
    print("\n=== Content Classifier Test ===")

    config = {
        "categories": [
            "뉴스/기사",
            "학술/교육",
            "기술/프로그래밍",
            "일상/기타",
        ],
        "min_confidence": 0.6,
    }
    classifier = ContentClassifier(config)

    # 테스트 1: 뉴스 기사
    text = """
    Latest news: Scientists discover breakthrough in quantum computing.
    The research team reported significant progress in quantum algorithms today.
    This breakthrough could revolutionize computing.
    """
    result = classifier.classify(text)
    print(f"Test 1 (News): {result['category']} "
          f"(confidence: {result['confidence']:.3f})")

    # 테스트 2: 학술 논문
    text = """
    Abstract: We propose a novel approach to deep learning that improves
    upon existing methods. Our research methodology involves extensive
    experiments and statistical analysis of the results.
    """
    result = classifier.classify(text)
    print(f"Test 2 (Academic): {result['category']} "
          f"(confidence: {result['confidence']:.3f})")

    # 테스트 3: 기술/프로그래밍
    text = """
    Here's a code example in Python:
    ```python
    def hello_world():
        print("Hello, World!")
    ```
    This API provides methods for data processing and algorithm implementation.
    """
    result = classifier.classify(text)
    print(f"Test 3 (Tech): {result['category']} "
          f"(confidence: {result['confidence']:.3f})")

    # 테스트 4: 카테고리 분포
    texts = [
        "Breaking news today about politics.",
        "How to learn Python programming.",
        "Research paper on climate change.",
        "Just my daily thoughts.",
    ]
    classifications = classifier.classify_batch(texts)
    dist = classifier.get_category_distribution(classifications)
    print(f"\nTest 4 (Batch Distribution):")
    for cat, info in dist["distribution"].items():
        print(f"  {cat}: {info['count']} ({info['percentage']:.1f}%)")


def main():
    """모든 테스트 실행"""
    print("ASCIIMASTER Module Tests")
    print("=" * 50)

    try:
        test_copyright_checker()
        test_language_detector()
        test_content_classifier()

        print("\n" + "=" * 50)
        print("✓ All tests completed successfully!")
        return 0

    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
