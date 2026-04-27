# Módulo 05 — FastAPI: Construindo APIs REST Profissionais

> Framework web moderno, rápido e com tipagem — o "ASP.NET Core" do mundo Python.

---

## 1. Por que FastAPI?

| Recurso                  | FastAPI         | Flask      | Django REST    |
|--------------------------|-----------------|------------|----------------|
| Async nativo             | **Sim**         | Não        | Parcial        |
| Validação automática     | **Pydantic**    | Manual     | Serializers    |
| OpenAPI/Swagger auto     | **Sim**         | Extensão   | Extensão       |
| Type hints               | **Nativo**      | Não        | Não            |
| Performance              | **Alta** (Starlette) | Média | Média          |
| DI nativa                | **Depends()**   | Não        | Não            |

---

## 2. Hello World

```python
from fastapi import FastAPI

app = FastAPI(title="Order API", version="1.0.0")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

```powershell
uv run uvicorn order_api.main:app --reload --port 8000
# Swagger: http://localhost:8000/docs
# ReDoc:   http://localhost:8000/redoc
```

---

## 3. Rotas CRUD

```python
from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/", response_model=list[ProductRead])
async def listar(service: ProductService = Depends(get_product_service)):
    return await service.listar_todos()

@router.get("/{product_id}", response_model=ProductRead)
async def buscar(product_id: int):
    produto = await service.buscar_por_id(product_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto

@router.post("/", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def criar(dados: ProductCreate, service: ProductService = Depends(get_product_service)):
    return await service.criar(dados)

@router.put("/{product_id}", response_model=ProductRead)
async def atualizar(product_id: int, dados: ProductUpdate, service: ProductService = Depends(get_product_service)):
    return await service.atualizar(product_id, dados)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deletar(product_id: int, service: ProductService = Depends(get_product_service)):
    await service.deletar(product_id)
```

---

## 4. Path, Query e Body Params

```python
from fastapi import Path, Query
from pydantic import BaseModel

# Path parameter — validado automaticamente
@router.get("/products/{product_id}")
async def buscar(
    product_id: int = Path(gt=0, description="ID do produto"),
):
    ...

# Query parameters — opcionais com default
@router.get("/products")
async def listar(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    nome: str | None = Query(default=None, min_length=1),
):
    ...

# Body parameter — modelo Pydantic
class ProductCreate(BaseModel):
    nome: str
    preco: float
    categoria_id: int

@router.post("/products")
async def criar(dados: ProductCreate):  # Body automático
    ...
```

---

## 5. Response Models e Status Codes

```python
from pydantic import BaseModel, ConfigDict

class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    preco: float
    ativo: bool

# response_model filtra campos — nunca vaza dados internos
@router.get("/products/{id}", response_model=ProductRead)
async def buscar(id: int):
    return await repo.buscar_por_id(id)  # campos extras do ORM são filtrados
```

---

## 6. Validação com Pydantic v2

```python
from pydantic import BaseModel, Field, field_validator

class ProductCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=200)
    preco: float = Field(gt=0, description="Preço em reais")
    sku: str = Field(pattern=r"^[A-Z]{3}-\d{4}$")

    @field_validator("nome")
    @classmethod
    def nome_capitalizado(cls, v: str) -> str:
        return v.strip().title()
```

Resposta automática em caso de erro (422):

```json
{
  "detail": [
    {
      "type": "greater_than",
      "loc": ["body", "preco"],
      "msg": "Input should be greater than 0",
      "input": -5
    }
  ]
}
```

---

## 7. Depends() — Injeção de Dependência

Cadeia completa de DI:

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

# Nível 1: Conexão com banco
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session  # yield = cleanup após o request

# Nível 2: Repositório (depende do banco)
async def get_product_repo(
    db: AsyncSession = Depends(get_db),
) -> ProductRepository:
    return ProductRepository(db)

# Nível 3: Serviço (depende do repositório)
async def get_product_service(
    repo: ProductRepository = Depends(get_product_repo),
) -> ProductService:
    return ProductService(repo)

# Nível 4: Endpoint (depende do serviço)
@router.get("/products")
async def listar(
    service: ProductService = Depends(get_product_service),
):
    return await service.listar_todos()
```

```
Request → get_db() → get_product_repo() → get_product_service() → endpoint
                                                                       ↓
Response ← cleanup db ← ──────────────────────────────────────── return
```

---

## 8. Middleware

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware customizado
@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    inicio = time.perf_counter()
    response = await call_next(request)
    duracao = time.perf_counter() - inicio
    logger.info(f"{request.method} {request.url.path} → {response.status_code} ({duracao:.3f}s)")
    return response
```

---

## 9. Exception Handlers

```python
class EntidadeNaoEncontrada(Exception):
    def __init__(self, entidade: str, id: int):
        self.entidade = entidade
        self.id = id

@app.exception_handler(EntidadeNaoEncontrada)
async def handler_nao_encontrado(request: Request, exc: EntidadeNaoEncontrada):
    return JSONResponse(
        status_code=404,
        content={"detail": f"{exc.entidade} com id={exc.id} não encontrado"},
    )
```

---

## 10. Routers (`APIRouter` + `include_router`)

```python
# api/v1/router.py
from fastapi import APIRouter
from .products import router as products_router
from .orders import router as orders_router
from .auth import router as auth_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(products_router)
api_router.include_router(orders_router)
api_router.include_router(auth_router)

# main.py
app.include_router(api_router)
```

URLs resultantes: `/api/v1/products`, `/api/v1/orders`, `/api/v1/auth/token`

---

## 11. Lifespan Events

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — conectar banco, cache, etc.
    await inicializar_banco()
    await conectar_redis()
    yield
    # Shutdown — limpar recursos
    await fechar_redis()
    await fechar_banco()

app = FastAPI(lifespan=lifespan)
```

---

## 12. Background Tasks

```python
from fastapi import BackgroundTasks

async def enviar_email(destinatario: str, assunto: str):
    await asyncio.sleep(2)  # simula envio
    print(f"Email enviado para {destinatario}")

@router.post("/orders", status_code=201)
async def criar_pedido(dados: OrderCreate, bg: BackgroundTasks):
    pedido = await service.criar(dados)
    bg.add_task(enviar_email, pedido.cliente_email, "Pedido confirmado!")
    return pedido  # retorna imediatamente — email vai em background
```

---

## 13. OpenAPI / Swagger

FastAPI gera documentação automaticamente a partir dos type hints:

- **Swagger UI**: `GET /docs`
- **ReDoc**: `GET /redoc`
- **OpenAPI JSON**: `GET /openapi.json`

```python
app = FastAPI(
    title="Order API",
    version="1.0.0",
    description="API de gerenciamento de pedidos",
    docs_url="/docs",
    redoc_url="/redoc",
)
```
