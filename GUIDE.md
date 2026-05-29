# ASCIIMASTER 사용 가이드

## 빠른 시작

### 1. 설치

```bash
# Python 3.9+ 필요
pip install -r requirements.txt
```

### 2. URL 목록 준비

`urls.txt` 파일을 만들고 수집할 URL을 한 줄씩 입력:

```
https://example.com/article1
https://example.com/article2
https://ko.wikipedia.org/wiki/...
```

### 3. 수집 실행

```bash
python scripts/collect.py --urls urls.txt --verbose
```

### 4. 데이터 분석

```bash
python scripts/analyze.py
```

### 5. 데이터 내보내기

```bash
# JSON 내보내기
python scripts/collect.py --urls urls.txt --export-json data.json

# CSV 내보내기
python scripts/collect.py --urls urls.txt --export-csv data.csv
```

## 설정 커스터마이징

`config.yaml` 파일을 수정하여 동작 커스터마이징:

### Crawler 설정

```yaml
crawler:
  max_workers: 5              # 동시 요청 수
  timeout: 10                 # 타임아웃 (초)
  respect_robots_txt: true    # robots.txt 준수
  delay_between_requests: 1.0 # 요청 간 대기
  max_retries: 3              # 재시도 횟수
```

### Copyright 설정

```yaml
copyright:
  enabled: true
  allowed_licenses:           # 허용 라이선스
    - "CC0"
    - "CC-BY"
    - "MIT"
```

### Language 설정

```yaml
language:
  supported_languages:        # 지원 언어
    - ko
    - en
    - ja
  min_confidence: 0.7         # 최소 신뢰도
```

### Classification 설정

```yaml
classification:
  categories:                 # 카테고리
    - "뉴스/기사"
    - "학술/교육"
    - "기술/프로그래밍"
  min_confidence: 0.6
```

## 고급 사용법

### 특정 언어로 필터링

```bash
python scripts/analyze.py --language en --limit 500
```

### 특정 카테고리 분석

```bash
python scripts/analyze.py --category "기술/프로그래밍"
```

### 보고서 생성

```bash
python scripts/analyze.py --report report.json
```

## 데이터베이스 구조

### documents 테이블

- `url`: 문서 URL (고유)
- `title`: 문서 제목
- `content`: 추출된 텍스트 내용
- `language_code`: 감지된 언어 코드
- `language_name`: 언어 이름
- `language_confidence`: 언어 감지 신뢰도
- `category`: 분류된 카테고리
- `category_confidence`: 분류 신뢰도
- `is_copyright_safe`: 저작권 안전성
- `copyright_confidence`: 저작권 검증 신뢰도
- `timestamp`: 수집 시간

### metadata 테이블

- 문서의 추가 메타데이터 저장

### stats 테이블

- 통계 정보 저장

## 저작권 검증 로직

ASCIIMASTER는 다음 방법으로 저작권을 검증합니다:

1. **도메인 화이트리스트**
   - Wikipedia, GitHub, ArXiv 등 신뢰할 수 있는 도메인

2. **라이선스 감지**
   - Creative Commons (CC-BY, CC0, CC-BY-SA)
   - Open Source Licenses (MIT, Apache, GPL)
   - Public Domain 표시

3. **메타데이터 확인**
   - Open Graph 라이선스
   - HTML meta tags
   - Schema.org 데이터

4. **텍스트 분석**
   - "All rights reserved" 확인
   - 저작권 기호(©) 확인
   - 의심 키워드 검사

## 언어 감지

지원 언어:
- Korean (ko)
- English (en)
- Japanese (ja)
- Chinese (zh)
- Spanish (es)
- French (fr)
- German (de)
- Russian (ru)

## 카테고리 분류

자동 카테고리 분류:
- **뉴스/기사**: 뉴스, 보도, 기사
- **블로그/의견**: 블로그, 리뷰, 칼럼
- **학술/교육**: 논문, 연구, 강의
- **기술/프로그래밍**: 코드, 개발, API
- **소설/문학**: 창작, 시, 이야기
- **법률/정책**: 법률, 규정, 정책
- **과학/연구**: 과학, 실험, 연구
- **일상/기타**: 기타 콘텐츠

## 로깅

로그는 `logs/asciimaster.log`에 저장됩니다.

```bash
# 로그 모니터링
tail -f logs/asciimaster.log
```

## 문제 해결

### robots.txt 관련 오류

robots.txt를 무시하려면 config.yaml에서:
```yaml
crawler:
  respect_robots_txt: false
```

### 언어 감지 실패

최소 신뢰도를 낮추거나 콘텐츠를 길게 제공:
```yaml
language:
  min_confidence: 0.5
```

### 메모리 부족

배치 크기를 줄이거나 `--limit` 옵션 사용:
```bash
python scripts/analyze.py --limit 100
```

## 성능 최적화

- `max_workers`를 높여서 동시 요청 증가 (단, 서버 부하 주의)
- `delay_between_requests`를 조정하여 폴라이트성 유지
- 데이터베이스에 인덱스 추가

## 법적 고지사항

ASCIIMASTER를 사용할 때:

1. **robots.txt 준수**: 웹사이트의 robots.txt를 항상 존중하세요
2. **약관 확인**: 각 웹사이트의 이용약관을 확인하세요
3. **저작권 존중**: CC0, CC-BY 등 명확한 라이선스를 가진 콘텐츠만 수집하세요
4. **레이트 제한**: 서버 부하를 고려하여 적절한 delay를 설정하세요
5. **법적 준수**: 해당 지역의 법률을 준수하세요

## 라이선스

MIT License - 자유롭게 사용, 수정, 배포 가능합니다.

## 기여

버그 리포트, 기능 제안, Pull Request를 환영합니다.

## 연락처

질문이나 피드백은 프로젝트 저장소를 통해 주세요.
