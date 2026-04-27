# ══════════════════════════════════════════════════════════
# Stage 1: BUILD — instala dependências com UV
# ══════════════════════════════════════════════════════════
FROM ghcr.io/astral-sh/uv:python3.12-bookworm AS builder

WORKDIR /app

# Copia apenas arquivos de dependência (cache layer)
COPY pyproject.toml uv.lock ./

# Instala dependências de produção (sem dev)
RUN uv sync --frozen --no-dev --no-install-project

# Copia código-fonte
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# Instala o projeto
RUN uv sync --frozen --no-dev

# ══════════════════════════════════════════════════════════
# Stage 2: RUNTIME — imagem slim para produção
# ══════════════════════════════════════════════════════════
FROM python:3.12-slim-bookworm

# Dependências de sistema para drivers de banco
RUN apt-get update && apt-get install -y --no-install-recommends \
    unixodbc \
    freetds-dev \
    libaio1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copia venv do builder
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/src /app/src
COPY --from=builder /app/alembic /app/alembic
COPY --from=builder /app/alembic.ini /app/alembic.ini

# Configura PATH para usar o venv
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import httpx; r = httpx.get('http://localhost:8000/health'); r.raise_for_status()"

CMD ["uvicorn", "order_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
