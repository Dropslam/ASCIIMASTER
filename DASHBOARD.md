# ASCIIMASTER 대시보드 가이드

## 개요

ASCIIMASTER는 CLI 기반의 실시간 수집 대시보드를 제공합니다. 수집 중에 다음 정보를 실시간으로 확인할 수 있습니다:

- 📊 **수집 통계**: 처리된 문서, 저장된 문서, 실패한 문서
- 🔤 **토큰 통계**: 총 토큰 수, 분당 토큰 수
- ⚡ **처리 속도**: 분당 URL 처리 속도
- 🌍 **언어 분포**: 감지된 언어별 통계 (Top 5)
- 🏷️ **카테고리 분포**: 분류된 카테고리별 통계 (Top 5)
- 🔐 **저작권 상태**: 안전한 콘텐츠 vs 위험한 콘텐츠
- ⟳ **현재 작업**: 지금 크롤링 중인 URL

## 사용법

### 1️⃣ 대시보드 데모

먼저 대시보드의 모양을 확인해보세요:

```bash
source venv/bin/activate
python3 demo_dashboard.py
```

**출력 예:**
```
╭────────────────────── ASCIIMASTER Collection Dashboard ──────────────────────╮
│                                                                              │
│    ✓ Processed: 8 | Saved: 6 | Failed: 2                                     │
│    ◆ Total Tokens: 1,250 | Speed: 125.5 tokens/min                           │
│    ⚡ URL Speed: 0.80 urls/min | Elapsed: 10m 30s                            │
│                                                                              │
│    ⟳ Processing: https://en.wikipedia.org/wiki/Deep_learning                 │
│                                                                              │
│    ✓ Copyright Safe: 6 (100.0%) ✗ Unsafe: 0                                  │
│                                                                              │
│    ╭─ Languages ─╮    ╭─ Categories ─╮                                       │
│    │  English  5 │    │  학술/교육   3 │                                    │
│    │  Korean   1 │    │  기술/프로그 3 │                                    │
│    │            │    │               │                                       │
│    ╰────────────╯    ╰───────────────╯                                       │
│                                                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

### 2️⃣ 실제 데이터 수집 (대시보드 포함)

대시보드를 표시하며 데이터를 수집합니다:

```bash
python3 scripts/collect_interactive.py --urls urls.txt
```

**옵션:**
```bash
# 기본 사용
python3 scripts/collect_interactive.py --urls urls.txt

# 최대 50개 문서 수집
python3 scripts/collect_interactive.py --urls urls.txt --max-documents 50

# JSON으로 내보내기
python3 scripts/collect_interactive.py --urls urls.txt --export-json data.json

# CSV로 내보내기
python3 scripts/collect_interactive.py --urls urls.txt --export-csv data.csv

# 모두 수행
python3 scripts/collect_interactive.py \
  --urls urls.txt \
  --max-documents 100 \
  --export-json data.json \
  --export-csv data.csv
```

## 대시보드 읽는 방법

### 상단 통계

```
✓ Processed: 25 | Saved: 20 | Failed: 5
```
- **Processed**: 처리한 URL 총 개수
- **Saved**: 저작권 안전 & 저장된 문서
- **Failed**: 저작권 위험 & 저장하지 않은 문서

### 토큰 통계

```
◆ Total Tokens: 125,450 | Speed: 2,350 tokens/min
```
- **Total Tokens**: 수집된 토큰(단어) 총 개수
- **Speed**: 분당 토큰 처리 속도
  - 1분당 몇 개의 토큰을 처리하는지 보여줍니다
  - 높을수록 빠른 수집

### 처리 속도

```
⚡ URL Speed: 0.75 urls/min | Elapsed: 5m 30s
```
- **URL Speed**: 분당 처리하는 URL 개수
  - 1분당 약 0.75개 URL 처리 중
- **Elapsed**: 지금까지 소요된 시간

### 현재 작업

```
⟳ Processing: https://en.wikipedia.org/wiki/Machine_learning
```
- 지금 크롤링 중인 URL을 표시

### 저작권 상태

```
✓ Copyright Safe: 6 (100.0%) ✗ Unsafe: 0
```
- **Safe**: 저작권 안전 판정된 문서
- **Unsafe**: 저작권 위험 판정된 문서 (저장하지 않음)

### 언어별 분포

```
Languages
  English     █████████░ 10
  Korean      ███████░░░ 7
  Japanese    █████░░░░░ 5
