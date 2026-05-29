#!/bin/bash
# ASCIIMASTER 실행 스크립트 - venv 자동 활성화

cd "$(dirname "$0")"
source venv/bin/activate

case "$1" in
  collect)
    python3 scripts/collect_simple.py "${@:2}"
    ;;
  crawl)
    python3 scripts/collect_recursive.py "${@:2}"
    ;;
  analyze)
    python3 scripts/analyze.py "${@:2}"
    ;;
  stats)
    python3 << 'EOF'
import sqlite3
conn = sqlite3.connect("data/asciimaster.db")
conn.row_factory = sqlite3.Row

total = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
tokens = conn.execute("SELECT SUM(LENGTH(content)) FROM documents").fetchone()[0] or 0
print(f"\n📊 ASCIIMASTER 데이터 현황")
print(f"{'─'*40}")
print(f"  총 문서:  {total:>6,} 개")
print(f"  총 토큰:  {tokens//5:>6,} 개 (추정)")

print(f"\n  📁 카테고리:")
for r in conn.execute("SELECT category, COUNT(*) n FROM documents GROUP BY category ORDER BY n DESC"):
    bar = "█" * (r['n'] * 20 // max(total,1))
    print(f"    {r['category']:<15} {bar:<20} {r['n']}")

print(f"\n  🌍 언어:")
for r in conn.execute("SELECT language_name, COUNT(*) n FROM documents GROUP BY language_name ORDER BY n DESC"):
    print(f"    {r['language_name']:<15} {r['n']}")
print()
EOF
    ;;
  *)
    echo ""
    echo "사용법:"
    echo "  ./run.sh collect  --urls urls.txt        # 일반 수집"
    echo "  ./run.sh crawl    --urls urls.txt         # 재귀 수집 (링크 자동 따라가기)"
    echo "  ./run.sh analyze                          # 분석"
    echo "  ./run.sh stats                            # 빠른 통계"
    echo ""
    ;;
esac
