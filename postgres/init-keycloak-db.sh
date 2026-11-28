#!/bin/sh
set -eu

# O banco da aplicação e o banco de identidade devem permanecer isolados.
if [ "$KEYCLOAK_DB_NAME" = "$POSTGRES_DB" ]; then
  echo "KEYCLOAK_DB_NAME must differ from POSTGRES_DB" >&2
  exit 1
fi

if [ "$KEYCLOAK_DB_USER" = "$POSTGRES_USER" ]; then
  echo "KEYCLOAK_DB_USER must differ from POSTGRES_USER" >&2
  exit 1
fi

# O entrypoint do PostgreSQL executa este script somente ao criar o diretório de dados.
# Os comandos também são idempotentes para permitir o provisionamento manual de um volume existente.
psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  --set=ON_ERROR_STOP=1 \
  --set=keycloak_db="$KEYCLOAK_DB_NAME" \
  --set=keycloak_db_user="$KEYCLOAK_DB_USER" \
  --set=keycloak_db_password="$KEYCLOAK_DB_PASSWORD" <<'SQL'
SELECT format(
  'CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION PASSWORD %L',
  :'keycloak_db_user',
  :'keycloak_db_password'
)
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = :'keycloak_db_user')
\gexec

SELECT format(
  'ALTER ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION PASSWORD %L',
  :'keycloak_db_user',
  :'keycloak_db_password'
)
WHERE EXISTS (SELECT FROM pg_roles WHERE rolname = :'keycloak_db_user')
\gexec

SELECT format('CREATE DATABASE %I OWNER %I', :'keycloak_db', :'keycloak_db_user')
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = :'keycloak_db')
\gexec

SELECT format('ALTER DATABASE %I OWNER TO %I', :'keycloak_db', :'keycloak_db_user')
\gexec

GRANT ALL PRIVILEGES ON DATABASE :"keycloak_db" TO :"keycloak_db_user";
SQL

psql --username "$POSTGRES_USER" --dbname "$KEYCLOAK_DB_NAME" \
  --set=ON_ERROR_STOP=1 \
  --set=keycloak_db_user="$KEYCLOAK_DB_USER" <<'SQL'
ALTER SCHEMA public OWNER TO :"keycloak_db_user";
GRANT ALL ON SCHEMA public TO :"keycloak_db_user";
SQL
