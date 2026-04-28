# Order API

API de gerenciamento de pedidos — Projeto completo do Curso Python para Devs Experientes.

## Stack

| Serviço       | Porta | Descrição                     |
|---------------|-------|-------------------------------|
| Order API     | 8000  | FastAPI + Uvicorn             |
| SQL Server    | 1433  | Datasource primário           |
| Oracle XE     | 1521  | Datasource secundário         |
| Redis         | 6379  | Cache (cache-aside pattern)   |
| CloudBeaver   | 8978  | UI web para consultar bancos  |

## Pré-requisitos

- Windows 11 + PowerShell 7+
- Docker Desktop
- Python 3.12+
- [UV](https://docs.astral.sh/uv/) (`winget install astral-sh.uv`)

## Setup Rápido

### 1. Criar pastas de dados

```powershell
New-Item -ItemType Directory -Path "$env:APPDATA\order-api\sqlserver",
    "$env:APPDATA\order-api\oracle",
    "$env:APPDATA\order-api\redis",
    "$env:APPDATA\order-api\cloudbeaver" -Force
```

### 2. Configurar .env

```powershell
Copy-Item .env.example .env
# Editar .env com suas credenciais Azure e senhas
```

### 3. Subir a stack

```powershell
# Opcional: forca imagem alternativa se sua imagem custom Oracle nao estiver disponivel
# $env:ORACLE_IMAGE="gvenzl/oracle-free:23-slim"

docker compose pull
docker compose up --build -d
```

### 4. Verificar

- Swagger UI: <http://localhost:8000/docs>
- Health Check: <http://localhost:8000/health>
- CloudBeaver: <http://localhost:8978>

## Desenvolvimento Local (sem Docker)

```powershell
uv sync                          # Instala dependências
uv run uvicorn order_api.main:app --reload  # Roda a API
uv run pytest                    # Roda testes
uv run ruff check .              # Linter
```

## Arquitetura

```
API (routers) → Services (regras) → Repositories (queries) → Infra (database)
                    ↓
                Core (security, cache, keyvault)
                    ↓
              Domain (models, schemas)
```

## Endpoints Principais

### Auth

- `POST /api/v1/auth/register` — Registrar usuário
- `POST /api/v1/auth/login` — Login (retorna JWT)
- `POST /api/v1/auth/refresh` — Renovar token

### Products (admin: create/update/delete)

- `GET /api/v1/products` — Listar (paginado, filtro por categoria)
- `GET /api/v1/products/{id}` — Detalhe (com cache)
- `POST /api/v1/products` — Criar
- `PUT /api/v1/products/{id}` — Atualizar
- `DELETE /api/v1/products/{id}` — Remover

### Orders (autenticado)

- `GET /api/v1/orders` — Listar (user: próprios, admin: todos)
- `POST /api/v1/orders` — Criar pedido
- `GET /api/v1/orders/{id}` — Detalhe
- `PATCH /api/v1/orders/{id}/status` — Mudar status (admin)
- `DELETE /api/v1/orders/{id}` — Cancelar

## Schemas de Banco

- **SQL Server**: database `ORDER_DB`, schema `order_api`
- **Oracle**: user/schema `ORDER_API`, tablespace `ORDER_DATA`
