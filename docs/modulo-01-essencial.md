# Módulo 01 — Python Essencial para Devs Experientes

> Guia prático para quem já programa em C#/Java e quer dominar Python rapidamente.

---

## 1. Tipagem Dinâmica vs Estática

Python é **dinamicamente tipada**: o tipo é associado ao *valor*, não à variável.

```python
x = 10        # int
x = "texto"   # agora é str — sem erro
```

### Type Hints (PEP 484+)

Type hints **não são enforçados em runtime** — servem para IDEs, linters (`mypy`) e documentação.

```python
def calcular_total(preco: float, qtd: int = 1) -> float:
    return preco * qtd

# Tipos genéricos (Python 3.10+)
def filtrar(itens: list[str], prefixo: str) -> list[str]:
    return [i for i in itens if i.startswith(prefixo)]
```

### Tabela Comparativa

| Conceito            | C# / Java                      | Python                          |
|---------------------|--------------------------------|---------------------------------|
| Declaração          | `int x = 10;`                  | `x = 10` ou `x: int = 10`      |
| Tipo em runtime     | Fixo após compilação           | Dinâmico, pode mudar            |
| Genéricos           | `List<String>`                 | `list[str]`                     |
| Nullable            | `int?` / `Optional<Integer>`   | `int \| None` ou `Optional[int]`|
| Verificação estática| Compilador                     | `mypy` / Pylance (opcional)     |

---

## 2. Estruturas de Dados Nativas

```python
# List — mutável, ordenada (≈ ArrayList / List<T>)
nomes = ["Ana", "Bruno", "Clara"]
nomes.append("Diana")

# Dict — chave-valor (≈ HashMap / Dictionary<K,V>)
config = {"host": "localhost", "port": 8000}
config["debug"] = True

# Set — únicos, não-ordenado (≈ HashSet)
tags = {"python", "fastapi", "python"}  # → {"python", "fastapi"}

# Tuple — imutável, ordenada
coordenada = (10.5, 20.3)
# coordenada[0] = 5  # TypeError!
```

### Dataclasses (Python 3.7+)

Equivalente a `record` (C#) ou classes com Lombok (Java):

```python
from dataclasses import dataclass, field

@dataclass
class Produto:
    nome: str
    preco: float
    tags: list[str] = field(default_factory=list)

p = Produto("Mouse", 79.90)
print(p)  # Produto(nome='Mouse', preco=79.9, tags=[])
```

---

## 3. Funções: *args, **kwargs, Decorators, Closures

```python
# *args — argumentos posicionais variáveis (tuple)
def somar(*valores: float) -> float:
    return sum(valores)

somar(1, 2, 3)  # 6

# **kwargs — argumentos nomeados variáveis (dict)
def criar_tag(**attrs: str) -> str:
    pares = [f'{k}="{v}"' for k, v in attrs.items()]
    return " ".join(pares)

criar_tag(id="btn", classe="primary")
```

### Decorators

Equivalente a *annotations* com interceptação (como `@Transactional` em Java):

```python
import functools
import time

def medir_tempo(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.perf_counter()
        resultado = func(*args, **kwargs)
        print(f"{func.__name__}: {time.perf_counter() - inicio:.4f}s")
        return resultado
    return wrapper

@medir_tempo
def processar(dados: list[int]) -> int:
    return sum(dados)
```

### Closures

```python
def multiplicador(fator: int):
    def multiplicar(valor: int) -> int:
        return valor * fator   # captura 'fator' do escopo externo
    return multiplicar

dobrar = multiplicador(2)
dobrar(5)  # 10
```

---

## 4. Compreensões (List/Dict/Set/Generator)

```python
# List comprehension (≈ LINQ Select/Where)
pares = [x for x in range(20) if x % 2 == 0]

# Dict comprehension
estoque = {p.nome: p.preco for p in produtos if p.preco > 0}

# Set comprehension
dominios = {email.split("@")[1] for email in emails}

# Generator expression — lazy, sem alocar lista
total = sum(p.preco for p in produtos)
```

---

## 5. Context Managers (`with`)

Equivalente ao `using` (C#) ou try-with-resources (Java):

```python
# Uso padrão — arquivo fecha automaticamente
with open("dados.csv") as f:
    conteudo = f.read()

# Criando seu próprio context manager
class Timer:
    def __enter__(self):
        self.inicio = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.duracao = time.perf_counter() - self.inicio
        print(f"Duração: {self.duracao:.4f}s")
        return False  # não suprime exceções

with Timer() as t:
    processar(range(1_000_000))
```

---

## 6. Exceções

```python
# Hierarquia: BaseException → Exception → ValueError, TypeError, ...

class PedidoNaoEncontradoError(Exception):
    """Exceção customizada de domínio."""
    def __init__(self, pedido_id: int):
        super().__init__(f"Pedido {pedido_id} não encontrado")
        self.pedido_id = pedido_id

# Uso com try/except/else/finally
try:
    pedido = buscar_pedido(42)
except PedidoNaoEncontradoError as e:
    print(e)        # "Pedido 42 não encontrado"
except Exception:
    raise           # re-raise para erros inesperados
else:
    processar(pedido)  # só executa se NÃO houve exceção
finally:
    fechar_conexao()   # sempre executa
```

---

## 7. Módulos e Pacotes

```
meu_projeto/
├── __init__.py          # torna o diretório um pacote
├── services/
│   ├── __init__.py
│   └── order_service.py
└── models/
    ├── __init__.py
    └── order.py
```

```python
# Imports absolutos (preferido)
from meu_projeto.services.order_service import OrderService

# Imports relativos (dentro do mesmo pacote)
from ..models.order import Order
```

---

## 8. Virtual Environments + UV

```powershell
# Instalar UV (Windows 11)
winget install astral-sh.uv

# Criar projeto
uv init meu-projeto
cd meu-projeto

# Adicionar dependências
uv add fastapi uvicorn

# Executar
uv run python main.py
```

> **Regra de ouro**: nunca instale pacotes no Python global. Sempre use um ambiente virtual.

---

## Resumo Rápido

| C# / Java               | Python                         |
|--------------------------|--------------------------------|
| `var x = 10;`           | `x = 10`                      |
| `new List<int>{1,2,3}`  | `[1, 2, 3]`                   |
| `using (...) { }`       | `with ... as ...:`             |
| `try/catch/finally`     | `try/except/else/finally`      |
| `namespace` / `package`  | módulo (`.py`) / pacote (dir + `__init__.py`) |
| NuGet / Maven            | UV / pip                       |
| `record`                 | `@dataclass`                   |
| LINQ `.Where().Select()` | list/dict comprehension        |
