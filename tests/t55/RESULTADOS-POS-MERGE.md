# T55 — revalidação da resolução com develop

Data: 05/12/2026 (America/Fortaleza). Branch `feature/realms-dev-producao`.
HEAD original `fcb4d42f8c304adbef0618cf5285e990d60c9088`;
MERGE_HEAD `b064da198b828416f28cc2e770ada62c0fe472dc`.
Este relatório registra a resolução do merge já iniciado; o commit de merge
continua reservado ao responsável humano. Não houve outro merge, rebase ou publicação.

## Diagnóstico e conflitos

Lidos AGENTS.md atualizado, SPEC-029 aprovada, SPEC-006 e SPEC-016 atualizadas,
contrato de identidade e decisões, incluindo `PT-PD-14`, `0312-Q13`, `INF-I8`,
além de CT-098/099 do Plano v5.6. Inspecionados status, diff, índice e estágios
base/HEAD/develop dos dois arquivos em conflito.

- `.github/workflows/infra-ci.yml`: a T55 validava dois JSONs em caminhos antigos;
  a develop separou Compose base/dev/prod e passou a validar a pasta de realms.
  A resolução mantém a arquitetura e a varredura da develop, exigindo explicitamente
  os dois realms da T55 para que a remoção de apenas um também reprove o CI.
- `README.md`: preservados os comandos e a organização introduzidos na develop,
  junto da documentação T55 de tempos, importação, migração administrativa e testes.
  Corrigidos os exemplos T55 que validavam a base como se fosse desenvolvimento.

Da develop foram preservados integralmente Compose base e override, AGENTS.md,
contrato de identidade e decisões; também permanecem as atualizações de arquitetura,
serviços locais, SPEC-006, SPEC-016 e `.gitattributes`. Da T55 permanecem os conteúdos
exatos dos dois realms, migrador, testes e evidências anteriores. Comparações de
bytes contra HEAD/MERGE_HEAD confirmaram essas preservações.

## Estrutura e configuração atuais

```text
keycloak/
└── realms/
    ├── argos-dev.json
    └── argos.json
```

Os dois JSONs antigos foram eliminados como caminhos ativos; o de produção foi
movido, sem alteração de conteúdo. Referências antigas restantes são históricas:
SPEC-006/016, registro anterior da SPEC-029, RESULTADOS.md/evidencias.jsonl e o
`git show e2b2c30:keycloak/realm-argos.json` usado como base fixa da regressão.
Não há arquivos de realm duplicados.

| Item | Desenvolvimento | Produção |
| --- | --- | --- |
| Realm | argos-dev | argos |
| JSON | keycloak/realms/argos-dev.json | keycloak/realms/argos.json |
| Token argos-client | 18000 s | 18000 s |
| SSO Idle / Max | 18000 / 36000 s | 18000 / 36000 s |
| Dashboard | padrão global preservado, 300 s | padrão global preservado, 300 s |
| Usuários no JSON | seis fictícios | nenhum |
| Matrícula | matricula, String, access token | equivalente |
| Clients / PKCE | argos-client e argos-dashboard / S256 | equivalentes |
| Papéis | professor, coordenador, participante | equivalentes |
| Dashboard URLs | localhost:5173, /sessoes e /login | ARGOS_DASHBOARD_ORIGIN, HTTPS autorizada pendente T50 |

O contrato atualizado não especifica nome/tipo técnico diferente para a claim de
matrícula; preservada a representação da T02. O coordenador recebe também professor
por atribuição administrativa, conforme implementação aprovada da SPEC-006.
`PT-PD-14` determina 5 h de token/idle, mas não outro máximo SSO; os 36000 s vêm
da SPEC-029 aprovada. O limite de avaliação de 4 h é uma regra das aplicações.

`compose.yaml` permanece base sem portas, comando de desenvolvimento ou importação.
`compose.override.yaml` importa somente argos-dev em
`/opt/keycloak/data/import/argos-dev-realm.json`, com senha parametrizada e portas
loopback. Nenhum desses arquivos precisou de edição adicional: a configuração
recebida da develop já estava correta. Redes, volumes e bancos foram preservados.

`INF-I8`/SPEC-016 renomeiam o futuro compose.sistema.yaml para compose.prod.yaml,
complementar à base. Nenhum dos dois existe. A T55 prepara argos.json e sua
importação isolada; a #12/T34 ainda deverá montar esse arquivo como
`/opt/keycloak/data/import/argos-realm.json`, fornecer a origem HTTPS oficial e
integrar proxy/hostname. Não foi criado Compose de produção nem antecipada a T34.

