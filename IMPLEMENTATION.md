# ASCIIMASTER 구현 문서

## 프로젝트 개요

ASCIIMASTER는 법적으로 수집 가능한 웹 콘텐츠를 자동으로 수집하고, 저작권을 검증한 후, 언어와 카테고리별로 분류하는 LLM 학습 데이터 수집기입니다.

## 핵심 기능

### 1. Web Crawler (`asciimaster/crawler.py`)
- **robots.txt 준수**: 웹사이트의 robots.txt 파일 자동 확인
- **레이트 제한**: 도메인별 요청 간 적절한 지연 설정
- **재시도 로직**: 실패한 요청에 대한 exponential backoff
- **메타데이터 추출**: HTML meta tags, Open Graph, Schema.org 정보 추출
- **텍스트 정제**: 스크립트/스타일 제거 후 깔끔한 텍스트만 추출

### 2. Copyright Checker (`asciimaster/copyright_checker.py`)
저작권 검증을 위해 4단계 프로세스 적용:
1. **도메인 화이트리스트**: Wikipedia, GitHub, ArXiv 등 신뢰할 수 있는 도메인
2. **라이선스 감지**: Creative Commons, Open Source, Public Domain 라이선스 감지
3. **메타데이터 분석**: Open Graph, HTML meta tags의 라이선스 정보
4. **텍스트 분석**: "All rights reserved" 등 저작권 표시 감지

결과: `is_safe` (Boolean) + `confidence` (0-1 점수)

### 3. Language Detector (`asciimaster/language_detector.py`)
- **자동 언어 감지**: langdetect 라이브러리 사용
- **신뢰도 계산**: 각 언어의 확률 점수 계산
- **다중 언어 지원**: 한국어, 영어, 일본어, 중국어 등 주요 언어
- **다중 언어 감지**: 하나의 텍스트에서 여러 언어 감지 가능

### 4. Content Classifier (`asciimaster/classifier.py`)
키워드 기반 + 구조 분석을 통한 분류:
- **뉴스/기사**: 현재성, 보도 키워드
- **블로그/의견**: 개인 관점, 리뷰 키워드
- **학술/교육**: 논문, 연구, 강의 관련 용어
- **기술/프로그래밍**: 코드, API, 개발 용어
- **소설/문학**: 창작, 시, 이야기 관련
- **법률/정책**: 법률, 규정, 정책 관련
- **과학/연구**: 과학, 실험, 연구 관련
- **일상/기타**: 기타 일반 콘텐츠

특징:
- 구조 분석 (제목 비율, 코드 블록, 링크 비율)
- 가중치 기반 점수 계산
- 상위 3 카테고리 반환

### 5. Data Storage (`asciimaster/storage.py`)
SQLite 기반 데이터 저장 및 내보내기:
- **documents 테이블**: 수집된 문서 저장
- **metadata 테이블**: 추가 메타데이터 저장
- **stats 테이블**: 통계 정보 저장
- **JSON/CSV 내보내기**: 분석용 데이터 포맷 변환
- **필터링 쿼리**: 언어, 카테고리, 저작권 상태별 조회

## 사용 흐름

### 1. 데이터 수집

```bash
python scripts/collect.py --urls urls.txt --verbose
```

흐름:
1. URL 목록 로드
2. 각 URL에 대해:
   - robots.txt 확인
   - HTTP 요청 (레이트 제한 적용)
   - HTML 파싱 및 텍스트 추출
   - 메타데이터 추출
   - 저작권 검증
   - 언어 감지
   - 카테고리 분류
   - 저작권 안전한 것만 데이터베이스에 저장

### 2. 데이터 분석

```bash
python scripts/analyze.py
```

기능:
- 전체 통계 (총 문서 수, 언어별, 카테고리별)
- 문서 길이 분석
- 신뢰도 분석
- 샘플 문서 표시

### 3. 데이터 내보내기

```bash
python scripts/collect.py --urls urls.txt --export-json data.json
python scripts/collect.py --urls urls.txt --export-csv data.csv
```

## 데이터 구조

### Document Record

```json
{
  "url": "https://example.com/article",
  "title": "Article Title",
  "content": "Full text content...",
  "language_code": "en",
  "language_name": "English",
  "language_confidence": 0.95,
  "category": "뉴스/기사",
  "category_confidence": 0.85,
  "is_copyright_safe": true,
  "copyright_confidence": 0.9,
  "metadata": {
    "description": "Article description",
    "author": "John Doe",
    "license": "CC-BY"
  }
}
```

