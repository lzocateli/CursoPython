# Módulo 08 — Azure Key Vault (Uso Real)

## Visão Geral

O **Azure Key Vault** é o cofre de segredos da Microsoft Azure. Neste módulo integramos o Key Vault com a aplicação FastAPI para carregar segredos (connection strings, API keys) de forma segura, sem expor credenciais no código.

---

## 1. O que é Azure Key Vault

- Serviço gerenciado para armazenar **secrets**, **keys** e **certificates**
- Acesso controlado via **RBAC** (Role-Based Access Control)
- Auditoria automática de quem acessou cada segredo
- Suporte a versionamento e rotação de segredos

---

## 2. Bibliotecas Necessárias

```toml
# pyproject.toml
dependencies = [
    "azure-identity>=1.16",
    "azure-keyvault-secrets>=4.8",
]
```

| Pacote | Função |
|--------|--------|
| `azure-identity` | Autenticação com Azure (Service Principal, Managed Identity) |
| `azure-keyvault-secrets` | Cliente para ler/escrever segredos no Key Vault |

---

## 3. DefaultAzureCredential — Cadeia de Autenticação

O `DefaultAzureCredential` tenta múltiplos métodos de autenticação em ordem:

| Ordem | Método | Ambiente |
|-------|--------|----------|
| 1 | Environment Variables | Dev (Service Principal via `.env`) |
| 2 | Managed Identity | Produção (Azure App Service, AKS) |
| 3 | Azure CLI | Dev local (`az login`) |
| 4 | VS Code | Dev local (extensão Azure) |

### Configuração Dev — Service Principal no `.env`

```env
# .env (NUNCA commitar este arquivo)
AZURE_TENANT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_SECRET=sua-secret-aqui
AZURE_KEYVAULT_URL=https://meu-keyvault.vault.azure.net/
```

### Produção — Managed Identity

Em produção, **não há variáveis de ambiente**. O Azure atribui uma identidade ao serviço automaticamente. Basta atribuir a role `Key Vault Secrets User` à Managed Identity.

---

## 4. KeyVaultManager — Implementação Async

```python
import logging
from azure.identity.aio import DefaultAzureCredential
from azure.keyvault.secrets.aio import SecretClient

logger = logging.getLogger(__name__)


class KeyVaultManager:
    """Gerencia acesso assíncrono ao Azure Key Vault com cache local."""

    def __init__(self, vault_url: str):
        self._vault_url = vault_url
        self._credential = DefaultAzureCredential()
        self._client = SecretClient(
            vault_url=vault_url,
            credential=self._credential,
        )
        self._cache: dict[str, str] = {}

    async def get_secret(self, name: str) -> str:
        """Retorna o segredo, usando cache local para evitar chamadas repetidas."""
        if name in self._cache:
            return self._cache[name]

        try:
            secret = await self._client.get_secret(name)
            self._cache[name] = secret.value
            logger.info("Secret '%s' carregado do Key Vault", name)
            return secret.value
        except Exception:
            logger.exception("Falha ao obter secret '%s'", name)
            raise

    async def close(self):
        """Fecha o client e a credential (libera recursos HTTP)."""
        await self._client.close()
        await self._credential.close()

    def clear_cache(self):
        """Limpa o cache local (útil para rotação de segredos)."""
        self._cache.clear()
```

> **Cache local**: evita chamadas repetidas ao Key Vault durante a vida da aplicação. Cada segredo é buscado uma única vez.

---

## 5. Integração com Pydantic Settings

O fluxo completo de inicialização:

```
App inicia → lê .env (creds Azure) → DefaultAzureCredential
→ conecta Key Vault → busca segredos → popula Settings
```

```python
from pydantic_settings import BaseSettings
from order_api.core.keyvault import KeyVaultManager


class Settings(BaseSettings):
    # Variáveis lidas do .env (ou ambiente)
    azure_keyvault_url: str = ""
    environment: str = "development"

    # Segredos carregados do Key Vault
    database_url: str = ""
    redis_url: str = ""
    jwt_secret_key: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


async def load_settings() -> Settings:
    """Carrega settings base do .env e segredos do Key Vault."""
    settings = Settings()

    if settings.azure_keyvault_url:
        kv = KeyVaultManager(settings.azure_keyvault_url)
        try:
            settings.database_url = await kv.get_secret("database-url")
            settings.redis_url = await kv.get_secret("redis-url")
            settings.jwt_secret_key = await kv.get_secret("jwt-secret-key")
        finally:
            await kv.close()

    return settings
```

---

## 6. Separação .env vs Key Vault

| Dado | Onde armazenar | Motivo |
|------|---------------|--------|
| `ENVIRONMENT` | `.env` | Não é sensível |
| `LOG_LEVEL` | `.env` | Configuração operacional |
| `AZURE_KEYVAULT_URL` | `.env` | Necessário para conectar ao KV |
| `AZURE_TENANT_ID` | `.env` | Credencial de dev |
| `DATABASE_URL` | Key Vault | Connection string sensível |
| `JWT_SECRET_KEY` | Key Vault | Segredo criptográfico |
| `REDIS_URL` | Key Vault | Pode conter senha |

**Regra geral**: se o valor contém senha, token ou chave criptográfica → Key Vault. Caso contrário → `.env` ou variável de ambiente.

---

## 7. Integração com Lifespan do FastAPI

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — carrega segredos
    settings = await load_settings()
    app.state.settings = settings
    yield
    # Shutdown — cleanup

app = FastAPI(lifespan=lifespan)
```

---

## 8. Boas Práticas

1. **Nunca** commitar `.env` com credenciais — adicione ao `.gitignore`
2. Use **Managed Identity** em produção — zero segredos no ambiente
3. Ative **soft-delete** e **purge protection** no Key Vault
4. Nomeie segredos com kebab-case: `database-url`, `jwt-secret-key`
5. Use **versionamento** para rotação sem downtime
6. Monitore acessos via **Azure Monitor** (diagnostic logs do Key Vault)

---

## Resumo

| Conceito | Ferramenta |
|----------|------------|
| Cofre de segredos | Azure Key Vault |
| Autenticação | `DefaultAzureCredential` (dev: SP, prod: MI) |
| Client async | `azure-keyvault-secrets` (`SecretClient`) |
| Cache | Dicionário local no `KeyVaultManager` |
| Settings | `pydantic-settings` + Key Vault |
