#!/bin/sh
set -eu

if [ "$KEYCLOAK_DB_NAME" = "$POSTGRES_DB" ]; then
  echo "KEYCLOAK_DB_NAME must differ from POSTGRES_DB" >&2
  exit 1
fi

psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --set=keycloak_db="$KEYCLOAK_DB_NAME" <<'SQL'
SELECT format('CREATE DATABASE %I', :'keycloak_db')
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = :'keycloak_db')
\gexec
SQL
