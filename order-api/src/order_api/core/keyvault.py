"""Azure Key Vault — client async com cache local de segredos."""

import logging

from order_api.config.settings import Settings

logger = logging.getLogger("order_api")

_cache: dict[str, str] = {}


async def load_secrets(settings: Settings) -> None:
    """Carrega segredos do Azure Key Vault para o settings no startup.

    Se AZURE_KEYVAULT_URL não estiver configurado, pula silenciosamente
    (útil para desenvolvimento local sem Azure).
    """
    if not settings.azure_keyvault_url:
        logger.warning("AZURE_KEYVAULT_URL not set — skipping Key Vault integration")
        return

    from azure.identity.aio import DefaultAzureCredential
    from azure.keyvault.secrets.aio import SecretClient

    credential = DefaultAzureCredential()
    client = SecretClient(vault_url=settings.azure_keyvault_url, credential=credential)

    try:
        # Segredos esperados no Key Vault
        secret_mappings = {
            "jwt-secret-key": "jwt_secret_key",
            "sqlserver-connection-string": "sqlserver_url",
            "oracle-connection-string": "oracle_url",
            "redis-password": "redis_password",
            "appinsights-connection-string": "appinsights_connection_string",
        }

        for vault_name, settings_attr in secret_mappings.items():
            try:
                secret = await client.get_secret(vault_name)
                if secret.value:
                    setattr(settings, settings_attr, secret.value)
                    _cache[vault_name] = secret.value
                    logger.info(
                        "Loaded secret from Key Vault",
                        extra={"custom_dimensions": {"secret": vault_name}},
                    )
            except Exception:
                logger.warning(
                    "Secret '%s' not found in Key Vault — using default", vault_name
                )

    finally:
        await client.close()
        await credential.close()

    logger.info(
        "Key Vault secrets loaded",
        extra={"custom_dimensions": {"secrets_count": len(_cache)}},
    )


async def get_secret(name: str) -> str | None:
    """Retorna segredo do cache local (carregado no startup)."""
    return _cache.get(name)
