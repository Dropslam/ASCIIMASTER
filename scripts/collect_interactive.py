#!/usr/bin/env python3
"""ASCIIMASTER - 인터랙티브 대시보드를 갖춘 데이터 수집"""

import sys
import yaml
import logging
import argparse
import threading
from pathlib import Path
from time import sleep

sys.path.insert(0, str(Path(__file__).parent.parent))

from asciimaster import (
    WebCrawler,
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
    DataStorage,
)
from asciimaster.dashboard import CollectionDashboard, ASCIIMASTER_ART


def setup_logging(log_file: str = "logs/asciimaster.log"):
    """로깅 설정"""
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
        ],
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """설정 파일 로드"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_urls(url_file: str) -> list:
    """URL 목록 파일 로드"""
    with open(url_file, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def collect_with_dashboard(
    urls: list,
    config: dict,
    max_documents: int = None,
):
    """대시보드를 표시하며 데이터 수집"""
    logger = logging.getLogger(__name__)

    # 모듈 초기화
    crawler = WebCrawler(config["crawler"])
    copyright_checker = CopyrightChecker(config["copyright"])
    language_detector = LanguageDetector(config["language"])
    classifier = ContentClassifier(config["classification"])
    storage = DataStorage(config["storage"])

    # 대시보드 초기화
    dashboard = CollectionDashboard()
    dashboard.start()

    # 대시보드 스레드 시작
    def update_dashboard():
        while dashboard.is_running:
            dashboard.display()
            sleep(0.5)

    dashboard_thread = threading.Thread(target=update_dashboard, daemon=True)
    dashboard_thread.start()

    logger.info(f"Starting collection from {len(urls)} URLs")

    processed = 0
    saved = 0

    for idx, url in enumerate(urls):
        if max_documents and saved >= max_documents:
            break

        # 현재 URL 업데이트
        dashboard.set_current_url(url)
        dashboard.update(processed=idx + 1)

        # 크롤링
        data = crawler.fetch(url)
        if not data:
            logger.warning(f"Failed to fetch {url}")
            dashboard.increment("failed")
            continue

        # 텍스트 추출
        text = crawler.extract_text(data["content"], url)
        if not text:
            logger.warning(f"No text extracted from {url}")
            dashboard.increment("failed")
            continue

        # 토큰 계산 (대략적: 단어 수)
        token_count = len(text.split())
        dashboard.add_tokens(token_count)

        # 메타데이터 추출
        metadata = crawler.extract_metadata(data["content"], url)

        # 언어 감지
        lang_info = language_detector.detect_and_validate(text)
        dashboard.add_language(lang_info["language_name"], lang_info["confidence"])

        # 저작권 체크
        copyright_info = copyright_checker.check(metadata, text, url)

        # 카테고리 분류
        category_info = classifier.classify(text, metadata)
        dashboard.add_category(category_info["category"], category_info["confidence"])

        # 저작권 안전성 업데이트
        if copyright_info["is_safe"]:
            dashboard.increment("copyright_safe")
        else:
            dashboard.increment("copyright_unsafe")

        # 저작권 안전한 것만 저장
        if not copyright_info["is_safe"]:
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
            dashboard.increment("saved")
        else:
            dashboard.increment("failed")

        processed += 1

    # 대시보드 종료
    dashboard.stop()
    dashboard_thread.join(timeout=1.0)

    # 최종 통계 출력
    logger.info(
        f"Collection complete: {processed} processed, {saved} saved, "
        f"{dashboard.stats.failed} failed"
    )
    logger.info(f"Total tokens: {dashboard.stats.total_tokens:,}")
    logger.info(f"Average speed: {dashboard.stats.tokens_per_minute:.1f} tokens/min")

    return storage.get_stats()


def main():
    parser = argparse.ArgumentParser(
        description="ASCIIMASTER - Interactive Data Collector with Dashboard"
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

    # 시작 화면 표시
    print("\n" + ASCIIMASTER_ART)
    print("\n" + "=" * 80)
    print("Starting Collection with Interactive Dashboard".center(80))
    print("=" * 80 + "\n")

    # 설정 로드
    config = load_config(args.config)

    # URL 로드
    if not Path(args.urls).exists():
        logger.error(f"URL 파일을 찾을 수 없음: {args.urls}")
        return 1

    urls = load_urls(args.urls)
    logger.info(f"Loaded {len(urls)} URLs")

    # 수집 (대시보드 표시)
    try:
        stats = collect_with_dashboard(
            urls,
            config,
            max_documents=args.max_documents,
        )

        # 내보내기
        if args.export_json or args.export_csv:
            storage = DataStorage(config["storage"])
            if args.export_json:
                storage.export_json(args.export_json)
            if args.export_csv:
                storage.export_csv(args.export_csv)

    except KeyboardInterrupt:
        logger.info("Collection interrupted by user")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
