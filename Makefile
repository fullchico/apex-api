.PHONY: help db-up db-down db-create db-clean db-verify db-console api-run api-dev install

# Variáveis
CONTAINER_NAME = oficina-postgres
DB_NAME = oficina_os
DB_USER = postgres

help:
	@echo "════════════════════════════════════════════════════"
	@echo "  Apex API - Comandos Disponíveis"
	@echo "════════════════════════════════════════════════════"
	@echo ""
	@echo "🐳 Docker/Banco:"
	@echo "  make db-up        - Subir container PostgreSQL"
	@echo "  make db-down      - Parar container"
	@echo "  make db-create    - Criar tabelas no banco"
	@echo "  make db-clean     - Limpar todas as tabelas"
	@echo "  make db-verify    - Verificar dados no banco"
	@echo "  make db-console   - Entrar no console psql"
	@echo ""
	@echo "🐍 Python/API:"
	@echo "  make install      - Instalar dependências"
	@echo "  make api-run      - Iniciar API"
	@echo "  make api-dev      - Iniciar API (modo dev)"
	@echo ""
	@echo "🚀 Setup Completo:"
	@echo "  make setup        - Setup completo (db + api)"
	@echo ""

# ════════════════════════════════════════════════════════
# Docker / Banco de Dados
# ════════════════════════════════════════════════════════

db-up:
	@echo "🐳 Subindo container PostgreSQL..."
	cd database && docker-compose up -d
	@echo "⏳ Aguardando container inicializar..."
	@sleep 10
	@echo "✅ Container rodando!"

db-down:
	@echo "🛑 Parando container..."
	cd database && docker-compose down
	@echo "✅ Container parado!"

db-create:
	@echo "📦 Criando tabelas no banco..."
	docker exec -i $(CONTAINER_NAME) psql -U $(DB_USER) -d $(DB_NAME) < database/01_criar_tabelas.sql
	@echo "✅ Tabelas criadas!"

db-clean:
	@echo "🧹 Limpando tabelas..."
	docker exec -i $(CONTAINER_NAME) psql -U $(DB_USER) -d $(DB_NAME) < database/03_limpar_tabelas.sql
	@echo "✅ Tabelas limpas!"

db-verify:
	@echo "🔍 Verificando dados no banco..."
	docker exec -i $(CONTAINER_NAME) psql -U $(DB_USER) -d $(DB_NAME) < database/04_verificar_dados.sql

db-console:
	@echo "💻 Entrando no console psql..."
	@echo "   Use \\q para sair"
	@echo ""
	docker exec -it $(CONTAINER_NAME) psql -U $(DB_USER) -d $(DB_NAME)

# ════════════════════════════════════════════════════════
# Python / API
# ════════════════════════════════════════════════════════

install:
	@echo "📦 Instalando dependências..."
	pip install -r requirements.txt
	@echo "✅ Dependências instaladas!"

api-run:
	@echo "🚀 Iniciando API..."
	python -m app.main

api-dev:
	@echo "🚀 Iniciando API (modo desenvolvimento)..."
	uvicorn app.main:app --reload

# ════════════════════════════════════════════════════════
# Setup Completo
# ════════════════════════════════════════════════════════

setup: db-up db-create install
	@echo ""
	@echo "════════════════════════════════════════════════════"
	@echo "✅ Setup completo!"
	@echo "════════════════════════════════════════════════════"
	@echo ""
	@echo "📝 Próximos passos:"
	@echo "  1. Configure o arquivo .env (veja .env.example)"
	@echo "  2. Inicie a API: make api-dev"
	@echo "  3. Acesse: http://127.0.0.1:8000/docs"
	@echo "  4. Faça upload do CSV via Swagger"
	@echo ""
	@echo "📚 Documentação:"
	@echo "  - GUIA_RAPIDO.md      - Guia rápido de uso"
	@echo "  - MAPEAMENTO_CSV.md   - Detalhes do CSV"
	@echo "  - database/README.md  - Comandos do banco"
	@echo ""
