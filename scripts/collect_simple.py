#!/usr/bin/env python3
"""ASCIIMASTER - 심플한 텍스트 기반 대시보드"""

import sys
import yaml
import logging
import argparse
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from asciimaster import (
    WebCrawler,
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
    DataStorage,
)
from asciimaster.dashboard import ASCIIMASTER_ART


STATS_TEMPLATE = """
┌─────────────────────────────────────────────────────────────┐
│                   ASCIIMASTER STATISTICS                    │
├─────────────────────────────────────────────────────────────┤
│ ✓ Processed:      {processed:>4d} urls                       │
│ ✓ Saved:          {saved:>4d} documents                     │
│ ✗ Failed:         {failed:>4d} documents                    │
│ ◆ Total Tokens:   {tokens:>7,d}                             │
│ ⚡ Speed:         {speed:>6.1f} tokens/min                  │
│ ⟳ URL Speed:      {url_speed:>6.2f} urls/min               │
│ ⏱ Elapsed:        {elapsed}                                 │
├─────────────────────────────────────────────────────────────┤
│ 🔐 Copyright Safe:     {safe:>4d} ({safe_pct:>5.1f}%)      │
│ 🔐 Copyright Unsafe:   {unsafe:>4d}                         │
├─────────────────────────────────────────────────────────────┤
│ Languages:                                                  │
{languages}
│                                                             │
│ Categories:                                                 │
{categories}
└─────────────────────────────────────────────────────────────┘
"""


def setup_logging(log_file: str = "logs/asciimaster.log"):
    """로깅 설정"""
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    # 파일에만 저장, 콘솔에는 WARNING 이상만 출력
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(),
        ],
    )

    # 콘솔 핸들러의 레벨을 WARNING으로 설정
    for handler in logging.root.handlers:
        if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
            handler.setLevel(logging.WARNING)


