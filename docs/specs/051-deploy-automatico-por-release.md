# SPEC-051 — T56 · Deploy automático por release (tag vX.Y.Z na main)

## Metadados

| Campo | Valor |
| --- | --- |
| Identificador da spec | SPEC-051 |
| Repositório | argos-infra (workflow reutilizado pelos repositórios dos serviços) |
| Issue: número e título | #51 — T56 · Deploy automático por release (tag vX.Y.Z na main) |
| Identificador da tarefa | T56 |
| Link da issue | https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/51 |
| Tipo | Infraestrutura / CI |
| Status | EM TESTES |
| Versão | 1.0.0 |
| Responsável | @murlokfs |
| Sprint | Sprint 9 · 06/12 |
| Estimativa | 3 SP |
| Dificuldade | Média |
| Dependências | #12 (T34, deploy manual no servidor); #24 (T47, primeira release real) |
| Branch / destino | `feature/deploy-automatico` → `develop` |
| Fontes documentais | `docs/project/decisoes.md` (`INF-I4`, `INF-I8`, `0612-deploy-release`), `docs/infra/deploy.md`, SPEC-012 |

## 1. Contexto

Desde a T34 o sistema está publicado e cada atualização é manual: alguém entra no servidor e roda `scripts/deploy.sh`. A `INF-I8` deixou o deploy automático como passo seguinte. Em 06/12 o modelo foi decidido: Git Flow, `main` como produção e deploy disparado pela publicação de uma release.

## 2. Objetivo

Uma release `vX.Y.Z` publicada na `main` de um repositório sobe aquele serviço no servidor, depois da aprovação do responsável, sem acesso manual à máquina, e o workflow confirma que o sistema continua respondendo.

## 3. Escopo

- `scripts/deploy-remoto.sh`: comando forçado da chave do Actions; aceita só `status` ou `<serviço> vX.Y.Z` e chama o `deploy.sh`.
- `.github/workflows/deploy-servico.yml`: workflow reutilizável (`workflow_call`) com o deploy por SSH e a conferência do sistema publicado.
- `.github/workflows/deploy.yml`: o deploy do próprio infra em cada release.
- Um `deploy.yml` de poucas linhas em argos-backend (`api`), argos-dashboard (`dashboard`), argos-evidence (`evidence`) e argos-report (`report`), em PRs próprios.
- Configuração no GitHub e no servidor, descrita em `docs/infra/deploy.md`: chave do Actions, segredos, variável `ARGOS_DOMAIN` e environment `production` com aprovação.

## 4. Fora do escopo

- Versão calculada a partir dos commits (semantic-release, release-please): os commits do time não seguem Conventional Commits.
- Deploy contínuo do `develop` ou de cada merge na `main`.
- Registry de imagens: o build continua no servidor (`INF-I4`).
- Rollback automático: volta-se publicando de novo a release anterior ou pelo `deploy.sh`.

## 5. Rastreabilidade

| Tipo | Identificador oficial | Fonte e relação |
| --- | --- | --- |
| Arquitetura/ADR | `INF-I4`, `INF-I8`, `0612-deploy-release` | Build no servidor, organização do deploy e modelo de release |
| CT/NFR | NFR-01 | O deploy não muda o proxy nem o TLS; a conferência final usa só HTTPS |
| Issue | #51, #12, #24 | Esta tarefa, o deploy manual e a primeira release |

## 6. Regras de negócio

- Só vai para produção uma tag SemVer `vX.Y.Z` sem sufixo cujo commit esteja na `main`.
- A decisão de publicar é manual (release no GitHub); o deploy é automático depois da aprovação no environment `production`.
- O `develop` nunca vai para produção pelo deploy automático.
- A chave do Actions não abre shell: só executa `deploy-remoto.sh`.

## 7. Requisitos técnicos

**Servidor.** Linha no `~/.ssh/authorized_keys` do usuário `deploy`:

```
command="bash /opt/argos/argos-infra/scripts/deploy-remoto.sh",restrict ssh-ed25519 AAAA... argos-deploy
```

`restrict` desliga terminal, encaminhamento de portas e de agente e X11. O script lê o pedido em `SSH_ORIGINAL_COMMAND`, aceita só letras minúsculas, dígitos, ponto e espaço, e confere serviço e tag antes de chamar o `deploy.sh`, que mantém a trava e o registro no `deploy.log`.

**GitHub.**

