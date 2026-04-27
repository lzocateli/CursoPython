# Módulo 09 — Logging Estruturado com Application Insights

## Visão Geral

Neste módulo configuramos **observabilidade completa** da aplicação usando OpenTelemetry + Azure Monitor (Application Insights). Traces, métricas e logs estruturados são enviados automaticamente para o Azure.

---

## 1. Por que Logging Estruturado?

| Abordagem | Exemplo | Pesquisável? |
|-----------|---------|-------------|
| `print("erro no pedido 123")` | Texto livre | Não |
| `logger.error("Pedido falhou", extra={"order_id": 123})` | Estruturado | Sim (KQL) |

Logging estruturado adiciona **campos pesquisáveis** (custom dimensions) a cada log, permitindo filtros, alertas e dashboards no Application Insights.

---

## 2. OpenTelemetry — Conceitos

| Conceito | O que é | Exemplo |
|----------|---------|---------|
| **Trace** | Fluxo completo de uma requisição | `POST /orders` do início ao fim |
| **Span** | Uma operação dentro do trace | Query SQL, chamada HTTP externa |
| **Metric** | Contador/gauge numérico | Pedidos criados por minuto |
| **Log** | Evento com contexto | `"Produto não encontrado" + product_id=42` |

O OpenTelemetry padroniza a coleta. O **Azure Monitor Exporter** envia tudo para o Application Insights.

---

## 3. Setup — azure-monitor-opentelemetry

```toml
# pyproject.toml
dependencies = [
    "azure-monitor-opentelemetry>=1.6",
    "opentelemetry-instrumentation-fastapi",
    "opentelemetry-instrumentation-sqlalchemy",
    "opentelemetry-instrumentation-redis",
    "opentelemetry-instrumentation-httpx",
]
```

### Configuração Principal

```python
# order_api/config/logging.py
import logging
from azure.monitor.opentelemetry import configure_azure_monitor


def setup_logging(connection_string: str, cloud_role: str = "order-api"):
    """Configura OpenTelemetry + Azure Monitor + logging padrão."""

    configure_azure_monitor(
        connection_string=connection_string,
        enable_live_metrics=True,
        instrumentation_options={
            "fastapi": {"enabled": True},
            "sqlalchemy": {"enabled": True},
            "redis": {"enabled": True},
            "httpx": {"enabled": True},
        },
        resource_attributes={
            "service.name": cloud_role,
        },
    )

    # Configura o logging padrão do Python
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Reduz verbosidade de libs externas
    logging.getLogger("azure").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
```

### Integração com Lifespan

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = await load_settings()

    if settings.appinsights_connection_string:
        setup_logging(settings.appinsights_connection_string)

    yield
```

---

## 4. Logging Estruturado com Custom Dimensions

```python
import logging

logger = logging.getLogger(__name__)


async def create_order(user_id: int, items: list):
    logger.info(
        "Criando pedido",
        extra={
            "custom_dimensions": {
                "user_id": user_id,
                "item_count": len(items),
                "action": "create_order",
            }
        },
    )
    # ... lógica do pedido ...

    logger.info(
        "Pedido criado com sucesso",
        extra={
            "custom_dimensions": {
                "user_id": user_id,
                "order_id": order.id,
                "total": order.total,
            }
        },
    )
```

> **Importante**: o campo deve ser `custom_dimensions` (dict) dentro do `extra`. O exporter do Azure Monitor mapeia automaticamente para o Application Insights.

---

## 5. Cloud Role Name

O `service.name` define o **Cloud Role Name** no Application Insights. Isso permite distinguir múltiplos serviços no Application Map:

```
resource_attributes={"service.name": "order-api"}
```

No Application Map, cada serviço aparece como um nó separado com suas dependências.

---

## 6. Auto-Instrumentação

Com as libs de instrumentação instaladas, o seguinte é capturado **automaticamente**:

| Componente | O que captura | Instrumentação |
|-----------|---------------|----------------|
| FastAPI | Requests (rota, status, duração) | `opentelemetry-instrumentation-fastapi` |
| SQLAlchemy | Queries SQL (duração, statement) | `opentelemetry-instrumentation-sqlalchemy` |
| Redis | Comandos Redis (GET, SET, duração) | `opentelemetry-instrumentation-redis` |
| httpx | Chamadas HTTP externas | `opentelemetry-instrumentation-httpx` |

---

## 7. Custom Metrics

```python
from opentelemetry import metrics

meter = metrics.get_meter(__name__)
orders_created = meter.create_counter(
    name="orders.created",
    description="Total de pedidos criados",
    unit="1",
)

async def create_order(...):
    # ... lógica ...
    orders_created.add(1, {"status": "success", "payment": "credit_card"})
```

---

## 8. Sampling

Para ambientes de alto tráfego, configure sampling para reduzir custos:

```python
configure_azure_monitor(
    connection_string=conn_str,
    sampling_ratio=0.5,  # 50% das requisições
)
```

Em dev, use `sampling_ratio=1.0` (100%).

---

## 9. Consultas KQL no Application Insights

### Requests com Erro (últimas 24h)

```kql
requests
| where timestamp > ago(24h)
| where success == false
| project timestamp, name, resultCode, duration, cloud_RoleName
| order by timestamp desc
| take 50
```

### Dependências Lentas (> 1s)

```kql
dependencies
| where timestamp > ago(24h)
| where duration > 1000
| project timestamp, name, type, duration, target, success
| order by duration desc
| take 20
```

### Logs com Custom Dimensions

```kql
traces
| where timestamp > ago(1h)
| where customDimensions.action == "create_order"
| project timestamp, message, 
    user_id = tostring(customDimensions.user_id),
    order_id = tostring(customDimensions.order_id)
| order by timestamp desc
```

### Percentil de Latência por Rota

```kql
requests
| where timestamp > ago(24h)
| summarize 
    p50 = percentile(duration, 50),
    p95 = percentile(duration, 95),
    p99 = percentile(duration, 99)
    by name
| order by p95 desc
```

---

## 10. Integração com structlog (Opcional)

Para quem prefere a API do `structlog`:

```python
import structlog

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

log = structlog.get_logger()
log.info("pedido_criado", order_id=123, total=99.90)
```

---

## Resumo

| Conceito | Ferramenta |
|----------|------------|
| Distro Azure | `azure-monitor-opentelemetry` |
| Auto-instrumentação | FastAPI, SQLAlchemy, Redis, httpx |
| Logs estruturados | `logging` + `custom_dimensions` |
| Custom metrics | `opentelemetry.metrics` |
| Consultas | KQL no Application Insights |
| Cloud Role | `resource_attributes["service.name"]` |