`check_realms.py` e `runtime.py` usam os caminhos novos, inclusive fixtures de
expiração e usuários sintéticos. A regressão estática agora verifica base sem
portas/importação, seleção local explícita e automática e definições dos volumes.
O runtime registra o arquivo-fonte efetivamente montado em cada ambiente.

## CI e regressão local

Preservados `Infra CI`, job/check `validate-infrastructure`, runner, checkout,
`contents: read` e eventos `pull_request` opened/synchronize/reopened para main e
develop, sem filtros de caminho. Etapas validam:

1. compose.yaml isolado com .env.example.
2. Base + compose.override.yaml, com senha exclusivamente fictícia.
3. Existência de argos-dev.json e argos.json e validade de todos os JSONs da pasta,
   exigindo exatamente um objeto JSON em cada arquivo.
4. rabbitmq/definitions.json com o mesmo critério.
5. Base + compose.prod.yaml com .env.prod.example obrigatória, quando presente.
   Se ausente, busca o SHA base exato: aceita ausência nas duas árvores com aviso
   #12; remoção, erros de fetch/inspeção ou configuração inválida falham.
   São as regras T40-infra do antigo compose.sistema.yaml, sob o nome oficial novo.

O executor temporário `/tmp/argos-t55-check-ci-pos-merge.py` leu o YAML e executou
os blocos reais `run` com `bash --noprofile --norc -e -o pipefail`, em cópias
isoladas e com credenciais fictícias. Não iniciou serviços. Para a ausência
normal e SHA inexistente usou Git real com remoto local apontando para este
repositório, somente leitura no original. Os cenários de remoção de produção e
falha de inspeção usam fixtures explícitas de `git ls-tree`; não representam um
arquivo real de produção. Nenhum commit de teste foi criado.

Resultado: **26 cenários PASS**, saída 0 do executor. Inclui ambos os realms
inválidos, ausentes, vazios, raiz array e objetos múltiplos; JSON adicional
inválido; definitions inválido/ausente; base/override inválidos/ausentes; variável
obrigatória vazia; produção válida em fixture, inválida, sem .env.prod.example,
link quebrado, remoção e falhas de Git. YAML lido e todos os blocos passaram em
`bash -n`; eventos, permissões e identidade do check comparados à develop.
Evidência: [ci-pos-merge.jsonl](ci-pos-merge.jsonl), 27 registros incluindo resumo.
Validação local não equivale à execução remota do GitHub Actions.

## Comandos executados

```bash
python3 tests/t55/check_realms.py
jq -se 'length == 1 and (.[0] | type == "object")' keycloak/realms/argos-dev.json >/dev/null
jq -se 'length == 1 and (.[0] | type == "object")' keycloak/realms/argos.json >/dev/null
jq -se 'length == 1 and (.[0] | type == "object")' rabbitmq/definitions.json >/dev/null
docker compose config --quiet
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=t55-fake docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=t55-fake docker compose --env-file .env.example config --quiet
python3 /tmp/argos-t55-check-ci-pos-merge.py
python3 tests/t55/runtime.py
python3 /tmp/argos-t55-runtime-subnets.py
sh -n postgres/init-keycloak-db.sh
git diff --check
git diff --cached --check
git diff --name-only --diff-filter=U
```

Testes estáticos: **5/5 OK**. JSONs, três formas de validar Compose com exemplos,
Compose local com .env sem imprimir valores e sintaxe do script PostgreSQL:
**saída 0**. Sintaxe Python conferida sem gerar bytecode. Uma asserção adicionada
foi corrigida durante a preparação: Compose renderiza comando ausente como null;
a versão final confere esse valor sem exigir ausência da chave JSON.

## Runtime após a resolução

A primeira execução direta de `python3 tests/t55/runtime.py` terminou **FAIL,
saída 1**, preservada em
[evidencias-pos-merge-tentativa-1.jsonl](evidencias-pos-merge-tentativa-1.jsonl).
Importou o dev no projeto `argos-t55-argos-dev-f97f23e8`, mas o segundo projeto
`argos-t55-argos-4b083777` não conseguiu criar rede. O diagnóstico confirmou
`all predefined address pools have been fully subnetted`: os pools automáticos
Docker estavam esgotados. Uma criação diagnóstica `argos-t55-argos-aec95fa0`
confirmou o mesmo erro antes de criar contêineres.

