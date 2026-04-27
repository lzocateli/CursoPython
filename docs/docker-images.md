# Docker Hub — Imagens Customizadas para SQL Server e Oracle

Este documento descreve como **construir e publicar** as imagens Docker
customizadas utilizadas pelo projeto Order API.

As imagens seguem o mesmo padrão do repositório
[lzocateli/containers](https://github.com/lzocateli/containers), que já mantém
imagens para PostgreSQL, SQL Server, Redis, entre outros.

---

## Estrutura dos Arquivos (por imagem)

```
<database>/
├── Dockerfile                  # Imagem base + cópia dos entrypoints
├── docker-entrypoint.sh        # ENTRYPOINT — inicia o serviço
├── docker-entrypoint-initdb.sh # Criação de database/user na 1ª execução
├── docker-compose.yml          # Exemplo de uso da imagem
└── readme.md                   # Parâmetros para build/push
```

---

## 1. SQL Server — `lzocateli/mssql-server`

### 1.1 Imagem base

```
mcr.microsoft.com/mssql/server:2022-CU17-ubuntu-22.04
```

### 1.2 Variáveis de ambiente

| Variável | Obrigatório | Descrição |
|---|---|---|
| `ACCEPT_EULA` | Sim | Aceite do EULA (`Y`) |
| `SA_PASSWORD` | Sim | Senha do superusuário SA |
| `MSSQL_DATABASE` | Não | Nome do database a criar |
| `MSSQL_DATABASE_COLLATE` | Não | Collation (padrão: `SQL_Latin1_General_CP1_CI_AI`) |
| `MSSQL_USER` | Não | Login/usuário da aplicação |
| `MSSQL_PASSWORD` | Não | Senha do usuário |

### 1.3 O que o entrypoint faz automaticamente

1. Inicia o SQL Server (`/opt/mssql/bin/sqlservr`)
2. Aguarda o serviço ficar pronto (loop com `sqlcmd`)
3. Cria o database com configurações otimizadas (compatibility level, recovery,
   scoped configurations)
4. Cria o login no `master` e o user no database com role `db_owner`
5. Executa scripts `.sh` e `.sql` montados em `/docker-entrypoint-initdb.d/`
6. Grava `~/init.lock` para não repetir no restart

### 1.4 Build e push

```powershell
# Clone o repositório de containers
git clone https://github.com/lzocateli/containers.git
cd containers/mssql-server

# Build
docker build -t lzocateli/mssql-server:2022-CU17-ubuntu-22.04 .

# Tag latest (opcional)
docker tag lzocateli/mssql-server:2022-CU17-ubuntu-22.04 lzocateli/mssql-server:latest

# Push
docker login
docker push lzocateli/mssql-server:2022-CU17-ubuntu-22.04
docker push lzocateli/mssql-server:latest
```

### 1.5 Uso com docker-compose

```yaml
services:
  sql:
    image: lzocateli/mssql-server:2022-CU17-ubuntu-22.04
    container_name: mssql
    environment:
      - ACCEPT_EULA=Y
      - SA_PASSWORD=Myadm@12390
      - MSSQL_DATABASE=ORDER_DB
      - MSSQL_DATABASE_COLLATE=SQL_Latin1_General_CP1_CI_AI
      - MSSQL_USER=order_api_user
      - MSSQL_PASSWORD=OrderApiStr0ng
    ports:
      - 1433:1433
    volumes:
      - ./scripts/sqlserver/:/docker-entrypoint-initdb.d/
    healthcheck:
      test: ["CMD", "/opt/mssql-tools/bin/sqlcmd", "-U", "order_api_user", "-P", "OrderApiStr0ng", "-Q", "SELECT 1"]
      start_period: 60s
      interval: 60s
      timeout: 10s
      retries: 2
```

### 1.6 Integração com Order API

No `docker-compose.yml` do Order API, basta trocar a imagem oficial pela customizada:

```yaml
sqlserver:
  image: lzocateli/mssql-server:2022-CU17-ubuntu-22.04
  environment:
    - ACCEPT_EULA=Y
    - SA_PASSWORD=${SQLSERVER_SA_PASSWORD}
    - MSSQL_DATABASE=ORDER_DB
    - MSSQL_DATABASE_COLLATE=SQL_Latin1_General_CP1_CI_AI
    - MSSQL_USER=order_api_user
    - MSSQL_PASSWORD=${ORDER_API_DB_PASSWORD}
  ports:
    - "1433:1433"
  volumes:
    - ${DATA_DIR}/sqlserver:/var/opt/mssql/data
    - ./scripts/sqlserver/:/docker-entrypoint-initdb.d/
```

Com isso, o database `ORDER_DB`, o login `order_api_user` e as permissões
`db_owner` são criados automaticamente no primeiro start. Os scripts em
`scripts/sqlserver/` (ex: criação do schema `order_api`) são executados
em seguida.

---

## 2. Oracle XE — `lzocateli/oracle`

### 2.1 Imagem base

```
gvenzl/oracle-xe:21-slim
```

### 2.2 Variáveis de ambiente

| Variável | Obrigatório | Descrição |
|---|---|---|
| `ORACLE_PASSWORD` | Sim | Senha do SYS/SYSTEM |
| `ORACLE_DATABASE` | Não | Nome do PDB (padrão: `XEPDB1`) |
| `ORACLE_TABLESPACE` | Não | Nome do tablespace a criar |
| `ORACLE_TABLESPACE_SIZE` | Não | Tamanho inicial (padrão: `100M`) |
| `ORACLE_USER` | Não | Usuário/schema da aplicação |
| `ORACLE_USER_PASSWORD` | Não | Senha do usuário |

### 2.3 O que o entrypoint faz automaticamente

1. Delega ao entrypoint original da imagem `gvenzl/oracle-xe` para iniciar o
   Oracle XE
2. Aguarda o serviço ficar pronto (loop com `sqlplus` + `SELECT 1 FROM DUAL`)
3. Cria o tablespace customizado (se `ORACLE_TABLESPACE` informado)
4. Cria o usuário/schema com quota unlimited no tablespace
5. Concede permissões: `CREATE SESSION`, `CREATE TABLE`, `CREATE SEQUENCE`,
   `CREATE VIEW`, `CREATE PROCEDURE`, `CREATE TRIGGER`, `CREATE TYPE`
6. Executa scripts `.sh` e `.sql` montados em `/docker-entrypoint-initdb.d/`
7. Grava `~/init.lock` para não repetir no restart

### 2.4 Build e push

```powershell
# Clone o repositório de containers
git clone https://github.com/lzocateli/containers.git
cd containers/oracle

# Build
docker build -t lzocateli/oracle:21-slim .

# Tag latest (opcional)
docker tag lzocateli/oracle:21-slim lzocateli/oracle:latest

# Push
docker login
docker push lzocateli/oracle:21-slim
docker push lzocateli/oracle:latest
```

### 2.5 Uso com docker-compose

```yaml
services:
  db:
    image: lzocateli/oracle:21-slim
    container_name: oracle
    environment:
      - ORACLE_PASSWORD=Myadm@12390
      - ORACLE_DATABASE=XEPDB1
      - ORACLE_TABLESPACE=app_data
      - ORACLE_USER=myuser
      - ORACLE_USER_PASSWORD=Teste@1234
    ports:
      - 1521:1521
    volumes:
      - ./scripts/oracle/:/docker-entrypoint-initdb.d/
    healthcheck:
      test: ["CMD", "healthcheck.sh"]
      start_period: 120s
      interval: 60s
      timeout: 10s
      retries: 3
```

### 2.6 Integração com Order API

No `docker-compose.yml` do Order API, basta trocar a imagem oficial pela customizada:

```yaml
oracle:
  image: lzocateli/oracle:21-slim
  environment:
    - ORACLE_PASSWORD=${ORACLE_PASSWORD}
    - ORACLE_DATABASE=XEPDB1
    - ORACLE_TABLESPACE=order_data
    - ORACLE_USER=order_api
    - ORACLE_USER_PASSWORD=${ORDER_API_DB_PASSWORD}
  ports:
    - "1521:1521"
  volumes:
    - ${DATA_DIR}/oracle:/opt/oracle/oradata
    - ./scripts/oracle/:/docker-entrypoint-initdb.d/
  healthcheck:
    test: healthcheck.sh
    start_period: 120s
    interval: 60s
    timeout: 10s
    retries: 3
```

Com isso, o tablespace `order_data`, o schema/user `order_api` e as permissões
são criados automaticamente no primeiro start. Os scripts em `scripts/oracle/`
são executados em seguida.

---

## 3. Scripts de inicialização customizados

Ambas as imagens suportam montagem de volume em `/docker-entrypoint-initdb.d/`
para scripts executados na **primeira inicialização** (quando `~/init.lock`
ainda não existe).

| Tipo | Comportamento |
|---|---|
| `*.sql` | Executado via `sqlcmd` (SQL Server) ou `sqlplus` (Oracle) |
| `*.sh` | Executado via `source` (herda variáveis de ambiente) |
| Outros | Ignorados com mensagem de log |

Os scripts são processados em **ordem alfabética**. Prefixe com números para
garantir a sequência:

```
/docker-entrypoint-initdb.d/
├── 01_create_schema.sql
├── 02_create_tables.sql
└── 03_seed_data.sql
```

---

## 4. Diferenças em relação às imagens oficiais

| Aspecto | Imagem Oficial | Imagem Customizada |
|---|---|---|
| Criação de database | Manual (SQL Server) / Automática mas limitada (Oracle) | Automática via variáveis de ambiente |
| Configurações otimizadas | Padrão | Aplicadas automaticamente (collation, recovery, timeouts) |
| Criação de usuário | Manual | Automática com permissões completas |
| Scripts de inicialização | Não suportado (SQL Server) / Limitado (Oracle) | Volume `/docker-entrypoint-initdb.d/` com `.sql` e `.sh` |
| Idempotência | N/A | `~/init.lock` evita re-execução em restarts |

---

## 5. Referência rápida — Comandos Docker Hub

```powershell
# Login no Docker Hub
docker login -u lzocateli

# Build + Push SQL Server
cd containers/mssql-server
docker build -t lzocateli/mssql-server:2022-CU17-ubuntu-22.04 .
docker push lzocateli/mssql-server:2022-CU17-ubuntu-22.04

# Build + Push Oracle
cd containers/oracle
docker build -t lzocateli/oracle:21-slim .
docker push lzocateli/oracle:21-slim

# Listar imagens locais
docker images lzocateli/*
```
