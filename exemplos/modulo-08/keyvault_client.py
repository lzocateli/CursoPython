"""
Módulo 08 — Cliente Assíncrono para Azure Key Vault
=====================================================
Demonstra como acessar segredos no Azure Key Vault usando
DefaultAzureCredential com cache local em memória.

Separação de responsabilidades:
  - .env  → configurações NÃO sensíveis (URLs, nomes de recursos, flags)
  - Key Vault → segredos sensíveis (connection strings, API keys, senhas)
"""

from typing import Dict, Optional

from azure.identity.aio import DefaultAzureCredential
from azure.keyvault.secrets.aio import SecretClient


class KeyVaultManager:
    """Gerenciador de segredos com cache local para evitar chamadas repetidas."""

    def __init__(self, vault_url: str) -> None:
        # DefaultAzureCredential tenta, nesta ordem:
        # EnvironmentCredential → ManagedIdentityCredential → AzureCliCredential → ...
        self._credential = DefaultAzureCredential()
        self._client = SecretClient(vault_url=vault_url, credential=self._credential)
        self._cache: Dict[str, str] = {}

    async def get_secret(self, name: str, *, use_cache: bool = True) -> Optional[str]:
        """
        Busca um segredo pelo nome.
        Se use_cache=True, retorna do cache local quando disponível.
        """
        if use_cache and name in self._cache:
            return self._cache[name]

        secret = await self._client.get_secret(name)
        value = secret.value

        if value is not None:
            self._cache[name] = value
        return value

    def clear_cache(self) -> None:
        """Limpa o cache local (útil para rotação de segredos)."""
        self._cache.clear()

    async def close(self) -> None:
        """Libera os recursos do cliente e da credencial."""
        await self._client.close()
        await self._credential.close()


# --- Exemplo de uso ---
# import asyncio
# from dotenv import load_dotenv
# import os
#
# load_dotenv()  # carrega apenas VAULT_URL (não sensível)
#
# async def main():
#     kv = KeyVaultManager(vault_url=os.environ["VAULT_URL"])
#     try:
#         conn_str = await kv.get_secret("database-connection-string")
#         api_key  = await kv.get_secret("external-api-key")
#         print(f"Conexão obtida: {conn_str[:20]}...")
#     finally:
#         await kv.close()
#
# asyncio.run(main())
