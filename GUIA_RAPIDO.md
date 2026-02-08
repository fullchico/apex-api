# 🚀 Guia Rápido - Apex API

## Setup Inicial (Primeira Vez)

### 1. Subir o Banco de Dados

```bash
cd database
docker-compose up -d
```

Aguarde 10-15 segundos para o container inicializar.

### 2. Criar Tabelas

```bash
cd database
./db.sh
```

Escolha: **6 (Executar todos os scripts)**

### 3. Instalar Dependências Python

```bash
cd ..  # Voltar para raiz
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente

Crie o arquivo `.env` na raiz:

```env
# API
PROJECT_NAME=Apex API
VERSION=1.0.0
DEBUG=true
HOST=0.0.0.0
PORT=8000

# Banco de Dados
DB_HOST=localhost
DB_PORT=5432
DB_NAME=oficina_os
DB_USER=postgres
DB_PASSWORD=postgres123
DB_SCHEMA=os_schema
DB_POOL_MIN=2
DB_POOL_MAX=10
```

### 5. Iniciar API

```bash
uvicorn app.main:app --reload
```

### 6. Verificar

- **Swagger:** http://127.0.0.1:8000/docs
- **Health:** http://127.0.0.1:8000/health

---

## 📤 Upload de CSV

### Via Swagger UI (Recomendado)

1. Acesse: http://127.0.0.1:8000/docs
2. Endpoint: `POST /api/v1/upload-csv`
3. Click "Try it out"
4. Selecione o arquivo CSV
5. Click "Execute"

### Via curl

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/upload-csv" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/caminho/para/arquivo.csv"
```

### Verificar Importação

**Via API:**
```bash
curl http://127.0.0.1:8000/debug/count
```

**Via Browser:**
- http://127.0.0.1:8000/debug/count
- http://127.0.0.1:8000/debug/amostra

**Via SQL:**
```bash
cd database
./db.sh
# Opção: 4 (Verificar dados)
```

---

## 🧹 Limpar Dados e Reimportar

### 1. Limpar Tabelas

```bash
cd database
./db.sh
# Opção: 3 (Limpar tabelas)
```

### 2. Fazer Novo Upload

Via Swagger: http://127.0.0.1:8000/docs

### 3. Verificar

```bash
curl http://127.0.0.1:8000/debug/count
```

**Resultado esperado:**
```json
{
  "empresa": 16,
  "cliente": 2875,
  "veiculo": 2634,
  "funcionario": 52,
  "ordem_servico": 4328,
  "financeiro_os": 4328,
  "item_os": 0,
  "servico_os": 0,
  "garantia_os": 0
}
```

---

## 📋 Endpoints da API

### Root
- `GET /` - Informações da API
- `GET /health` - Health check
- `GET /docs` - Swagger UI
- `GET /redoc` - ReDoc

### Upload
- `POST /api/v1/upload-csv` - Upload de CSV

### Ordens de Serviço (ORM)
- `GET /api/v1/ordens-servico/simples/lista` - Listar ordens (paginado)
- `GET /api/v1/ordens-servico/{id}` - Buscar por ID
- `POST /api/v1/ordens-servico` - Criar ordem
- `PUT /api/v1/ordens-servico/{id}` - Atualizar ordem
- `DELETE /api/v1/ordens-servico/{id}` - Deletar ordem

### Ordens de Serviço (SQL Nativo)
- `GET /api/v1/ordens-servico` - Listar com detalhes (JOIN)
- `GET /api/v1/ordens-servico/busca-avancada` - Busca com filtros
- `GET /api/v1/ordens-servico/buscar` - Buscar por cliente/placa

### Relatórios
- `GET /api/v1/relatorios/faturamento-consultor` - Faturamento por consultor
- `GET /api/v1/estatisticas` - Estatísticas gerais

### Debug
- `GET /debug/count` - Contagem de registros
- `GET /debug/amostra` - Amostra de dados

---

## 🐛 Troubleshooting

### Container não inicia

```bash
# Ver logs
docker-compose logs postgres

# Verificar se porta 5432 está ocupada
lsof -i :5432

# Se ocupada, parar processo ou mudar porta no docker-compose.yml
```

### API não conecta no banco

1. Verificar se container está rodando:
   ```bash
   docker ps | grep oficina-postgres
   ```

2. Testar conexão:
   ```bash
   docker exec -it oficina-postgres psql -U postgres -d oficina_os -c "SELECT 1;"
   ```

3. Verificar `.env` na raiz do projeto

### Upload de CSV falha

1. Verificar logs do servidor (terminal onde está rodando uvicorn)

2. Procurar por:
   - ✅ "COMMIT REALIZADO COM SUCESSO!" = OK
   - ❌ "ERRO NA IMPORTAÇÃO" = Problema

3. Verificar formato do CSV (ver `MAPEAMENTO_CSV.md`)

### Tabelas vazias após upload

1. Verificar via API:
   ```bash
   curl http://127.0.0.1:8000/debug/count
   ```

2. Verificar logs do upload:
   - Deve aparecer: "Financeiros importados: XXXX"
   - Deve aparecer: "✅ COMMIT REALIZADO COM SUCESSO!"

3. Se commit foi feito mas ainda está vazio, verificar se está olhando o banco/schema correto:
   ```bash
   docker exec -it oficina-postgres psql -U postgres -d oficina_os
   # Dentro do psql:
   SET search_path TO os_schema;
   SELECT COUNT(*) FROM ordem_servico;
   ```

---

## 📚 Documentação Completa

- **README.md** - Visão geral do projeto
- **MAPEAMENTO_CSV.md** - Mapeamento completo CSV → Banco
- **DEBUG.md** - Guia de debug detalhado
- **database/README.md** - Documentação do banco de dados
- **.cursorrules** - Regras e convenções do projeto

---

## ⚡ Performance

**Upload de ~5851 linhas:**
- Transformação (Pandas): ~0.08s
- Importação (psycopg2 bulk): ~1.20s
- **Total: ~1.30s**
- **Velocidade: ~3.326 linhas/segundo**

**Registros importados:**
- 16 empresas
- 2875 clientes
- 2634 veículos
- 52 funcionários
- 4328 ordens de serviço (807 duplicatas removidas)
- 4328 registros financeiros