## 설정 시스템

`config.yaml`를 통한 완전한 설정 커스터마이징:

```yaml
crawler:
  max_workers: 5              # 병렬 처리 워커 수
  timeout: 10                 # HTTP 타임아웃
  respect_robots_txt: true    # robots.txt 준수
  delay_between_requests: 1.0 # 요청 간 지연 (초)
  max_retries: 3              # 재시도 횟수

copyright:
  enabled: true
  allowed_licenses:           # 허용할 라이선스
    - "CC0"
    - "CC-BY"
    - "MIT"
  suspicious_keywords:        # 저작권 위험 키워드
    - "All rights reserved"

language:
  supported_languages:        # 지원할 언어
    - ko
    - en
  min_confidence: 0.7         # 최소 감지 신뢰도

classification:
  categories: [...]           # 분류 카테고리
  min_confidence: 0.6         # 최소 분류 신뢰도

storage:
  db_path: "data/asciimaster.db"
  dump_dir: "data/dumps"
  save_json: true
  save_csv: true
```

## 테스트

```bash
# 모듈 테스트
python test_modules.py
```

테스트 내용:
- 저작권 체커: 안전한 콘텐츠, 보호된 콘텐츠, 화이트리스트 도메인
- 언어 감지: 영어, 한국어, 다중 언어
- 카테고리 분류: 뉴스, 학술, 기술, 배치 처리

## 성능 특성

- **처리량**: 설정에 따라 초당 1-10개 URL 처리 가능
- **메모리**: 배치당 약 100MB (문서 100개 기준)
- **저장소**: SQLite 데이터베이스, CSV/JSON 내보내기

## 라이센스 및 법적 사항

### ASCIIMASTER 자체
- MIT License: 자유롭게 사용, 수정, 배포 가능

### 수집된 데이터
- **크롤링 정책 준수**
  - robots.txt 자동 준수
  - User-Agent 식별
  - 적절한 레이트 제한

- **저작권 존중**
  - CC0, CC-BY, MIT 등 명시된 라이선스만 수집
  - "All rights reserved" 콘텐츠 자동 제외
  - 도메인 기반 신뢰성 검증

- **이용약관 준수**
  - 각 웹사이트의 이용약관 준수
  - 개인 정보 보호
  - 비상업적 사용 유도

## 향후 개선 사항

1. **머신러닝 분류**: TF-IDF, SVM 등을 통한 더 정확한 분류
2. **병렬 처리**: 멀티프로세싱을 통한 성능 향상
3. **웹훅**: 외부 API와의 연동
4. **UI 대시보드**: 웹 기반 모니터링 인터페이스
5. **캐싱**: Redis 등을 통한 결과 캐싱
6. **통계 시각화**: Matplotlib/Plotly를 통한 그래프
7. **품질 보증**: 자동 품질 검사 및 이상 탐지

## 프로젝트 구조

```
ASCIIMASTER/
├── README.md              # 프로젝트 개요
├── GUIDE.md              # 사용 가이드
├── IMPLEMENTATION.md     # 이 파일
├── requirements.txt      # 의존성
├── config.yaml          # 설정 파일
├── sample_urls.txt      # 샘플 URL 목록
├── test_modules.py      # 모듈 테스트
├── .gitignore          # Git 무시 파일
├── asciimaster/        # 메인 패키지
│   ├── __init__.py
│   ├── crawler.py          # 웹 크롤러
│   ├── copyright_checker.py # 저작권 검증
│   ├── language_detector.py # 언어 감지
│   ├── classifier.py       # 카테고리 분류
│   └── storage.py          # 데이터 저장소
└── scripts/            # 실행 스크립트
    ├── collect.py      # 데이터 수집
    └── analyze.py      # 데이터 분석
```

## 시작하기

1. **설치**
   ```bash
   pip install -r requirements.txt
   ```

2. **URL 준비**
   - sample_urls.txt를 수정하거나 새로운 urls.txt 작성

3. **수집 실행**
   ```bash
   python scripts/collect.py --urls urls.txt --verbose
   ```

4. **분석**
   ```bash
   python scripts/analyze.py
   ```

5. **내보내기**
   ```bash
   python scripts/collect.py --urls urls.txt --export-json data.json
   ```

## 문의 및 기여

이슈 리포트, 기능 제안, Pull Request를 환영합니다.
