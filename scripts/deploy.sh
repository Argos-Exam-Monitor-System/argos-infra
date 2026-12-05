#!/usr/bin/env bash
# Deploy do ARGOS no servidor (INF-I8). Rode como o usuário deploy, de qualquer pasta:
#
#   bash scripts/deploy.sh status
#   bash scripts/deploy.sh <api|dashboard|evidence|report> <versão>
#   bash scripts/deploy.sh infra <versão>
#   bash scripts/deploy.sh certificado
#
# <versão> é uma tag vX.Y.Z ou um SHA completo; develop e main são aceitos só para teste.
# Cada mudança fica registrada em ../deploy.log, e um deploy espera o outro terminar.
#
# Todo o corpo fica dentro de funções e só roda na última linha: o "infra" faz git checkout
# neste repositório, e assim o bash já leu o arquivo inteiro antes de ele mudar.
set -euo pipefail

readonly USUARIO_ESPERADO="${ARGOS_DEPLOY_USER:-deploy}"
readonly COMPOSE_FILE_ESPERADO="compose.yaml:compose.prod.yaml"

main() {
  REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  readonly REPO_DIR
  readonly LOCK_FILE="${ARGOS_DEPLOY_LOCK:-$REPO_DIR/../.deploy.lock}"
  readonly LOG_FILE="${ARGOS_DEPLOY_LOG:-$REPO_DIR/../deploy.log}"
  cd "$REPO_DIR"

  local acao="${1:-}"
  case "$acao" in
    status)
      [ $# -eq 1 ] || uso
      checar_ambiente
      status
      ;;
    infra)
      [ $# -eq 2 ] || uso
      checar_ambiente
      checar_versao "$2"
      com_trava deploy_infra "$2"
      ;;
    certificado)
      [ $# -eq 1 ] || uso
      checar_ambiente
      com_trava certificado
      ;;
    api | dashboard | evidence | report)
      [ $# -eq 2 ] || uso
      checar_ambiente
      checar_versao "$2"
      com_trava deploy_servico "$acao" "$2"
      ;;
    *)
      uso
      ;;
  esac
}

uso() {
  sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
  exit 2
}

falha() {
  echo "Erro: $*" >&2
  exit 1
}

aviso() {
  echo "Aviso: $*" >&2
}

checar_ambiente() {
  [ "$(id -u)" -ne 0 ] || falha "não rode como root. Use: sudo -iu $USUARIO_ESPERADO"
  [ "$(id -un)" = "$USUARIO_ESPERADO" ] || falha "rode como o usuário $USUARIO_ESPERADO (sudo -iu $USUARIO_ESPERADO)."
  command -v docker >/dev/null || falha "docker não encontrado."
  command -v flock >/dev/null || falha "flock não encontrado."
  [ -f .env ] || falha "falta o .env em $REPO_DIR (veja docs/infra/deploy.md)."
  [ "$(stat -c %a .env)" = "600" ] || falha ".env precisa de chmod 600."
  [ "$(ler_env COMPOSE_FILE)" = "$COMPOSE_FILE_ESPERADO" ] ||
    falha "o .env precisa de COMPOSE_FILE=$COMPOSE_FILE_ESPERADO, senão o Compose carrega o ambiente de desenvolvimento."
}

checar_versao() {
  local versao="$1"
  if [[ "$versao" =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$ || "$versao" =~ ^[0-9a-f]{40}$ ]]; then
    return 0
  fi
  if [[ "$versao" == "develop" || "$versao" == "main" ]]; then
    aviso "$versao é uma branch e não fixa a versão (INF-I4). Use só para teste."
    return 0
  fi
  falha "versão inválida: $versao. Use uma tag vX.Y.Z, um SHA completo, develop ou main."
}

variavel_do_servico() {
  case "$1" in
    api) echo BACKEND_REF ;;
    dashboard) echo DASHBOARD_REF ;;
    evidence) echo EVIDENCE_REF ;;
    report) echo REPORT_REF ;;
  esac
}

ler_env() {
  sed -n "s/^$1=//p" .env | tail -n 1
}

gravar_env() {
  local chave="$1" valor="$2"
  if grep -q "^$chave=" .env; then
    sed -i "s|^$chave=.*|$chave=$valor|" .env
  else
    printf '%s=%s\n' "$chave" "$valor" >>.env
  fi
}

