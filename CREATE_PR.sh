#!/bin/bash

# 🚀 Instruções para Criar o Pull Request

echo "════════════════════════════════════════════════════════════"
echo "  📝 CRIAR PULL REQUEST - WHISPER-MODAL Platform"
echo "════════════════════════════════════════════════════════════"
echo ""

# Get repo info
REPO_USER="leolefferdev-max"
REPO_NAME="WHISPER-MODAL.md"
BRANCH_NAME="claude/innovative-project-setup-011CUoL3ESHS9kfsjva9ZrAu"

# Generate GitHub URL
PR_URL="https://github.com/${REPO_USER}/${REPO_NAME}/compare/main...${BRANCH_NAME}?expand=1"

echo "✅ Branch criada e pushed: ${BRANCH_NAME}"
echo "✅ Commits: 2 (feat + docs)"
echo "✅ Arquivos: 27 arquivos criados"
echo ""
echo "════════════════════════════════════════════════════════════"
echo "  🌐 ABRA ESTA URL NO NAVEGADOR:"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "${PR_URL}"
echo ""
echo "════════════════════════════════════════════════════════════"
echo "  📋 PREENCHA O PR:"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Título:"
echo "  🚀 WHISPER-MODAL: AI Content Atomizer Platform"
echo ""
echo "Descrição:"
echo "  Copie o conteúdo do arquivo: PR_DESCRIPTION.md"
echo "  (Está na raiz do projeto)"
echo ""
echo "════════════════════════════════════════════════════════════"
echo "  ✅ DEPOIS:"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "1. Clique em 'Create Pull Request'"
echo "2. PR estará criado e pronto para review!"
echo "3. Código seguro no GitHub ✅"
echo ""
echo "════════════════════════════════════════════════════════════"
echo ""

# Try to open in browser (optional)
if command -v xdg-open &> /dev/null; then
    read -p "Abrir URL automaticamente? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        xdg-open "${PR_URL}"
    fi
elif command -v open &> /dev/null; then
    read -p "Abrir URL automaticamente? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        open "${PR_URL}"
    fi
fi

echo "✨ URL copiada para criar o PR!"
echo ""
