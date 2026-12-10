# SPEC-016 — Validação do Compose no CI

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #16 |
| Tarefa | T40-infra |
| Tipo | Feature |
| Status | EM TESTES |
| Versão | 1.2 |
| Responsável | @vix-git |
| Sprint | Sprint 5 |
| Estimativa | 1 SP |
| Dificuldade | Baixa |
| Frente | Qualidade |
| Dependência | #7 — T03-infra |
| Branch | feature/validacao-compose-ci |
| Branch de destino | develop |

Issue oficial: https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16

> **Atualização de 05/12/2026 (`INF-I8`).** O Compose do sistema passou a se chamar `compose.prod.yaml` e é validado junto com a base, com `.env.prod.example`: `docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml config --quiet`. O Compose principal virou a base (`compose.yaml`, validada sozinha) mais o desenvolvimento (`compose.override.yaml`), e o realm passou para `keycloak/realms/`, com todos os arquivos da pasta validados. Onde esta spec diz `compose.sistema.yaml`, leia `compose.prod.yaml`. Desde o PR #49, a ausência reprova a validação: a exceção temporária foi encerrada.

## 1. Contexto

O repositório argos-infra contém os arquivos responsáveis pelo provisionamento da infraestrutura do ARGOS.

As configurações do Docker Compose, do realm do Keycloak e das definições do RabbitMQ precisam ser verificadas automaticamente antes da integração de alterações.

A T03-infra estabeleceu a proteção das branches main e develop, deixando a obrigatoriedade das verificações de CI para a T40-infra.

Ajuste complementar autorizado em 04/12/2026: a T40-infra será entregue antes da issue #12, responsável por criar `compose.sistema.yaml`. Sua ausência inicial é esperada e aceita exclusivamente nos termos de RT-06; a #12 não bloqueia a entrega da #16.

## 2. Objetivo

Implementar um workflow de integração contínua utilizando GitHub Actions para validar os arquivos de infraestrutura a cada Pull Request, impedindo a integração de configurações inválidas nas branches protegidas.

## 3. Escopo

- Criar ou adaptar um workflow do GitHub Actions.
- Validar `compose.yaml` utilizando `docker compose config`.
- Exigir `compose.prod.yaml` e `.env.prod.example` e validar produção com a base e todos os perfis; ausência, link quebrado ou configuração inválida reprovam o job.
- Validar o JSON do realm do Keycloak.
- Validar `rabbitmq/definitions.json`.
- Executar as verificações automaticamente nos Pull Requests.
- Garantir que arquivos inválidos provoquem falha no CI.
- Documentar a execução local das verificações.
- Tornar o status check obrigatório nas branches main e develop.
- Registrar evidências de execução positiva e negativa.

## 4. Fora do escopo

- Deploy automatizado.
- Publicação de imagens Docker.
- Configuração de CD.
- Inicialização completa dos serviços no CI.
- Testes de integração entre os serviços.
- Alterações nas configurações funcionais do Keycloak, RabbitMQ, MinIO ou PostgreSQL.
- Alterações nos demais repositórios do ARGOS.
- Introdução de ferramentas complexas de análise estática sem necessidade.

## 5. Rastreabilidade

| Referência | Relação |
|---|---|
| Issue #16 | Origem da especificação |
| T40-infra | Validação automatizada da infraestrutura |
| Issue #7 / T03-infra | Proteção das branches no Ruleset `Git Flow: main e develop` |
| Issue #12 / T34 | Criação futura de `compose.sistema.yaml`; retirada da exceção temporária após integração |
| Ruleset `Git Flow: main e develop` | Check `validate-infrastructure` obrigatório para main e develop; configuração administrativa pendente |
| Issue #6 / T02 | Realm versionado do Keycloak |
| Issue #11 / T08 | Definições do RabbitMQ |
| AGENTS.md | Diretrizes de desenvolvimento |
| Estratégia de Testes | Verificações automatizadas e qualidade |

Esta tarefa possui natureza técnica e não implementa diretamente requisitos funcionais do ARGOS.

Não inventar identificadores de casos oficiais do Plano de Testes.

## 6. Requisitos técnicos

### RT-01 — Workflow

Criar ou adaptar um workflow no diretório `.github/workflows/`.

Nome sugerido:

`.github/workflows/infra-ci.yml`

