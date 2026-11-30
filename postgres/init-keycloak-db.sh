#!/bin/sh

set -eu

# Validação das variáveis de ambiente obrigatórias.
: "${POSTGRES_DB:?POSTGRES_DB não definida}"
: "${POSTGRES_USER:?POSTGRES_USER não definida}"
: "${KEYCLOAK_DB_NAME:?KEYCLOAK_DB_NAME não definida}"
: "${KEYCLOAK_DB_USER:?KEYCLOAK_DB_USER não definida}"
: "${KEYCLOAK_DB_PASSWORD:?KEYCLOAK_DB_PASSWORD não definida}"

# Garante que os bancos sejam distintos.
if [ "$KEYCLOAK_DB_NAME" = "$POSTGRES_DB" ]; then
    echo "Erro: os bancos do ARGOS e do Keycloak devem ser diferentes." >&2
    exit 1
fi

# Garante que os usuários sejam distintos.
if [ "$KEYCLOAK_DB_USER" = "$POSTGRES_USER" ]; then
    echo "Erro: os usuários do ARGOS e do Keycloak devem ser diferentes." >&2
    exit 1
fi

echo "Iniciando configuração do banco de dados do Keycloak..."

# Cria ou atualiza o usuário e o banco de dados do Keycloak.
psql \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=ON_ERROR_STOP=1 \
    --set=keycloak_db="$KEYCLOAK_DB_NAME" \
    --set=keycloak_db_user="$KEYCLOAK_DB_USER" \
    --set=keycloak_db_password="$KEYCLOAK_DB_PASSWORD" <<'SQL'

SELECT format(
    'CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION PASSWORD %L',
    :'keycloak_db_user',
    :'keycloak_db_password'
)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_roles
    WHERE rolname = :'keycloak_db_user'
)
\gexec

SELECT format(
    'ALTER ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION PASSWORD %L',
    :'keycloak_db_user',
    :'keycloak_db_password'
)
\gexec

SELECT format(
    'CREATE DATABASE %I OWNER %I',
    :'keycloak_db',
    :'keycloak_db_user'
)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_database
    WHERE datname = :'keycloak_db'
)
\gexec

SELECT format(
    'ALTER DATABASE %I OWNER TO %I',
    :'keycloak_db',
    :'keycloak_db_user'
)
\gexec

GRANT ALL PRIVILEGES ON DATABASE :"keycloak_db"
TO :"keycloak_db_user";

SQL

echo "Usuário e banco de dados do Keycloak configurados."

# Configura as permissões do schema utilizado pelo Keycloak.
psql \
    --username "$POSTGRES_USER" \
    --dbname "$KEYCLOAK_DB_NAME" \
    --set=ON_ERROR_STOP=1 \
    --set=keycloak_db_user="$KEYCLOAK_DB_USER" <<'SQL'

ALTER SCHEMA public OWNER TO :"keycloak_db_user";

GRANT ALL PRIVILEGES ON SCHEMA public
TO :"keycloak_db_user";

SQL

echo "Permissões do Keycloak configuradas."
echo "Inicialização do banco de dados do Keycloak concluída com sucesso."