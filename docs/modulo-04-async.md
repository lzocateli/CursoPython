# Módulo 04 — Async/Await em Python

> Concorrência assíncrona com asyncio — para quem já usa async/await em C#.

---

## 1. Coroutines e Event Loop

Uma **coroutine** é uma função declarada com `async def`. Ela só executa dentro de um **event loop**.

```python
import asyncio

async def saudacao(nome: str) -> str:
    await asyncio.sleep(1)  # simula I/O (não bloqueia o loop)
    return f"Olá, {nome}!"

# Executar a coroutine
resultado = asyncio.run(saudacao("Python"))
print(resultado)  # "Olá, Python!"
```

### Comparação com C\#

| C#                              | Python                          |
|---------------------------------|---------------------------------|
| `async Task<string> Foo()`     | `async def foo() -> str:`       |
| `await Task.Delay(1000)`       | `await asyncio.sleep(1)`        |
| `Task.WhenAll(t1, t2)`         | `asyncio.gather(t1, t2)`        |
| Thread pool implícito           | Event loop single-threaded      |
| `Task.Run(() => CpuWork())`    | `loop.run_in_executor(None, cpu_work)` |

---

## 2. `async def` / `await`

```python
import httpx

async def buscar_usuario(user_id: int) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.example.com/users/{user_id}")
        response.raise_for_status()
        return response.json()
```

**Regras fundamentais:**
- `await` só funciona dentro de `async def`
- Só pode dar `await` em objetos *awaitable* (coroutines, Tasks, Futures)
- Uma coroutine sem `await` **não executa** — retorna um objeto coroutine

---

## 3. `asyncio.gather` — Concorrência

Executa múltiplas coroutines **concorrentemente** (não em paralelo):

```python
async def buscar_dados_completos(user_id: int):
    # As 3 chamadas iniciam ao mesmo tempo
    usuario, pedidos, notificacoes = await asyncio.gather(
        buscar_usuario(user_id),
        buscar_pedidos(user_id),
        buscar_notificacoes(user_id),
    )
    return {"usuario": usuario, "pedidos": pedidos, "notificacoes": notificacoes}
```

### Benchmark: Sequencial vs Concorrente

```python
import asyncio
import time

async def simular_io(nome: str, segundos: float) -> str:
    await asyncio.sleep(segundos)
    return f"{nome} concluído"

async def sequencial():
    inicio = time.perf_counter()
    await simular_io("A", 1)
    await simular_io("B", 1)
    await simular_io("C", 1)
    print(f"Sequencial: {time.perf_counter() - inicio:.2f}s")  # ~3.00s

async def concorrente():
    inicio = time.perf_counter()
    await asyncio.gather(
        simular_io("A", 1),
        simular_io("B", 1),
        simular_io("C", 1),
    )
    print(f"Concorrente: {time.perf_counter() - inicio:.2f}s")  # ~1.00s

asyncio.run(sequencial())
asyncio.run(concorrente())
```

---

## 4. `asyncio.TaskGroup` (Python 3.11+)

Alternativa mais segura ao `gather` — cancela todas as tasks se uma falhar:

```python
async def buscar_dados_seguro(user_id: int):
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(buscar_usuario(user_id))
        t2 = tg.create_task(buscar_pedidos(user_id))
        t3 = tg.create_task(buscar_notificacoes(user_id))

    # Se qualquer task falhar, as outras são canceladas
    # e um ExceptionGroup é levantado
    return {
        "usuario": t1.result(),
        "pedidos": t2.result(),
        "notificacoes": t3.result(),
    }
```

| Recurso                  | `asyncio.gather`         | `asyncio.TaskGroup`     |
|--------------------------|--------------------------|--------------------------|
| Cancelamento automático  | Não (por padrão)         | **Sim**                  |
| Tratamento de erros      | `return_exceptions=True` | `ExceptionGroup`         |
| Context manager          | Não                      | **Sim** (`async with`)   |
| Python mínimo            | 3.4                      | **3.11**                 |

---

## 5. Sync vs Async — Quando Usar

### I/O-bound → **async** (banco, HTTP, arquivos de rede)

```python
# ✅ Correto — I/O assíncrono
async def listar_produtos(db: AsyncSession) -> list[Produto]:
    result = await db.execute(select(Produto))
    return list(result.scalars().all())
```

### CPU-bound → **sync** + thread/process pool

```python
import asyncio
from concurrent.futures import ProcessPoolExecutor

def calcular_hash_pesado(dados: bytes) -> str:
    """Operação CPU-bound — NÃO use async."""
    import hashlib
    for _ in range(1_000_000):
        dados = hashlib.sha256(dados).digest()
    return dados.hex()

async def processar():
    loop = asyncio.get_event_loop()
    # Delega para um processo separado
    resultado = await loop.run_in_executor(
        ProcessPoolExecutor(), calcular_hash_pesado, b"dados"
    )
    return resultado
```

---

## 6. Armadilhas Comuns

### ❌ Bloquear o Event Loop

```python
import time

async def errado():
    time.sleep(5)  # ❌ BLOQUEIA todo o event loop!
    # Nenhuma outra coroutine executa durante 5 segundos

async def correto():
    await asyncio.sleep(5)  # ✅ Libera o loop durante a espera
```

### ❌ Esquecer o `await`

```python
async def buscar():
    return {"id": 1}

async def errado():
    resultado = buscar()    # ❌ resultado é um objeto coroutine, não dict!
    print(resultado)        # <coroutine object buscar at 0x...>

async def correto():
    resultado = await buscar()  # ✅ agora sim é dict
    print(resultado)            # {"id": 1}
```

### ❌ Chamar código sync bloqueante em libs

```python
# ❌ requests é síncrono — bloqueia o event loop
import requests
async def errado():
    response = requests.get("https://api.example.com")  # BLOQUEIA!

# ✅ httpx tem cliente assíncrono
import httpx
async def correto():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com")
```

---

## 7. FastAPI e Async

FastAPI detecta automaticamente se o endpoint é sync ou async:

```python
from fastapi import FastAPI

app = FastAPI()

# Endpoint ASYNC — roda diretamente no event loop
@app.get("/async")
async def endpoint_async():
    await asyncio.sleep(0.1)
    return {"modo": "async"}

# Endpoint SYNC — FastAPI roda em thread pool automaticamente
@app.get("/sync")
def endpoint_sync():
    time.sleep(0.1)  # OK aqui — FastAPI isola em thread
    return {"modo": "sync"}
```

**Regra prática no FastAPI:**
- Usa `await` no corpo → `async def`
- Não usa `await` → `def` (FastAPI cuida da thread)
- **Nunca** misture: `async def` com chamadas bloqueantes

---

## Resumo

| Cenário                          | Abordagem                        |
|----------------------------------|----------------------------------|
| Chamada HTTP / banco de dados    | `async def` + `await`            |
| Múltiplas chamadas I/O           | `asyncio.gather` / `TaskGroup`   |
| CPU pesada                       | `run_in_executor` + ProcessPool  |
| Lib síncrona (ex: requests)      | `run_in_executor` + ThreadPool   |
| FastAPI sem await                | `def` (sync — thread automática) |
