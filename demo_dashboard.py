#!/usr/bin/env python3
"""ASCIIMASTER 대시보드 데모"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from asciimaster.dashboard import CollectionDashboard


def demo_dashboard():
    """대시보드 데모"""
    from asciimaster.dashboard import ASCIIMASTER_ART

    dashboard = CollectionDashboard()
    dashboard.start()

    # 샘플 데이터
    sample_urls = [
        "https://en.wikipedia.org/wiki/Machine_learning",
        "https://en.wikipedia.org/wiki/Artificial_intelligence",
        "https://en.wikipedia.org/wiki/Python_(programming_language)",
        "https://en.wikipedia.org/wiki/Data_science",
        "https://en.wikipedia.org/wiki/Neural_network",
        "https://en.wikipedia.org/wiki/Deep_learning",
        "https://en.wikipedia.org/wiki/Natural_language_processing",
        "https://en.wikipedia.org/wiki/Computer_vision",
    ]

    languages = ["English", "Korean", "Japanese"]
    categories = ["기술/프로그래밍", "학술/교육", "뉴스/기사"]

    print("\n" + ASCIIMASTER_ART)
    print("\n" + "=" * 80)
    print("Dashboard Demo - 대시보드가 실시간으로 업데이트됩니다".center(80))
    print("=" * 80 + "\n")

    for idx, url in enumerate(sample_urls, 1):
        dashboard.set_current_url(url)

        # 처리 중
        for i in range(5):
            dashboard.display()
            time.sleep(0.6)

        # 통계 업데이트
        dashboard.increment("processed")
        dashboard.add_tokens(150 + (idx * 50))

        # 언어 추가 (번갈아가며)
        lang = languages[idx % len(languages)]
        dashboard.add_language(lang)

        # 카테고리 추가 (번갈아가며)
        cat = categories[idx % len(categories)]
        dashboard.add_category(cat)

        # 저작권 상태
        is_safe = idx % 3 != 0  # 3개마다 하나는 unsafe
        if is_safe:
            dashboard.increment("saved")
            dashboard.increment("copyright_safe")
        else:
            dashboard.increment("copyright_unsafe")

    # 최종 화면
    dashboard.display()
    print("\n✓ Demo completed!")
    print(f"Total statistics:")
    print(f"  Processed: {dashboard.stats.processed}")
    print(f"  Saved: {dashboard.stats.saved}")
    print(f"  Total Tokens: {dashboard.stats.total_tokens:,}")
    print(f"  Speed: {dashboard.stats.tokens_per_minute:.1f} tokens/min")
    print(f"  Elapsed: {dashboard.stats.elapsed_time}\n")

    dashboard.stop()


if __name__ == "__main__":
    try:
        demo_dashboard()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(0)