Para completar a verificação sem excluir recursos existentes, o runner temporário
`/tmp/argos-t55-runtime-subnets.py` executa o runtime.py real via runpy, acrescentando
somente `-f` para overrides temporários de IPAM. Confere ausência de sobreposição
com redes Docker e rotas locais, usando `10.254.55.0/24` e `10.254.56.0/24` nesta
execução. Nenhuma asserção, prazo, fluxo de login, arquivo de realm ou serviço é
substituído. Os overrides estão fora do repositório; não alteram a arquitetura
base/dev. As redes preexistentes não foram removidas. Em outra execução é preciso
reavaliar sub-redes livres; não reutilizar estes valores indiscriminadamente.

O resultado dessa repetição está registrado separadamente em
[evidencias-pos-merge.jsonl](evidencias-pos-merge.jsonl).

**PASS na suíte rápida com override temporário de rede, código 0**, com 35 registros
(incluindo o registro de sub-redes). Projetos `argos-t55-argos-dev-84870b62` e
`argos-t55-argos-b220f344`, parados ao terminar, com volumes preservados.

| Verificação repetida | Resultado |
| --- | --- |
| Caminhos-fonte efetivos | keycloak/realms/argos-dev.json e keycloak/realms/argos.json |
| Importação exclusiva | master + realm esperado, sem cruzamento |
| Usuários iniciais | dev 6 / produção 0, antes da fixture |
| SSO via Admin API | Idle 18000 / Max 36000; limites de client herdados |
| Tokens reais do cliente | exp - iat 18000 em ambos os realms |
| Dashboard | exp - iat 300 em ambos os realms |
| Claims | matrícula string, papéis e mappers equivalentes |
| PKCE e redirects | pedidos sem PKCE, plain, verifier incorreto e retorno externo rejeitados |
| URLs produção | placeholder resolvido para fixture HTTPS .invalid; domínio real ainda pendente |
| Migração existente | dry-run, bloqueio de override curto, aplicação idempotente, dados e sessão preservados |
| Reinicialização | configuração, usuários e marcador administrativo preservados |
| CT-098 infraestrutura | PASS: Keycloak indisponível, JWT válido offline e adulteração rejeitada |
| CT-099 expiração complementar | PASS: token de fixture 3 s expirou, rejeição local e UserInfo HTTP 401 |
| CT-099 inatividade >30 min | A EXECUTAR; não repetido |

A primeira execução direta continua FAIL por falta de pool; a repetição PASS
usa rede explícita e não apaga nem substitui aquela evidência.

## Casos oficiais, issue #29 e limitações

CT-098/099 seguem o registro oficial de decisões de 03/12, que prevalece sobre
as propostas antigas ainda marcadas como pendentes no Plano v5.6. A cobertura
isolada não prova monitoramento contínuo, fila local, bandeja ou ausência de perda
de eventos nas aplicações. A issue #29 continua **EM TESTES**, sem aprovação
integral da entrega.

- **CT-098 integral: BLOCKED**, dependente do cenário integrado com aplicações/SUAP.
- **CT-099 integral: BLOCKED**, dependente da integração e do teste temporal.
- **CT-099 inatividade: A EXECUTAR**. Não foi executado após a resolução o comando
  `python3 tests/t55/runtime.py --idle-seconds 1860`. Não há nova evidência de
  ociosidade superior a 30 minutos ou refresh após esse intervalo.
- Origem pública HTTPS autorizada: **BLOCKED/T50**; preservada parametrização sem
  domínio inventado ou wildcard global.
- Integração no Compose definitivo: **BLOCKED/#12/T34**. Importação isolada não a conclui.
- CI remoto, Ruleset/check obrigatório, revisão humana e integração: **A EXECUTAR**.
- Regressão operacional completa de RabbitMQ, MinIO e aplicações: não executada;
  configuração, definitions e script de banco foram verificados.

[RESULTADOS.md](RESULTADOS.md) e [evidencias.jsonl](evidencias.jsonl) permanecem
idênticos ao HEAD anterior à resolução. Os resultados históricos da SPEC-029
estão identificados como anteriores; a seção 11.1 e o roteiro descrevem o estado
atual. Não houve reclassificação retroativa de testes.

## Preparação e finalização manual

Os arquivos resolvidos e as adaptações estão preparados com `git add`.
`git diff --name-only --diff-filter=U` não retorna arquivos. Os comandos
`git diff --check` e `git diff --cached --check` terminam com saída 0.
O merge permanece em andamento, sem commit. Arquivos .env reais não foram
adicionados; somente exemplos já versionados foram usados para os testes de CI.

Após revisar o conteúdo preparado no índice, na raiz de argos-infra:

```bash
git diff --cached --stat
git diff --cached --check
git diff --name-only --diff-filter=U
git commit
git status
```

`git commit` finaliza o merge já aberto. Nenhum commit, push, force-push, rebase,
novo merge, remoção de volume/imagem ou atualização de realm habitual foi executado.