Nome sugerido do workflow:

`Infra CI`

Nome sugerido do job:

`validate-infrastructure`

Utilizar nomes estáveis e exclusivos para permitir que o status check seja configurado como obrigatório nas regras de proteção.

Preservar as convenções existentes do repositório.

### RT-02 — Eventos de execução

O workflow deverá executar automaticamente em Pull Requests direcionados às branches main e develop.

Deverá executar quando um PR for aberto, atualizado ou reaberto.

Não utilizar filtros de caminhos que possam impedir a execução de um status check obrigatório.

A execução em outras branches ou eventos poderá ser adicionada quando justificada pelas convenções existentes.

### RT-03 — Ambiente de execução

Utilizar runner Linux do GitHub Actions.

Verificar a disponibilidade das ferramentas necessárias:

- Docker Compose v2.
- jq ou outro validador JSON equivalente.

Preferir ferramentas já disponíveis no runner.

Não instalar dependências desnecessárias.

Utilizar permissões mínimas no workflow, preferencialmente `contents: read`.

Não utilizar `pull_request_target` para executar código não confiável proveniente de Pull Requests.

### RT-04 — Variáveis de ambiente

Inspecionar as variáveis exigidas pelos dois arquivos Compose.

Criar um ambiente de validação utilizando exclusivamente valores fictícios.

Considerar as variáveis obrigatórias introduzidas nas tarefas anteriores, incluindo as configurações de PostgreSQL, Keycloak, RabbitMQ e MinIO.

Utilizar o `.env.example` como referência, preenchendo eventuais variáveis obrigatórias vazias com valores exclusivos de teste.

Caso necessário, criar um arquivo temporário de ambiente específico para o CI.

Não utilizar credenciais reais, secrets de produção ou dados pessoais.

Não alterar o `.env` local do desenvolvedor.

Não eliminar validações de variáveis obrigatórias dos arquivos Compose para facilitar a execução do CI.

### RT-05 — Validação do compose.yaml

Executar a validação utilizando Docker Compose.

Comando de referência:

```bash
docker compose -f compose.yaml config --quiet
```

Adicionar `--env-file` quando necessário.

A execução deverá falhar caso o arquivo contenha YAML inválido, configuração incompatível ou variáveis obrigatórias ausentes.

### RT-06 — Validação do Compose de produção

`INF-I8` e a T34 definem `compose.prod.yaml`, complementar à base. Desde o
PR #49, integrado em 06/12/2026, o workflow exige os dois arquivos:

```bash
for required in compose.prod.yaml .env.prod.example; do
  [ -f "$required" ] || { echo "Arquivo obrigatório ausente: $required"; exit 1; }
done
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet
```

A ausência sempre reprova o job, inclusive links quebrados. Não há aviso de
exceção nem consulta à árvore base. A lógica anterior de 04/12 permanece apenas
no registro histórico da seção 11 e não descreve o comportamento atual.

### RT-07 — Validação do realm

Validar o arquivo:

`keycloak/realm-argos.json`

Comando de referência:

```bash
jq -e 'type == "object"' keycloak/realm-argos.json > /dev/null
```

A validação deverá falhar caso o arquivo:

- Não exista.
- Contenha JSON inválido.
- Não possua um objeto JSON válido na raiz.

Preservar os placeholders de variáveis de ambiente utilizados pelo Keycloak.

Não modificar o realm implementado na T02.

### RT-08 — Validação das definições RabbitMQ

Validar o arquivo:

`rabbitmq/definitions.json`

Comando de referência:

```bash
jq -e 'type == "object"' rabbitmq/definitions.json > /dev/null
```

A validação deverá falhar caso o arquivo esteja ausente ou contenha JSON inválido.

Caso a T08 ainda não esteja integrada, registrar essa dependência técnica encontrada.

Não criar definições fictícias ou ignorar silenciosamente arquivos ausentes.

A validação sintática do JSON não deverá ser apresentada como comprovação de funcionamento integral do RabbitMQ ou Keycloak.

### RT-09 — Tratamento de falhas

Qualquer falha nas verificações obrigatórias deverá produzir falha no job do GitHub Actions.

Não utilizar:

- `continue-on-error: true`.
- Comandos que ignorem códigos de saída.
- Validações condicionais que silenciem arquivos ausentes; RT-06 permite apenas a ausência temporária explicitamente avisada e confirmada na base.
- Configurações que permitam aprovação artificial do workflow.

