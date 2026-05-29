#!/usr/bin/env python3
"""수집된 데이터 분석 스크립트"""

import sys
import yaml
import json
import argparse
import logging
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent))

from asciimaster import DataStorage


def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """설정 파일 로드"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def analyze_collections(
    config: dict,
    language: str = None,
    category: str = None,
    limit: int = 1000,
):
    """수집된 데이터 분석"""
    logger = logging.getLogger(__name__)

    storage = DataStorage(config["storage"])

    # 기본 통계
    logger.info("\n=== Basic Statistics ===")
    stats = storage.get_stats()
    logger.info(f"Total Documents: {stats['total_documents']}")

    logger.info("\nBy Language:")
    for lang_code, info in sorted(stats["by_language"].items(),
                                  key=lambda x: x[1]["count"], reverse=True):
        logger.info(f"  {info['name']}: {info['count']}")

    logger.info("\nBy Category:")
    for category, count in sorted(stats["by_category"].items(),
                                  key=lambda x: x[1], reverse=True):
        logger.info(f"  {category}: {count}")

    logger.info("\nBy Copyright Status:")
    for status, count in stats["by_copyright_status"].items():
        status_str = "Safe" if status else "Unsafe"
        logger.info(f"  {status_str}: {count}")

    # 필터링된 문서 조회
    logger.info(f"\n=== Sample Documents (limit: {limit}) ===")
    documents = storage.get_documents(
        language=language,
        category=category,
        copyright_safe=True,
        limit=limit,
    )

    if documents:
        logger.info(f"Retrieved {len(documents)} documents")

        # 문서 길이 분석
        lengths = [len(doc.get("content", "").split()) for doc in documents]
        if lengths:
            logger.info(f"\nContent Length Statistics:")
            logger.info(f"  Min: {min(lengths)} words")
            logger.info(f"  Max: {max(lengths)} words")
            logger.info(f"  Avg: {sum(lengths) / len(lengths):.1f} words")

        # 카테고리 분포
        categories = Counter(doc.get("category") for doc in documents)
        logger.info(f"\nCategory Distribution (sample):")
        for category, count in categories.most_common(5):
            logger.info(f"  {category}: {count}")

        # 언어 분포
        languages = Counter(doc.get("language_name") for doc in documents)
        logger.info(f"\nLanguage Distribution (sample):")
        for lang, count in languages.most_common(5):
            logger.info(f"  {lang}: {count}")

        # 신뢰도 분석
        lang_confidence = [
            doc.get("language_confidence", 0) for doc in documents
        ]
        cat_confidence = [
            doc.get("category_confidence", 0) for doc in documents
        ]

        if lang_confidence:
            logger.info(f"\nLanguage Detection Confidence:")
            logger.info(f"  Avg: {sum(lang_confidence) / len(lang_confidence):.3f}")
            logger.info(f"  Min: {min(lang_confidence):.3f}")
            logger.info(f"  Max: {max(lang_confidence):.3f}")

        if cat_confidence:
            logger.info(f"\nCategory Classification Confidence:")
            logger.info(f"  Avg: {sum(cat_confidence) / len(cat_confidence):.3f}")
            logger.info(f"  Min: {min(cat_confidence):.3f}")
            logger.info(f"  Max: {max(cat_confidence):.3f}")

        # 샘플 문서 표시
        logger.info(f"\n=== Sample Documents ===")
        for i, doc in enumerate(documents[:3], 1):
            logger.info(f"\n[{i}] {doc.get('title', 'Untitled')}")
            logger.info(f"  URL: {doc.get('url')}")
            logger.info(f"  Language: {doc.get('language_name')} "
                       f"({doc.get('language_confidence'):.3f})")
            logger.info(f"  Category: {doc.get('category')} "
                       f"({doc.get('category_confidence'):.3f})")
            logger.info(f"  Content Length: {len(doc.get('content', '').split())} words")
            logger.info(f"  Preview: {doc.get('content', '')[:100]}...")


def generate_report(config: dict, output_file: str = "analysis_report.json"):
    """분석 보고서 생성"""
    logger = logging.getLogger(__name__)

    storage = DataStorage(config["storage"])
    stats = storage.get_stats()

    report = {
        "generated_at": Path(config["storage"]["db_path"]).stat().st_mtime,
        "summary": stats,
        "documents_by_language": {},
        "documents_by_category": {},
    }

    # 언어별 문서
    for lang_code in list(stats["by_language"].keys())[:5]:
        docs = storage.get_documents(language=lang_code, limit=5)
        report["documents_by_language"][lang_code] = [
            {
                "url": doc.get("url"),
                "title": doc.get("title"),
                "confidence": doc.get("language_confidence"),
            }
            for doc in docs
        ]

    # 카테고리별 문서
    for category in list(stats["by_category"].keys())[:5]:
        docs = storage.get_documents(category=category, limit=5)
        report["documents_by_category"][category] = [
            {
                "url": doc.get("url"),
                "title": doc.get("title"),
                "confidence": doc.get("category_confidence"),
            }
            for doc in docs
        ]

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    logger.info(f"Report generated: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="ASCIIMASTER Data Analysis"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="설정 파일 경로",
    )
    parser.add_argument(
        "--language",
        type=str,
        help="특정 언어로 필터링 (예: en, ko)",
    )
    parser.add_argument(
        "--category",
        type=str,
        help="특정 카테고리로 필터링",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1000,
        help="분석할 최대 문서 수",
    )
    parser.add_argument(
        "--report",
        type=str,
        help="보고서 파일로 저장",
    )

    args = parser.parse_args()

    setup_logging()
    logger = logging.getLogger(__name__)

    config = load_config(args.config)

    # 분석
    analyze_collections(
        config,
        language=args.language,
        category=args.category,
        limit=args.limit,
    )

    # 보고서 생성
    if args.report:
        generate_report(config, args.report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
