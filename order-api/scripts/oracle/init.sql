-- scripts/oracle/init.sql
-- Executado automaticamente no primeiro docker compose up.
-- Mantem compatibilidade com imagens Oracle custom e oficiais.

-- Cria tablespace apenas se ainda nao existir
DECLARE
    v_count NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_count
    FROM dba_tablespaces
    WHERE tablespace_name = 'ORDER_DATA';

    IF v_count = 0 THEN
        EXECUTE IMMEDIATE q'[
            CREATE TABLESPACE order_data
            DATAFILE '/opt/oracle/oradata/ORDER_DATA01.dbf'
            SIZE 100M AUTOEXTEND ON NEXT 50M MAXSIZE 1G
        ]';
    END IF;
END;
/

-- Nao cria usuario aqui para evitar senha hardcoded e conflitos.
-- O usuario/order schema deve ser criado via variaveis de ambiente:
-- ORACLE_USER e ORACLE_USER_PASSWORD.

-- Permissoes sao concedidas pelo entrypoint custom quando ORACLE_USER e definido.
