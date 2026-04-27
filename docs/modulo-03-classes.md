# Módulo 03 — Anatomia de Classes e Métodos em Python

> Tudo sobre orientação a objetos em Python — para quem já domina OOP em C#/Java.

---

## 1. Classes Básicas (`__init__`, `self`)

Em Python, `self` é **explícito** (equivalente ao `this` implícito de C#/Java).

```python
class Produto:
    def __init__(self, nome: str, preco: float):
        self.nome = nome      # atributo público
        self._estoque = 0     # convenção: "protegido"
        self.__id = id(self)  # name mangling: _Produto__id

    def aplicar_desconto(self, percentual: float) -> float:
        return self.preco * (1 - percentual / 100)
```

| C# / Java                  | Python                          |
|-----------------------------|--------------------------------|
| `public Produto(string n)`  | `def __init__(self, n: str)`   |
| `this.nome`                 | `self.nome`                    |
| `private int _id`           | `self.__id` (name mangling)    |
| `protected`                 | `self._campo` (convenção)      |

---

## 2. Herança

### Herança Simples

```python
class Animal:
    def __init__(self, nome: str):
        self.nome = nome

    def falar(self) -> str:
        raise NotImplementedError

class Cachorro(Animal):
    def falar(self) -> str:
        return f"{self.nome} diz: Au au!"
```

### Herança Múltipla e MRO

Python suporta herança múltipla. A ordem de resolução segue o algoritmo **C3 Linearization (MRO)**.

```python
class Serializavel:
    def to_dict(self) -> dict:
        return self.__dict__

class Auditavel:
    def __init__(self):
        self.criado_em = datetime.now()

class Pedido(Serializavel, Auditavel):
    def __init__(self, numero: int):
        Auditavel.__init__(self)
        self.numero = numero

# Verificar MRO
print(Pedido.__mro__)
# (Pedido, Serializavel, Auditavel, object)
```

### `super()` — Delegação Cooperativa

```python
class Base:
    def __init__(self, valor: int):
        self.valor = valor

class Filha(Base):
    def __init__(self, valor: int, extra: str):
        super().__init__(valor)  # chama Base.__init__
        self.extra = extra
```

---

## 3. Tipos de Métodos

```python
class Pedido:
    _contador: int = 0

    def __init__(self, cliente: str):
        Pedido._contador += 1
        self.numero = Pedido._contador
        self.cliente = cliente

    # Método de instância — acessa self
    def resumo(self) -> str:
        return f"Pedido #{self.numero} - {self.cliente}"

    # Método de classe — acessa cls (a classe)
    @classmethod
    def total_criados(cls) -> int:
        return cls._contador

    # Método estático — não acessa self nem cls
    @staticmethod
    def validar_cpf(cpf: str) -> bool:
        return len(cpf) == 11 and cpf.isdigit()
```

| Tipo           | Decorator        | 1º parâmetro | Acessa instância? | Acessa classe? |
|----------------|------------------|-------------|-------------------|----------------|
| Instância      | (nenhum)         | `self`      | Sim               | Via `self.__class__` |
| Classe         | `@classmethod`   | `cls`       | Não               | Sim            |
| Estático       | `@staticmethod`  | (nenhum)    | Não               | Não            |

---

## 4. Properties (`@property`)

Equivalente a getters/setters do C#:

```python
class ContaBancaria:
    def __init__(self, saldo_inicial: float = 0):
        self._saldo = saldo_inicial

    @property
    def saldo(self) -> float:
        """Getter — acessado como atributo."""
        return self._saldo

    @saldo.setter
    def saldo(self, valor: float):
        """Setter — validação ao atribuir."""
        if valor < 0:
            raise ValueError("Saldo não pode ser negativo")
        self._saldo = valor

conta = ContaBancaria(100)
print(conta.saldo)    # 100 (usa getter)
conta.saldo = 200     # usa setter
# conta.saldo = -50   # ValueError!
```

---

## 5. Dunder Methods (Métodos Mágicos)

```python
class Dinheiro:
    def __init__(self, centavos: int):
        self._centavos = centavos

    def __repr__(self) -> str:               # repr() / debug
        return f"Dinheiro({self._centavos})"

    def __str__(self) -> str:                # str() / print()
        return f"R$ {self._centavos / 100:.2f}"

    def __eq__(self, other: object) -> bool: # ==
        if not isinstance(other, Dinheiro):
            return NotImplemented
        return self._centavos == other._centavos

    def __hash__(self) -> int:               # hash() / uso em set/dict
        return hash(self._centavos)

    def __add__(self, other: "Dinheiro") -> "Dinheiro":  # +
        return Dinheiro(self._centavos + other._centavos)

    def __lt__(self, other: "Dinheiro") -> bool:  # <
        return self._centavos < other._centavos
```

---

## 6. ABC — Classes Abstratas

```python
from abc import ABC, abstractmethod

class Repositorio(ABC):
    @abstractmethod
    async def buscar_por_id(self, id: int) -> dict | None:
        ...

    @abstractmethod
    async def salvar(self, entidade: dict) -> dict:
        ...

# Não pode instanciar Repositorio diretamente
# repo = Repositorio()  # TypeError!

class PedidoRepository(Repositorio):
    async def buscar_por_id(self, id: int) -> dict | None:
        return {"id": id}

    async def salvar(self, entidade: dict) -> dict:
        return entidade
```

---

## 7. Protocols — Structural Subtyping (Duck Typing Tipado)

Equivalente a interfaces implícitas — sem herança explícita:

```python
from typing import Protocol

class Repositorio(Protocol):
    async def buscar_por_id(self, id: int) -> dict | None: ...
    async def salvar(self, entidade: dict) -> dict: ...

# Não precisa herdar de Repositorio!
class PedidoRepositorioSQL:
    async def buscar_por_id(self, id: int) -> dict | None:
        return {"id": id}

    async def salvar(self, entidade: dict) -> dict:
        return entidade

# Funciona — PedidoRepositorioSQL satisfaz o Protocol
def processar(repo: Repositorio):
    ...

processar(PedidoRepositorioSQL())  # OK para mypy
```

---

## 8. Dataclasses vs Pydantic

```python
# Dataclass — dados simples, sem validação em runtime
from dataclasses import dataclass

@dataclass
class ProdutoDTO:
    nome: str
    preco: float

# Pydantic — validação em runtime + serialização
from pydantic import BaseModel, Field

class ProdutoSchema(BaseModel):
    nome: str = Field(min_length=1, max_length=200)
    preco: float = Field(gt=0)

# Pydantic valida automaticamente
ProdutoSchema(nome="", preco=-1)  # ValidationError!
```

| Recurso            | `@dataclass`    | `BaseModel` (Pydantic) |
|--------------------|-----------------|------------------------|
| Validação runtime  | Não             | **Sim**                |
| Serialização JSON  | Manual          | `.model_dump_json()`   |
| Performance        | Mais rápido     | Mais lento (valida)    |
| Uso ideal          | Interno/domínio | API / entrada de dados |

---

## 9. Dependency Injection com `Depends()`

FastAPI usa DI funcional via `Depends()`:

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session

async def get_product_repo(
    db: AsyncSession = Depends(get_db),
) -> ProductRepository:
    return ProductRepository(db)

async def get_product_service(
    repo: ProductRepository = Depends(get_product_repo),
) -> ProductService:
    return ProductService(repo)

# No endpoint — recebe o service pronto
@router.get("/products")
async def listar(service: ProductService = Depends(get_product_service)):
    return await service.listar_todos()
```

Cadeia: `get_db` → `get_product_repo` → `get_product_service` → endpoint.
