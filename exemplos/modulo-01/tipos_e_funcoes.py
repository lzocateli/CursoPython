"""
Módulo 01 — Tipos, Funções e Expressões Idiomáticas do Python
=============================================================
Demonstra: type hints, *args/**kwargs, decorators, closures,
comprehensions e generator expressions.
Para devs vindos de C#/Java: Python é tipado dinamicamente,
mas type hints permitem análise estática (mypy/pyright).
"""

import time
from functools import wraps
from typing import Optional, Union

# --- Type Hints (equivalente a genéricos em C#/Java) ---


def buscar_usuario(id: int) -> Optional[dict[str, str]]:
    """Optional[X] = X | None — similar a Nullable<T> em C#."""
    usuarios: dict[int, dict[str, str]] = {
        1: {"nome": "Ana", "email": "ana@email.com"},
    }
    return usuarios.get(id)


def formatar_valor(valor: Union[int, float, str]) -> str:
    """Union[X, Y] — aceita múltiplos tipos (antes do Python 3.10 usar |)."""
    return f"R$ {float(valor):,.2f}"


def processar_tags(tags: list[str]) -> dict[str, int]:
    """Genéricos inline — list[str] ao invés de List[str] (Python 3.9+)."""
    return {tag: len(tag) for tag in tags}


# --- *args / **kwargs (parâmetros variádicos) ---


def log_evento(mensagem: str, *contextos: str, **metadados: str) -> str:
    """*args captura posicionais extras; **kwargs captura nomeados extras."""
    partes = [mensagem]
    partes.extend(contextos)
    for chave, valor in metadados.items():
        partes.append(f"{chave}={valor}")
    return " | ".join(partes)


# --- Decorator (equivalente a atributos/annotations em C#/Java) ---


def medir_tempo(func):
    """Decorator que mede o tempo de execução — padrão cross-cutting concern."""

    @wraps(func)  # preserva __name__ e __doc__ da função original
    def wrapper(*args, **kwargs):
        inicio = time.perf_counter()
        resultado = func(*args, **kwargs)
        duracao = time.perf_counter() - inicio
        print(f"⏱  {func.__name__} executou em {duracao:.4f}s")
        return resultado

    return wrapper


# --- Closure (função que captura variáveis do escopo externo) ---


def criar_multiplicador(fator: int):
    """Closure — 'fator' fica capturado no escopo da função interna."""

    def multiplicar(valor: int) -> int:
        return valor * fator

    return multiplicar


# --- Comprehensions e Generators ---


@medir_tempo
def demonstrar_comprehensions() -> None:
    numeros = range(1, 11)

    # List comprehension — cria lista inteira na memória
    quadrados = [n**2 for n in numeros if n % 2 == 0]
    print(f"Quadrados pares: {quadrados}")

    # Dict comprehension
    mapa = {f"item_{n}": n * 10 for n in numeros}
    print(f"Dict comprehension: {mapa}")

    # Set comprehension — elimina duplicatas automaticamente
    restos = {n % 3 for n in numeros}
    print(f"Restos mod 3 (set): {restos}")

    # Generator expression — avaliação preguiçosa (lazy), sem alocar lista
    soma_lazy = sum(n**2 for n in range(1_000_000))
    print(f"Soma lazy de 1M quadrados: {soma_lazy}")


if __name__ == "__main__":
    print(buscar_usuario(1))
    print(formatar_valor(1234.5))
    print(processar_tags(["python", "fastapi", "async"]))
    print(log_evento("pedido criado", "ctx:web", usuario="ana", ip="127.0.0.1"))

    dobro = criar_multiplicador(2)
    print(f"Closure dobro(5) = {dobro(5)}")

    demonstrar_comprehensions()
