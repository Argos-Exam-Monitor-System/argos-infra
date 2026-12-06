# T55 / issue #29 — evidências para revisão e T42

Data: 05/12/2026. Branch `feature/realms-dev-producao`; destino futuro `develop`.
Sem commit, push, merge, alteração de regras do GitHub ou aplicação no ambiente habitual.

## Diagnóstico e fontes

Git começou limpo no commit `e2b2c30`, na branch solicitada. Lidos integralmente
AGENTS.md, SPEC-029 (APROVADA), SPEC-006, contrato de identidade e registro de
decisões; consultados CT-098/099 do Plano v5.6 e o workflow T40-infra integrado.
As descrições oficiais foram consultadas com:

```bash
gh issue view 29 --repo Argos-Exam-Monitor-System/argos-infra --json number,title,body,state
gh issue view 6 --repo Argos-Exam-Monitor-System/argos-infra --json number,title,body,state
```

A #29 está OPEN e depende da #6, CLOSED. O comando destrutivo histórico citado
pela #6 não foi executado. Os documentos unificados estão disponíveis;
não houve necessidade de inferir seu conteúdo.

Antes: somente `argos-dev`, seis contas fictícias, dois clients públicos com
Authorization Code/S256; Implicit/Direct Access Grants/service accounts desligados;
nenhum lifespan específico, nenhum timeout SSO explícito. A importação padrão do
26.0.7 usa access token global de 300 s, SSO Idle de 1800 s e Max de 36000 s.
O caminho e a montagem de desenvolvimento foram preservados.

A versão efetiva foi confirmada em contêiner isolado com
`/opt/keycloak/bin/kc.sh --version`: **Keycloak 26.0.7**, JVM 21.0.5. A imagem
local é `sha256:4388e2379b7e870a447adbe7b80bd61f5fbf04e925832b19669fda4957f05a81`.
Não houve atualização de imagem ou de outros serviços.

`PT-PD-14` confirma token e idle de 5 h; `0312-Q13` separa `argos-dev`/`argos`.
Max de 36000 segue a SPEC-029 aprovada e o pedido; o registro atual não estabelece
outra duração máxima SSO. O limite de 4 h de uma avaliação é outro conceito,
controlado nas aplicações. `INF-I2/I3` determinam domínio único, dashboard `/`,
Keycloak `/auth`; o domínio definitivo não está definido (T50).

O contrato confirma identificação pela matrícula, mas não explicita nome/tipo
da claim. Preservados e testados os mappers da T02: `matricula`/String, somente
access token, e papéis em `realm_access.roles`. Não foi inventada uma atualização
do contrato. A herança do coordenador continua por atribuição dos dois papéis,
sem criar um papel composto.

## Configuração e arquivos

| Campo | argos-dev | argos |
| --- | --- | --- |
| JSON | `keycloak/realm-argos.json` | `keycloak/argos-realm.json` |
| Habilitado / registro livre | true / false | true / false |
| Client access token | 18000 s | 18000 s |
| Dashboard access token | padrão preservado, 300 s | padrão preservado, 300 s |
| SSO Idle / Max | 18000 / 36000 s | 18000 / 36000 s |
| Client Session Idle / Max inicial | 0 / 0, herdados | 0 / 0, herdados |
| Clients | argos-client, argos-dashboard | equivalentes |
| Papéis funcionais | professor, coordenador, participante | equivalentes |
| Mapper | matricula, oidc-usermodel-attribute-mapper | equivalente, exceto ID gerado |
| Usuários no JSON | seis fictícios preservados | ausentes |
| Dashboard | localhost:5173, /sessoes e /login | `${ARGOS_DASHBOARD_ORIGIN}`, /sessoes e /login |
| Loopback desktop | http://127.0.0.1/* | preservado |

O único wildcard é o loopback desktop já aprovado. Produção não copia senhas,
secrets, chaves privadas, usuários, URLs locais da dashboard ou federação.
Redirects e logout usam caminhos restritos e Web Origins usa somente a origem.
O teste confirma substituição efetiva do placeholder pelo Keycloak; a fixture
HTTPS `.invalid` não é um domínio oficial. A origem real depende da T50.

