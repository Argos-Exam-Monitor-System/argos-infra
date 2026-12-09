> Registro histórico da consolidação anterior ao perfil com email vazio.
> Estado atual: RELATORIO.md e REVISAO-NATIVA.md. Não promover a SPI 1.0.2 como
> compatível com a nova política de email sem a revisão/aprovação descrita ali.

# T33 / issue #14 — Relatório para revisão

06/12/2026, `feature/federacao-keycloak-suap` → `develop`.
**Componentes técnicos preparados para homologação; candidato /api/rh/eu/,
scopes identificacao email e SPI 1.0.2. Instalação de produção OFF.** Nenhum commit,
push, merge, deploy, ativação de produção, alteração no SUAP ou administração GitHub.

## O que mudou na continuação

O formulário confirmado pelo responsável resolveu a existência do cadastro ARGOS
ativo, Confidential/Authorization Code, **No OIDC support** e callback exato.
Não é necessário cadastrar outra aplicação nem aguardar OIDC. O formulário não
exibe escopos; sua autorização e o contrato do perfil continuam sem confirmação.

Foi implementada a solução mínima: broker OAuth2 nativo 26.8.2 para Code/state,
mapper Java `argos-suap-profile-v1` para validação/importação/sincronização e
protocol mapper existente para emitir `matricula`. Não se implementou outro broker
nem se modificou código interno do Keycloak. A imagem de produção incorpora
somente o JAR próprio, compilado com Java 21, dependências/plugins fixos e bases
Maven/Keycloak por digest. Fonte, build, manutenção e riscos em
`../../keycloak/suap-mapper/README.md` (removido; referência histórica).

A política de vínculo simultâneo foi respondida: **a instituição deverá indicar
o vínculo de atuação**. A SPI usa exclusivamente essa indicação no perfil
institucional; sem seleção válida não concede papel automático. O campo e as
enumerações reais ainda precisam de confirmação. A atuação não vem do cliente.
Aluno→participante e servidor→professor usam grupos reservados da federação;
mudanças removem somente essas associações. Grants administrativos diretos e
outros grupos são preservados; coordenador continua exclusivamente administrativo.

## Itens solicitados e estado atual

