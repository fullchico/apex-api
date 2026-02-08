#!/bin/bash

# ============================================
# Script para testar importação completa
# ============================================

echo "════════════════════════════════════════════════════"
echo "  Teste de Importação - Apex API"
echo "════════════════════════════════════════════════════"
echo ""

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 1. Verificar se API está rodando
echo -e "${BLUE}[1/4] Verificando se API está rodando...${NC}"
if curl -s http://127.0.0.1:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API está rodando${NC}"
else
    echo -e "${RED}❌ API não está rodando!${NC}"
    echo -e "${YELLOW}Execute: make api-dev ou uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo ""

# 2. Verificar se banco está rodando
echo -e "${BLUE}[2/4] Verificando se banco está rodando...${NC}"
if docker ps | grep -q oficina-postgres; then
    echo -e "${GREEN}✅ Banco está rodando${NC}"
else
    echo -e "${RED}❌ Banco não está rodando!${NC}"
    echo -e "${YELLOW}Execute: make db-up${NC}"
    exit 1
fi
echo ""

# 3. Contar registros ANTES
echo -e "${BLUE}[3/4] Contando registros ANTES da importação...${NC}"
BEFORE=$(curl -s http://127.0.0.1:8000/debug/count)
echo "$BEFORE" | jq '.' 2>/dev/null || echo "$BEFORE"
echo ""

# 4. Instruções para o usuário
echo -e "${YELLOW}[4/4] Próximo passo: FAÇA O UPLOAD DO CSV${NC}"
echo ""
echo "Via Swagger:"
echo "  1. Acesse: http://127.0.0.1:8000/docs"
echo "  2. Endpoint: POST /api/v1/upload-csv"
echo "  3. Selecione o arquivo CSV"
echo "  4. Execute"
echo ""
echo "Via curl:"
echo '  curl -X POST "http://127.0.0.1:8000/api/v1/upload-csv" \'
echo '    -F "file=@/caminho/para/arquivo.csv"'
echo ""

# Aguardar upload
echo -e "${YELLOW}Pressione ENTER após fazer o upload...${NC}"
read

# 5. Contar registros DEPOIS
echo ""
echo -e "${BLUE}Contando registros DEPOIS da importação...${NC}"
AFTER=$(curl -s http://127.0.0.1:8000/debug/count)
echo "$AFTER" | jq '.' 2>/dev/null || echo "$AFTER"
echo ""

# 6. Comparar
echo "════════════════════════════════════════════════════"
echo -e "${GREEN}✅ Teste concluído!${NC}"
echo "════════════════════════════════════════════════════"
echo ""
echo "Verifique se os números aumentaram, especialmente:"
echo "  - ordem_servico: deve ter ~4328 registros"
echo "  - financeiro_os: deve ter ~4328 registros"
echo ""
echo "Se financeiro_os = 0, há um problema no commit!"
echo ""
