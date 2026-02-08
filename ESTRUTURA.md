# 📂 Estrutura do Projeto - Apex API

## 🗂️ Árvore de Arquivos

```
apex-api/
├── 📄 README.md                      # Documentação principal
├── 📄 GUIA_RAPIDO.md                 # Setup rápido (COMECE AQUI!)
├── 📄 COMANDOS.md                    # Referência de comandos
├── 📄 MAPEAMENTO_CSV.md              # Mapeamento CSV → Banco
├── 📄 DEBUG.md                       # Guia de troubleshooting
├── 📄 ESTRUTURA.md                   # Este arquivo
├── 📄 Makefile                       # Comandos make
├── 📄 .env.example                   # Exemplo de configuração
├── 📄 requirements.txt               # Dependências Python
│
├── 🐳 database/
│   ├── 📄 README.md                  # Doc do banco
│   ├── 📄 COMANDOS_DOCKER.md         # Comandos Docker
│   ├── 🐳 docker-compose.yml         # Config Docker
│   ├── 🔧 db.sh                      # Script auxiliar (interativo)
│   ├── 📄 01_criar_tabelas.sql       # Criar estrutura
│   ├── 📄 02_constraints.sql         # Constraints
│   ├── 📄 03_limpar_tabelas.sql      # Limpar dados
│   └── 📄 04_verificar_dados.sql     # Verificar dados
│
├── 🐍 app/
│   ├── 📄 main.py                    # FastAPI app + endpoints
│   │
│   ├── 📁 core/
│   │   ├── config.py                 # Configurações (pydantic-settings)
│   │   └── database.py               # Conexões ORM + Raw SQL
│   │
│   ├── 📁 models/
│   │   └── ordem_servico.py          # SQLAlchemy models
│   │
│   ├── 📁 schemas/
│   │   ├── ordem_servico.py          # Pydantic schemas
│   │   └── csv_upload.py             # Schemas de upload
│   │
│   ├── 📁 repositories/
│   │   └── ordem_servico_repo.py     # Repository pattern (ORM + SQL)
│   │
│   ├── 📁 services/
│   │   └── csv_importer_optimized.py # Importador CSV otimizado
│   │
│   ├── 📁 utils/
│   │   └── pandas_helpers.py         # Funções auxiliares Pandas
│   │
│   └── 📁 api/
│       └── v1/
│           └── endpoints/
│               └── upload.py         # Endpoint de upload
│
└── 📁 scripts/
    ├── verificar_banco.py            # Script de verificação
    └── limpar_banco.sql              # SQL de limpeza

```

---

## 📚 Guia de Documentação

### Para Começar
1. **[GUIA_RAPIDO.md](GUIA_RAPIDO.md)** ⭐ COMECE AQUI!
   - Setup em 5 minutos
   - Passo a passo visual
   - Comandos prontos

### Para Usar
2. **[COMANDOS.md](COMANDOS.md)** ⚡ Referência rápida
   - Comandos mais usados
   - Tabela de referência
   - Exemplos práticos

3. **[database/COMANDOS_DOCKER.md](database/COMANDOS_DOCKER.md)** 🐳 Docker
   - Todos os comandos Docker
   - Backup/Restore
   - Troubleshooting

### Para Entender
4. **[MAPEAMENTO_CSV.md](MAPEAMENTO_CSV.md)** 📊 Mapeamento
   - Cada coluna do CSV explicada
   - Relacionamentos
   - Performance

5. **[database/README.md](database/README.md)** 🗄️ Banco
   - Estrutura das tabelas
   - Scripts SQL
   - Comandos PostgreSQL

### Para Debugar
6. **[DEBUG.md](DEBUG.md)** 🐛 Troubleshooting
   - Problemas comuns
   - Soluções
   - Checklist

---

## 🎯 Fluxos de Trabalho

### Fluxo 1: Desenvolvedor Novo

```bash
# 1. Ler documentação
cat GUIA_RAPIDO.md

# 2. Setup
make setup

# 3. Iniciar API
make api-dev

# 4. Testar upload
# http://127.0.0.1:8000/docs
```

### Fluxo 2: Importar CSV

```bash
# 1. Limpar (opcional)
make db-clean

# 2. Upload via Swagger
# http://127.0.0.1:8000/docs

# 3. Verificar
curl http://127.0.0.1:8000/debug/count
```

### Fluxo 3: Desenvolvimento

```bash
# Terminal 1 - API
uvicorn app.main:app --reload

# Terminal 2 - Banco (quando precisar)
cd database && ./db.sh

# Browser - Swagger
# http://127.0.0.1:8000/docs
```

---

## 🛠️ Ferramentas Auxiliares

### Makefile (Raiz)

```bash
make help       # Ver todos os comandos
make setup      # Setup completo
make db-up      # Subir banco
make db-create  # Criar tabelas
make db-clean   # Limpar dados
make db-verify  # Verificar dados
make api-dev    # Rodar API
```

### db.sh (database/)

```bash
cd database
./db.sh

# Menu interativo:
# 1. Criar tabelas
# 2. Constraints
# 3. Limpar
# 4. Verificar
# 5. Console psql
# 6. Executar tudo
```

### Scripts Python (scripts/)

```bash
# Verificar banco via Python
python scripts/verificar_banco.py
```

---

## 📊 Estrutura do Banco

```
os_schema
├── empresa (16)           ─┐
├── funcionario (52)       ─┤
├── cliente (2875)         ─┤
├── veiculo (2634)         ─┤
│                           │
└── ordem_servico (4328) ◄─┴─ FKs para todas acima
    ├── financeiro_os (4328)   ◄─ 1:1
    ├── item_os (0)            ◄─ 1:N (CSV não tem)
    ├── servico_os (0)         ◄─ 1:N (CSV não tem)
    └── garantia_os (0)        ◄─ 1:1 (CSV não tem)

( ) = Quantidade após importar CSV de exemplo
```

---

## 🔑 Informações Importantes

### Banco de Dados (Docker)
```
Host: localhost
Port: 5432
Database: oficina_os
User: postgres
Password: postgres123
Schema: os_schema
```

### API
```
URL: http://127.0.0.1:8000
Swagger: http://127.0.0.1:8000/docs
Health: http://127.0.0.1:8000/health
```

### Performance do Upload
```
5851 linhas → ~1.30s
~3.326 linhas/segundo
Método: Bulk insert com psycopg2
```

---

## 📖 Convenções

### Commits (Semântico em Português)

```
feat(escopo): Descrição curta

[nome-da-branch] - Descrição longa
```

**Tipos:** feat, fix, docs, style, refactor, test, chore

**Exemplo:**
```
feat(upload-csv): Adicionar mapeamento flexível de colunas

[feature/csv-upload] - Implementar suporte para múltiplas variações 
de nomes de colunas no CSV, com normalização automática
```

### Código Python

- Type hints em tudo
- PEP 8
- Docstrings em funções públicas
- snake_case para variáveis
- PascalCase para classes

### SQL

- Sempre usar parametrização (%s)
- NUNCA f-strings em queries
- RealDictCursor para dicts
- Commit explícito

---

## 🎓 Próximos Passos

1. ✅ Ler [GUIA_RAPIDO.md](GUIA_RAPIDO.md)
2. ✅ Executar `make setup`
3. ✅ Fazer upload de CSV
4. ✅ Ver [COMANDOS.md](COMANDOS.md) para referência
5. ✅ Desenvolver! 🚀
