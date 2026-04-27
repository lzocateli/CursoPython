-- scripts/sqlserver/init.sql
-- Executado automaticamente no primeiro docker compose up.
-- Cria database ORDER_DB, schema order_api e user dedicado.

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'ORDER_DB')
BEGIN
    CREATE DATABASE ORDER_DB;
END
GO

USE ORDER_DB;
GO

-- Schema dedicado (nunca usar dbo)
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'order_api')
BEGIN
    EXEC('CREATE SCHEMA order_api');
END
GO

-- Login no nível do servidor
IF NOT EXISTS (SELECT * FROM sys.server_principals WHERE name = 'order_api_user')
BEGIN
    CREATE LOGIN order_api_user WITH PASSWORD = 'OrderApi!Str0ng';
END
GO

-- User no database mapeado ao login
IF NOT EXISTS (SELECT * FROM sys.database_principals WHERE name = 'order_api_user')
BEGIN
    CREATE USER order_api_user FOR LOGIN order_api_user WITH DEFAULT_SCHEMA = order_api;
END
GO

-- Permissões restritas ao schema order_api
GRANT ALTER, INSERT, UPDATE, DELETE, SELECT, EXECUTE ON SCHEMA::order_api TO order_api_user;
GO
