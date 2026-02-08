# Instruções para Assistentes de IA

Este documento serve como guia para assistentes de IA (Cursor, Claude CLI, GitHub Copilot, etc.) trabalharem neste projeto.

---

## Contexto do Projeto

**Nome:** Apex API
**Descrição:** API REST para gestão de Ordens de Serviço Automotivo
**Linguagem:** Python 3.10+
**Framework:** FastAPI

### Objetivo

Sistema para gerenciar ordens de serviço de oficinas automotivas, incluindo:
- Cadastro de empresas, clientes, veículos e funcionários
- Criação e acompanhamento de ordens de serviço
- Controle de itens (peças) e serviços (mão de obra)
- Relatórios financeiros e estatísticas

---

## Stack Tecnológica

| Componente | Tecnologia | Versão |
|------------|------------|--------|
| Framework Web | FastAPI | >= 0.128.0 |
| Servidor ASGI | Uvicorn | >= 0.40.0 |
| ORM | SQLAlchemy | >= 2.0.23 |
| Validação | Pydantic | >= 2.7.0 |
| Configuração | pydantic-settings | >= 2.1.0 |
| Banco de Dados | PostgreSQL | 15 |
| Driver SQL | psycopg2-binary | >= 2.9.9 |
| Variáveis Ambiente | python-dotenv | >= 1.0.0 |

---

## Estrutura do Projeto

```
apex-api/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Aplicação FastAPI + endpoints
│   │
│   ├── core/                      # Configurações centrais
│   │   ├── __init__.py
│   │   ├── config.py              # Settings com pydantic-settings
│   │   └── database.py            # Conexões ORM e SQL nativo
│   │
│   ├── models/                    # SQLAlchemy Models
│   │   ├── __init__.py
│   │   └── ordem_servico.py       # Todas as entidades do domínio
│   │
│   ├── schemas/                   # Pydantic Schemas
│   │   ├── __init__.py
│   │   └── ordem_servico.py       # DTOs de request/response
│   │
│   └── repositories/              # Camada de acesso a dados
│       ├── __init__.py
│       └── ordem_servico_repo.py  # Métodos ORM + SQL nativo
│
├── requirements.txt               # Dependências Python
├── .env                           # Variáveis de ambiente (não versionar)
├── .env.example                   # Template de variáveis
├── .cursorrules                   # Regras para o Cursor AI
├── .gitignore                     # Arquivos ignorados pelo Git
├── README.md                      # Documentação do projeto
└── INSTRUCTIONS.md                # Este arquivo
```

---

## Arquitetura

### Padrão de Camadas

```
┌─────────────────────────────────────────┐
│              main.py                     │
│         (Endpoints FastAPI)              │
├─────────────────────────────────────────┤
│            repositories/                 │
│    (Acesso a dados ORM + SQL nativo)     │
├─────────────────────────────────────────┤
│     models/          schemas/            │
│   (SQLAlchemy)       (Pydantic)          │
├─────────────────────────────────────────┤
│              core/                       │
│     (Config + Database connections)      │
└─────────────────────────────────────────┘
```

### Abordagem Híbrida de Acesso a Dados

Este projeto usa duas formas de acesso ao banco:

**1. SQLAlchemy ORM** - Para operações CRUD simples:
- create, get_by_id, update, delete
- Mais legível e type-safe
- Melhor para transações simples

**2. SQL Nativo (psycopg2)** - Para queries complexas:
- JOINs múltiplos, agregações, relatórios
- Melhor performance em queries analíticas
- Maior controle sobre a query

---

## Banco de Dados

### Configuração

- **Host:** localhost (configurável via .env)
- **Porta:** 5432
- **Database:** oficina_os
- **Schema:** os_schema
- **Usuário:** postgres

### Entidades (Tabelas)

| Tabela | Descrição | Chave Primária |
|--------|-----------|----------------|
| empresa | Empresas do grupo | id_empresa |
| funcionario | Consultores e produtivos | id_funcionario |
| cliente | Clientes da oficina | id_cliente |
| veiculo | Veículos dos clientes | id_veiculo |
| ordem_servico | Ordens de serviço | id_os |
| item_os | Peças/produtos da OS | id_item |
| servico_os | Serviços/mão de obra | id_servico |
| financeiro_os | Totalizadores financeiros | id_financeiro |
| garantia_os | Dados de garantia | id_garantia |

### Relacionamentos

```
empresa (1) ─────────────────────── (N) ordem_servico
cliente (1) ─────────────────────── (N) ordem_servico
cliente (1) ─────────────────────── (N) veiculo
veiculo (1) ─────────────────────── (N) ordem_servico
funcionario (1) ─────────────────── (N) ordem_servico (como consultor)
ordem_servico (1) ───────────────── (N) item_os
ordem_servico (1) ───────────────── (N) servico_os
ordem_servico (1) ───────────────── (1) financeiro_os
ordem_servico (1) ───────────────── (1) garantia_os
```

---

## Padrões de Código

### Python

```python
# Type hints obrigatórios
def get_by_id(self, db: Session, id_os: int) -> Optional[OrdemServico]:
    ...

# Docstrings em funções públicas
def create(self, db: Session, data: OrdemServicoCreate) -> OrdemServico:
    """
    Cria uma nova Ordem de Serviço.

    Args:
        db: Sessão do SQLAlchemy
        data: Dados para criação

    Returns:
        OrdemServico criada
    """
    ...

# snake_case para variáveis e funções
ordem_servico = repo.get_by_id(db, id_os)

# PascalCase para classes
class OrdemServicoRepository:
    ...
```

### SQLAlchemy 2.0

