# SPEC-016 — Validação do Compose no CI

## Metadados

| Campo | Valor |
|---|---|
| Repositório | argos-infra |
| Issue | #16 |
| Tarefa | T40-infra |
| Tipo | Feature |
| Status | APROVADA |
| Versão | 1.0 |
| Responsável | @vix-git |
| Sprint | Sprint 5 |
| Estimativa | 1 SP |
| Dificuldade | Baixa |
| Frente | Qualidade |
| Dependência | #7 — T03-infra |
| Branch | feature/validacao-compose-ci |
| Branch de destino | develop |

Issue oficial: https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16

## 1. Contexto

O repositório argos-infra contém os arquivos responsáveis pelo provisionamento da infraestrutura do ARGOS.

As configurações do Docker Compose, do realm do Keycloak e das definições do RabbitMQ precisam ser verificadas automaticamente antes da integração de alterações.

A T03-infra estabeleceu a proteção das branches main e develop, deixando a obrigatoriedade das verificações de CI para a T40-infra.

## 2. Objetivo

Implementar um workflow de integração contínua utilizando GitHub Actions para validar os arquivos de infraestrutura a cada Pull Request, impedindo a integração de configurações inválidas nas branches protegidas.

## 3. Escopo

- Criar ou adaptar um workflow do GitHub Actions.
- Validar `compose.yaml` utilizando `docker compose config`.
- Validar `compose.sistema.yaml` utilizando `docker compose config`.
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
| Issue #7 / T03-infra | Proteção das branches |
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

### RT-06 — Validação do compose.sistema.yaml

Executar a validação do arquivo `compose.sistema.yaml`.

Inspecionar previamente se esse arquivo é independente ou complementar ao `compose.yaml`.

Caso seja independente:

```bash
docker compose -f compose.sistema.yaml config --quiet
```

Caso seja um arquivo complementar:

```bash
docker compose -f compose.yaml \
  -f compose.sistema.yaml config --quiet
```

Utilizar a forma de composição oficialmente adotada pelo projeto.

Não modificar a estrutura do Compose apenas para permitir uma validação isolada artificial.

Caso o arquivo ainda não exista, registrar a pendência e não criar um Compose vazio ou fictício.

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
- Validações condicionais que silenciem arquivos ausentes.
- Configurações que permitam aprovação artificial do workflow.

As etapas deverão possuir nomes claros para identificar qual arquivo apresentou problemas.

### RT-10 — Proteção das branches

Identificar o status check efetivamente publicado pelo GitHub Actions.

Documentar como torná-lo obrigatório nas branches main e develop, utilizando as regras estabelecidas na T03-infra.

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
| VT-010 | Omitir arquivo obrigatório | Rejeitado |
| VT-011 | Abrir PR com arquivos válidos | CI verde |
| VT-012 | Abrir PR com YAML inválido | CI vermelho |
| VT-013 | Verificar bloqueio de merge | Merge impedido |
| VT-014 | Corrigir arquivo inválido | CI verde novamente |
| VT-015 | Revisar exposição de credenciais | Nenhum segredo real |

Os identificadores VT pertencem exclusivamente a esta especificação.

Executar os testes negativos locais utilizando cópias temporárias dos arquivos.

Não deixar arquivos intencionalmente inválidos na implementação final.

O teste remoto com YAML inválido deverá ser realizado em um PR de teste controlado, sem integrar a alteração inválida.

## 9. Plano de implementação

- [ ] Ler AGENTS.md.
- [ ] Conferir a descrição original da issue #16.
- [ ] Verificar a entrega da issue #7.
- [ ] Inspecionar os dois arquivos Compose.
- [ ] Inspecionar os arquivos JSON.
- [ ] Identificar variáveis de ambiente obrigatórias.
- [ ] Inspecionar workflows existentes.
- [ ] Criar ou adaptar o workflow.
- [ ] Configurar ambiente fictício de validação.
- [ ] Implementar validação do Compose principal.
- [ ] Implementar validação do Compose do sistema.
- [ ] Implementar validação JSON do Keycloak.
- [ ] Implementar validação JSON do RabbitMQ.
- [ ] Executar testes positivos locais.
- [ ] Executar testes negativos locais.
- [ ] Atualizar README.
- [ ] Registrar resultados na SPEC-016.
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

- Existência de compose.sistema.yaml.
- Existência de keycloak/realm-argos.json.
- Existência de rabbitmq/definitions.json.
- Situação das entregas T02 e T08.
- Disponibilidade das ferramentas no runner.
- Permissões administrativas para configurar o Ruleset.

Não inventar o estado dessas entregas.

## 11. Registro de implementação e validação

| Item | Valor |
|---|---|
| Workflow | A definir |
| Nome do job | A definir |
| Status check | A confirmar no GitHub |
| Runner | A definir |
| Versão Docker Compose | A verificar |
| Validador JSON | A definir |

### Resultados

Registrar individualmente VT-001 a VT-015, incluindo comando, resultado esperado, resultado observado, evidência e status.

Status permitidos:

- PASS
- FAIL
- BLOCKED
- A EXECUTAR

Não registrar PASS para testes remotos não realizados.

### Arquivos modificados

A preencher durante a implementação.

### Pendências

A preencher durante a implementação.

## 12. Definition of Done

- [ ] Workflow versionado no Git.
- [ ] Execução automática a cada PR.
- [ ] compose.yaml validado.
- [ ] compose.sistema.yaml validado.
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
- AGENTS.md.
- https://docs.github.com/en/actions
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- https://docs.docker.com/reference/cli/docker/compose/config/
- https://jqlang.org/manual/