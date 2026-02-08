# ⚡ Comandos Rápidos - Apex API

## 🎯 Comandos Essenciais

### Setup Completo (Primeira Vez)

```bash
# Via Makefile (Recomendado)
make setup

# Ou manualmente:
cd database && docker-compose up -d && sleep 10
cd database && docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql
cd .. && pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Limpar e Reimportar

```bash
# 1. Limpar tabelas
make db-clean
# ou: cd database && docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql

# 2. Upload via Swagger
# http://127.0.0.1:8000/docs → POST /api/v1/upload-csv

# 3. Verificar
make db-verify
# ou: curl http://127.0.0.1:8000/debug/count
```

---

## 🐳 Docker

| Comando | Descrição |
|---------|-----------|
| `cd database && docker-compose up -d` | Subir container |
| `docker-compose down` | Parar container |
| `docker-compose logs -f` | Ver logs |
| `docker exec -it oficina-postgres psql -U postgres -d oficina_os` | Console psql |
| `docker exec -i oficina-postgres psql -U postgres -d oficina_os < ARQUIVO.sql` | Executar SQL |

---

## 🗄️ Banco de Dados

| Comando | Descrição |
|---------|-----------|
| `make db-up` | Subir container |
| `make db-create` | Criar tabelas |
| `make db-clean` | Limpar tabelas |
| `make db-verify` | Verificar dados |
| `make db-console` | Console psql |

### Scripts SQL Disponíveis

```bash
cd database

# Criar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql

# Limpar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql

# Verificar dados
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

---

## 🐍 Python / API

| Comando | Descrição |
|---------|-----------|
| `make install` | Instalar dependências |
| `make api-dev` | Iniciar API (dev mode) |
| `make api-run` | Iniciar API (production) |
| `python -m app.main` | Iniciar API |
| `uvicorn app.main:app --reload` | Iniciar API com reload |

---

## 📤 Upload de CSV

### Via Swagger UI (Mais Fácil)

1. Acesse: http://127.0.0.1:8000/docs
2. Endpoint: `POST /api/v1/upload-csv`
3. "Try it out"
4. Selecione o arquivo CSV
5. "Execute"

### Via curl

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/upload-csv" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/caminho/para/dados-freela.csv"
```

---

## 🔍 Verificar Dados

### Via API (Recomendado)

```bash
# Contagem de registros
curl http://127.0.0.1:8000/debug/count

# Amostra de dados
curl http://127.0.0.1:8000/debug/amostra

# Via Browser
open http://127.0.0.1:8000/debug/count
```

### Via SQL

```bash
cd database

# Script completo
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql

# Comando direto
docker exec -i oficina-postgres psql -U postgres -d oficina_os \
  -c "SET search_path TO os_schema; SELECT COUNT(*) FROM ordem_servico;"
```

### Via Console psql

```bash
docker exec -it oficina-postgres psql -U postgres -d oficina_os
```

Dentro do psql:
```sql
SET search_path TO os_schema;

-- Listar tabelas
\dt

-- Contar registros
SELECT COUNT(*) FROM ordem_servico;
SELECT COUNT(*) FROM financeiro_os;

-- Amostra
SELECT * FROM ordem_servico LIMIT 5;

-- Sair
\q
```

---

## 🧹 Limpeza

### Limpar Tabelas (Manter Estrutura)

```bash
# Via Makefile
make db-clean

# Via script SQL
cd database
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 03_limpar_tabelas.sql

# Via console
docker exec -it oficina-postgres psql -U postgres -d oficina_os
# Depois: TRUNCATE TABLE os_schema.ordem_servico CASCADE;
```

### Resetar Tudo (⚠️ APAGA DADOS!)

```bash
cd database
docker-compose down -v  # Remove volumes
docker-compose up -d
sleep 10
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql
```

---

## 📊 Monitoramento

### Via Logs

```bash
# Logs do container
docker-compose logs -f postgres

# Logs da API
# (Terminal onde está rodando uvicorn)
```

### Via API

```bash
# Health check
curl http://127.0.0.1:8000/health

# Contagem
curl http://127.0.0.1:8000/debug/count
```

---

## 🎓 Exemplos Práticos

### Exemplo 1: Setup do Zero

```bash
# Terminal 1 - Banco
cd database
docker-compose up -d
sleep 10
./db.sh  # Opção 6: Executar tudo

# Terminal 2 - API
uvicorn app.main:app --reload

# Browser
# http://127.0.0.1:8000/docs
```

### Exemplo 2: Reimportar CSV

```bash
# 1. Limpar
make db-clean

# 2. Upload no Swagger
# http://127.0.0.1:8000/docs → POST /api/v1/upload-csv

# 3. Verificar
curl http://127.0.0.1:8000/debug/count
```

### Exemplo 3: Debug de Problema

```bash
# 1. Ver dados no banco
make db-verify

# 2. Ver logs da API
# (Terminal onde está o uvicorn)

# 3. Verificar via API
curl http://127.0.0.1:8000/debug/count

# 4. Entrar no psql para investigar
make db-console
# SET search_path TO os_schema;
# SELECT * FROM ordem_servico LIMIT 1;
```

---

## 🔗 Links Rápidos

**API:**
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health
- Debug Count: http://127.0.0.1:8000/debug/count
- Debug Amostra: http://127.0.0.1:8000/debug/amostra

**Documentação:**
- [GUIA_RAPIDO.md](GUIA_RAPIDO.md) - Setup completo
- [MAPEAMENTO_CSV.md](MAPEAMENTO_CSV.md) - Detalhes do CSV
- [database/COMANDOS_DOCKER.md](database/COMANDOS_DOCKER.md) - Referência Docker
- [DEBUG.md](DEBUG.md) - Troubleshooting

---

## ✅ Checklist Pós-Importação

Após fazer upload do CSV (5851 linhas), verificar:

- [ ] API retorna 200 OK
- [ ] Logs mostram "✅ COMMIT REALIZADO COM SUCESSO!"
- [ ] `/debug/count` mostra:
  - empresa: 16
  - cliente: ~2875
  - veiculo: ~2634
  - funcionario: 52
  - ordem_servico: ~4328
  - financeiro_os: ~4328
- [ ] `/api/v1/ordens-servico/simples/lista` retorna dados
- [ ] Tempo total: ~1-2 segundos

Se algum item falhar, veja [DEBUG.md](DEBUG.md)
