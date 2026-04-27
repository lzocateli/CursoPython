"""
Módulo 03 — Classes, Protocolos e Dataclasses
==============================================
Demonstra: ABC, @property, @classmethod, @staticmethod, dunder methods,
dataclass e Protocol. Domínio: Product/Repository.
Para devs C#/Java: Python suporta herança, interfaces (via ABC e Protocol)
e data classes — mas com muito menos boilerplate.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Protocol, Self
from uuid import UUID, uuid4

# --- Dataclass (equivalente a record em C# / record em Java 16+) ---


@dataclass
class Product:
    """Dataclass gera __init__, __repr__, __eq__ automaticamente."""

    name: str
    price: float
    id: UUID = field(default_factory=uuid4)  # valor padrão com factory
    active: bool = True

    def __post_init__(self):
        """Validação pós-inicialização — como construtor com regras."""
        if self.price < 0:
            raise ValueError(f"Preço não pode ser negativo: {self.price}")

    # Dunder methods — equivalente a ToString(), Equals(), GetHashCode()
    def __str__(self) -> str:
        status = "✅" if self.active else "❌"
        return f"{status} {self.name} — R$ {self.price:.2f}"

    def __hash__(self) -> int:
        return hash(self.id)


# --- Protocol (tipagem estrutural — equivalente a duck typing tipado) ---
# Diferente de ABC: não precisa herdar, basta ter os métodos certos.


class Repository(Protocol):
    """Interface estrutural — qualquer classe com esses métodos é compatível."""

    def add(self, product: Product) -> None: ...
    def get_by_id(self, id: UUID) -> Product | None: ...
    def list_all(self) -> list[Product]: ...


# --- ABC (classe abstrata — equivalente a abstract class em C#/Java) ---


class BaseRepository(ABC):
    """Classe abstrata com método template — força implementação nas filhas."""

    @abstractmethod
    def _save(self, product: Product) -> None:
        """Subclasses devem implementar a persistência real."""

    def add(self, product: Product) -> None:
        """Template method: valida e delega para _save."""
        if not product.name:
            raise ValueError("Nome do produto é obrigatório")
        self._save(product)


# --- Implementação concreta com @property, @classmethod, @staticmethod ---


class InMemoryProductRepository(BaseRepository):
    """Repositório em memória — implementa ABC e satisfaz Protocol."""

    def __init__(self) -> None:
        self._storage: dict[UUID, Product] = {}

    # @property — equivalente a getter em C#/Java (acesso como atributo)
    @property
    def count(self) -> int:
        return len(self._storage)

    # @classmethod — factory method (acessa a classe, não a instância)
    @classmethod
    def with_sample_data(cls) -> Self:
        """Factory: cria repositório já populado — padrão comum em testes."""
        repo = cls()
        repo.add(Product(name="Notebook", price=4999.90))
        repo.add(Product(name="Mouse", price=89.90))
        repo.add(Product(name="Teclado", price=199.90))
        return repo

    # @staticmethod — não recebe self nem cls (função pura no namespace da classe)
    @staticmethod
    def generate_id() -> UUID:
        return uuid4()

    # Implementação do método abstrato
    def _save(self, product: Product) -> None:
        self._storage[product.id] = product

    def get_by_id(self, id: UUID) -> Product | None:
        return self._storage.get(id)

    def list_all(self) -> list[Product]:
        return list(self._storage.values())

    # Dunder: permite usar len(repo)
    def __len__(self) -> int:
        return self.count

    # Dunder: permite usar 'product in repo'
    def __contains__(self, product: Product) -> bool:
        return product.id in self._storage


# --- Função que aceita Protocol (tipagem estrutural) ---


def listar_produtos(repo: Repository) -> None:
    """Aceita QUALQUER objeto com add/get_by_id/list_all — sem herança."""
    for produto in repo.list_all():
        print(f"  {produto}")


if __name__ == "__main__":
    # Factory method
    repo = InMemoryProductRepository.with_sample_data()

    # @property — acesso sem parênteses
    print(f"Total de produtos: {repo.count}")

    # Dunder __len__ — permite len()
    print(f"len(repo) = {len(repo)}")

    # Dunder __contains__ — permite 'in'
    todos = repo.list_all()
    print(f"Primeiro produto está no repo? {todos[0] in repo}")

    # Protocol — tipagem estrutural
    print("\nListagem via Protocol:")
    listar_produtos(repo)

    # Dataclass __eq__ — comparação por valor
    p1 = Product(name="Test", price=10, id=UUID("00000000-0000-0000-0000-000000000001"))
    p2 = Product(name="Test", price=10, id=UUID("00000000-0000-0000-0000-000000000001"))
    print(f"\np1 == p2 (mesmo id/dados): {p1 == p2}")

    # Dunder __str__
    print(f"__str__: {p1}")