def load_config(config_path: str = "config.yaml") -> dict:
    """설정 파일 로드"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_urls(url_file: str) -> list:
    """URL 목록 파일 로드"""
    with open(url_file, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


def format_time(seconds: float) -> str:
    """시간 형식 지정"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        return f"{int(seconds // 60)}m {int(seconds % 60)}s"
    else:
        return f"{int(seconds // 3600)}h {int((seconds % 3600) // 60)}m"


def print_stats(stats: dict, processed: int, saved: int, failed: int,
                total_tokens: int, start_time: float, current_url: str = ""):
    """통계 출력"""
    elapsed = time.time() - start_time
    speed = (total_tokens / elapsed * 60) if elapsed > 0 else 0
    url_speed = (processed / elapsed * 60) if elapsed > 0 else 0
    safe_pct = (saved / max(1, processed) * 100) if processed > 0 else 0

    # 언어별 표시
    lang_lines = []
    for lang_code, info in sorted(
        stats.get("by_language", {}).items(),
        key=lambda x: x[1]["count"],
        reverse=True,
    )[:5]:
        count = info.get("count", 0)
        name = info.get("name", lang_code)
        bar_len = (count // max(1, max(
            [v.get("count", 0) for v in stats.get("by_language", {}).values()],
            default=1
        ) // 15))
        bar = "█" * bar_len
        lang_lines.append(f"│   {name:<10} {bar:<15} {count:>3d}")

    if not lang_lines:
        lang_lines.append("│   (None yet)")

    # 카테고리별 표시
    cat_lines = []
    for cat, count in sorted(
        stats.get("by_category", {}).items(),
        key=lambda x: x[1],
        reverse=True,
    )[:5]:
        bar_len = (count // max(1, max(
            stats.get("by_category", {}).values(),
            default=1
        ) // 15))
        bar = "█" * bar_len
        cat_lines.append(f"│   {cat:<13} {bar:<15} {count:>3d}")

    if not cat_lines:
        cat_lines.append("│   (None yet)")

    languages_str = "\n".join(lang_lines)
    categories_str = "\n".join(cat_lines)

    print(STATS_TEMPLATE.format(
        processed=processed,
        saved=saved,
        failed=failed,
        tokens=total_tokens,
        speed=speed,
        url_speed=url_speed,
        elapsed=format_time(elapsed),
        safe=saved,
        unsafe=failed,
        safe_pct=safe_pct,
        languages=languages_str,
        categories=categories_str,
    ))

    if current_url:
        print(f"⟳ Processing: {current_url[:70]}")


def collect_with_simple_dashboard(
    urls: list,
    config: dict,
    max_documents: int = None,
):
    """심플한 대시보드를 표시하며 데이터 수집"""
    logger = logging.getLogger(__name__)

    # 모듈 초기화
    crawler = WebCrawler(config["crawler"])
    copyright_checker = CopyrightChecker(config["copyright"])
    language_detector = LanguageDetector(config["language"])
    classifier = ContentClassifier(config["classification"])
    storage = DataStorage(config["storage"])

    # 시작 화면
    print(ASCIIMASTER_ART)
    print("\n" + "=" * 65)
    print("Starting Collection with Simple Dashboard".center(65))
    print("=" * 65 + "\n")

    start_time = time.time()
    processed = 0
    saved = 0
    failed = 0
    total_tokens = 0

    # 초기 통계
    stats = {
        "by_language": {},
        "by_category": {},
    }

    for idx, url in enumerate(urls):
        if max_documents and saved >= max_documents:
            break

        processed = idx + 1

        # 크롤링
        data = crawler.fetch(url)
        if not data:
            logger.warning(f"Failed to fetch {url}")
            failed += 1
            continue

        # 텍스트 추출
        text = crawler.extract_text(data["content"], url)
        if not text:
            logger.warning(f"No text extracted from {url}")
            failed += 1
            continue

        # 토큰 계산
        token_count = len(text.split())
        total_tokens += token_count

        # 메타데이터 추출
        metadata = crawler.extract_metadata(data["content"], url)

        # 언어 감지
        lang_info = language_detector.detect_and_validate(text)
        lang_code = lang_info["language_code"]
        if lang_code not in stats["by_language"]:
            stats["by_language"][lang_code] = {
                "name": lang_info["language_name"],
                "count": 0,
            }
        stats["by_language"][lang_code]["count"] += 1

        # 저작권 체크
        copyright_info = copyright_checker.check(metadata, text, url)

        # 카테고리 분류
        category_info = classifier.classify(text, metadata)
        cat = category_info["category"]
        if cat not in stats["by_category"]:
            stats["by_category"][cat] = 0
        stats["by_category"][cat] += 1

        # 저작권 안전한 것만 저장
        if not copyright_info["is_safe"]:
            failed += 1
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
        else:
            failed += 1

        # 매 5개마다 통계 출력
        if processed % 5 == 0:
            print("\033[2J\033[H")  # 화면 지우기
            print(ASCIIMASTER_ART)
            print_stats(stats, processed, saved, failed, total_tokens, start_time, url)

    # 최종 통계
    print("\033[2J\033[H")  # 화면 지우기
    print(ASCIIMASTER_ART)
    print_stats(stats, processed, saved, failed, total_tokens, start_time)

    # 최종 로그
    elapsed = time.time() - start_time
    logger.info(
        f"Collection complete: {processed} processed, {saved} saved, "
        f"{failed} failed"
    )
    logger.info(f"Total tokens: {total_tokens:,}")
    logger.info(f"Average speed: {(total_tokens / elapsed * 60):.1f} tokens/min")
    logger.info(f"Elapsed: {format_time(elapsed)}")

    return storage.get_stats()


def main():
    parser = argparse.ArgumentParser(
        description="ASCIIMASTER - Simple Dashboard Data Collector"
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

    # 설정 로드
    config = load_config(args.config)

    # URL 로드
    if not Path(args.urls).exists():
        logger.error(f"URL 파일을 찾을 수 없음: {args.urls}")
        return 1

    urls = load_urls(args.urls)
    logger.info(f"Loaded {len(urls)} URLs")

    # 수집
    try:
        stats = collect_with_simple_dashboard(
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
