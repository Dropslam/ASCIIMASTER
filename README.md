# ASCIIMASTER - LLM Training Data Collector

```
▗▄▖  ▗▄▄▖ ▗▄▄▖▗▄▄▄▖▗▄▄▄▖▗▖  ▗▖ ▗▄▖  ▗▄▄▖▗▄▄▄▖▗▄▄▄▖▗▄▄▖
▐▌ ▐▌▐▌   ▐▌     █    █  ▐▛▚▞▜▌▐▌ ▐▌▐▌     █  ▐▌   ▐▌ ▐▌
▐▛▀▜▌ ▝▀▚▖▐▌     █    █  ▐▌  ▐▌▐▛▀▜▌ ▝▀▚▖  █  ▐▛▀▀▘▐▛▀▚▖
▐▌ ▐▌▗▄▄▞▘▝▚▄▄▖▗▄█▄▖▗▄█▄▖▐▌  ▐▌▐▌ ▐▌▗▄▄▞▘  █  ▐▙▄▄▖▐▌ ▐▌
         LLM Training Data Collector
```

웹에서 법적으로 수집 가능한 데이터를 찾아 저작권을 체크하고, 언어/카테고리별로 분류하는 LLM 학습 데이터 수집기입니다.

## 특징

- **Web Crawler**: robots.txt 준수, 레이트 제한, User-Agent 식별
- **Copyright Checker**: 메타데이터, 라이선스 표시, 저작권 정보 검증
- **Language Detection**: 자동 언어 감지
- **Category Classification**: ML 기반 자동 분류
- **Data Management**: 중복 제거, 메타데이터 저장

## 구조

```
ASCIIMASTER/
├── README.md
├── requirements.txt
├── config.yaml
├── asciimaster/
│   ├── __init__.py
│   ├── crawler.py          # 웹 크롤러
│   ├── copyright_checker.py # 저작권 검증
│   ├── language_detector.py # 언어 감지
│   ├── classifier.py        # 카테고리 분류
│   └── storage.py           # 데이터 저장
└── scripts/
    ├── collect.py           # 메인 수집 스크립트
    └── analyze.py           # 수집 데이터 분석
```

## 사용법

```bash
# 데이터 수집
python scripts/collect.py --urls urls.txt --output data/

# 데이터 분석
python scripts/analyze.py --data data/
```

## 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.
