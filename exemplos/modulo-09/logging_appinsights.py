"""
Módulo 09 — Logging Estruturado com Azure Monitor / Application Insights
==========================================================================
Demonstra a configuração do OpenTelemetry com azure-monitor-opentelemetry
para enviar logs estruturados ao Application Insights.
Inclui exemplos de custom_dimensions e consultas KQL.
"""

import logging

from azure.monitor.opentelemetry import configure_azure_monitor


def setup_logging(connection_string: str, service_name: str = "order-api") -> None:
    """
    Configura o Azure Monitor (Application Insights) via OpenTelemetry.
    Deve ser chamado UMA VEZ no startup da aplicação (lifespan do FastAPI).
    """
    configure_azure_monitor(
        connection_string=connection_string,
        # Nome do serviço que aparece no Application Map
        service_name=service_name,
        # Nível mínimo de log enviado ao Azure
        logger_name="order_api",
    )


# --- Logger da aplicação ---
logger = logging.getLogger("order_api")


def exemplo_logs() -> None:
    """Exemplos de logs estruturados com custom_dimensions."""

    # Log simples — aparece em traces no App Insights
    logger.info("Aplicação iniciada com sucesso")

    # Log com dimensões customizadas — permite filtrar no KQL
    logger.info(
        "Pedido criado",
        extra={
            "custom_dimensions": {
                "order_id": "12345",
                "user_id": "42",
                "total": "299.90",
            }
        },
    )

    # Log de erro com exceção — gera entrada em exceptions no App Insights
    try:
        resultado = 1 / 0
    except ZeroDivisionError:
        logger.exception(
            "Erro ao calcular desconto",
            extra={"custom_dimensions": {"operation": "calculate_discount"}},
        )

    # Log de warning para monitoramento
    logger.warning(
        "Cache miss — fallback para banco de dados",
        extra={"custom_dimensions": {"cache_key": "product:99"}},
    )


# --- Consultas KQL úteis (usar no portal do Application Insights) ---
#
# 1) Todos os logs do serviço:
#    traces | where cloud_RoleName == "order-api" | order by timestamp desc
#
# 2) Filtrar por custom_dimensions:
#    traces | where customDimensions.order_id == "12345"
#
# 3) Erros das últimas 24h:
#    exceptions | where timestamp > ago(24h) | summarize count() by outerMessage
#
# 4) Latência de requests por endpoint:
#    requests | summarize avg(duration) by name | order by avg_duration desc