| Item | Onde | Conteúdo |
| --- | --- | --- |
| `DEPLOY_SSH_KEY` | segredo da organização (repositórios dos serviços) ou do environment `production` | chave privada do Actions |
| `DEPLOY_HOST` | idem | endereço do servidor; nunca em arquivo versionado |
| `DEPLOY_KNOWN_HOSTS` | idem | linhas do `ssh-keyscan` do servidor, conferidas antes |
| `ARGOS_DOMAIN` | variável da organização | domínio público, para a conferência final |
| environment `production` | cada repositório | revisor obrigatório: Murilo |

**Workflow reutilizável.** Confere serviço, tag e domínio; faz checkout da tag e confirma que ela está na `main`; abre o SSH com `StrictHostKeyChecking yes`; pede `<serviço> <tag>`; mostra o `status`; e espera até 5 min que `/` responda 200, `/auth/realms/argos/.well-known/openid-configuration` 200 e `/api/v1/sessions` 401. Concorrência de um deploy por repositório; no servidor, a trava do `deploy.sh` serializa os repositórios.

**Chamada nos serviços.**

```yaml
on:
  release:
    types: [published]
jobs:
  deploy:
    uses: Argos-Exam-Monitor-System/argos-infra/.github/workflows/deploy-servico.yml@main
    with:
      servico: api
    secrets: inherit
```

## 8. Critérios de aceitação

- CA-01: Dada uma release `vX.Y.Z` publicada na `main` de um serviço, quando o deploy é aprovado, então o servidor passa a rodar aquela tag e o `deploy.log` registra a troca.
- CA-02: Dada a chave do Actions, quando usada num `ssh` comum ou com outro comando, então não há shell e o pedido é recusado.
- CA-03: Dada uma tag fora do padrão ou fora da `main`, quando a release é publicada, então o workflow falha antes do SSH.
- CA-04: Dado o deploy concluído, quando o sistema não responde como esperado em 5 min, então o workflow falha e indica como voltar.
- CA-05: Dada a release anterior, quando publicada de novo, então o serviço volta à versão dela.

## 9. Estratégia de testes

