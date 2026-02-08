# Apex API

API REST para gestão de Ordens de Serviço Automotivo construída com FastAPI e PostgreSQL.

---

## 🚀 Início Rápido

```bash
# Setup completo em 3 comandos
make setup          # 1. Subir banco + criar tabelas
uvicorn app.main:app --reload  # 2. Iniciar API
# 3. Upload CSV via http://127.0.0.1:8000/docs
```

**Novo aqui?** 
- 📖 [GUIA_RAPIDO.md](GUIA_RAPIDO.md) - Setup passo a passo
- ⚡ [COMANDOS.md](COMANDOS.md) - Referência rápida de comandos
- 🐳 [database/COMANDOS_DOCKER.md](database/COMANDOS_DOCKER.md) - Comandos Docker

---

## Requisitos

- Python 3.10+
- PostgreSQL 15+
- Docker (opcional, para o banco de dados)

## Instalação

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd apex-api
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

Edite o arquivo `.env` conforme necessário.

## Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `PROJECT_NAME` | Oficina OS API | Nome do projeto |
| `VERSION` | 1.0.0 | Versão da API |
| `DEBUG` | false | Ativa modo debug |
| `HOST` | 0.0.0.0 | Host do servidor |
| `PORT` | 8000 | Porta do servidor |
| `DB_HOST` | localhost | Host do PostgreSQL |
| `DB_PORT` | 5432 | Porta do PostgreSQL |
| `DB_NAME` | oficina_os | Nome do banco |
| `DB_USER` | postgres | Usuário do banco |
| `DB_PASSWORD` | postgres123 | Senha do banco |
| `DB_SCHEMA` | os_schema | Schema do banco |

## Executando

```bash
python -m app.main
```

Ou com uvicorn diretamente:
```bash
uvicorn app.main:app --reload
```

## Documentação

### 📖 Guias Disponíveis

- **[GUIA_RAPIDO.md](GUIA_RAPIDO.md)** - Setup completo em minutos
- **[MAPEAMENTO_CSV.md](MAPEAMENTO_CSV.md)** - Mapeamento completo CSV → Banco
- **[DEBUG.md](DEBUG.md)** - Guia de troubleshooting
- **[database/README.md](database/README.md)** - Comandos Docker/PostgreSQL
- **[database/COMANDOS_DOCKER.md](database/COMANDOS_DOCKER.md)** - Referência rápida Docker

### 🌐 Documentação da API

Após iniciar o servidor, acesse:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

### 🐛 Endpoints de Debug

- **Contagem:** http://localhost:8000/debug/count
- **Amostra:** http://localhost:8000/debug/amostra

## Estrutura do Projeto

```
apex-api/
├── app/
│   ├── main.py                  # FastAPI app + endpoints
│   ├── core/
│   │   ├── config.py            # Configurações (pydantic-settings)
│   │   └── database.py          # Conexões ORM + Raw SQL
│   ├── models/
│   │   └── ordem_servico.py     # SQLAlchemy models
│   ├── schemas/
│   │   └── ordem_servico.py     # Pydantic schemas
│   └── repositories/
│       └── ordem_servico_repo.py # Repository pattern
├── requirements.txt
├── .env.example
└── README.md
```

## Arquitetura

A API utiliza uma abordagem híbrida:

- **SQLAlchemy ORM**: Para operações CRUD simples
- **SQL Nativo (psycopg2)**: Para queries complexas com JOINs e agregações

## Endpoints

### Root
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Informações da API |
| GET | `/health` | Health check |

### Ordens de Serviço - ORM
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/v1/ordens-servico` | Criar ordem |
| GET | `/api/v1/ordens-servico/{id}` | Buscar por ID |
| GET | `/api/v1/ordens-servico/{id}/completa` | Buscar com relacionamentos |
| PUT | `/api/v1/ordens-servico/{id}` | Atualizar ordem |
| DELETE | `/api/v1/ordens-servico/{id}` | Deletar ordem |
| GET | `/api/v1/ordens-servico/simples/lista` | Listar paginado |

### Ordens de Serviço - SQL Nativo
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/ordens-servico` | Listar com detalhes |
| GET | `/api/v1/ordens-servico/busca-avancada` | Busca com filtros |
| GET | `/api/v1/ordens-servico/buscar` | Busca por texto |

### Relatórios
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/relatorios/faturamento-consultor` | Faturamento por consultor |
| GET | `/api/v1/estatisticas` | Estatísticas gerais |

## Banco de Dados

O schema `os_schema` contém as seguintes tabelas:

- `empresa` - Empresas do grupo
- `funcionario` - Funcionários (consultores, produtivos)
- `cliente` - Clientes
- `veiculo` - Veículos dos clientes
- `ordem_servico` - Ordens de serviço
- `item_os` - Itens/peças da OS
- `servico_os` - Serviços/mão de obra da OS
- `financeiro_os` - Totalizadores financeiros
- `garantia_os` - Dados de garantia

## Upload de CSV

### Endpoint
```
POST /api/v1/upload-csv
```

### Formato do Arquivo
- **Encoding:** UTF-8
- **Separador:** Vírgula (,)
- **Tamanho máximo:** 50MB
- **Estrutura:**
  - Linha 1-2: Headers (ignorados)
  - Linha 3: Nomes das colunas
  - Linha 4+: Dados

### Performance
- **5851 linhas** em **~1.30s**
- **Velocidade:** ~3.326 linhas/segundo
- **Método:** Bulk insert com psycopg2

### Dados Importados
- ✅ Empresas
- ✅ Clientes  
- ✅ Veículos
- ✅ Funcionários (Consultores)
- ✅ Ordens de Serviço
- ✅ Financeiro (totalizadores)

### Documentação Completa
Veja [MAPEAMENTO_CSV.md](MAPEAMENTO_CSV.md) para detalhes do mapeamento completo de todas as colunas.
