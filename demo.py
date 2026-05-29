#!/usr/bin/env python3
"""ASCIIMASTER 데모 - 로컬 테스트 파일을 사용한 시뮬레이션"""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from asciimaster import (
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
    DataStorage,
)


def demo():
    """ASCIIMASTER 데모"""
    print("\n" + "=" * 70)
    print("ASCIIMASTER - LLM Training Data Collector Demo".center(70))
    print("=" * 70)

    # 설정 로드
    config = {
        "copyright": {
            "enabled": True,
            "allowed_licenses": ["CC0", "CC-BY", "CC-BY-SA", "MIT"],
            "suspicious_keywords": ["All rights reserved", "Proprietary"],
        },
        "language": {
            "supported_languages": ["ko", "en", "ja", "zh"],
            "min_confidence": 0.7,
        },
        "classification": {
            "categories": [
                "뉴스/기사",
                "블로그/의견",
                "학술/교육",
                "기술/프로그래밍",
                "소설/문학",
                "법률/정책",
                "과학/연구",
                "일상/기타",
            ],
            "min_confidence": 0.6,
        },
        "storage": {
            "db_path": "demo_data/asciimaster.db",
            "dump_dir": "demo_data/dumps",
            "save_json": True,
            "save_csv": True,
        },
    }

    # 모듈 초기화
    copyright_checker = CopyrightChecker(config["copyright"])
    language_detector = LanguageDetector(config["language"])
    classifier = ContentClassifier(config["classification"])
    storage = DataStorage(config["storage"])

    print("\n📚 Demo Samples Processing...\n")

    # 샘플 문서들
    samples = [
        {
            "url": "https://en.wikipedia.org/wiki/Machine_Learning",
            "title": "Machine Learning",
            "text": """
                Machine learning is a subset of artificial intelligence (AI) that provides
                systems the ability to automatically learn and improve from experience without
                being explicitly programmed. Machine learning focuses on the development of
                computer programs that can access data and use it to learn for themselves.
                The process of learning begins with observations or data, such as examples,
                direct experience, or instruction, in order to look for patterns in the data
                and make better decisions in the future based on the examples that we provide.
            """,
            "metadata": {"title": "Machine Learning", "license": "CC-BY-SA"},
        },
        {
            "url": "https://example.com/copyrighted-article",
            "title": "Proprietary Content",
            "text": """
                Copyright © 2024 Example Corp. All rights reserved.
                This article contains proprietary information that cannot be reproduced
                without explicit permission from the copyright holder.
            """,
            "metadata": {"title": "Proprietary Content", "copyright": "© 2024"},
        },
        {
            "url": "https://example.com/korean-blog",
            "title": "한국어 기술 블로그",
            "text": """
                파이썬으로 웹 크롤링을 하는 방법에 대해 설명하겠습니다.
                BeautifulSoup과 requests 라이브러리를 사용하면 쉽게 웹 페이지의
                데이터를 추출할 수 있습니다. 이번 포스팅에서는 실제 예제를 통해
                단계별로 구현하는 방법을 배워보겠습니다.
            """,
            "metadata": {"title": "한국어 기술 블로그"},
        },
        {
            "url": "https://example.com/research-paper",
            "title": "Novel Approach to Deep Learning",
            "text": """
                Abstract: We propose a novel convolutional neural network architecture
                for image classification. Our methodology involves extensive experimentation
                and statistical validation of the results. The experimental results show
                a 5% improvement over previous methods. Keywords: Deep Learning, CNN, Classification
            """,
            "metadata": {"title": "Research Paper"},
        },
        {
            "url": "https://example.com/daily-life",
            "title": "일상 일기",
            "text": """
                오늘은 날씨가 정말 좋았다. 아침에 일어나서 커피를 마시고
                산책을 갔다. 공원에는 많은 사람들이 있었고, 꽃들이 피어있었다.
                정말 아름다운 하루였다.
            """,
            "metadata": {"title": "Daily Blog"},
        },
    ]

    # 각 샘플 처리
    documents = []
    for i, sample in enumerate(samples, 1):
        print(f"\n{'─' * 70}")
        print(f"Sample {i}: {sample['title']}")
        print(f"{'─' * 70}")

        url = sample["url"]
        text = sample["text"].strip()
        metadata = sample["metadata"]

        # 저작권 검증
        copyright_result = copyright_checker.check(metadata, text, url)
        safe_status = "✓ Safe" if copyright_result["is_safe"] else "✗ Unsafe"
        print(f"Copyright: {safe_status} "
              f"(confidence: {copyright_result['confidence']:.2f})")
        print(f"  Reason: {copyright_result['reasons']}")

        # 언어 감지
        lang_result = language_detector.detect_and_validate(text)
        print(f"Language: {lang_result['language_name']} "
              f"(confidence: {lang_result['confidence']:.3f})")

        # 카테고리 분류
        category_result = classifier.classify(text)
        print(f"Category: {category_result['category']} "
              f"(confidence: {category_result['confidence']:.3f})")
        print(f"  Top 3: {[c[0] for c in category_result['top_3']]}")

        # 저작권 안전한 것만 저장
        if copyright_result["is_safe"]:
            doc_id = storage.save_document(
                url=url,
                title=sample["title"],
                content=text,
                language_info=lang_result,
                category_info=category_result,
                copyright_info=copyright_result,
                metadata=metadata,
            )

            if doc_id:
                print(f"Status: ✓ Saved to database (ID: {doc_id})")
                documents.append({
                    "id": doc_id,
                    "title": sample["title"],
                    "language": lang_result["language_name"],
                    "category": category_result["category"],
                })
            else:
                print(f"Status: ⚠ Already exists in database")
        else:
            print(f"Status: ✗ Skipped (copyright issues)")

    # 통계 출력
    print(f"\n{'═' * 70}")
    print("📊 Collection Statistics".center(70))
    print(f"{'═' * 70}")

    stats = storage.get_stats()
    print(f"\nTotal Documents: {stats['total_documents']}")

    print(f"\nBy Language:")
    for lang_code, info in sorted(stats["by_language"].items(),
                                  key=lambda x: x[1]["count"], reverse=True):
        print(f"  {info['name']}: {info['count']}")

    print(f"\nBy Category:")
    for category, count in sorted(stats["by_category"].items(),
                                  key=lambda x: x[1], reverse=True):
        print(f"  {category}: {count}")

    print(f"\nBy Copyright Status:")
    for status, count in sorted(stats["by_copyright_status"].items()):
        status_str = "Safe" if status else "Unsafe"
        print(f"  {status_str}: {count}")

    # 저장된 문서 조회
    print(f"\n{'═' * 70}")
    print("📄 Saved Documents Summary".center(70))
    print(f"{'═' * 70}")

    all_docs = storage.get_documents(copyright_safe=True, limit=10)
    for doc in all_docs:
        print(f"\n• {doc.get('title')}")
        print(f"  URL: {doc.get('url')}")
        print(f"  Language: {doc.get('language_name')}")
        print(f"  Category: {doc.get('category')}")
        content_preview = doc.get('content', '')[:50] + "..."
        print(f"  Preview: {content_preview}")

    # 마무리
    print(f"\n{'═' * 70}")
    print("✓ Demo Complete!".center(70))
    print(f"{'═' * 70}")
    print(f"\nData saved to: {config['storage']['db_path']}")
    print(f"Run 'python scripts/analyze.py' to view detailed statistics")
    print()


if __name__ == "__main__":
    try:
        demo()
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