As etapas deverão possuir nomes claros para identificar qual arquivo apresentou problemas.

### RT-10 — Proteção das branches

Identificar o status check efetivamente publicado pelo GitHub Actions.

Documentar como torná-lo obrigatório nas branches main e develop, no Ruleset **`Git Flow: main e develop`**, conforme a descrição atualizada da issue #16 e as regras estabelecidas na T03-infra. O contexto esperado é `validate-infrastructure`, do workflow `Infra CI`; confirmar no GitHub e vincular à origem GitHub Actions quando disponível. A consulta de 04/12/2026 identificou o Ruleset ativo de ID `28764453`, para ambas as branches, sem status check obrigatório. A configuração pode ser feita após um CI verde da #16, sem aguardar a #12.

A configuração deverá preservar:

- Exigência de Pull Request.
- Uma aprovação de outro integrante.
- Bloqueio de force-push.
- Bloqueio de push direto.

A alteração das configurações administrativas do GitHub será realizada pelo responsável humano.

Não modificar Rulesets automaticamente.

### RT-11 — Documentação

Atualizar o README com:

- Finalidade do CI.
- Arquivos validados.
- Eventos que disparam o workflow.
- Comandos para reproduzir as verificações localmente.
- Variáveis fictícias utilizadas.
- Procedimento para verificar falhas.
- Nome do status check obrigatório.
- Procedimento de configuração do Ruleset.

Atualizar esta especificação e o índice conforme os resultados reais.

## 7. Critérios de aceitação

### CA-01 — Execução automática

Dado um Pull Request direcionado à main ou develop,

Quando ele for aberto, atualizado ou reaberto,

Então o workflow deverá executar automaticamente.

### CA-02 — Compose principal

Dado um compose.yaml válido,

Quando a validação executar,

Então deverá terminar com sucesso.

### CA-03 — Compose do sistema

Dado um compose.sistema.yaml válido,

Quando a validação executar conforme a composição utilizada pelo projeto,

Então deverá terminar com sucesso.

A ausência de `compose.prod.yaml` ou `.env.prod.example`, configuração inválida ou link quebrado reprova o CI, conforme RT-06 atualizado após integrar a #12.

### CA-04 — JSON do Keycloak

Dado o realm versionado,

Quando a validação JSON executar,

Então o arquivo deverá ser aceito caso seja válido e recusado caso seja inválido.

### CA-05 — JSON do RabbitMQ

Dadas as definições versionadas,

Quando a validação JSON executar,

Então o arquivo deverá ser aceito caso seja válido e recusado caso seja inválido.

### CA-06 — YAML inválido

Dado um Pull Request de teste contendo YAML inválido em um dos arquivos Compose,

Quando o GitHub Actions executar,

Então o CI deverá falhar.

### CA-07 — Status check obrigatório

Dado um Pull Request com falha no CI,

Quando alguém tentar realizar o merge em uma branch protegida,

Então a integração deverá ser bloqueada.

### CA-08 — Segurança

O workflow deverá executar sem utilizar ou expor credenciais reais.

### CA-09 — Revisão e integração

O PR deverá apresentar todas as verificações aprovadas, receber revisão de outro integrante e ser integrado à develop.

## 8. Estratégia de testes

| ID | Cenário | Resultado esperado |
|---|---|---|
| VT-001 | Validar compose.yaml válido | PASS |
| VT-002 | Validar compose.sistema.yaml válido | PASS |
| VT-003 | Validar realm-argos.json válido | PASS |
| VT-004 | Validar definitions.json válido | PASS |
| VT-005 | Validar compose.yaml inválido | Rejeitado |
| VT-006 | Validar compose.sistema.yaml inválido | Rejeitado |
| VT-007 | Validar JSON de realm inválido | Rejeitado |
| VT-008 | Validar JSON de RabbitMQ inválido | Rejeitado |
| VT-009 | Omitir variável obrigatória | Rejeitado |
| VT-010 | Omitir compose.yaml ou um dos JSONs obrigatórios | Rejeitado |
| VT-011 | Abrir PR com arquivos válidos | CI verde |
| VT-012 | Abrir PR com YAML inválido | CI vermelho |
| VT-013 | Verificar bloqueio de merge | Merge impedido |
| VT-014 | Corrigir arquivo inválido | CI verde novamente |
| VT-015 | Revisar exposição de credenciais | Nenhum segredo real |
| VT-016 | compose.prod.yaml ausente | Rejeitado, independentemente da base |
| VT-017 | Remover compose.sistema.yaml existente na base | Rejeitado |
| VT-018 | .env.prod.example ausente ou link quebrado | Rejeitado sem consulta à base |

