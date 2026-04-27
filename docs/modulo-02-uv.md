# Módulo 02 — UV: Gerenciamento Moderno de Projetos Python

> UV é o gerenciador de projetos Python mais rápido da atualidade. Substitui pip, pip-tools, virtualenv, poetry e pyenv — em uma única ferramenta escrita em Rust.

---

## 1. Por que UV?

| Ferramenta Antiga | Problema                       | UV resolve             |
|-------------------|--------------------------------|------------------------|
| pip + venv        | Sem lockfile, lento            | `uv lock` + cache Rust |
| Poetry            | Resolução lenta, conflitos     | Resolução em segundos  |
| pyenv + pip-tools | Muitas ferramentas separadas   | Tudo em um binário     |
| conda             | Pesado, conflitos de canais    | Leve, PyPI nativo      |

**Velocidade**: UV é 10-100x mais rápido que pip para resolver e instalar dependências.

---

## 2. Instalação (Windows 11)

```powershell
# Via winget (recomendado)
winget install astral-sh.uv

# Verificar instalação
uv --version
```

---

## 3. Ciclo de Vida do Projeto

### 3.1 Criar um novo projeto

```powershell
uv init order-api
cd order-api
```

Estrutura gerada:

```
order-api/
├── .python-version    # versão do Python
├── pyproject.toml     # manifesto do projeto
├── README.md
└── src/
    └── order_api/
        └── __init__.py
```

### 3.2 Adicionar dependências

```powershell
# Dependências de produção
uv add fastapi uvicorn[standard] sqlalchemy asyncpg

# Dependências de desenvolvimento (grupo "dev")
uv add --group dev pytest pytest-asyncio httpx ruff mypy

# Dependências de teste (grupo "test")
uv add --group test pytest-cov factory-boy
```

### 3.3 Remover dependências

```powershell
uv remove httpx
uv remove --group dev mypy
```

### 3.4 Sincronizar ambiente

```powershell
# Instala tudo do lockfile (produção + dev)
uv sync

# Apenas produção (sem grupos extras)
uv sync --no-group dev --no-group test
```

### 3.5 Executar comandos no ambiente

```powershell
# Executar a aplicação
uv run uvicorn order_api.main:app --reload

# Executar testes
uv run pytest

# Executar qualquer script
uv run python scripts/seed.py
```

### 3.6 Gerar/atualizar lockfile

```powershell
# Gera uv.lock a partir do pyproject.toml
uv lock

# Atualizar todas as dependências para versões mais recentes
uv lock --upgrade
```

---

## 4. Anatomia do `pyproject.toml`

```toml
[project]
name = "order-api"
version = "0.1.0"
description = "API de pedidos com FastAPI"
readme = "README.md"
requires-python = ">=3.12"

# Dependências de produção
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.34",
    "sqlalchemy>=2.0",
    "asyncpg>=0.30",
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
]

[dependency-groups]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24",
    "httpx>=0.27",
    "ruff>=0.8",
    "mypy>=1.13",
]
test = [
    "pytest-cov>=6.0",
    "factory-boy>=3.3",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

# === Configurações de ferramentas ===

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
filterwarnings = ["error"]

[tool.ruff]
target-version = "py312"
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "I", "N", "UP", "B", "SIM"]

[tool.mypy]
python_version = "3.12"
strict = true
```

---

## 5. Dependency Groups — Quando Usar

| Grupo       | Conteúdo                         | Quando instalar             |
|-------------|----------------------------------|-----------------------------|
| (padrão)    | FastAPI, SQLAlchemy, Pydantic    | Sempre (produção + dev)     |
| `dev`       | pytest, ruff, mypy, httpx        | Desenvolvimento local       |
| `test`      | pytest-cov, factory-boy          | CI/CD + local               |

```powershell
# CI: instalar produção + test (sem dev)
uv sync --no-group dev

# Docker: apenas produção
uv sync --no-group dev --no-group test
```

---

## 6. Comandos Essenciais — Referência Rápida

| Comando                          | Descrição                                   |
|----------------------------------|---------------------------------------------|
| `uv init nome-projeto`          | Criar novo projeto                          |
| `uv add pacote`                 | Adicionar dependência de produção           |
| `uv add --group dev pacote`     | Adicionar dependência de desenvolvimento    |
| `uv remove pacote`              | Remover dependência                         |
| `uv sync`                       | Instalar tudo do lockfile                   |
| `uv sync --no-group dev`        | Instalar sem grupo dev                      |
| `uv lock`                       | Gerar/atualizar lockfile                    |
| `uv lock --upgrade`             | Atualizar para versões mais recentes        |
| `uv run comando`                | Executar no ambiente virtual                |
| `uv python install 3.12`        | Instalar versão específica do Python        |
| `uv python list`                | Listar versões disponíveis                  |
| `uv tree`                       | Mostrar árvore de dependências              |
| `uv pip list`                   | Listar pacotes instalados                   |

---

## 7. UV vs Outras Ferramentas

| Recurso              | pip + venv | Poetry | UV      |
|----------------------|------------|--------|---------|
| Velocidade           | Lento      | Médio  | **Rápido** |
| Lockfile             | Não        | Sim    | **Sim** |
| Gerencia Python      | Não        | Não    | **Sim** |
| Dependency groups    | Não        | Sim    | **Sim** |
| Substitui pyenv      | Não        | Não    | **Sim** |
| Arquivo de config    | requirements.txt | pyproject.toml | **pyproject.toml** |
| Escrito em           | Python     | Python | **Rust** |

---

## 8. Dica: `.python-version`

UV respeita o arquivo `.python-version` na raiz do projeto:

```
3.12
```

Se a versão não estiver instalada, `uv run` baixa e instala automaticamente.

---

## Resumo

1. **`uv init`** → cria o projeto
2. **`uv add`** → adiciona dependências
3. **`uv lock`** → trava versões
4. **`uv sync`** → instala ambiente
5. **`uv run`** → executa no ambiente
