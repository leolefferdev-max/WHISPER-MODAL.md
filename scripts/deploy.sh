#!/bin/bash

# WHISPER-MODAL Deployment Script
# Deploys all Modal apps and services

set -e  # Exit on error

echo "╔══════════════════════════════════════════════════════════╗"
echo "║     WHISPER-MODAL Platform Deployment                   ║"
echo "║     AI Content Atomizer on Modal Infrastructure         ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Modal CLI is installed
if ! command -v modal &> /dev/null; then
    echo -e "${RED}❌ Modal CLI not found${NC}"
    echo "Install with: pip install modal"
    exit 1
fi

echo -e "${GREEN}✅ Modal CLI found${NC}"

# Check Modal authentication
echo ""
echo "🔑 Checking Modal authentication..."
if ! modal token ls &> /dev/null; then
    echo -e "${YELLOW}⚠️  Not authenticated with Modal${NC}"
    echo "Authenticate with: modal token new"
    exit 1
fi

echo -e "${GREEN}✅ Authenticated with Modal${NC}"

# Check for required secrets
echo ""
echo "🔐 Checking required secrets..."

SECRETS_MISSING=0

if ! modal secret ls | grep -q "anthropic-api-key"; then
    echo -e "${RED}❌ Missing secret: anthropic-api-key${NC}"
    echo "Create with: modal secret create anthropic-api-key ANTHROPIC_API_KEY=<your-key>"
    SECRETS_MISSING=1
fi

if [ $SECRETS_MISSING -eq 1 ]; then
    echo ""
    echo -e "${RED}⚠️  Please create missing secrets before deploying${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All required secrets found${NC}"

# Deploy Modal apps
echo ""
echo "🚀 Deploying Modal apps..."
echo ""

# Deploy Whisper transcriber
echo "📦 Deploying Whisper transcriber..."
modal deploy src/whisper_modal.py
echo -e "${GREEN}✅ Whisper transcriber deployed${NC}"
echo ""

# Deploy content atomizer
echo "📦 Deploying content atomizer..."
modal deploy src/content_atomizer.py
echo -e "${GREEN}✅ Content atomizer deployed${NC}"
echo ""

# Deploy API (optional - can also run locally)
echo "📦 Deploying FastAPI backend..."
# Note: You might want to deploy this separately or run locally
# modal deploy src/api.py
echo -e "${YELLOW}⚠️  API deployment skipped (run locally with: python src/api.py)${NC}"
echo ""

# Summary
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║              Deployment Complete! 🎉                     ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Deployed components:"
echo "  ✅ Whisper transcriber (GPU-accelerated)"
echo "  ✅ Content atomizer (multi-platform)"
echo ""
echo "🔗 Next steps:"
echo "  1. Run examples: modal run examples/example_usage.py"
echo "  2. Start API: python src/api.py"
echo "  3. Test transcription: modal run src/whisper_modal.py --audio-file test.mp3"
echo ""
echo "📚 Documentation: See README.md and docs/"
echo "💰 Monitor costs: modal app logs whisper-modal-atomizer"
echo ""
echo -e "${GREEN}Happy transcribing! 🎙️${NC}"