Os identificadores VT pertencem exclusivamente a esta especificação.

Executar os testes negativos locais utilizando cópias temporárias dos arquivos.

Não deixar arquivos intencionalmente inválidos na implementação final.

O teste remoto com YAML inválido deverá ser realizado em um PR de teste controlado, sem integrar a alteração inválida.

## 9. Plano de implementação

- [x] Ler AGENTS.md.
- [x] Conferir a descrição original da issue #16.
- [x] Verificar a entrega da issue #7.
- [ ] Inspecionar os dois arquivos Compose.
- [x] Inspecionar os arquivos JSON.
- [x] Identificar variáveis de ambiente obrigatórias.
- [x] Inspecionar workflows existentes.
- [x] Criar ou adaptar o workflow.
- [x] Configurar ambiente fictício de validação.
- [x] Implementar validação do Compose principal.
- [x] Implementar validação do Compose do sistema com exceção temporária e proteção contra remoção.
- [x] Implementar validação JSON do Keycloak.
- [x] Implementar validação JSON do RabbitMQ.
- [x] Executar testes positivos locais com arquivos disponíveis e fixture temporária do Compose do sistema.
- [x] Executar testes negativos locais.
- [x] Atualizar README.
- [x] Registrar resultados na SPEC-016.
- [ ] Abrir PR para develop.
- [ ] Confirmar execução remota do CI.
- [ ] Configurar status check obrigatório.
- [ ] Comprovar falha remota com YAML inválido.
- [ ] Confirmar bloqueio de merge.
- [ ] Obter revisão de outro integrante.
- [ ] Integrar ao develop.

## 10. Dependências e decisões pendentes

Dependência formal:

- Issue #7 — T03-infra.

Verificações adicionais:

- Integração futura da #12: existência de compose.sistema.yaml passará a ser obrigatória; não é pré-requisito da #16.
- Existência de keycloak/realm-argos.json.
- Existência de rabbitmq/definitions.json.
- Situação das entregas T02 e T08.
- Disponibilidade das ferramentas no runner.
- Permissões administrativas para configurar o Ruleset.

Não inventar o estado dessas entregas.

## 11. Registro de implementação e validação

### Ajuste complementar de 04/12/2026

A implementação inicial de 03/12/2026 falhava pela ausência de `compose.sistema.yaml`. O ajuste autorizado remove esse bloqueio apenas quando o arquivo também estiver ausente na base. A #12 continua responsável por criá-lo; nenhum Compose definitivo foi criado. O workflow preserva eventos, permissões, nomes, runner, checkout, ferramentas e as demais validações obrigatórias. A última etapa agora usa o SHA base exato, busca rasa e `git ls-tree` quando o arquivo estiver ausente. A execução Bash propaga erros de Git, Compose e jq, sem `continue-on-error` ou supressão de falhas.

Consulta de leitura à issue #16 em 04/12/2026 confirmou a referência ao Ruleset **`Git Flow: main e develop`**, substituindo a referência histórica a `protect-main-and-develop`. A API retornou ID `28764453`, ativo para `refs/heads/main` e `refs/heads/develop`, com PR, uma aprovação, descarte de aprovações antigas, resolução de discussões, bloqueio de exclusão e force-push. Existe bypass de administradores da organização somente via PR; não há status check obrigatório. Nenhuma configuração administrativa foi alterada. O README contém o procedimento para adicionar o check preservando as proteções.

| Item | Valor |
|---|---|
| Workflow | `.github/workflows/infra-ci.yml` — Infra CI |
| Nome do job / contexto esperado | `validate-infrastructure`; confirmar na execução remota |
| Ruleset | `Git Flow: main e develop` — ID `28764453` |
| Rastreabilidade | #16 / T40-infra → #7 / T03-infra → check obrigatório nas duas branches |
| Exceção temporária | #12 cria o Compose do sistema; após sua integração, exigir existência e retirar a exceção |
| Runner | `ubuntu-latest` |
| Ferramentas locais | Docker Compose v5.5.1; jq 1.8.1; Python 3 com PyYAML para o executor temporário |

