#!/bin/bash

# ASCIIMASTER 설정 스크립트

set -e

echo "🚀 ASCIIMASTER Setup"
echo "===================="
echo ""

# Python 버전 확인
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3이 설치되지 않았습니다."
    echo "brew install python3를 실행해주세요."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python 3 found: $PYTHON_VERSION"

# 가상 환경 생성
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# 가상 환경 활성화
source venv/bin/activate
echo "✓ Virtual environment activated"

# 의존성 설치
echo ""
echo "Installing dependencies..."
pip3 install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# 디렉토리 생성
mkdir -p data logs demo_data/dumps

echo ""
echo "✓ Setup completed successfully!"
echo ""
echo "📖 Quick Start:"
echo "  1. Run demo:    python3 demo.py"
echo "  2. Run tests:   python3 test_modules.py"
echo "  3. Collect data: python3 scripts/collect.py --urls urls.txt"
echo "  4. Analyze:     python3 scripts/analyze.py"
echo ""
echo "📚 Documentation:"
echo "  - README.md (overview)"
echo "  - GUIDE.md (detailed usage)"
echo "  - IMPLEMENTATION.md (technical details)"
echo ""
echo "Happy data collecting! 🎉"
