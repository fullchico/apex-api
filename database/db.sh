#!/bin/bash

# ============================================
# Script auxiliar para gerenciar banco de dados
# ============================================

CONTAINER_NAME="oficina-postgres"
DB_NAME="oficina_os"
DB_USER="postgres"

# Cores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Apex API - Gerenciador de Banco     ║${NC}"
echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo ""

# Verificar se container está rodando
if ! docker ps | grep -q $CONTAINER_NAME; then
    echo -e "${RED}❌ Container '$CONTAINER_NAME' não está rodando!${NC}"
    echo -e "${YELLOW}Execute: docker-compose up -d${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Container '$CONTAINER_NAME' está rodando${NC}"
echo ""

# Menu
echo -e "${BLUE}Escolha uma opção:${NC}"
echo "1) Criar tabelas (01_criar_tabelas.sql)"
echo "2) Aplicar constraints (02_constraints.sql)"
echo "3) Limpar tabelas (03_limpar_tabelas.sql)"
echo "4) Verificar dados (04_verificar_dados.sql)"
echo "5) Entrar no psql (console interativo)"
echo "6) Executar todos os scripts (1 + 2)"
echo "0) Sair"
echo ""
read -p "Opção: " opcao

case $opcao in
    1)
        echo -e "${YELLOW}Executando 01_criar_tabelas.sql...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 01_criar_tabelas.sql
        echo -e "${GREEN}✅ Tabelas criadas!${NC}"
        ;;
    2)
        echo -e "${YELLOW}Executando 02_constraints.sql...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 02_constraints.sql
        echo -e "${GREEN}✅ Constraints aplicadas!${NC}"
        ;;
    3)
        echo -e "${YELLOW}Executando 03_limpar_tabelas.sql...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 03_limpar_tabelas.sql
        echo -e "${GREEN}✅ Tabelas limpas!${NC}"
        ;;
    4)
        echo -e "${YELLOW}Executando 04_verificar_dados.sql...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 04_verificar_dados.sql
        ;;
    5)
        echo -e "${BLUE}Entrando no psql...${NC}"
        echo -e "${YELLOW}(Use \\q para sair)${NC}"
        docker exec -it $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME
        ;;
    6)
        echo -e "${YELLOW}Executando todos os scripts...${NC}"
        echo ""
        echo -e "${BLUE}[1/2] Criando tabelas...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 01_criar_tabelas.sql
        echo ""
        echo -e "${BLUE}[2/2] Aplicando constraints...${NC}"
        docker exec -i $CONTAINER_NAME psql -U $DB_USER -d $DB_NAME < 02_constraints.sql
        echo ""
        echo -e "${GREEN}✅ Banco configurado com sucesso!${NC}"
        ;;
    0)
        echo -e "${BLUE}Saindo...${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Opção inválida!${NC}"
        exit 1
        ;;
esac
