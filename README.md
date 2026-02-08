# Apex API

API REST construída com FastAPI.

## Requisitos

- Python 3.10+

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
| `APP_HOST` | 0.0.0.0 | Host do servidor |
| `APP_PORT` | 8000 | Porta do servidor |
| `APP_DEBUG` | false | Ativa reload automático |
| `APP_TITLE` | API | Título no Swagger |

## Executando

```bash
python main.py
```

Ou com uvicorn diretamente:
```bash
uvicorn main:app --reload
```

## Documentação

Após iniciar o servidor, acesse:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Mensagem de boas-vindas |
| GET | `/items` | Lista todos os items |
| GET | `/items/{id}` | Busca item por ID |
| POST | `/items` | Cria novo item |
| PUT | `/items/{id}` | Atualiza item |
| DELETE | `/items/{id}` | Remove item |
