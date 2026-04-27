# Módulo 12 — Frameworks e Libs do Ecossistema Python

## Visão Geral

Referência rápida das principais bibliotecas do ecossistema Python moderno, organizadas por categoria. Para cada lib: o que resolve e o equivalente no mundo C#/Java.

---

## 1. Tabela de Referência

### API REST / Web

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **FastAPI** | Framework web async com validação automática e docs OpenAPI | ASP.NET Minimal API / Spring Boot |
| **Uvicorn** | Servidor ASGI (roda o FastAPI) | Kestrel / Tomcat embedded |
| **Starlette** | Framework ASGI base do FastAPI (routing, middleware) | ASP.NET Core middleware / Spring WebFlux |
| **Pydantic** | Validação e serialização de dados via type hints | FluentValidation / Jakarta Bean Validation |

### ORM e Banco de Dados

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **SQLAlchemy 2.0** | ORM + Core SQL, suporte async nativo | Entity Framework Core / Hibernate |
| **Alembic** | Migrations de banco (versionamento de schema) | EF Migrations / Flyway |
| **oracledb** | Driver Oracle (thin mode, sem client) | Oracle.ManagedDataAccess / ojdbc |
| **aioodbc** | Driver ODBC async (SQL Server via FreeTDS) | Microsoft.Data.SqlClient / mssql-jdbc |

### Validação e Configuração

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **pydantic-settings** | Carrega config de .env e variáveis de ambiente | `IConfiguration` / Spring `@Value` |
| **python-dotenv** | Lê arquivos `.env` para variáveis de ambiente | — (nativo em ASP.NET) / dotenv-java |

### Autenticação e Segurança

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **python-jose** | Geração e validação de JWT | `System.IdentityModel.Tokens.Jwt` / `io.jsonwebtoken` |
| **passlib** | Hashing de senhas (bcrypt, argon2) | `BCrypt.Net` / `BCrypt` |
| **cryptography** | Primitivas criptográficas (AES, RSA, etc.) | `System.Security.Cryptography` / Bouncy Castle |

### HTTP Client

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **httpx** | Client HTTP async/sync (substituto do requests) | `HttpClient` / OkHttp |
| **requests** | Client HTTP sync (simples e popular) | `WebClient` / Apache HttpClient |

### Cache e Mensageria

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **redis-py** (`redis.asyncio`) | Client Redis async | StackExchange.Redis / Lettuce |
| **Celery** | Task queue distribuída (background jobs) | Hangfire / Spring Batch |

### Testes

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **pytest** | Framework de testes (fixtures, parametrize) | xUnit / JUnit 5 |
| **pytest-asyncio** | Suporte a testes async no pytest | xUnit async / JUnit + Reactor |
| **httpx** (em testes) | `AsyncClient` para testar FastAPI in-process | `WebApplicationFactory` / `MockMvc` |
| **factory-boy** | Fábricas de objetos para testes | Bogus / EasyRandom |

### Mocking e Fixtures

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **unittest.mock** | Mock, patch, MagicMock (stdlib) | Moq / Mockito |
| **pytest-mock** | Wrapper do mock para pytest (fixture `mocker`) | — |
| **Faker** | Geração de dados falsos (nomes, emails, etc.) | Bogus / JavaFaker |

### Linting, Formatação e Type Check

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **Ruff** | Linter + formatter ultra-rápido (substitui flake8/black/isort) | StyleCop + dotnet format / Checkstyle + Spotless |
| **mypy** | Type checking estático | Compilador C# / Compilador Java |
| **pyright** | Type checker rápido (base do Pylance no VS Code) | — |

### Logging e Observabilidade

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **structlog** | Logging estruturado (JSON, contexto) | Serilog / Logback + Logstash |
| **azure-monitor-opentelemetry** | Distro Azure para OpenTelemetry | Application Insights SDK / Azure Monitor OpenTelemetry |
| **opentelemetry-api** | API padrão de traces, metrics, logs | OpenTelemetry .NET / OpenTelemetry Java |

### Cloud e Infra

| Lib | O que resolve | Equivalente C# / Java |
|-----|--------------|----------------------|
| **azure-identity** | Autenticação com Azure (DefaultAzureCredential) | `Azure.Identity` / `azure-identity` (Java) |
| **azure-keyvault-secrets** | Client para Azure Key Vault | `Azure.Security.KeyVault.Secrets` / `azure-security-keyvault-secrets` |
| **Docker** (não é lib) | Containerização da aplicação | Mesmo |

### Package Manager

| Ferramenta | O que resolve | Equivalente C# / Java |
|-----------|--------------|----------------------|
| **uv** | Package manager + virtualenv ultra-rápido | NuGet + dotnet / Maven + Gradle |
| **pip** | Instalador de pacotes (padrão) | NuGet / Maven |

### DB UI

| Ferramenta | O que resolve | Equivalente |
|-----------|--------------|-------------|
| **CloudBeaver** | UI web para bancos (porta 8978) | Azure Data Studio / DBeaver Desktop |

---

## 2. Quando Escolher

### FastAPI vs Flask vs Django

| Critério | FastAPI | Flask | Django |
|----------|---------|-------|--------|
| Async nativo | ✅ | ❌ (precisa de extensão) | ✅ (Django 4.1+) |
| Validação automática | ✅ (Pydantic) | ❌ (manual) | ✅ (forms/serializers) |
| Docs OpenAPI | ✅ (automático) | ❌ (manual) | ❌ (DRF) |
| Admin panel | ❌ | ❌ | ✅ |
| Ideal para | APIs modernas | Microserviços simples | Apps full-stack |

### SQLAlchemy vs Django ORM

| Critério | SQLAlchemy 2.0 | Django ORM |
|----------|---------------|------------|
| Async nativo | ✅ | ✅ (limitado) |
| Uso fora do Django | ✅ | ❌ |
| Complexidade | Maior (mais flexível) | Menor (mais opinativo) |
| Migrations | Alembic (separado) | Built-in |

### pytest vs unittest

| Critério | pytest | unittest |
|----------|--------|----------|
| Fixtures | ✅ (poderoso) | setUp/tearDown |
| Parametrize | ✅ `@pytest.mark.parametrize` | `subTest` (limitado) |
| Assertions | `assert x == y` (simples) | `self.assertEqual(x, y)` |
| Plugins | Enorme ecossistema | Poucos |

### Ruff vs Black + flake8 + isort

| Critério | Ruff | Black + flake8 + isort |
|----------|------|----------------------|
| Performance | 10-100x mais rápido | Lento em projetos grandes |
| Configuração | Um único `[tool.ruff]` | Três configs separadas |
| Funcionalidade | Linter + formatter | Precisa de 3 ferramentas |

---

## 3. Instalação Rápida (uv)

```powershell
# Grupo principal
uv add fastapi uvicorn sqlalchemy alembic pydantic-settings

# Drivers de banco
uv add oracledb aioodbc

# Auth
uv add "python-jose[cryptography]" "passlib[bcrypt]"

# Cache
uv add redis

# Azure
uv add azure-identity azure-keyvault-secrets azure-monitor-opentelemetry

# HTTP Client
uv add httpx

# Dev / Testes
uv add --dev pytest pytest-asyncio pytest-mock httpx ruff mypy factory-boy faker
```

---

## Resumo

Este módulo serve como **mapa de referência** do ecossistema. Consulte-o sempre que precisar escolher uma lib para um problema específico. A combinação **FastAPI + SQLAlchemy + Pydantic + pytest + Ruff + uv** cobre a grande maioria dos cenários de APIs Python modernas.