### Resultados locais de 04/12/2026

O executor temporário `/tmp/test-t40-compose-ci.py` carrega o YAML do workflow e executa seus blocos `run` sem alterações, em ordem, usando `bash --noprofile --norc -e -o pipefail`, interrompendo no primeiro erro. Cada cenário usa um diretório temporário com cópias de `.env.example`, `compose.yaml` e dos dois JSONs, ambiente isolado e somente valores fictícios. A consulta de base usa Git real com um remoto local e árvores sintéticas, com e sem o arquivo, sem criar commits. A fixture válida do sistema contém somente um serviço com imagem de teste; não implementa a #12. Nenhum serviço ou contêiner é iniciado e o `.env` local não é utilizado.

Comando executado na raiz: `python3 /tmp/test-t40-compose-ci.py`. Retorno do executor: **0**, todos os resultados esperados confirmados. Logs por cenário e `results.json`: `/tmp/argos-t40-nsxlql45/` (evidências locais temporárias, não versionadas).

| ID / cenário | Resultado observado | Status |
|---|---|---|
| VT-001 / compose.yaml atual | saída 0 | PASS |
| VT-002 / sistema presente e válido, com e sem arquivo na base | saída 0 nos dois casos | PASS (fixture temporária) |
| VT-003 / realm atual | saída 0 | PASS |
| VT-004 / definições atuais | saída 0 | PASS |
| VT-005 / compose.yaml inválido | saída 1 na etapa do Compose principal | PASS |
| VT-006 / sistema presente e inválido, com e sem arquivo na base | saída 1 nos dois casos | PASS (fixture temporária) |
| VT-007 / realm inválido | saída 5 na etapa do realm | PASS |
| VT-008 / definições inválidas | saída 5 na etapa do RabbitMQ | PASS |
| VT-009 / POSTGRES_PASSWORD vazio em cópia de .env.example | saída 1 | PASS |
| VT-010 / compose.yaml ou cada JSON ausente | Compose saída 1; jq saída 2 para cada JSON | PASS |
| VT-015 / isolamento e credenciais no workflow | ambiente fictício, sem secrets ou leitura do .env local | PASS |
| VT-016 / ausência esperada do sistema na base e no PR | saída 0 e `::warning` explícito sobre a issue #12 | PASS |
| VT-017 / arquivo do sistema presente na base e removido no PR | saída 1 e `::error` explícito | PASS |
| VT-018 / SHA base inexistente no remoto de teste | saída 128 de Git, sem aviso de ausência aceita | PASS |
| Link quebrado para compose.sistema.yaml | saída 1 de Compose, sem aviso de ausência aceita | PASS |
| Todos os arquivos atualmente disponíveis | todas as etapas aprovadas; ausência do sistema aceita com aviso | PASS |
| Sintaxe e preservação do workflow | YAML lido, todos os blocos passam em `bash -n`; eventos, permissões e demais etapas idênticos ao HEAD | PASS |
| VT-011 a VT-014 / CI remoto e bloqueio de merge | não executados; exigem publicação e configuração humana | A EXECUTAR |

### Arquivos modificados

`.github/workflows/infra-ci.yml`, `README.md`, `docs/infra/specs/016-validacao-compose-ci.md` e a linha da #16 em `docs/infra/specs/README.md`.

### Pendências

Abrir PR para develop, confirmar ferramentas e contexto do check no runner, configurar `validate-infrastructure` como obrigatório no Ruleset `Git Flow: main e develop` por responsável humano, executar os testes remotos, obter revisão e integrar. Não houve commit, push, merge ou alteração do Ruleset. A ausência inicial do Compose do sistema não bloqueia mais a #16. Após integrar a #12, exigir a existência do arquivo, retirar a exceção temporária, confirmar composição e ambiente fictício e repetir VT-002 e VT-006 com cópia real. O bloqueio efetivo de push e merge permanece sem comprovação remota.

## 12. Definition of Done

