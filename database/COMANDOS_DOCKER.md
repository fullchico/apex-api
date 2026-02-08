# 🐳 Comandos Docker - Guia Visual

## Setup Inicial

```bash
# 1️⃣ Subir container
cd database
docker-compose up -d

# 2️⃣ Verificar se está rodando
docker ps | grep oficina-postgres

# 3️⃣ Criar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql

# 4️⃣ Verificar criação
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

---

## 🔄 Fluxo Completo de Importação

```bash
# 1️⃣ Limpar tabelas (antes do upload)
cd database
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql

# 2️⃣ Fazer upload via API
# Acesse: http://127.0.0.1:8000/docs
# Endpoint: POST /api/v1/upload-csv

# 3️⃣ Verificar dados importados
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

---

## 📋 Comandos Individuais

### Gerenciar Container

```bash
# Subir
docker-compose up -d

# Parar
docker-compose down

# Parar e remover volumes (⚠️ APAGA DADOS!)
docker-compose down -v

# Ver logs
docker-compose logs -f postgres

# Reiniciar
docker-compose restart
```

### Executar Scripts SQL

```bash
# Template
docker exec -i oficina-postgres psql -U postgres -d oficina_os < ARQUIVO.sql

# Exemplos
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

### Executar Comando SQL Direto

```bash
# Contar ordens de serviço
docker exec -i oficina-postgres psql -U postgres -d oficina_os \
  -c "SELECT COUNT(*) FROM os_schema.ordem_servico;"

# Listar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os \
  -c "\dt os_schema.*"
```

### Console Interativo (psql)

```bash
# Entrar no psql
docker exec -it oficina-postgres psql -U postgres -d oficina_os

# Dentro do psql:
SET search_path TO os_schema;        # Configurar schema
\dt                                  # Listar tabelas
\d ordem_servico                     # Descrever tabela
SELECT COUNT(*) FROM ordem_servico;  # Consulta
\q                                   # Sair
```

---

## 🛠️ Atalhos Úteis

### Via Script Auxiliar

```bash
cd database
./db.sh
```

**Menu:**
1. Criar tabelas
2. Aplicar constraints  
3. Limpar tabelas
4. Verificar dados
5. Console psql
6. Executar tudo

### Via Makefile (Raiz do Projeto)

```bash
# Ver comandos disponíveis
make help

# Setup completo
make setup

# Gerenciar banco
make db-up
make db-create
make db-clean
make db-verify

# Gerenciar API
make install
make api-dev
```

---

## 🔍 Verificar Dados

### Via Docker

```bash
# Contagem
docker exec -i oficina-postgres psql -U postgres -d oficina_os \
  -c "SELECT 'ordem_servico' as tabela, COUNT(*) FROM os_schema.ordem_servico UNION ALL SELECT 'financeiro_os', COUNT(*) FROM os_schema.financeiro_os;"

# Script completo
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

### Via API (Mais Fácil!)

```bash
# Contagem
curl http://127.0.0.1:8000/debug/count

# Amostra
curl http://127.0.0.1:8000/debug/amostra
```

---

## 🧪 Testes

### Teste de Conexão

```bash
# Teste rápido
docker exec -i oficina-postgres psql -U postgres -d oficina_os -c "SELECT 1;"

# Verificar healthcheck
docker inspect oficina-postgres | grep -A 5 Health
```

### Teste Via API

```bash
curl http://127.0.0.1:8000/health
```

---

## 📦 Backup e Restore

### Backup Completo

```bash
# Backup do banco inteiro
docker exec -t oficina-postgres pg_dump -U postgres oficina_os > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup apenas do schema os_schema
docker exec -t oficina-postgres pg_dump -U postgres oficina_os -n os_schema > backup_os_schema_$(date +%Y%m%d_%H%M%S).sql

# Backup apenas dados (sem estrutura)
docker exec -t oficina-postgres pg_dump -U postgres oficina_os --data-only -n os_schema > backup_dados_$(date +%Y%m%d_%H%M%S).sql
```

### Restore

```bash
# Restore completo
docker exec -i oficina-postgres psql -U postgres -d oficina_os < backup.sql

# Restore apenas dados
docker exec -i oficina-postgres psql -U postgres -d oficina_os < backup_dados.sql
```

---

## ⚠️ Troubleshooting

### Container não inicia

```bash
# Ver logs
docker-compose logs postgres

# Verificar porta 5432
lsof -i :5432

# Se porta ocupada, matar processo
kill -9 $(lsof -ti:5432)

# Ou mudar porta no docker-compose.yml:
#   ports:
#     - "5433:5432"  # Usar 5433 localmente
```

### Erro "relation does not exist"

```bash
# Verificar se schema existe
docker exec -i oficina-postgres psql -U postgres -d oficina_os -c "\dn"

# Verificar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os -c "\dt os_schema.*"

# Recriar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql
```

### Esquecer senha do banco

```bash
# Resetar container (apaga dados!)
docker-compose down -v
docker-compose up -d

# Ou verificar senha no docker-compose.yml:
grep POSTGRES_PASSWORD docker-compose.yml
```

---

## 📚 Referências

- [PostgreSQL Docker Hub](https://hub.docker.com/_/postgres)
- [Docker Compose Docs](https://docs.docker.com/compose/)
- [psql Commands](https://www.postgresql.org/docs/current/app-psql.html)

---

## 🎯 Comandos Mais Usados

```bash
# Setup inicial
cd database && docker-compose up -d && sleep 10 && docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql

# Limpar e verificar
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql

# Entrar no psql
docker exec -it oficina-postgres psql -U postgres -d oficina_os

# Verificar dados (via API - mais fácil!)
curl http://127.0.0.1:8000/debug/count
```
