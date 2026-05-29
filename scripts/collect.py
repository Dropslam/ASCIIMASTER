#!/usr/bin/env python3
"""LLM 학습 데이터 수집 메인 스크립트"""

import sys
import yaml
import logging
import argparse
from pathlib import Path

# 부모 디렉토리를 경로에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from asciimaster import (
    WebCrawler,
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
    DataStorage,
)


def setup_logging(log_file: str = "logs/asciimaster.log"):
    """로깅 설정"""
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(),
        ],
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """설정 파일 로드"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_urls(url_file: str) -> list:
    """URL 목록 파일 로드"""
    with open(url_file, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def collect_from_urls(
    urls: list,
    config: dict,
    max_documents: int = None,
    verbose: bool = False,
):
    """URL 리스트에서 데이터 수집"""
    logger = logging.getLogger(__name__)

    # 초기화
    crawler = WebCrawler(config["crawler"])
    copyright_checker = CopyrightChecker(config["copyright"])
    language_detector = LanguageDetector(config["language"])
    classifier = ContentClassifier(config["classification"])
    storage = DataStorage(config["storage"])

    logger.info(f"Starting data collection from {len(urls)} URLs")

    processed = 0
    saved = 0

    for idx, url in enumerate(urls):
        if max_documents and saved >= max_documents:
            break

        if verbose:
            logger.info(f"[{idx+1}/{len(urls)}] Processing {url}")

        # 크롤링
        data = crawler.fetch(url)
        if not data:
            logger.warning(f"Failed to fetch {url}")
            continue

        # 텍스트 추출
        text = crawler.extract_text(data["content"], url)
        if not text:
            logger.warning(f"No text extracted from {url}")
            continue

        # 메타데이터 추출
        metadata = crawler.extract_metadata(data["content"], url)

        # 언어 감지
        lang_info = language_detector.detect_and_validate(text)

        # 저작권 체크
        copyright_info = copyright_checker.check(metadata, text, url)

        # 카테고리 분류
        category_info = classifier.classify(text, metadata)

        # 저작권 안전한 것만 저장
        if not copyright_info["is_safe"]:
            if verbose:
                logger.info(f"Skipped (copyright): {url}")
            continue

        # 저장
        doc_id = storage.save_document(
            url=url,
            title=metadata.get("title", ""),
            content=text,
            language_info=lang_info,
            category_info=category_info,
            copyright_info=copyright_info,
            metadata=metadata,
        )

        if doc_id:
            saved += 1
            if verbose:
                logger.info(
                    f"Saved [{lang_info['language_name']}] "
                    f"[{category_info['category']}] {url}"
                )
        else:
            logger.warning(f"Failed to save {url}")

        processed += 1

    logger.info(
        f"Collection complete: {processed} processed, {saved} saved"
    )
    return storage.get_stats()


def main():
    parser = argparse.ArgumentParser(
        description="ASCIIMASTER - LLM Training Data Collector"
    )
    parser.add_argument(
        "--urls",
        type=str,
        required=True,
        help="URL 목록 파일 (한 줄에 하나씩)",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="설정 파일 경로",
    )
    parser.add_argument(
        "--max-documents",
        type=int,
        default=None,
        help="수집할 최대 문서 수",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="상세 로깅",
    )
    parser.add_argument(
        "--export-json",
        type=str,
        help="JSON으로 결과 내보내기",
    )
    parser.add_argument(
        "--export-csv",
        type=str,
        help="CSV로 결과 내보내기",
    )

    args = parser.parse_args()

    # 로깅 설정
    setup_logging()
    logger = logging.getLogger(__name__)

    # 설정 로드
    config = load_config(args.config)

    # URL 로드
    if not Path(args.urls).exists():
        logger.error(f"URL 파일을 찾을 수 없음: {args.urls}")
        return 1

    urls = load_urls(args.urls)
    logger.info(f"Loaded {len(urls)} URLs")

    # 수집
    stats = collect_from_urls(
        urls,
        config,
        max_documents=args.max_documents,
        verbose=args.verbose,
    )

    # 통계 출력
    logger.info("\n=== Collection Statistics ===")
    logger.info(f"Total Documents: {stats['total_documents']}")
    logger.info(f"By Language: {stats['by_language']}")
    logger.info(f"By Category: {stats['by_category']}")
    logger.info(f"By Copyright Status: {stats['by_copyright_status']}")

    # 내보내기
    storage = DataStorage(config["storage"])

    if args.export_json:
        storage.export_json(args.export_json)

    if args.export_csv:
        storage.export_csv(args.export_csv)

    return 0


if __name__ == "__main__":
    sys.exit(main())