- [ ] Workflow versionado no Git.
- [ ] Execução automática a cada PR.
- [ ] compose.yaml validado.
- [ ] compose.sistema.yaml validado quando presente; ausência temporária somente conforme RT-06.
- [ ] JSON do realm validado.
- [ ] definitions.json validado.
- [ ] YAML inválido provoca falha no CI.
- [ ] JSON inválido provoca falha na validação.
- [ ] Nenhuma credencial real exposta.
- [ ] README atualizado.
- [ ] Workflow verde no GitHub.
- [ ] Status check obrigatório na main.
- [ ] Status check obrigatório na develop.
- [ ] Merge com CI inválido bloqueado.
- [ ] Testes e análise estática aplicáveis aprovados.
- [ ] PR revisado por outra pessoa.
- [ ] PR integrado ao develop.

A implementação local do workflow não representa a conclusão integral da issue.

## 13. Referências

- Issue #16 — T40-infra.
- Issue #7 — T03-infra.
- Issue #12 — T34; criação futura de compose.sistema.yaml.
- Ruleset Git Flow: main e develop — https://github.com/Argos-Exam-Monitor-System/argos-infra/rules/28764453
- AGENTS.md.
- https://docs.github.com/en/actions
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- https://docs.docker.com/reference/cli/docker/compose/config/
- https://jqlang.org/manual/


## 14. Procedimentos atuais

Atualização T33 em 06/12/2026. Aprovação do escopo da T40 preservada; status de
implementação e índice passam a EM TESTES, pois CA-07 ainda carece de evidência.
PRs #35 e #49 já integraram workflow e obrigatoriedade da produção; não repetir
essas alterações. A consulta de leitura ao Ruleset 28764453 confirmou
`validate-infrastructure` obrigatório em `main` e `develop`, com GitHub Actions
(integração 15368). Não houve alteração administrativa nesta execução.

### Reprodução local das validações declarativas

```bash
bash --noprofile --norc -e -o pipefail <<'BASH'
docker compose version
jq --version
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=ci-only-fake-password docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
for required in keycloak/realms/argos-dev.json keycloak/realms/argos.json; do
  [ -f "$required" ] || { echo "::error file=$required::Realm obrigatório ausente."; exit 1; }
done
for realm in keycloak/realms/*.json; do
  jq -se 'length == 1 and (.[0] | type == "object")' "$realm" > /dev/null
done
jq -se 'length == 1 and (.[0] | type == "object")' rabbitmq/definitions.json > /dev/null
for required in compose.prod.yaml .env.prod.example; do
  [ -f "$required" ] || { echo "::error file=$required::Arquivo obrigatório ausente (T34, issue #12)."; exit 1; }
done
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet
BASH
```

O workflow também verifica `nginx -t` nas duas configurações, `bash -n`,
`shellcheck` e a preparação/runtime sintético T33. Para estes últimos, consultar
[tests/t33/README.md](../../../tests/t33/README.md). JSONs do provider são validados
além dos realms. O job mantém seu nome e possui timeout de 20 minutos.

### CA-07 — procedimento externo, sem merge

1. Em outro checkout, partir de `origin/develop` e criar uma branch exclusiva,
   por exemplo `test/t40-ca07-yaml-invalido`. Não usar a branch T33.
2. Nessa branch de ensaio, tornar **apenas** uma cópia versionada do Compose
   inválida (por exemplo `services: [invalid`), publicar e abrir PR para
   `develop`. O responsável humano faz commit/push/abertura; este trabalho não
   executa essas operações.
3. Aguardar `Infra CI / validate-infrastructure` falhar no Compose. Abrir a área
   de merge e registrar a mensagem de bloqueio **pelo check obrigatório**.
   Uma falta de aprovação, sozinha, não comprova CA-07. Não usar bypass nem
   clicar em merge. Repetir para `main` se necessário para a evidência.
4. Corrigir o arquivo somente na branch de ensaio, publicar e confirmar CI verde.
   Registrar URL do PR, SHA inválido/corrigido, execuções do Actions, nome do check
   e capturas sem dados sensíveis. Fechar o PR sem integrar a fixture inválida.
5. Guardar o resultado para T42. Até essa execução, CA-07 permanece A EXECUTAR.

Se o Ruleset mudar futuramente, um administrador deverá preservar as proteções
existentes e confirmar o contexto `validate-infrastructure`. A T33 não configura
Rulesets. Procedimentos antigos e consultas datadas na seção 11 são históricos.