Modificados: JSON dev (somente três campos), `.github/workflows/infra-ci.yml`
(somente extensão da etapa JSON), README, SPEC-029, índice das specs e referência
de evolução na SPEC-006, sem reescrever suas evidências históricas.
Criados: JSON de produção, `tools/keycloak_t55_update.py`,
`tests/compose.t55-isolated.yaml`, `tests/t55/check_realms.py`, `runtime.py`,
`README.md`, este relatório e as evidências JSONL.

`compose.yaml` não foi modificado: continua importando somente o JSON dev.
`compose.sistema.yaml` não existe; não foi criado nem executado. A importação
de produção foi feita no Compose **independente de teste**, não no Compose
definitivo da T34. Não declarar CA-07/DoD de produção implantada como atendidos.

## Execução e evidências

Comandos e resultados observados estão registrados abaixo. O
[roteiro](README.md) traz pré-requisitos, detalhes, painel, JWT e resultados
esperados. A saída JSONL preserva apenas dados fictícios e resultados sem segredos.

```bash
python3 tests/t55/check_realms.py
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=t55-fake docker compose --env-file .env.example -f compose.yaml config --quiet
python3 tests/t55/runtime.py
git diff --check
sh -n postgres/init-keycloak-db.sh
```

Resultado final: **PASS na suíte rápida, código 0**. Saída original em
[evidencias.jsonl](evidencias.jsonl), com 34 registros sem tokens, authorization
codes, refresh tokens ou senhas. Projetos finais:
`argos-t55-argos-dev-74bea618` e `argos-t55-argos-27af3c78`.
Ambos foram parados; volumes e redes preservados. O ambiente habitual não foi
iniciado, atualizado ou parado pelo executor.

| Verificação | Esperado | Observado |
| --- | --- | --- |
| Importação inicial | só master + realm escolhido | PASS nos dois projetos; sem cruzamento |
| Usuários iniciais | dev 6 / produção 0 | 6 / 0, antes da fixture de produção |
| Token cliente dev | exp - iat 18000 | iat 1796491458, exp 1796509458; assinatura/claims PASS |
| Token cliente produção | exp - iat 18000 | iat 1796491462, exp 1796509462; assinatura/claims PASS |
| Dashboard dev e produção | 300 s | 1796491760 - 1796491460 = 300; 1796491762 - 1796491462 = 300 |
| Matrícula e papéis | string e perfis esperados | seis perfis dev e fixture de produção verificados |
| Atualização existente | preservar dados e sessão | dry-run e aplicação idempotente PASS nos dois realms; sessão renovou com mesmo sid |
| Reinicialização | preservar configurações/dados | PASS nos dois realms; marcador fora do JSON preservado |
| CT-098 infra | validar offline durante parada | PASS, JWKS prévio, assinatura e exp válidos; adulteração recusada |
| Expiração complementar | recusar token realmente expirado | PASS local e UserInfo 401; realm descartável com 3 s |
| Inatividade >30 min | aguardar >1800 s e renovar | A EXECUTAR; não foi executado o intervalo temporal |

O teste estático passou (5 testes). O Compose principal e a sintaxe dos scripts
passaram. A etapa JSON real do workflow foi executada em cópias temporárias,
com `bash --noprofile --norc -e -o pipefail`: dois JSONs válidos saíram 0;
dev/prod inválidos saíram 5; dev/prod ausentes saíram 2; produção com raiz array
saiu 1. Todos os resultados esperados foram confirmados. Não foi criado workflow
concorrente e nenhuma alteração administrativa do GitHub foi feita.

As guardas do executor rejeitaram intervalo de 1800 s, origem HTTP, barra final
e wildcard (código 2 antes de iniciar Docker). Regressão compara o dev ao commit
anterior à T55; a seleção de importação é conferida no Compose real renderizado.
Os demais serviços não foram iniciados: não há evidência de regressão operacional
integral de RabbitMQ, MinIO ou dos componentes ARGOS.

Durante a preparação do executor foram corrigidos: comparação de redirects como
lista ordenada (a API usa conjunto), cookies Secure em contexto loopback do
navegador, criação da fixture com atributo não gerenciado via importação parcial
e simulação de herança em PUT de client (omitir atributo não o remove).
Também foi ajustada a redescoberta da porta dinâmica após reiniciar: o Docker
realocou a porta publicada e a espera na porta anterior não comprovava o reinício.
Essas execuções intermediárias terminaram FAIL e pararam seus projetos; os
volumes foram preservados. Não foram tratadas como PASS da suíte completa.
Nenhuma dessas correções relaxa a autenticação nos realms definitivos.