```python
# Usar Mapped e mapped_column
class OrdemServico(Base):
    __tablename__ = "ordem_servico"
    __table_args__ = {"schema": "os_schema"}

    id_os: Mapped[int] = mapped_column(Integer, primary_key=True)
    numero_os: Mapped[str] = mapped_column(String(50), unique=True)

    # Relationships com back_populates
    cliente: Mapped["Cliente"] = relationship(back_populates="ordens_servico")
```

### Pydantic v2

```python
# ConfigDict para compatibilidade com ORM
class OrdemServicoResponse(BaseModel):
    id_os: int
    numero_os: str

    model_config = ConfigDict(from_attributes=True)

# Field para validações
class OrdemServicoCreate(BaseModel):
    numero_os: str = Field(..., min_length=1, max_length=50)
    km_inicial: int | None = Field(None, ge=0)
```

### SQL Nativo Seguro

```python
# SEMPRE usar parametrização com %s
query = """
    SELECT * FROM ordem_servico
    WHERE id_empresa = %s AND status = %s
"""
cursor.execute(query, (empresa_id, status))

# NUNCA usar f-strings para SQL
# ERRADO: f"SELECT * FROM ordem_servico WHERE id = {id_os}"
```

### FastAPI

```python
# Dependency Injection
@app.get("/ordens-servico/{id_os}")
def buscar_ordem(id_os: int, db: Session = Depends(get_db)):
    ...

# HTTPException para erros
if not ordem:
    raise HTTPException(status_code=404, detail="Ordem não encontrada")

# Query params com validação
@app.get("/ordens-servico")
def listar(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    ...
```

---

## Endpoints da API

### Estrutura de URLs

```
/                                    # Root info
/health                              # Health check
/docs                                # Swagger UI
/redoc                               # ReDoc

/api/v1/ordens-servico               # CRUD de OS
/api/v1/ordens-servico/{id}          # OS por ID
/api/v1/ordens-servico/{id}/completa # OS com relacionamentos
/api/v1/ordens-servico/simples/lista # Listagem paginada
/api/v1/ordens-servico/busca-avancada # Filtros dinâmicos
/api/v1/ordens-servico/buscar        # Busca por texto

/api/v1/relatorios/faturamento-consultor # Relatório
/api/v1/estatisticas                 # Estatísticas gerais
```

### Códigos de Status

| Código | Uso |
|--------|-----|
| 200 | Sucesso em GET, PUT |
| 201 | Sucesso em POST (criação) |
| 204 | Sucesso em DELETE (sem conteúdo) |
| 400 | Erro de validação / Bad Request |
| 404 | Recurso não encontrado |
| 500 | Erro interno do servidor |

---

## Comandos Úteis

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar em desenvolvimento
uvicorn app.main:app --reload

# Executar via módulo
python -m app.main

# Verificar tipos (se usar mypy)
mypy app/

# Formatar código (se usar black)
black app/

# Ordenar imports (se usar isort)
isort app/
```

---

## Convenções de Commit

### Formato

```
<tipo>(<escopo>): <descrição curta>

[nome-da-branch] - <descrição longa>
```

### Tipos

| Tipo | Descrição |
|------|-----------|
| feat | Nova funcionalidade |
| fix | Correção de bug |
| docs | Documentação |
| style | Formatação (sem mudança de lógica) |
| refactor | Refatoração de código |
| test | Testes |
| chore | Manutenção, configs |

### Regras

1. **Descrição curta:** Máximo 72 caracteres
2. **Descrição longa:** Máximo 320 caracteres
3. **Modo verbal:** Imperativo (Adicionar, Corrigir, Atualizar)
4. **Branch:** Sempre incluir [nome-da-branch] na descrição longa
5. **Idioma:** Português

### Exemplo

```
feat(ordem-servico): Adicionar filtro por período

[feature/filtro-periodo] - Implementar filtro de ordens de serviço por data de entrada com validação de datas
```

---

## Dicas para IAs

### Ao Criar Novos Endpoints

1. Adicionar em `app/main.py`
2. Usar Depends() para injetar db/conn
3. Definir response_model
4. Incluir tags para organização no Swagger
5. Escrever docstring descritiva

### Ao Criar Novas Entidades

1. Model em `app/models/ordem_servico.py`
2. Schema em `app/schemas/ordem_servico.py`
3. Repository em `app/repositories/`
4. Usar __table_args__ = {"schema": "os_schema"}

### Ao Criar Queries SQL

1. SEMPRE usar %s para parâmetros
2. Usar RealDictCursor para retornar dicts
3. Fechar cursor após uso
4. Tratar exceções e fazer rollback

### Ao Modificar Código Existente

1. Manter type hints
2. Manter docstrings
3. Seguir padrões existentes
4. Não quebrar compatibilidade de API

---

## Variáveis de Ambiente

```env
# API
PROJECT_NAME=Oficina OS API
VERSION=1.0.0
API_V1_STR=/api/v1
DEBUG=true
HOST=0.0.0.0
PORT=8000

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=oficina_os
DB_USER=postgres
DB_PASSWORD=postgres123
DB_SCHEMA=os_schema

# Pool
DB_POOL_MIN=2
DB_POOL_MAX=10
```

---

## Checklist de Qualidade

Antes de finalizar uma tarefa, verificar:

- [ ] Type hints em todas as funções
- [ ] Docstrings em funções públicas
- [ ] Tratamento de erros apropriado
- [ ] SQL com parametrização (nunca f-strings)
- [ ] Mensagens de erro em português
- [ ] Código segue PEP 8
- [ ] Imports organizados
- [ ] Sem código comentado desnecessário
- [ ] Sem TODOs deixados para trás
