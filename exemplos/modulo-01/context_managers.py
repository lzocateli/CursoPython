"""
Módulo 01 — Context Managers e Hierarquia de Exceções
=====================================================
Demonstra: __enter__/__exit__ (equivalente a IDisposable/try-with-resources),
@contextmanager, async context manager e exceções customizadas.
"""

import asyncio
import time
from contextlib import asynccontextmanager, contextmanager

# --- Hierarquia de exceções customizada ---


class AppError(Exception):
    """Exceção base da aplicação — todas herdam desta."""


class NotFoundError(AppError):
    """Recurso não encontrado (equivalente a NotFoundException em C#/Java)."""


class ValidationError(AppError):
    """Erro de validação de dados de entrada."""

    def __init__(self, campo: str, mensagem: str):
        self.campo = campo
        super().__init__(f"Validação falhou em '{campo}': {mensagem}")


# --- Context Manager via classe (protocolo __enter__/__exit__) ---


class Cronometro:
    """Mede tempo de execução de um bloco — similar a using/Stopwatch em C#."""

    def __init__(self, label: str):
        self.label = label
        self.inicio: float = 0

    def __enter__(self):
        self.inicio = time.perf_counter()
        print(f"⏱  [{self.label}] iniciado")
        return self  # o que é atribuído ao 'as'

    def __exit__(self, exc_type, exc_val, exc_tb):
        duracao = time.perf_counter() - self.inicio
        print(f"⏱  [{self.label}] finalizado em {duracao:.4f}s")
        # Retornar True suprimiria a exceção (não recomendado em geral)
        return False


# --- Context Manager via decorator (mais conciso) ---


@contextmanager
def transacao_fake(nome: str):
    """Simula begin/commit/rollback — padrão muito usado com bancos de dados."""
    print(f"🔄 BEGIN transação '{nome}'")
    try:
        yield nome  # ponto onde o bloco 'with' executa
        print(f"✅ COMMIT transação '{nome}'")
    except Exception as e:
        print(f"❌ ROLLBACK transação '{nome}': {e}")
        raise


# --- Async Context Manager (para recursos async como conexões HTTP/DB) ---


@asynccontextmanager
async def sessao_http_fake(base_url: str):
    """Simula aquisição/liberação de sessão HTTP async."""
    print(f"🌐 Abrindo sessão para {base_url}")
    sessao = {"base_url": base_url, "headers": {"Authorization": "Bearer token"}}
    try:
        yield sessao
    finally:
        print(f"🌐 Fechando sessão para {base_url}")


async def demo_async():
    async with sessao_http_fake("https://api.exemplo.com") as sessao:
        print(f"  Fazendo request com: {sessao}")


if __name__ == "__main__":
    # Context manager por classe
    with Cronometro("cálculo pesado"):
        total = sum(i**2 for i in range(500_000))
        print(f"  Resultado: {total}")

    # Context manager por decorator
    with transacao_fake("inserir_pedido") as tx:
        print(f"  Executando operações na transação '{tx}'")

    # Demonstra hierarquia de exceções
    try:
        raise ValidationError("email", "formato inválido")
    except AppError as e:
        print(f"Capturado como AppError: {e}")

    # Async context manager
    asyncio.run(demo_async())
