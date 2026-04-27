"""
Módulo 04 — Async/Await e Concorrência
=======================================
Demonstra: sequencial vs concorrente (asyncio.gather), TaskGroup,
bloqueante vs não-bloqueante, e run_in_executor para código sync.
Para devs C#/Java: async/await em Python funciona de forma similar,
mas usa um event loop único (como Node.js) ao invés de thread pool.
"""

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

# --- Simulação de I/O (como chamada HTTP ou query ao banco) ---


async def buscar_dados(servico: str, delay: float) -> dict:
    """Simula chamada async a um serviço externo."""
    print(f"  ⏳ Buscando de '{servico}'...")
    await asyncio.sleep(delay)  # NÃO bloqueia o event loop
    return {"servico": servico, "dados": f"resultado_{servico}", "delay": delay}


# --- 1. Sequencial vs Concorrente (asyncio.gather) ---


async def benchmark_sequencial():
    """Executa chamadas uma após a outra — tempo total = soma dos delays."""
    inicio = time.perf_counter()
    r1 = await buscar_dados("usuarios", 1.0)
    r2 = await buscar_dados("pedidos", 1.5)
    r3 = await buscar_dados("produtos", 0.8)
    duracao = time.perf_counter() - inicio
    print(f"  📊 Sequencial: {duracao:.2f}s (esperado ~3.3s)")
    return [r1, r2, r3]


async def benchmark_concorrente():
    """Executa chamadas em paralelo — tempo total = max dos delays."""
    inicio = time.perf_counter()
    r1, r2, r3 = await asyncio.gather(
        buscar_dados("usuarios", 1.0),
        buscar_dados("pedidos", 1.5),
        buscar_dados("produtos", 0.8),
    )
    duracao = time.perf_counter() - inicio
    print(f"  📊 Concorrente (gather): {duracao:.2f}s (esperado ~1.5s)")
    return [r1, r2, r3]


# --- 2. TaskGroup (concorrência estruturada — Python 3.11+) ---
# Equivalente a Task.WhenAll com cancelamento automático em caso de erro.


async def demo_taskgroup():
    """TaskGroup: se qualquer task falhar, todas são canceladas."""
    inicio = time.perf_counter()
    resultados: list[dict] = []

    async with asyncio.TaskGroup() as tg:
        # Cada create_task agenda uma coroutine no grupo
        tasks = [
            tg.create_task(buscar_dados("auth", 0.5)),
            tg.create_task(buscar_dados("cache", 0.3)),
            tg.create_task(buscar_dados("config", 0.7)),
        ]

    # Se chegou aqui, todas completaram com sucesso
    resultados = [t.result() for t in tasks]
    duracao = time.perf_counter() - inicio
    print(f"  📊 TaskGroup: {duracao:.2f}s (esperado ~0.7s)")
    return resultados


# --- 3. Código bloqueante em thread (run_in_executor) ---
# Para quando você PRECISA chamar código sync (ex: lib sem suporte async).


def operacao_bloqueante_sync(nome: str, delay: float) -> str:
    """Simula operação CPU-bound ou lib sync — USA time.sleep (bloqueante!)."""
    time.sleep(delay)  # BLOQUEIA a thread — nunca usar em código async direto
    return f"resultado_sync_{nome}"


async def demo_executor():
    """run_in_executor: roda código sync em thread separada sem bloquear o loop."""
    loop = asyncio.get_running_loop()
    inicio = time.perf_counter()

    # ThreadPoolExecutor é o padrão — similar a Task.Run() em C#
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            loop.run_in_executor(executor, operacao_bloqueante_sync, "db", 1.0),
            loop.run_in_executor(executor, operacao_bloqueante_sync, "file", 0.8),
            loop.run_in_executor(executor, operacao_bloqueante_sync, "api", 1.2),
        ]
        resultados = await asyncio.gather(*futures)

    duracao = time.perf_counter() - inicio
    print(f"  📊 run_in_executor: {duracao:.2f}s (esperado ~1.2s)")
    print(f"  Resultados: {resultados}")


# --- Main: executa todos os benchmarks ---


async def main():
    print("=" * 50)
    print("1️⃣  SEQUENCIAL")
    await benchmark_sequencial()

    print("\n2️⃣  CONCORRENTE (asyncio.gather)")
    await benchmark_concorrente()

    print("\n3️⃣  TASKGROUP (concorrência estruturada)")
    await demo_taskgroup()

    print("\n4️⃣  RUN_IN_EXECUTOR (código sync em thread)")
    await demo_executor()
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
