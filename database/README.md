# Banco de Dados - Apex API

## 🐳 Configuração com Docker

### Informações de Conexão

```
Host: localhost
Port: 5432
Database: oficina_os
User: postgres
Password: postgres123
Schema: os_schema
```

---

## 🚀 Quick Start

### 1. Iniciar Container

```bash
cd database
docker-compose up -d
```

**Verificar se está rodando:**
```bash
docker ps | grep oficina-postgres
```

### 2. Criar Banco de Dados

**Opção A - Script Interativo (Recomendado):**
```bash
cd database
./db.sh
# Escolha opção 6 (Executar todos os scripts)
```

**Opção B - Comandos Manuais:**
```bash
cd database

# Criar tabelas
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 01_criar_tabelas.sql

# Aplicar constraints (se existir)
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 02_constraints.sql
```

**Opção C - Via Makefile (Raiz do Projeto):**
```bash
# Na raiz do projeto
make db-up      # Subir container
make db-create  # Criar tabelas
```

### 3. Verificar Criação

```bash
cd database
./db.sh
# Escolha opção 4 (Verificar dados)
```

Ou direto:
```bash
docker exec -i oficina-postgres psql -U postgres -d oficina_os < 04_verificar_dados.sql
```

---

## 📁 Arquivos SQL

| Arquivo | Descrição | Quando Usar |
|---------|-----------|-------------|
| `01_criar_tabelas.sql` | Cria schema, tabelas, índices e triggers | Setup inicial |
| `02_constraints.sql` | Constraints adicionais (se existir) | Após criar tabelas |
| `03_limpar_tabelas.sql` | Limpa todas as tabelas (TRUNCATE) | Antes de reimportar CSV |
| `04_verificar_dados.sql` | Verifica contagem e amostra de dados | Após importar CSV |

---

## 🔧 Scripts Auxiliares

### db.sh

Script interativo para gerenciar o banco:

```bash
cd database
chmod +x db.sh
./db.sh
```

**Opções disponíveis:**
1. Criar tabelas
2. Aplicar constraints
3. Limpar tabelas
4. Verificar dados
5. Entrar no psql (console interativo)
6. Executar todos os scripts (setup completo)

---

## 📊 Estrutura do Banco

### Schema: os_schema

#### Tabelas Principais

1. **empresa**
   - Empresas/concessionárias do grupo
   - Chave: `codigo_empresa` (UNIQUE)

2. **funcionario**
   - Funcionários (consultores, produtivos)
   - Chave: `codigo_funcionario` (UNIQUE)

3. **cliente**
   - Clientes
   - Chave: `nome` (UNIQUE)

4. **veiculo**
   - Veículos dos clientes
   - Chave: `placa` (PRIMARY KEY ou UNIQUE)
   - FK: `id_cliente`

5. **ordem_servico**
   - Ordens de serviço (principal)
   - Chave: `numero_os` (UNIQUE)
   - FKs: `id_empresa`, `id_cliente`, `id_veiculo`, `id_consultor`

#### Tabelas Relacionadas (1:1 com OS)

6. **financeiro_os**
   - Totalizadores financeiros
   - FK: `id_os` (UNIQUE)
   - Dados: valores líquidos, descontos

7. **item_os**
   - Itens/peças da OS
   - FK: `id_os`

8. **servico_os**
   - Serviços/mão de obra
   - FK: `id_os`

9. **garantia_os**
   - Dados de garantia
   - FK: `id_os` (UNIQUE)

---

## 🔄 Fluxo de Trabalho

### Setup Inicial (Primeira vez)

```bash
# 1. Subir container
cd database
docker-compose up -d

# 2. Aguardar healthcheck (10-15s)
docker ps | grep oficina-postgres

# 3. Criar tabelas
./db.sh
# Opção: 6 (Executar todos)
```

### Reimportar Dados (Limpar e importar novamente)

```bash
# 1. Limpar tabelas
cd database
./db.sh
# Opção: 3 (Limpar tabelas)

# 2. Fazer upload via API
# POST http://127.0.0.1:8000/api/v1/upload-csv

# 3. Verificar dados
./db.sh
# Opção: 4 (Verificar dados)
```

---

## 🛠️ Comandos Docker Úteis

### Gerenciar Container

```bash
# Iniciar
docker-compose up -d

# Parar
docker-compose down

# Parar e remover volumes (⚠️ APAGA DADOS!)
docker-compose down -v

# Ver logs
docker-compose logs -f

# Reiniciar
docker-compose restart
```

### Acessar PostgreSQL

```bash
# Console interativo
docker exec -it oficina-postgres psql -U postgres -d oficina_os

# Executar comando SQL direto
docker exec -i oficina-postgres psql -U postgres -d oficina_os -c "SELECT COUNT(*) FROM os_schema.ordem_servico;"

# Executar script SQL
docker exec -i oficina-postgres psql -U postgres -d oficina_os < arquivo.sql
```

### Backup e Restore

```bash
# Backup
docker exec -t oficina-postgres pg_dump -U postgres oficina_os > backup.sql

# Restore
docker exec -i oficina-postgres psql -U postgres -d oficina_os < backup.sql
```

---

## 🐛 Troubleshooting

### Container não inicia

```bash
# Ver logs
docker-compose logs postgres

# Verificar porta 5432
lsof -i :5432

# Reiniciar
docker-compose restart
```

### Tabelas não criadas

```bash
# Entrar no psql
docker exec -it oficina-postgres psql -U postgres -d oficina_os

# Verificar schemas
\dn

# Verificar tabelas no schema
\dt os_schema.*

# Sair
\q
```

### Erro de permissão nos scripts

```bash
chmod +x db.sh
```

### Dados não persistem após upload

1. Verificar logs da API:
   ```
   Procure por: "✅ COMMIT REALIZADO COM SUCESSO!"
   ```

2. Verificar se dados foram inseridos:
   ```bash
   ./db.sh
   # Opção 4: Verificar dados
   ```

3. Verificar conexão:
   ```
   GET http://127.0.0.1:8000/health
   ```

---

## 📝 Comandos Rápidos

```bash
# Setup completo (primeira vez)
cd database && docker-compose up -d && sleep 10 && ./db.sh

# Limpar e preparar para novo import
cd database && ./db.sh  # Opção 3

# Verificar dados após import
cd database && ./db.sh  # Opção 4

# Console interativo
docker exec -it oficina-postgres psql -U postgres -d oficina_os

# Dentro do psql:
SET search_path TO os_schema;
\dt                                    # Listar tabelas
SELECT COUNT(*) FROM ordem_servico;    # Contar OSs
\q                                     # Sair
```

---

## 🔗 Integração com API

Após configurar o banco, atualize o arquivo `.env` na raiz do projeto:

```env
# Banco de Dados
DB_HOST=localhost
DB_PORT=5432
DB_NAME=oficina_os
DB_USER=postgres
DB_PASSWORD=postgres123
DB_SCHEMA=os_schema
```

Depois inicie a API:
```bash
cd ..  # Voltar para raiz do projeto
python -m app.main
# ou
uvicorn app.main:app --reload
```

---

## 📊 Verificação de Dados

Após fazer upload do CSV, verifique via API:

**Via Browser:**
- http://127.0.0.1:8000/debug/count
- http://127.0.0.1:8000/debug/amostra

**Via curl:**
```bash
curl http://127.0.0.1:8000/debug/count
```

**Resultado esperado (após upload de ~5851 linhas):**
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