registrar() {
  printf '%s %s %s\n' "$(date -Iseconds)" "$(id -un)" "$*" >>"$LOG_FILE"
  echo "$*"
}

com_trava() {
  exec 9>"$LOCK_FILE"
  if ! flock -n 9; then
    echo "Outro deploy está em andamento; esperando ele terminar..."
    flock 9
  fi
  "$@"
}

versao_infra() {
  git describe --tags --exact-match 2>/dev/null || git rev-parse --short HEAD
}

status() {
  local branch
  branch="$(git rev-parse --abbrev-ref HEAD)"
  echo "Infra: $(versao_infra) (${branch/HEAD/sem branch})"
  local var
  for var in BACKEND_REF DASHBOARD_REF EVIDENCE_REF REPORT_REF REPORT_REPLICAS COMPOSE_PROFILES; do
    printf '%-17s %s\n' "$var" "$(ler_env "$var")"
  done
  echo
  docker compose ps
  if [ -f "$LOG_FILE" ]; then
    echo
    echo "Últimos deploys:"
    tail -n 5 "$LOG_FILE"
  fi
}

deploy_servico() {
  local servico="$1" nova="$2" var antiga
  var="$(variavel_do_servico "$servico")"
  antiga="$(ler_env "$var")"
  if [ "$antiga" = "$nova" ]; then
    aviso "$servico já está em $nova; reconstruindo mesmo assim."
  fi

  gravar_env "$var" "$nova"
  echo "Construindo $servico em $nova..."
  if ! docker compose build --pull "$servico"; then
    gravar_env "$var" "$antiga"
    registrar "FALHOU o build de $servico em $nova; mantido em $antiga"
    exit 1
  fi
  docker compose up -d --no-deps "$servico"
  registrar "$servico: $antiga -> $nova (infra $(versao_infra))"
  docker compose ps "$servico"
}

deploy_infra() {
  local nova="$1" antiga
  antiga="$(versao_infra)"
  [ -z "$(git status --porcelain)" ] ||
    falha "há mudanças locais em $REPO_DIR. O servidor não é editado à mão; descarte-as antes."

  git fetch --tags --prune origin
  if [[ "$nova" == "develop" || "$nova" == "main" ]]; then
    git checkout -q "$nova"
    git pull -q --ff-only origin "$nova"
  else
    git -c advice.detachedHead=false checkout -q "$nova"
  fi

  # Sem o arquivo, o Docker criaria um diretório no lugar dele ao montar o realm.
  [ -f keycloak/realms/argos.json ] ||
    falha "falta keycloak/realms/argos.json (realm de produção, T55) nesta versão do infra."

  docker compose up -d --build --remove-orphans
  registrar "infra: $antiga -> $(versao_infra)"
  docker compose ps
}

certificado() {
  local dominio email
  dominio="$(ler_env ARGOS_DOMAIN)"
  email="$(ler_env LETSENCRYPT_EMAIL)"
  if [ -z "$dominio" ] || [[ "$dominio" == *.invalid ]]; then
    falha "defina ARGOS_DOMAIN no .env com o domínio real."
  fi
  if [ -z "$email" ] || [[ "$email" == *.invalid ]]; then
    falha "defina LETSENCRYPT_EMAIL no .env."
  fi
  echo "O domínio $dominio precisa apontar para este servidor, com a porta 80 liberada."

  docker compose stop nginx >/dev/null 2>&1 || true
  docker compose --profile certificado up -d nginx-bootstrap
  local resultado=0
  docker compose run --rm --entrypoint certbot certbot certonly \
    --webroot -w /var/www/certbot -d "$dominio" \
    --email "$email" --agree-tos --no-eff-email --non-interactive --keep-until-expiring ||
    resultado=$?
  docker compose --profile certificado rm -sf nginx-bootstrap >/dev/null
  if [ "$resultado" -ne 0 ]; then
    # Se já havia um certificado, o site volta a responder com ele.
    docker compose up -d nginx >/dev/null 2>&1 || true
    falha "o certbot não emitiu o certificado (código $resultado)."
  fi

  docker compose up -d nginx certbot
  registrar "certificado: emitido ou mantido para $dominio"
}

main "$@"