| Cenário | Caso oficial | Resultado esperado | Estado |
| --- | --- | --- | --- |
| `deploy-remoto.sh` com pedidos válidos (`status`, `api v1.2.0`, `infra v1.0.0`) | CA-01 | chama o `deploy.sh` com os mesmos argumentos | PASS (local, `deploy.sh` simulado) |
| `deploy-remoto.sh` com pedido vazio, `develop`, `v1.2`, `v01.2.0`, `v1.2.0-rc1`, argumento a mais, `; rm`, `$(id)`, maiúsculas, serviço desconhecido | CA-02 | recusa com código 2, sem chamar o `deploy.sh` | PASS (local) |
| `shellcheck scripts/*.sh` | — | sem avisos | PASS (local) |
| Release de teste num serviço, com aprovação | CA-01 | servidor na tag; conferência final OK | PASS (06/12, argos-dashboard `v0.0.0`, run #4: aprovação no `production`, `deploy.sh dashboard v0.0.0` em 21 s, `status` e conferência final OK) |
| `ssh` com a chave do Actions pedindo shell | CA-02 | recusado | PASS (06/12, no servidor: `status` responde; `whoami` recusado com `serviço desconhecido`; sem comando, terminal negado e `pedido vazio`) |
| `DEPLOY_KNOWN_HOSTS` sem a identidade do endereço em `DEPLOY_HOST` | CA-02 | SSH recusa a conexão, nada executa no servidor | PASS (06/12, runs #1 e #2: `Host key verification failed`; corrigido recadastrando os segredos) |
| Tag fora da `main` | CA-03 | workflow falha antes do SSH | A EXECUTAR |
| Republicar a release anterior | CA-05 | versão anterior no servidor | A EXECUTAR |

## 10. Plano de implementação

- [x] `scripts/deploy-remoto.sh` e testes locais
- [x] Workflow reutilizável e deploy do infra
- [x] `docs/infra/deploy.md` e decisão `0612-deploy-release`
- [x] Chave do Actions no servidor, segredos, variável e environments no GitHub
- [x] `deploy.yml` nos quatro repositórios dos serviços (backend #50, dashboard #25, evidence #7, report #11; já na `main` da dashboard e do report)
- [x] Release de teste e prova da chave restrita
- [ ] Tag fora da `main` (CA-03) e rollback (CA-05)

## 11. Dependências e decisões pendentes

| Item | Dependência/bloqueador | Estado e responsável |
| --- | --- | --- |
| Chave e segredos | Chave gerada no servidor em 06/12; a privada foi só para o segredo da organização e apagada do servidor com `shred` | FEITO, Murilo |
| Primeira release real | T47 (#24) com `v1.0.0` | PENDENTE, Vitor |
| Workflow reutilizável em `@main` | Chegou à `main` do argos-infra pelo PR #53 | FEITO |
| `deploy.yml` na `main` do backend e do evidence | PR `develop → main` de cada um (naturalmente na T47) | PENDENTE |
| Segredos colados com diferença invisível | PR #54 (hotfix): grava a chave do servidor sob `HostKeyAlias` e limpa espaços e `\r` dos segredos | EM REVISÃO |
# SPEC-051 — T56 · Deploy automático por release (tag vX.Y.Z na main)

## Metadados

| Campo | Valor |
| --- | --- |
| Identificador da spec | SPEC-051 |
| Repositório | argos-infra (workflow reutilizado pelos repositórios dos serviços) |
| Issue: número e título | #51 — T56 · Deploy automático por release (tag vX.Y.Z na main) |
| Identificador da tarefa | T56 |
| Link da issue | https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/51 |
| Tipo | Infraestrutura / CI |
| Status | EM IMPLEMENTAÇÃO |
| Versão | 1.0.0 |
| Responsável | @murlokfs |
| Sprint | Sprint 9 · 06/12 |
| Estimativa | 3 SP |
| Dificuldade | Média |
| Dependências | #12 (T34, deploy manual no servidor); #24 (T47, primeira release real) |
| Branch / destino | `feature/deploy-automatico` → `develop` |
| Fontes documentais | `docs/project/decisoes.md` (`INF-I4`, `INF-I8`, `0612-deploy-release`), `docs/infra/deploy.md`, SPEC-012 |

## 1. Contexto

Desde a T34 o sistema está publicado e cada atualização é manual: alguém entra no servidor e roda `scripts/deploy.sh`. A `INF-I8` deixou o deploy automático como passo seguinte. Em 06/12 o modelo foi decidido: Git Flow, `main` como produção e deploy disparado pela publicação de uma release.

## 2. Objetivo

Uma release `vX.Y.Z` publicada na `main` de um repositório sobe aquele serviço no servidor, depois da aprovação do responsável, sem acesso manual à máquina, e o workflow confirma que o sistema continua respondendo.

## 3. Escopo

- `scripts/deploy-remoto.sh`: comando forçado da chave do Actions; aceita só `status` ou `<serviço> vX.Y.Z` e chama o `deploy.sh`.
- `.github/workflows/deploy-servico.yml`: workflow reutilizável (`workflow_call`) com o deploy por SSH e a conferência do sistema publicado.
- `.github/workflows/deploy.yml`: o deploy do próprio infra em cada release.
- Um `deploy.yml` de poucas linhas em argos-backend (`api`), argos-dashboard (`dashboard`), argos-evidence (`evidence`) e argos-report (`report`), em PRs próprios.
- Configuração no GitHub e no servidor, descrita em `docs/infra/deploy.md`: chave do Actions, segredos, variável `ARGOS_DOMAIN` e environment `production` com aprovação.

## 4. Fora do escopo

- Versão calculada a partir dos commits (semantic-release, release-please): os commits do time não seguem Conventional Commits.
- Deploy contínuo do `develop` ou de cada merge na `main`.
- Registry de imagens: o build continua no servidor (`INF-I4`).
- Rollback automático: volta-se publicando de novo a release anterior ou pelo `deploy.sh`.

## 5. Rastreabilidade

| Tipo | Identificador oficial | Fonte e relação |
| --- | --- | --- |
| Arquitetura/ADR | `INF-I4`, `INF-I8`, `0612-deploy-release` | Build no servidor, organização do deploy e modelo de release |
| CT/NFR | NFR-01 | O deploy não muda o proxy nem o TLS; a conferência final usa só HTTPS |
| Issue | #51, #12, #24 | Esta tarefa, o deploy manual e a primeira release |

## 6. Regras de negócio

- Só vai para produção uma tag SemVer `vX.Y.Z` sem sufixo cujo commit esteja na `main`.
- A decisão de publicar é manual (release no GitHub); o deploy é automático depois da aprovação no environment `production`.
- O `develop` nunca vai para produção pelo deploy automático.
- A chave do Actions não abre shell: só executa `deploy-remoto.sh`.

## 7. Requisitos técnicos

**Servidor.** Linha no `~/.ssh/authorized_keys` do usuário `deploy`:

```
command="bash /opt/argos/argos-infra/scripts/deploy-remoto.sh",restrict ssh-ed25519 AAAA... argos-deploy
```

`restrict` desliga terminal, encaminhamento de portas e de agente e X11. O script lê o pedido em `SSH_ORIGINAL_COMMAND`, aceita só letras minúsculas, dígitos, ponto e espaço, e confere serviço e tag antes de chamar o `deploy.sh`, que mantém a trava e o registro no `deploy.log`.

**GitHub.**

| Item | Onde | Conteúdo |
| --- | --- | --- |
| `DEPLOY_SSH_KEY` | segredo da organização (repositórios dos serviços) ou do environment `production` | chave privada do Actions |
| `DEPLOY_HOST` | idem | endereço do servidor; nunca em arquivo versionado |
| `DEPLOY_KNOWN_HOSTS` | idem | linhas do `ssh-keyscan` do servidor, conferidas antes |
| `ARGOS_DOMAIN` | variável da organização | domínio público, para a conferência final |
| environment `production` | cada repositório | revisor obrigatório: Murilo |

**Workflow reutilizável.** Confere serviço, tag e domínio; faz checkout da tag e confirma que ela está na `main`; abre o SSH com `StrictHostKeyChecking yes`; pede `<serviço> <tag>`; mostra o `status`; e espera até 5 min que `/` responda 200, `/auth/realms/argos/.well-known/openid-configuration` 200 e `/api/v1/sessions` 401. Concorrência de um deploy por repositório; no servidor, a trava do `deploy.sh` serializa os repositórios.

**Chamada nos serviços.**

```yaml
on:
  release:
    types: [published]
jobs:
  deploy:
    uses: Argos-Exam-Monitor-System/argos-infra/.github/workflows/deploy-servico.yml@main
    with:
      servico: api
    secrets: inherit
```

## 8. Critérios de aceitação

- CA-01: Dada uma release `vX.Y.Z` publicada na `main` de um serviço, quando o deploy é aprovado, então o servidor passa a rodar aquela tag e o `deploy.log` registra a troca.
- CA-02: Dada a chave do Actions, quando usada num `ssh` comum ou com outro comando, então não há shell e o pedido é recusado.
- CA-03: Dada uma tag fora do padrão ou fora da `main`, quando a release é publicada, então o workflow falha antes do SSH.
- CA-04: Dado o deploy concluído, quando o sistema não responde como esperado em 5 min, então o workflow falha e indica como voltar.
- CA-05: Dada a release anterior, quando publicada de novo, então o serviço volta à versão dela.

## 9. Estratégia de testes

| Cenário | Caso oficial | Resultado esperado | Estado |
| --- | --- | --- | --- |
| `deploy-remoto.sh` com pedidos válidos (`status`, `api v1.2.0`, `infra v1.0.0`) | CA-01 | chama o `deploy.sh` com os mesmos argumentos | PASS (local, `deploy.sh` simulado) |
| `deploy-remoto.sh` com pedido vazio, `develop`, `v1.2`, `v01.2.0`, `v1.2.0-rc1`, argumento a mais, `; rm`, `$(id)`, maiúsculas, serviço desconhecido | CA-02 | recusa com código 2, sem chamar o `deploy.sh` | PASS (local) |
| `shellcheck scripts/*.sh` | — | sem avisos | PASS (local) |
| Release de teste num serviço, com aprovação | CA-01 | servidor na tag; conferência final OK | A EXECUTAR |
| `ssh` com a chave do Actions pedindo shell | CA-02 | recusado | A EXECUTAR |
| Tag fora da `main` | CA-03 | workflow falha antes do SSH | A EXECUTAR |
| Republicar a release anterior | CA-05 | versão anterior no servidor | A EXECUTAR |

## 10. Plano de implementação

- [x] `scripts/deploy-remoto.sh` e testes locais
- [x] Workflow reutilizável e deploy do infra
- [x] `docs/infra/deploy.md` e decisão `0612-deploy-release`
- [ ] Chave do Actions no servidor, segredos, variável e environments no GitHub
- [ ] `deploy.yml` nos quatro repositórios dos serviços
- [ ] Release de teste, rollback e prova da chave restrita

## 11. Dependências e decisões pendentes

| Item | Dependência/bloqueador | Estado e responsável |
| --- | --- | --- |
| Chave e segredos | Gerados pelo Murilo; a chave privada não passa por chat nem repositório | PENDENTE, Murilo |
| Primeira release real | T47 (#24) com `v1.0.0` | PENDENTE, Vitor |
| Workflow reutilizável em `@main` | Só vale nos serviços depois que este PR chegar à `main` do argos-infra | PENDENTE |