| # | Item | Resultado / evidência |
| --- | --- | --- |
| 1 | Dependências | #6, #10, #12, #29 e #16 consultadas anteriormente via gh: CLOSED; #14 OPEN. Cadastro ativo confirmado pelo responsável. Não equivale à conclusão da federação. |
| 2 | Matriz anterior | [AUDITORIA.md](AUDITORIA.md), com matriz inicial e adendos preservados por etapa. |
| 3 | Resolvido pelos colegas | T02/clients/roles/matrícula; T55/realms/tempos; T34/Compose prod/proxy/HTTPS; PR #49/produção obrigatória no CI. Não refeitos. |
| 4 | Resolvido aqui | Plano B administrativo, perfil protegido antes do upgrade, fluxos sem senha local, SPI de identidade/vínculo, imagem/build, instalação idempotente OFF, ativação separada com preflight, coletor local Code/state, testes/limpeza e documentação T40. |
| 5 | Pendências | Homologação: aceitação OAuth2 no perfil candidato, escopos concedidos, método post/basic, semântica/estabilidade de identificacao e valores reais de vínculo/atuação; login real, transição de sessões, aplicações/Insomnia, CI remoto, revisão e PR. Callback, OIDC, estrutura documentada e componentes de mapeamento deixaram de ser pendências de desenvolvimento. |
| 6 | Versões | Base/dev 26.0.7 preservados. Produção constrói argos-keycloak:26.8.2-t33.3 sobre 26.8.2 por digest; Java 21/Maven 3.9.12. Migração no mesmo banco exclusivo testada. Nenhum servidor atualizado; versão efetiva do servidor não consultada administrativamente. |
| 7 | Protocolo | ARGOS ativo, Confidential / Authorization Code / No OIDC support, confirmado no formulário pelo responsável. Método de autenticação do cliente no token endpoint ainda pendente. |
| 8 | Endpoints/escopos | Candidatos adotados: /o/authorize/, /o/token/, /api/rh/eu/ sem parâmetros e scopes identificacao email. Estrutura Swagger/OAuth2TokenAuth documentada; aceitação/escopos a comprovar no Code real. /api/eu/ é referência legada, não o candidato atual; documentos_pessoais não solicitado. [Pesquisa e coletor](CONTRATO-SUAP.md). |
| 9 | Realms | argos.json e argos-dev.json originais T55 preservados: produção sem usuários e dev com seis fixtures. Patches não são realms; importação não configura federação sozinha. |
| 10 | Identity Provider | suap / SUAP / oauth2; Enabled=false, TrustEmail=false, StoreToken=false, sem read-token role. Aplicação administrativa somente em argos. Ativação institucional não executada. |
| 11 | Mapeadores | Nativo para OAuth/ID/nomes parciais/email; SPI oficial para matrícula/vínculo/grupos e nome integral protegido; mapper nativo de token suap_nome→name. 9 testes Java; sem broker próprio ou OIDC mapper incompatível. |
| 12 | Identidade | Mesmo alias+ID/sub nos logins sintéticos; matrícula String com zeros iniciais; nome/e-mail sincronizados. Conflitos de ID/matrícula/email/username e campos obrigatórios inválidos recusados. Sem associação automática por e-mail. Estabilidade institucional do ID exige confirmação externa. |
| 13 | Papéis | Aluno→participante, servidor→professor; desconhecido/ausente sem auto grant. Mudanças sincronizam somente grupos reservados. Múltiplos: atuação institucional válida; sem indicação não concede. Campos de roles/parâmetros do cliente ignorados. Coordenador+professor administrativos preservados. PASS sintético, contrato IFRN pendente. |
| 14 | Credenciais | SUAP_* privados, arquivo 600 ou ambiente; leitura literal sem shell. Nada real no Git, clients públicos, argumentos ou evidências. Secret do IdP fica na configuração/banco administrativo Keycloak; não se afirma criptografia/cofre. |
| 15 | Callback | Confirmado no formulário: https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint. Coletor usa exatamente essa URI, com resolução apenas local em VM autorizada/TLS confiável; produção não recebe o callback do ensaio. |
| 16 | Issuer | https://argos.murlok.dev/auth/realms/argos; discovery público retornou 200 na etapa anterior. Tokens sintéticos usam issuer loopback com /auth. |
| 17 | Proxy | T34 preservada: TLS/xforwarded e /auth. Dois nginx -t anteriores aprovados com certificado sintético. PR #50/túnel administrativo não alterado. |
| 18 | Regressões T02/T55 | PASS na nova imagem com SPI; baseline oficial 26.0.7 e candidata oficial 26.8.2 anteriores preservadas. PKCE, claims, tempos, restart, atualização/preservação e expiração. Ociosidade de 31 min A EXECUTAR; CT-098/099 integrados BLOCKED. |
| 19 | T40 | Produção obrigatória/exceção removida pelo PR #49 preservadas; mesmo validate-infrastructure, timeout 20 min, README objetivo e status EM TESTES. CI agora constrói/testa SPI e regressão T55. Ruleset apenas lido; CA-07 remoto A EXECUTAR em branch/PR separados. |
| 20 | Testes executados | 8 preparação, 15 contrato/coletor/isolamento, 5 regressão estática e 9 Java; build reproduzível; Keycloak real com OAuth2 sintético + T55 na imagem SPI. Ver [RESULTADOS.md](RESULTADOS.md) e evidências. Coletor TLS testado localmente com troca/perfil simulados, sem SUAP real. |
| 21 | Casos oficiais | CT-001, CT-003, CT-005 e TRN-05 continuam BLOCKED; tabela abaixo. |
| 22 | Plano A / B | A: solução técnica implementada/testada, pendente contrato institucional e ensaios reais. B: preservado/OFF e demonstração em argos-dev. Aplicar browser flow com provider OFF bloqueia novos logins, sem fallback local. |
| 23 | Comandos exatos | [HOMOLOGACAO](HOMOLOGACAO.md): 19 etapas executáveis; [README](README.md#validação-local-sem-credenciais-reais): build, estáticos, runtime e regressão; [CONTRATO-SUAP](CONTRATO-SUAP.md): coleta real controlada, instalação e ativação posterior. |
| 24 | Resultados esperados | README identifica PASS técnico, BLOCKED oficial/ativação e retorno 1 da falha controlada. Insomnia descreve assinatura/claims e respostas 401/403/200/201/422. Procedimento real ainda não executado. |
| 25 | Responsável / equipe | Obter contrato mínimo com a instituição, executar coleta controlada sem compartilhar credenciais/PII, revisar esquema/fixture e SPI; formalizar política nos documentos oficiais em PR próprio, conforme AGENTS; planejar transição; autorizar ativação e executar casos reais. Não há nova precedência de vínculos a escolher. |
| 26 | Servidor | Backup/restore isolado, manutenção, perfil antes do upgrade, build da imagem revisada, recriar só Keycloak, preparar Plano B e instalar mapper OFF. Ativação posterior separada exige contrato/evidências/autorização/flag privada; tratar sessões/JWT antigos. Rollback exige dump+imagem compatíveis, sem apagar realm/volumes. |
| 27 | Arquivos | Todos em argos-infra, lista abaixo. Outros repositórios somente leitura; docs/project não modificados. |
| 28 | Commit/PR sugeridos | Commit: feat: implementar mapper complementar suap e validacao de contrato. PR para develop: [Feature] Implementar federação OAuth2 SUAP com mapper complementar e ativação controlada. Não afirmar login institucional concluído. Nenhuma operação Git remota realizada. |

## Evidências atuais da consolidação

[consolidacao-evidencias.jsonl](consolidacao-evidencias.jsonl): T33 PASS em t33.3,
perfil /api/rh/eu/ sintético, primeiro/segundo login, matrícula textual, nomes
parciais separados e nome integral com nomes do meio, mudança/preservação de
papéis, conflitos, dados extras, flows, tempos e idempotência/limpeza.
[consolidacao-t55.jsonl](consolidacao-t55.jsonl): T55 PASS na imagem final, sem
simular ociosidade de 31 min nem aprovar CT-098/099 integrados.
[consolidacao-build-final.json](consolidacao-build-final.json): 9 testes Java,
dois builds limpos idênticos e hash conferido no JAR da imagem final.
[consolidacao-homologacao.jsonl](consolidacao-homologacao.jsonl): instalação OFF,
TLS verificado, issuer exato, realm vazio e cleanup PASS, sem SUAP real.
[consolidacao-homologacao-falha.jsonl](consolidacao-homologacao-falha.jsonl): SAN
inválido recusado, retorno 1 esperado e cleanup PASS na imagem intermediária.

[consolidacao-tentativas.jsonl](consolidacao-tentativas.jsonl) preserva a falha
intermediária: a expectativa do teste omitia participante quando coexistia com
professor/coordenador administrativos. Corrigida a expectativa, mantendo a regra
de preservar grants administrativos. Nesta revisão também foi coberto o caso em
que primeiro/último nome não contêm todos os nomes do campo nome; o mapper nativo
de atributo preserva o nome integral sem outra SPI de protocolo.

Comandos, esperados e ações externas: [HOMOLOGACAO.md](HOMOLOGACAO.md). Somente
ensaios institucionais/ativação/integração continuam pendentes; os componentes
não dependem de outra rodada genérica de pesquisa para serem executados.

## Evidências da continuação anterior (histórico)

[continuacao-evidencias.jsonl](continuacao-evidencias.jsonl): suíte T33 PASS,
upgrade 26.0.7→26.8.2, Code/PKCE, tokens assinados 18000/300 s, primeiro/segundo
login, atributos, roles, alterações de vínculo/atuação, conflitos/ausências,
indisponibilidade, instalação repetida, recusa de login local e limpeza PASS.
Aquela execução usou a fixture anterior, com ID separado e escopo sintético.
A `fixture-contract.json` (removido; referência histórica) segue a estrutura documentada de /api/rh/eu/;
seus valores/enums são sintéticos, sem comprovar a resposta OAuth2 autorizada do IFRN.

[continuacao-t55.jsonl](continuacao-t55.jsonl): T55 PASS na imagem com SPI, ambos
realms, sem alterar a configuração base/dev. [build-continuacao.json](build-continuacao.json):
dois builds limpos com SHA idêntico. Falha intermediária preservada em
[continuacao-tentativas.jsonl](continuacao-tentativas.jsonl): REST omitia campo
opcional vazio; corrigido para omiti-lo também na configuração esperada. Cleanup
passou nessa falha e na execução final. Resultados anteriores não foram substituídos.

A compatibilidade comprovada é com a SPI/broker OAuth2 **26.8.2** e contrato de
teste. A aplicação real sem OIDC é coerente com essa arquitetura; não há ainda
prova de que seu endpoint/scopes/perfil correspondem à fixture. Usar o
[roteiro controlado](CONTRATO-SUAP.md), sem password grant/API JWT alternativo.
A ferramenta imprime estrutura/tipos e enums explicitamente conhecidos; não
imprime tokens, credenciais ou valores pessoais. O ensaio não prova sozinho que
o ID é imutável: isso precisa de garantia institucional.

A [conferência daquela etapa](continuacao-verificacoes.json) confirmou que o JAR da imagem
tem o mesmo SHA do build reproduzível e não restaram contêineres/redes T33/T55.
Volumes T55 foram preservados. AST/JSON/JSONL/YAML, Compose e diff sem erros.

## Casos oficiais — Plano v5.6

| Caso | Estado | Falta para execução integral |
| --- | --- | --- |
| CT-001 | BLOCKED | Contrato e login SUAP real de professor, papel e dashboard |
| CT-003 | BLOCKED | Contrato e login SUAP real de participante no desktop/navegador do sistema |
| CT-005 | BLOCKED | Identidade real, ingresso e associação de participação no backend |
| TRN-05 | BLOCKED | Publicação autorizada, SUAP obrigatório e transição de sessões/tokens preexistentes |

Insomnia/API ARGOS usa Code + PKCE dos clients públicos, secret vazio e token do
Keycloak, conforme [roteiro](README.md#testes-reais-e-insomnia--a-executar-depois-do-plano-a).
Não usar token direto SUAP/API JWT para validar o backend. Autenticação no SUAP
ocorre no navegador do responsável; senha/token não são enviados ao agente.

## Arquivos do escopo

- `AGENTS.md`, `.env.example`, `.env.prod.example`, `.gitignore`, `compose.prod.yaml`, `README.md`.
- `.github/workflows/infra-ci.yml`.
- `keycloak/Dockerfile`, `keycloak/.dockerignore`, `keycloak/suap-mapper/`, `keycloak/suap/`.
- `tools/keycloak_t33_update.py`, `tools/keycloak_t33_federation.py`, `tools/suap_contract_probe.py`, `tools/keycloak_t33_homologation.py`.
- `tests/compose.t33-isolated.yaml`, `tests/compose.t33-homologation.yaml`, `tests/t33/`.
- `tests/compose.t55-isolated.yaml`, `tests/t55/runtime.py`, `tests/t55/README.md`.
- `docs/infra/specs/014-federacao-keycloak-suap.md`, `016-validacao-compose-ci.md`, índice.

## Texto sugerido para o PR

O cadastro ARGOS ativo usa Authorization Code/Confidential sem OIDC e contém o
callback público correto. Este PR combina o broker OAuth2 nativo com mapper SPI
para validar identidade, importar matrícula e sincronizar grupos por vínculo,
preservando atribuições administrativas. Mantém nomes parciais separados e nome
integral via mapper nativo profile/full name, com ID preservado. Inclui homologação
local isolada com TLS, minimização do contexto de perfil e imagem/build fixos, migração e
instaladores com dry-run/backup. Instalação fica OFF; ativação é separada e exige
contrato institucional validado e autorização explícita.

Validação: build reproduzível, testes Java/Python, Keycloak real com OAuth2
sintético e regressão T02/T55 na imagem revisada, com limpeza dos recursos próprios.
Perfil/scopes/ID estável/atuação reais, login SUAP, casos oficiais, CI remoto e
CA-07 seguem pendentes. Revisão deve avaliar SPI privada/versionada, migração,
proveniência dos grants e transição de sessões. Não houve commit/push/merge/deploy.

## Conclusão desta consolidação

Já integrados pelos colegas: clients/PKCE/roles/matrícula (T02), Compose/proxy/
issuer (T34/T50), separação/tempos (T55) e produção obrigatória no CI (PR #49).
Já existiam nesta branch: Plano B, instaladores, SPI 1.0.0, imagem t33.1,
regressões e evidências anteriores. Esta continuação consolidou candidato Swagger,
nomes parciais e nome integral, minimização do contexto de perfil, fixture no
formato /api/rh/eu/, verificação de dados extras, homologação isolada e roteiro de
19 passos. Imagem final proposta t33.3/SPI 1.0.2, mesma base fixa 26.8.2.

A versão fixa foi mantida; release oficial 26.8.2 foi reconferida, com correções
publicadas de segurança, inclusive associação de conta por email não verificado.
Não se afirma imunidade a vulnerabilidades futuras; atualização de SPI/base exige
nova compilação/regressões. [Release oficial](https://github.com/keycloak/keycloak/releases/tag/26.8.2).

### Comparação com todos os requisitos da issue #14

| Requisito da issue | Entrega / estado |
| --- | --- |
| Provedor SUAP no argos de produção com cadastro T50 | Configuração candidata externalizada, imagem/instalação administrativa prontas; cadastro ativo confirmado; produção OFF até ensaio e autorização |
| Matrícula, nome, e-mail e criação no primeiro login | Componentes implementados: String/zeros iniciais, nomes parciais separados e nome integral, criação/vínculo único; cobertura automatizada sintética, validação institucional pendente |
| Aluno→participante, servidor→professor; coordenador administrativo | Configurável por valores exatos; grupos gerenciados preservam grants administrativos; atuação múltipla indicada pela instituição; enums reais a validar |
| Plano B configurado/OFF e demonstração com usuários de teste | Preservado; fixtures exclusivamente em argos-dev; nenhuma conta fictícia no servidor/realm real de produção |
| CT-001 — professor/SUAP/dashboard | BLOCKED integral; automação parcial de broker/papel/token, execução institucional no roteiro |
| CT-003 — participante/desktop/SUAP | BLOCKED integral; Code/PKCE/token cobertos em simulação; desktop real pendente |
| CT-005 — identificar participante pela identidade SUAP | BLOCKED integral; matrícula/sub/atributos cobertos em simulação; ingresso/associação real pendentes |
| TRN-05 — SUAP obrigatório | BLOCKED integral; fluxo/hints/grants cobertos em isolamento; publicação e transição de sessões reais pendentes |
| Login real funciona ou Plano B registrado na issue | Plano B documentado nos arquivos da entrega; login real não executado e issue não alterada, pois mutações remotas não autorizadas |
| Casos marcados quando passarem e evidências para T42 | Nenhum PASS integral inventado; evidências técnicas separadas por execução; T42 poderá anexar resultados institucionais posteriormente |
| Testes/análise estática verdes no CI | Workflow preserva check validate-infrastructure/timeout 20 min, produção obrigatória; novos testes locais e smoke TLS. CI remoto A EXECUTAR, sem push/PR |
| Revisão por outra pessoa e integração develop | A EXECUTAR pelo responsável; sem commit/push/merge nesta sessão |

Plano A tem componentes técnicos disponíveis para o responsável executar a
homologação, sem nova pesquisa genérica obrigatória. Somente ativação/publicação
e aprovação dos casos integrais dependem do ensaio real e da autorização.
Confirmar nessa etapa: token OAuth2 aceito no perfil, scopes efetivamente concedidos,
método, semântica/estabilidade de identificacao, enums e atuação. Plano B permanece
alternativa segura; não é fallback silencioso na produção.

O administrador deve seguir backup/perfil/restore, construir e instalar a imagem
revisada, declarar suap_nome protegido, aplicar instalação OFF e conferir mapper
profile/full name, clients/keys/links e saúde. Ativação separada após evidências e
aprovação, com transição de sessões e janela de JWT. CA-07 da SPEC-016 continua
A EXECUTAR em PR separado conforme o procedimento já documentado, sem YAML inválido
nesta branch. Outros repositórios/branches integradas não foram alterados.
