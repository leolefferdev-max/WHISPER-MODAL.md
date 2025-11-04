#!/bin/bash

# WHISPER-MODAL Setup Script
# Automated setup for development environment

set -e  # Exit on error

echo "╔══════════════════════════════════════════════════════════╗"
echo "║     WHISPER-MODAL Platform Setup                        ║"
echo "║     AI Content Atomizer Installation                    ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check Python version
echo "🐍 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.11"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo -e "${RED}❌ Python 3.11+ required (found $PYTHON_VERSION)${NC}"
    echo "Install Python 3.11+ from https://www.python.org/"
    exit 1
fi

echo -e "${GREEN}✅ Python $PYTHON_VERSION${NC}"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source venv/bin/activate || {
    echo -e "${RED}❌ Failed to activate virtual environment${NC}"
    exit 1
}

echo -e "${GREEN}✅ Virtual environment activated${NC}"

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip -q
echo -e "${GREEN}✅ Pip upgraded${NC}"

# Install dependencies
echo ""
echo "📚 Installing dependencies..."
pip install -r requirements.txt -q
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Install Modal CLI
echo ""
echo "🚀 Installing Modal CLI..."
pip install modal -q
echo -e "${GREEN}✅ Modal CLI installed${NC}"

# Check Modal authentication
echo ""
echo "🔑 Checking Modal authentication..."
if modal token ls &> /dev/null; then
    echo -e "${GREEN}✅ Already authenticated with Modal${NC}"
else
    echo -e "${YELLOW}⚠️  Not authenticated with Modal${NC}"
    echo ""
    echo "Please authenticate with Modal:"
    echo -e "${BLUE}modal token new${NC}"
    echo ""
    read -p "Press Enter after authenticating..."
fi

# Check for secrets
echo ""
echo "🔐 Checking required secrets..."

if ! modal secret ls 2>/dev/null | grep -q "anthropic-api-key"; then
    echo -e "${YELLOW}⚠️  Missing secret: anthropic-api-key${NC}"
    echo ""
    echo "To create the secret, run:"
    echo -e "${BLUE}modal secret create anthropic-api-key ANTHROPIC_API_KEY=<your-key>${NC}"
    echo ""
    echo "Get your API key from: https://console.anthropic.com/"
    echo ""
else
    echo -e "${GREEN}✅ anthropic-api-key secret found${NC}"
fi

# Setup web frontend
echo ""
echo "🌐 Setting up web frontend..."
if command -v npm &> /dev/null; then
    cd web
    if [ ! -d "node_modules" ]; then
        echo "Installing npm dependencies..."
        npm install -q
        echo -e "${GREEN}✅ Web dependencies installed${NC}"
    else
        echo -e "${YELLOW}⚠️  Node modules already installed${NC}"
    fi
    cd ..
else
    echo -e "${YELLOW}⚠️  npm not found, skipping web setup${NC}"
    echo "Install Node.js from https://nodejs.org/"
fi

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p examples/sample_audio
mkdir -p tests/fixtures
mkdir -p logs
mkdir -p cache
echo -e "${GREEN}✅ Directories created${NC}"

# Setup complete
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║              Setup Complete! 🎉                          ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Next steps:"
echo ""
echo "1. Make sure you have created the Anthropic API secret:"
echo -e "   ${BLUE}modal secret create anthropic-api-key ANTHROPIC_API_KEY=<key>${NC}"
echo ""
echo "2. Deploy to Modal:"
echo -e "   ${BLUE}./scripts/deploy.sh${NC}"
echo ""
echo "3. Try the example:"
echo -e "   ${BLUE}modal run src/whisper_modal.py --audio-file examples/test.mp3${NC}"
echo ""
echo "4. Start the API server:"
echo -e "   ${BLUE}python src/api.py${NC}"
echo ""
echo "5. Start the web interface:"
echo -e "   ${BLUE}cd web && npm run dev${NC}"
echo ""
echo "📚 Documentation:"
echo "   - Quick Start: docs/QUICK_START.md"
echo "   - API Reference: docs/API_REFERENCE.md"
echo "   - Use Cases: docs/USE_CASES.md"
echo ""
echo -e "${GREEN}Happy transcribing! 🎙️✨${NC}"
