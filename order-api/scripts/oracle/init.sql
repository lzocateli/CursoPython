-- scripts/oracle/init.sql
-- Executado automaticamente no primeiro docker compose up.
-- Cria tablespace ORDER_DATA e user/schema ORDER_API.

-- Tablespace dedicado
CREATE TABLESPACE order_data
    DATAFILE '/opt/oracle/oradata/ORDER_DATA01.dbf'
    SIZE 100M AUTOEXTEND ON NEXT 50M MAXSIZE 1G;

-- User/schema dedicado (no Oracle, user = schema)
CREATE USER order_api IDENTIFIED BY "OrderApiStr0ng"
    DEFAULT TABLESPACE order_data
    QUOTA UNLIMITED ON order_data;

-- Permissões mínimas
GRANT CREATE SESSION TO order_api;
GRANT CREATE TABLE TO order_api;
GRANT CREATE SEQUENCE TO order_api;
GRANT CREATE VIEW TO order_api;
GRANT CREATE PROCEDURE TO order_api;
