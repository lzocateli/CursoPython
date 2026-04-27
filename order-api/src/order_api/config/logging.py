"""Configuração de logging estruturado com Application Insights."""

import logging

from order_api.config.settings import Settings


def setup_logging(settings: Settings) -> None:
    """Configura logging estruturado com App Insights. Chamar ANTES de importar libs instrumentadas."""

    # Configura Application Insights se a connection string estiver disponível
    if settings.appinsights_connection_string:
        from azure.monitor.opentelemetry import configure_azure_monitor

        configure_azure_monitor(
            connection_string=settings.appinsights_connection_string,
            logger_name="order_api",
        )

    # Logger do namespace da aplicação
    logger = logging.getLogger("order_api")
    logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)

    # Handler para console (desenvolvimento local)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.info(
        "Logging configured",
        extra={
            "custom_dimensions": {
                "environment": settings.environment,
                "version": settings.app_version,
                "appinsights": bool(settings.appinsights_connection_string),
            }
        },
    )
