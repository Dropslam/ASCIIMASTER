# ASCIIMASTER - 빠른 시작 가이드

## 📋 필수 요구사항

- macOS (또는 Linux)
- Python 3.9 이상
- 인터넷 연결

## 🚀 1단계: 초기 설정 (2분)

```bash
cd /Users/jounwon/Projects/ASCIIMASTER
chmod +x setup.sh
./setup.sh
```

또는 수동으로:

```bash
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
mkdir -p data logs demo_data/dumps
```

## ▶️ 2단계: 데모 실행 (1분)

ASCIIMASTER가 제대로 작동하는지 테스트:

```bash
source venv/bin/activate
python3 demo.py
```

**출력:**
```
======================================================================
            ASCIIMASTER - LLM Training Data Collector Demo            
======================================================================

📚 Demo Samples Processing...
✓ Demo Complete!

Data saved to: demo_data/asciimaster.db
```

## 📊 3단계: 모듈 테스트 (30초)

각 기능을 개별 테스트:

```bash
python3 test_modules.py
```

**테스트 내용:**
- ✓ Copyright Checker (저작권 검증)
- ✓ Language Detector (언어 감지)
- ✓ Content Classifier (카테고리 분류)

## 🌐 4단계: 실제 데이터 수집

### A. URL 목록 준비

`urls.txt` 파일 생성:

```bash
cat > urls.txt << 'EOF'
https://en.wikipedia.org/wiki/Machine_learning
https://en.wikipedia.org/wiki/Artificial_intelligence
https://ko.wikipedia.org/wiki/기계_학습
EOF
```

**권장 출처:**
- Wikipedia (CC-BY-SA)
- ArXiv (Open Access)
- GitHub (Various open licenses)
- Gutenberg.org (Public Domain)
- Commons.wikimedia.org (CC licenses)

### B. 데이터 수집

```bash
python3 scripts/collect.py --urls urls.txt --verbose
```

**옵션:**
- `--max-documents 100`: 최대 100개 수집
- `--verbose`: 상세 로깅

### C. 데이터 내보내기

```bash
# JSON 형식
python3 scripts/collect.py --urls urls.txt --export-json data.json

# CSV 형식
python3 scripts/collect.py --urls urls.txt --export-csv data.csv
```

## 📈 5단계: 데이터 분석

### 전체 통계

```bash
python3 scripts/analyze.py
```

**출력:**
```
=== Basic Statistics ===
Total Documents: 123
By Language:
  English: 87 (70.7%)
  Korean: 36 (29.3%)
By Category:
  뉴스/기사: 45
  학술/교육: 38
  기술/프로그래밍: 40
```

### 특정 언어로 필터링

```bash
python3 scripts/analyze.py --language en
```

### 특정 카테고리 분석

```bash
python3 scripts/analyze.py --category "기술/프로그래밍"
```

### 분석 보고서 생성

```bash
python3 scripts/analyze.py --report report.json
```

## 📁 파일 구조

수집 후 생성되는 파일들:

```
ASCIIMASTER/
├── data/
│   ├── asciimaster.db      # 메인 데이터베이스 (SQLite)
│   ├── dumps/
│   │   ├── data.json       # JSON 내보내기
│   │   └── data.csv        # CSV 내보내기
│   └── ...
├── logs/
│   └── asciimaster.log     # 실행 로그
└── demo_data/              # 데모 데이터
    └── asciimaster.db
```

## ⚙️ 설정 커스터마이징

`config.yaml`를 수정하여 동작 커스터마이징:

### 동시 요청 수 증가 (빠른 수집)

```yaml
crawler:
  max_workers: 10           # 기본값: 5
  delay_between_requests: 0.5  # 기본값: 1.0
```

### 새로운 카테고리 추가

```yaml
classification:
  categories:
    - "뉴스/기사"
    - "블로그/의견"
    - "내_커스텀_카테고리"  # 새로 추가
```

### 언어 설정 변경

```yaml
language:
  supported_languages:
    - ko
    - en
    - es    # 스페인어 추가
```

## 🔍 데이터베이스 확인

### SQLite 직접 조회

```bash
source venv/bin/activate
python3 << 'EOF'
import sqlite3
conn = sqlite3.connect('data/asciimaster.db')
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM documents")
print(f"Total documents: {cursor.fetchone()[0]}")
conn.close()
EOF
```

### JSON/CSV 파일 확인

```bash
# JSON 확인
python3 -m json.tool data/dumps/data.json | head -50

# CSV 확인
head -10 data/dumps/data.csv
```

## 🎯 일반적인 작업 흐름

### 1. 특정 도메인에서만 수집

```bash
# example.com과 wikipedia.org에서만 수집
cat > urls.txt << 'EOF'
https://en.wikipedia.org/wiki/Article1
https://en.wikipedia.org/wiki/Article2
EOF

python3 scripts/collect.py --urls urls.txt
```

### 2. 한국어 데이터만 추출

```bash
python3 scripts/analyze.py --language ko --export-csv korean_data.csv
```

### 3. 학술 콘텐츠만 수집

```python
# scripts/collect.py 수정하여 필터링
# if category_info['category'] == '학술/교육':
#     save_document(...)
```

### 4. 정기적으로 새 데이터 추가

```bash
# 매일 10개씩 수집
while true; do
  python3 scripts/collect.py --urls new_urls.txt --max-documents 10
  sleep 86400  # 24시간
done
```

## 📚 다음 단계

1. **문서 읽기**: `README.md` (개요), `GUIDE.md` (상세)
2. **설정 튜닝**: `config.yaml` 수정
3. **스크립트 커스터마이징**: `scripts/collect.py` 수정
4. **데이터 시각화**: pandas로 분석 및 시각화

## 🆘 트러블슈팅

### "command not found: python3"
```bash
# Homebrew로 설치
brew install python3
```

### "ModuleNotFoundError"
```bash
# 가상 환경 활성화 확인
source venv/bin/activate
which python3  # venv/bin/python3 이어야 함
```

### 수집이 너무 느림
```yaml
# config.yaml에서:
crawler:
  max_workers: 20  # 증가
  delay_between_requests: 0.1  # 감소
```

### robots.txt 제한 무시
```yaml
crawler:
  respect_robots_txt: false  # 주의: 웹사이트 규칙 위반!
```

## 📞 도움말

```bash
# 각 스크립트의 옵션 확인
python3 scripts/collect.py --help
python3 scripts/analyze.py --help
python3 demo.py --help
```

## 💡 팁

1. **시작은 Wikipedia로**: 저작권 문제가 없고 안정적
2. **작게 시작**: `--max-documents 10`으로 테스트 후 확대
3. **로그 모니터링**: `tail -f logs/asciimaster.log`
4. **레이트 제한**: 최대 1초에 1개 요청 (기본값)
5. **정기 백업**: `data/asciimaster.db` 자주 백업

## 🎓 학습 자료

- **웹 크롤링**: `asciimaster/crawler.py` (robots.txt, 레이트 제한)
- **저작권**: `asciimaster/copyright_checker.py` (라이선스 감지)
- **NLP**: `asciimaster/language_detector.py` (언어 감지)
- **분류**: `asciimaster/classifier.py` (카테고리 분류)

## ✨ 다음 기능

향후 추가될 예정인 기능:
- [ ] 웹 UI 대시보드
- [ ] 멀티프로세싱 (더 빠른 수집)
- [ ] Elasticsearch 통합
- [ ] 자동 스케줄링
- [ ] API 서버

---

**지금 바로 시작하세요!** 🚀

```bash
cd /Users/jounwon/Projects/ASCIIMASTER
source venv/bin/activate
python3 demo.py
```