## Casos oficiais e T42

| Caso | Parte coberta pela T55 | Resultado da parte | Status integral |
| --- | --- | --- | --- |
| CT-098 | Token 5 h emitido antes de parada isolada, JWKS prévio e assinatura/claims/exp offline | PASS, registro CT-098-infra no JSONL | BLOCKED — componentes reais, SUAP, fila e aviso não exercitados |
| CT-099 | Token 5 h, dashboard 300 s, PKCE, rejeição real de expirado em fixture 3 s | PASS parcial; CT-099-expiracao-complementar no JSONL | BLOCKED — inatividade e integração pendentes |
| CT-099 / inatividade | Script reproduzível pronto; execução >30 min e refresh posterior | A EXECUTAR | A EXECUTAR na infraestrutura |

O Plano v5.6 ainda contém o texto histórico de PD-14 pendente. Prevalece o
registro atualizado: se expirar e não renovar, monitoramento continua, eventos
ficam na fila local e a bandeja pede login. Esses componentes, SUAP, aviso de
indisponibilidade e ausência de perda de eventos não foram exercitados aqui;
o cenário integrado de cada CT não pode ser marcado PASS pela infraestrutura.

## Comparação com todos os itens da issue #29

| Item oficial | Evidência / situação |
| --- | --- |
| Token argos-client 5 h | JSON específico e emissão real nos dois realms |
| SSO idle 5 h e máximo >=5 h | 18000/36000 na Admin API; limites client herdados |
| argos sem usuários de teste | Importação inicial vazia, antes de qualquer fixture |
| URLs públicas da dashboard | Parametrização resolvida; origem definitiva pendente T50 |
| argos-dev só no Compose local | Montagem única preservada e ausência cruzada no teste |
| Mesmos papéis, clients e mapper | Comparação estática e administrativa; claims emitidas |
| README por ambiente | Atualizado, com integração T34 explicitamente pendente |
| CT-098, parte validade | Evidência específica de infraestrutura; cenário integrado pendente |
| CT-099 | Expiração complementar e script longo; inatividade e integração pendentes |
| Compose do zero / exp 5 h | Projetos novos, redes/volumes próprios, exp/iat conferidos |
| Sessão parada >30 min | A EXECUTAR; sem encurtar o intervalo |
| Importar no Compose do sistema | BLOCKED — arquivo ainda ausente, responsabilidade T34 |
| PR revisado e integrado develop | A EXECUTAR — nenhuma publicação automática |
| T33 / T34 fora do escopo | Sem federação, deploy, proxy ou mudanças nas aplicações |

## Pendências e proposta de PR

Executar o teste temporal, integrar seleção de produção quando a T34 criar o
Compose definitivo, definir origem pública com a T50, executar cenários integrados
com aplicações/SUAP, confirmar CI remoto e obter revisão antes do merge.
O contrato técnico definitivo de matrícula e o provisionamento/perfil da T33
precisam considerar que Users REST do 26.0.7 descarta atributos não gerenciados
no perfil padrão; o mapper já existente foi preservado, não ampliado nesta T55.

Comando temporal exato (esperado >1800 s, token original válido e refresh PASS):

```bash
python3 tests/t55/runtime.py --idle-seconds 1860
```

Commit sugerido: `feat: configurar tokens de cinco horas e realm de produção`.

Título de PR: `[Feature] Configurar validade dos tokens e realm de produção`.

Descrição proposta:

> Configura o argos-client para tokens de 18000 s e SSO Idle/Max de 18000/36000 s,
> preservando os 300 s da dashboard e os contratos existentes de autenticação.
> Adiciona realm argos sem usuários, URLs HTTPS parametrizadas, migrador
> administrativo e testes isolados de importação, PKCE, tokens, preservação,
> indisponibilidade e expiração. Amplia apenas a validação JSON no Infra CI.
>
> Validação: testes estáticos e suíte isolada conforme tests/t55/RESULTADOS.md.
> Pendentes: execução >30 min, origem T50, Compose definitivo T34, CTs integrados,
> CI remoto e revisão humana. Não inclui federação, deploy ou mudanças nas aplicações.
