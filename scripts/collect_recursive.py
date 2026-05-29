#!/usr/bin/env python3
"""ASCIIMASTER - 재귀적 크롤링 + 실시간 대시보드"""

import sys
import yaml
import logging
import argparse
import time
from collections import deque
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).parent.parent))

from asciimaster import (
    CopyrightChecker,
    LanguageDetector,
    ContentClassifier,
    DataStorage,
)
from asciimaster.recursive_crawler import RecursiveCrawler
from asciimaster.dashboard import ASCIIMASTER_ART

_dashboard_lines = 0


def setup_logging(log_file: str = "logs/asciimaster.log"):
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(log_file)],
    )


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_urls(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


def fmt_time(s: float) -> str:
    if s < 60:   return f"{int(s)}s"
    if s < 3600: return f"{int(s//60)}m {int(s%60)}s"
    return f"{int(s//3600)}h {int((s%3600)//60)}m"


def draw_dashboard(processed, saved, failed, total_tokens,
                   start_time, queued, stats, max_pages):
    """대시보드를 항상 같은 자리에 덮어서 출력"""
    global _dashboard_lines

    elapsed = time.time() - start_time
    tok_speed  = (total_tokens / elapsed * 60) if elapsed > 0 else 0
    url_speed  = (processed / elapsed * 60) if elapsed > 0 else 0
    safe_pct   = (saved / max(processed, 1) * 100)
    progress   = int(processed / max(max_pages, 1) * 30)

    # 언어 막대
    lang_rows = []
    lmax = max((v["count"] for v in stats["by_language"].values()), default=1)
    for code, info in sorted(stats["by_language"].items(),
                             key=lambda x: x[1]["count"], reverse=True)[:5]:
        bar = "█" * int(info["count"] / lmax * 18)
        lang_rows.append(f"│   {info['name']:<12} {bar:<18} {info['count']}")
    if not lang_rows:
        lang_rows = ["│   (수집 중...)                                          "]

    # 카테고리 막대
    cat_rows = []
    cmax = max(stats["by_category"].values(), default=1)
    for cat, cnt in sorted(stats["by_category"].items(),
                           key=lambda x: x[1], reverse=True)[:5]:
        bar = "█" * int(cnt / cmax * 18)
        cat_rows.append(f"│   {cat:<15} {bar:<18} {cnt}")
    if not cat_rows:
        cat_rows = ["│   (수집 중...)                                          "]

    prog_bar = "█" * progress + "░" * (30 - progress)

    lines = [
        "┌─────────────────────────────────────────────────────────────┐",
        "│                   ASCIIMASTER STATISTICS                    │",
        "├─────────────────────────────────────────────────────────────┤",
        f"│  [{prog_bar}] {processed}/{max_pages}             │",
        "├─────────────────────────────────────────────────────────────┤",
        f"│  ✓ Processed:    {processed:>5d} urls                            │",
        f"│  ✓ Saved:        {saved:>5d} documents                          │",
        f"│  ✗ Failed:       {failed:>5d} documents                          │",
        f"│  ⏳ Queued:       {queued:>5d} urls waiting                       │",
        "├─────────────────────────────────────────────────────────────┤",
        f"│  ◆ Total Tokens: {total_tokens:>10,}                             │",
        f"│  ⚡ Speed:       {tok_speed:>10,.0f} tokens/min                   │",
        f"│  ⟳ URL Speed:    {url_speed:>10.2f} urls/min                      │",
        f"│  ⏱  Elapsed:     {fmt_time(elapsed):>10}                            │",
        "├─────────────────────────────────────────────────────────────┤",
        f"│  🔐 Copyright Safe:   {saved:>5d} ({safe_pct:>5.1f}%)                  │",
        f"│  🔐 Copyright Unsafe: {failed:>5d}                                 │",
        "├─────────────────────────────────────────────────────────────┤",
        "│  Languages:                                                 │",
        *lang_rows,
        "│                                                             │",
        "│  Categories:                                                │",
        *cat_rows,
        "└─────────────────────────────────────────────────────────────┘",
    ]

    # 커서를 위로 올려 덮어쓰기
    if _dashboard_lines > 0:
        sys.stdout.write(f"\033[{_dashboard_lines}A")
    for line in lines:
        sys.stdout.write(f"\033[2K{line}\n")
    sys.stdout.flush()
    _dashboard_lines = len(lines)


def collect_recursive(start_urls, config, max_pages=100, max_depth=2):
    logger = logging.getLogger(__name__)

    crawler          = RecursiveCrawler(config["crawler"])
    copyright_checker = CopyrightChecker(config["copyright"])
    language_detector = LanguageDetector(config["language"])
    classifier       = ContentClassifier(config["classification"])
    storage          = DataStorage(config["storage"])

    # 헤더 (한 번만 출력)
    print(ASCIIMASTER_ART)
    print(f"  Max Pages: {max_pages}  |  Max Depth: {max_depth}  |  Start URLs: {len(start_urls)}\n")
    sys.stdout.flush()

    start_time    = time.time()
    processed = saved = failed = total_tokens = 0
    stats = {"by_language": {}, "by_category": {}}

    queue   = deque([(u, 0) for u in start_urls])
    visited = set()

    draw_dashboard(0, 0, 0, 0, start_time, len(queue), stats, max_pages)

    while queue and processed < max_pages:
        url, depth = queue.popleft()
        if url in visited:
            continue
        visited.add(url)

        data = crawler.fetch(url)
        if not data:
            failed += 1
            draw_dashboard(processed, saved, failed, total_tokens,
                           start_time, len(queue), stats, max_pages)
            continue

        text = crawler.extract_text(data["content"], url)
        if not text:
            failed += 1
            continue

        metadata = crawler.extract_metadata(data["content"], url)

        # 분석
        token_count = len(text.split())
        total_tokens += token_count
        lang_info       = language_detector.detect_and_validate(text)
        copyright_info  = copyright_checker.check(metadata, text, url)
        category_info   = classifier.classify(text, metadata)

        lc = lang_info["language_code"]
        stats["by_language"].setdefault(lc, {"name": lang_info["language_name"], "count": 0})
        stats["by_language"][lc]["count"] += 1
        cat = category_info["category"]
        stats["by_category"][cat] = stats["by_category"].get(cat, 0) + 1

        processed += 1

        # 저장
        if copyright_info["is_safe"]:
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

        # 새 링크 추출
        if depth < max_depth:
            domain = urlparse(url).netloc
            new_links = crawler.extract_links(data["content"], url, domain_filter=domain)
            in_queue = {q[0] for q in queue}
            for link in new_links:
                if link not in visited and link not in in_queue:
                    queue.append((link, depth + 1))

        # 대시보드 갱신
        draw_dashboard(processed, saved, failed, total_tokens,
                       start_time, len(queue), stats, max_pages)

    # 완료 메시지
    print(f"\n  🎉 완료!  saved={saved}  tokens={total_tokens:,}  elapsed={fmt_time(time.time()-start_time)}\n")
    sys.stdout.flush()

    return storage.get_stats()


def main():
    parser = argparse.ArgumentParser(description="ASCIIMASTER - Recursive Crawler")
    parser.add_argument("--urls",          required=True)
    parser.add_argument("--config",        default="config.yaml")
    parser.add_argument("--max-pages",     type=int, default=100)
    parser.add_argument("--max-depth",     type=int, default=2)
    parser.add_argument("--export-json",   type=str)
    parser.add_argument("--export-csv",    type=str)
    args = parser.parse_args()

    setup_logging()

    config = load_config(args.config)
    urls   = load_urls(args.urls)

    try:
        collect_recursive(urls, config,
                          max_pages=args.max_pages,
                          max_depth=args.max_depth)

        if args.export_json or args.export_csv:
            storage = DataStorage(config["storage"])
            if args.export_json:
                storage.export_json(args.export_json)
            if args.export_csv:
                storage.export_csv(args.export_csv)

    except KeyboardInterrupt:
        print("\n\n  중단됨 (저장된 데이터는 유지됩니다)\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
