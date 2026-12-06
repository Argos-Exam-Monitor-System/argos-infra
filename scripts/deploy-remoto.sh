#!/usr/bin/env bash
# Entrada do deploy automático (T56, 0612-deploy-release). É o comando forçado da chave do
# GitHub Actions no ~/.ssh/authorized_keys do usuário deploy:
#
#   command="bash /opt/argos/argos-infra/scripts/deploy-remoto.sh",restrict ssh-ed25519 AAAA... argos-deploy
#
# O pedido chega em SSH_ORIGINAL_COMMAND e só pode ser um destes:
#
#   status
#   <api|dashboard|evidence|report|infra> vX.Y.Z
#
# Qualquer outra coisa é recusada sem executar nada. A chave não abre shell, não faz túnel
# e não chega ao sudo. O deploy em si é o mesmo do manual: scripts/deploy.sh, com trava e
# registro no deploy.log.
set -euo pipefail

main() {
  local pasta pedido servico versao resto
  pasta="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  pedido="${SSH_ORIGINAL_COMMAND:-}"

  [ -n "$pedido" ] || recusar "pedido vazio. Use: status ou <serviço> vX.Y.Z."
  # Só letras minúsculas, dígitos, ponto e um espaço entre as partes.
  [[ "$pedido" =~ ^[a-z0-9.\ ]{1,40}$ ]] || recusar "pedido com caracteres não permitidos."
  read -r servico versao resto <<<"$pedido"
  [ -z "${resto:-}" ] || recusar "argumentos demais."

  if [ "$servico" = "status" ] && [ -z "${versao:-}" ]; then
    exec bash "$pasta/deploy.sh" status
  fi

  case "$servico" in
    api | dashboard | evidence | report | infra) ;;
    *) recusar "serviço desconhecido: $servico." ;;
  esac
  # Só releases: SemVer sem sufixo, nada de branch nem SHA pelo deploy automático.
  [[ "${versao:-}" =~ ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] ||
    recusar "versão inválida: use uma tag vX.Y.Z."

  exec bash "$pasta/deploy.sh" "$servico" "$versao"
}

recusar() {
  echo "deploy-remoto: $*" >&2
  exit 2
}

main "$@"