```
- Top 5 언어와 각 언어의 문서 개수
- 막대 그래프로 상대적 비교

### 카테고리별 분포

```
Categories
  기술/프로그 █████████░ 12
  학술/교육   ███████░░░ 8
  뉴스/기사   ████░░░░░░ 5
```
- Top 5 카테고리와 각 카테고리의 문서 개수
- 막대 그래프로 상대적 비교

## 실시간 모니터링 팁

### 1. 속도 확인

```
Speed: 125.5 tokens/min
```
- **느린 속도** (< 100 tokens/min): 서버 부하, 네트워크 지연 확인
- **보통 속도** (100-300 tokens/min): 정상 속도
- **빠른 속도** (> 300 tokens/min): 최적 성능

### 2. 저작권 비율

```
Safe: 14 (87.5%) Unsafe: 2
```
- 저작권 안전한 문서가 많을수록 좋습니다
- 매우 낮은 비율 (< 50%)이면 URL 소스 검토 필요

### 3. 언어 다양성

```
English: 15, Korean: 8, Japanese: 2
```
- 다양한 언어를 수집하고 싶다면 URL 소스 조정
- 특정 언어에 편중되어 있는지 확인

### 4. 카테고리 균형

```
학술/교육: 12, 기술/프로그래밍: 10, 뉴스/기사: 3
```
- 특정 카테고리에 편중되어 있는지 확인
- 필요시 URL 소스 다양화

## 트러블슈팅

### 대시보드가 업데이트되지 않음

```bash
# 로그 확인
tail -f logs/asciimaster.log
```

### 속도가 매우 느림

```yaml
# config.yaml에서 설정 조정:
crawler:
  max_workers: 10      # 5 → 10으로 증가
  delay_between_requests: 0.5  # 1.0 → 0.5로 감소
```

### 메모리 부족

```bash
# 더 작은 배치로 실행
python3 scripts/collect_interactive.py \
  --urls urls.txt \
  --max-documents 10  # 작은 수로 시작
```

### 중단하고 싶을 때

```
Ctrl + C
```
- 언제든지 중단 가능
- 저장된 데이터는 유지됩니다

## 대시보드 없이 수집

기존 방식 (프로그레스 바 없음):

```bash
python3 scripts/collect.py --urls urls.txt --verbose
```

## 대시보드 커스터마이징

`asciimaster/dashboard.py`를 수정하여 커스터마이징할 수 있습니다:

### 새로운 통계 추가

```python
# dashboard.py의 CollectionStats 클래스에 추가
self.custom_stat = 0

# render_dashboard에서 표시
grid.add_row(f"[bold]Custom:[/] {self.stats.custom_stat}")
```

### 갱신 빈도 조정

```python
# collect_interactive.py에서:
dashboard_thread = threading.Thread(
    target=lambda: dashboard.live_display(update_interval=0.2),  # 0.5 → 0.2
    daemon=True
)
```

### 색상 변경

```python
# 색상 옵션: cyan, green, red, yellow, magenta, blue, white, gray
Text(ASCIIMASTER_ART, style="magenta")  # cyan → magenta
```

## 성능 최적화

### 빠른 수집을 위해

```bash
python3 scripts/collect_interactive.py \
  --urls urls.txt \
  --max-documents 100
```

그리고 config.yaml 수정:
```yaml
crawler:
  max_workers: 20
  delay_between_requests: 0.2
```

### 안정적인 수집을 위해

```yaml
crawler:
  max_workers: 3
  delay_between_requests: 2.0
```

## 데이터 분석

수집 후 분석:

```bash
# 기본 분석
python3 scripts/analyze.py

# 특정 언어만
python3 scripts/analyze.py --language en

# 특정 카테고리만
python3 scripts/analyze.py --category "기술/프로그래밍"

# 보고서 생성
python3 scripts/analyze.py --report report.json
```

## 자동 스크립트

정기적으로 수집하기:

```bash
#!/bin/bash
while true; do
  python3 scripts/collect_interactive.py \
    --urls urls.txt \
    --max-documents 20 \
    --export-json data_$(date +%Y%m%d).json
  
  sleep 86400  # 24시간 대기
done
```

---

**팁**: 대시보드를 보면서 수집 상황을 실시간으로 모니터링하세요! 🚀
