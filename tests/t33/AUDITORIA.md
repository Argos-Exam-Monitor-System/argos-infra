# T33 — Auditoria anterior à implementação

Consulta de 06/12/2026, branch `feature/federacao-keycloak-suap`, HEAD inicial
`6ac7d5f`, develop local/remota conhecida `e7457fb`. Árvore inicialmente limpa.
SPEC-014 v1.0 explicitamente APROVADA. Esta matriz registra o estado **anterior**
à implementação; resultados posteriores ficam em `RESULTADOS.md`.

| Item | Estado inicial | Evidência / encaminhamento |
| --- | --- | --- |
| T02 / #6 | RESOLVIDO (base) | Issue CLOSED; realm dev, dois clients públicos Code/S256, três roles, matrícula String; PR #26 integrado. Login SUAP não coberto pela T02. |
| Coordenador administrativo | PENDENTE (teste) | T02 atribui professor + coordenador diretamente, sem composição; não transformar vínculo em coordenador. |
| T50 / #10: domínio | RESOLVIDO | Issue CLOSED; discovery público HTTPS respondeu 200, issuer `https://argos.murlok.dev/auth/realms/argos`. |
| T50 / #10: cadastro ARGOS aprovado | BLOCKED | Issue comprova pedido enviado, sem evidência da aprovação, escopos, autenticação confidencial ou perfil autorizado. Não consultar credenciais reais. |
| OAuth2 versus OIDC | PENDENTE | Cliente oficial IFRN documenta Confidential/Code e `/o/authorize/`, `/o/token/`, `/api/eu/`; isso não comprova OIDC ou autorização atual da aplicação. |
| Perfil SUAP | BLOCKED | OpenAPI atual `/api/openapi.json` documenta `/api/rh/eu/` (`EuSchema`), diferente do cliente antigo. `identificacao`, `nome`, `email`, `tipo_usuario` documentados; sem enum de vínculos, escopos mínimos ou garantia de identificador imutável. Não presumir equivalência dos endpoints. |
| Vínculos múltiplos e sincronização | BLOCKED | Sem política aprovada nas fontes do projeto; perguntar à equipe sem interromper preparação segura. |
| T34 / #12 | RESOLVIDO (artefatos) | Issue CLOSED, PR #43 integrado; `INF-I8` usa `compose.prod.yaml`, não criar `compose.sistema.yaml`. |
| Proxy/issuer | RESOLVIDO (configuração/discovery) | `/auth`, `KC_HOSTNAME`, `KC_PROXY_HEADERS=xforwarded`, TLS no Nginx, API no mesmo domínio; discovery público confirmado. A consulta não testa conectividade de saída do servidor ao SUAP. |
| Conectividade servidor → SUAP | BLOCKED | Sem acesso ao servidor; executar pelo administrador. |
| T55 / #29 | RESOLVIDO (artefatos) | Issue CLOSED, PR #41 integrado; `keycloak/realms/{argos,argos-dev}.json`, produção sem usuários, client 18000, SSO 18000/36000, dashboard padrão. Preservar testes e evidências históricas. |
| Keycloak | PENDENTE | 26.0.7 na base e testes; não contém broker OAuth2 genérico, introduzido no 26.3.0. Avaliar versão fixa e migração em banco isolado. |
| Importação em realm existente | PENDENTE | `--import-realm` ignora realm existente. Necessário atualizador restrito/idempotente, sem recriação. |
| T40: fim da exceção/aviso | RESOLVIDO | PR #49 integrado; Compose prod e `.env.prod.example` obrigatórios. Não repetir implementação. |
| T40: nome do check e Ruleset | RESOLVIDO (consulta) | API retornou Ruleset 28764453 ativo em main/develop, `validate-infrastructure` obrigatório, integração 15368; nenhuma alteração administrativa. |
| T40: CA-07 | PENDENTE | Revisão do PR #35 exige evidência de PR inválido; lista de PRs não mostrou ensaio correspondente. Procedimento separado, sem YAML inválido nesta branch. |
| T40: README, status e timeout | PENDENTE | README ainda tem procedimentos administrativos; cabeçalho SPEC-016 APROVADA versus índice EM IMPLEMENTAÇÃO; job sem timeout. Ajustes pequenos autorizados. |
| Docker: redes abandonadas | PENDENTE (prevenção) | Consulta atual encontrou 9 redes incluindo padrões Docker; relato histórico de 35 não reproduzido. T55 finaliza com `stop`, mantendo redes e contêineres. Corrigir apenas finalização própria e preservar volumes/evidências. |
| CT-001, CT-003, CT-005, TRN-05 integrais | BLOCKED | Plano v5.6 disponível em docs/project; exigem cadastro/perfil SUAP autorizados e aplicações reais. Simulação não equivale a PASS oficial. |
| Deploy, cadastro SUAP, Ruleset, commit/push/merge | FORA DO ESCOPO | Executados somente pelo responsável fora desta sessão, conforme solicitação. |
| Outros repositórios | FORA DO ESCOPO (escrita) | Consulta local somente leitura de contratos/código; não alterar backend, dashboard ou cliente. |

Fontes remotas consultadas: issues [#14](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14),
[#6](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/6),
[#10](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10),
[#12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12),
[#29](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/29),
[#16](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/16), PRs #35/#41/#49
e Ruleset 28764453 via `gh` em leitura. Na sandbox o acesso foi indisponível;
as consultas autorizadas fora da sandbox funcionaram. Não houve login novo.

## Plano técnico

1. Preparar broker OAuth2 nativo desligado, separado dos realms da T55, credenciais
   externas e fluxo de produção sem autenticação local, inclusive no Plano B.
2. Testar versão fixa recente, importação e atualização do banco em projeto novo;
   mudar a versão versionada somente após validar. Nenhuma ação na produção.
3. Aplicar configuração por Admin API com dry-run, validações prévias e read-back;
   não interpretar placeholders no JSON como prova de substituição.
4. Priorizar recursos nativos. Se não cobrirem validação de perfil e atribuição
   segura de papéis, documentar a lacuna e a extensão mínima necessária antes de
   qualquer ativação. Não liberar produção com identidade ou papéis presumidos.
5. Automatizar o que puder ser comprovado com Keycloak real e provedor sintético,
   separar BLOCKED de PASS e liberar somente os recursos próprios após evidências.
6. Atualizar SPEC-014/índice, ajustes locais da T40 e roteiro administrativo/Insomnia.

## Fontes institucionais e da versão

- [Cliente oficial IFRN](https://github.com/ifrn-oficial/cliente_suap_django),
  [backend do cliente](https://github.com/ifrn-oficial/cliente_suap_django/blob/master/suap_backend/backends.py).
- [OpenAPI atual SUAP](https://suap.ifrn.edu.br/api/openapi.json), obtido sem autenticação;
  somente esquema, nunca resposta de perfil pessoal.
- [Broker OAuth2 nativo](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker_oauth),
  [introdução no 26.3](https://www.keycloak.org/docs/26.3.5/release_notes/),
  [upgrade](https://www.keycloak.org/docs/latest/upgrading/),
  [release fixa avaliada 26.8.2](https://github.com/keycloak/keycloak/releases/tag/26.8.2).

## Adendo — evidência fornecida após a auditoria inicial

A captura enviada pelo usuário nesta conversa mostra uma aplicação OAuth2 ARGOS
**ativa**, com Client type **Confidential** e Authorization grant type
**Authorization code**. O identificador recebido não foi gravado em arquivos
versionados; a captura também não foi copiada para o repositório.

| Item | Estado atualizado | Evidência / limite |
| --- | --- | --- |
| Existência de cadastro ARGOS ativo | RESOLVIDO | Captura fornecida pelo usuário; não foi consulta autenticada executada pelo agente |
| Client type / grant | RESOLVIDO | Confidential / Authorization Code exibidos no cadastro |
| Callback cadastrado / suporte OIDC | PENDENTE | Não aparecem na captura; conferir na edição da aplicação |
| Escopos, autenticação post/basic e perfil autorizado | BLOCKED | Não comprovados pela listagem do cadastro |

A matriz inicial acima permanece como registro anterior à nova evidência.
Cadastro ativo não demonstra login, troca de code, mapeamento ou casos oficiais.

## Adendo da continuação — formulário e implementação, 06/12/2026

O responsável confirmou o formulário de edição: cadastro ARGOS ativo,
Confidential/Authorization Code, **No OIDC support** e callback exato
`https://argos.murlok.dev/auth/realms/argos/broker/suap/endpoint`.
Este adendo supera as pendências equivalentes da matriz/listagem anteriores,
sem reescrever sua evidência histórica. Escopos não aparecem no formulário.

| Item | Estado atual | Evidência / limite |
| --- | --- | --- |
| Cadastro ativo / Code / Confidential | RESOLVIDO | Formulário confirmado pelo responsável; nenhuma credencial copiada |
| OIDC e callback cadastrado | RESOLVIDO | Sem OIDC; URI exata confirmada. Broker OAuth2 nativo adequado ao protocolo informado |
| Limitação dos mappers nativos | RESOLVIDO tecnicamente | Fonte 26.8.2 e SPI complementar executada na imagem real; não reutiliza mappers OIDC incompatíveis |
| Matrícula/papéis automáticos | PASS sintético | String/zeros iniciais, aluno/servidor, sincronização e conflitos na nova suíte; não prova formato autorizado IFRN |
| Vínculo simultâneo | DECISÃO INFORMADA | “A instituição deverá indicar o vínculo de atuação.” Implementado campo institucional configurável; sem seleção válida não concede roles automáticas. Campo/enums reais ainda pendentes |
| Preservação de grants administrativos | PASS sintético | Grupos exclusivos identificam origem da concessão; roles diretas/outros grupos preservados; coordenador nunca automático |
| Contrato institucional | BLOCKED | Perfil autorizado, scopes mínimos, método post/basic, ID estável e representação dos vínculos/atuação não comprovados |
| Coleta Code real | PREPARADA / A EXECUTAR | Ferramenta local state/cookie/TLS, callback exato e estrutura sanitizada; não executada no SUAP real |
| T02/T55 | PASS nova imagem | Evidência nova separada; ociosidade longa A EXECUTAR e casos integrados BLOCKED |
| T40 / CA-07 | A EXECUTAR remoto | Produção obrigatória, check/timeout/status preservados; CI local validado, sem push/PR ou mutação no Ruleset |
| Plano A / B | A técnico testado / B preservado OFF | Contrato real e autorização ainda exigidos; nenhuma produção alterada |

Fontes e limites: [CONTRATO-SUAP.md](CONTRATO-SUAP.md).
Estado completo: [RELATORIO.md](RELATORIO.md).

## Consolidação — candidato documentado e homologação preparada, 06/12/2026

Sem repetir consultas de cadastro/domínio: o responsável consolidou as evidências
manuais de DNS/HTTPS/Nginx/dashboard 200, issuer público e Swagger. A implementação
agora adota `/api/rh/eu/` sem parâmetros, os scopes candidatos identificacao email
e campos primeiro_nome/ultimo_nome, mantendo ajuste por contrato JSON privado.
OAuth2TokenAuth HTTP Bearer documentado é o mecanismo pertinente; JWTAuth de
`/api/token/pair`, SessionAuth e TrustedAppAuth não substituem o grant Code.

A documentação não comprovou o token Code deste cadastro em `/api/rh/eu/`, nem os
enums/estabilidade do ID. Essas validações entram no ensaio institucional; não
impedem construir/testar os componentes. Cadastro, prefixo /auth, issuer e URI de
produção não voltaram a ser tratados como indefinidos. Callback dev é excepcional
e autorizado; múltiplas URIs no SUAP são separadas por espaços, nunca vírgulas.

A SPI 1.0.2 preserva nome completo em suap_nome protegido e primeiro/último nome
separados. O mapper nativo de atributo do scope profile emite name sem perder
nomes do meio; seu ID/flags e demais mappers são preservados. O JSON bruto do
perfil é minimizado antes da serialização do primeiro login, além da seleção de
atributos/claims. Campos pessoais extras não são necessários ao ARGOS.

A homologação é um projeto Docker local novo com argos vazio, PostgreSQL em tmpfs,
gateway TLS em loopback e logs desativados. Habilitação de ensaio verifica projeto,
contêiner, realm e origem; não opera sobre URL externa. O ativador de produção
continua separado, condicionado a contrato e autorização. Roteiro executável em
[HOMOLOGACAO.md](HOMOLOGACAO.md), com as 19 etapas solicitadas.

A [issue #14](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/14)
foi relida para comparação final dos quatro itens de escopo, quatro casos e
critérios de pronto. Continua OPEN; nenhuma checkbox/issue/PR foi alterada. Ver
[RELATORIO.md](RELATORIO.md) e resultados por execução em [RESULTADOS.md](RESULTADOS.md).

## Perfil observado e revisão final sem extensão — 06/12/2026

Dados fornecidos pelo responsável: perfil autenticado /api/rh/eu/, identificacao
como matrícula String, Aluno observado, email primário vazio e alternativas
acadêmico/preferencial preenchidas. Docente é referência informada pela equipe,
sem tratá-la como observação direta. Não houve compartilhamento/uso de perfil
pessoal real pelo agente; fixture nova somente sintética.

O contrato não exige email e a implementação do backend confirma nullable/não
persistido no provisionamento. User Profile nativo agora aceita sua ausência;
a cadeia de prioridade dos três campos não foi implementada na SPI antiga.
Instalador/ativador recusam esse contrato, inclusive antes de pedir senha no CLI.

A revisão oficial sem JAR comprovou matrícula via username por protocol mapper
nativo, criação/reuso de usuário, nomes, PKCE/tempos e proteção contra alternativa
local. OIDC mappers não anunciados compatíveis executam via API: role direto perde
grant administrativo; grupos preservam grants e distinguem Aluno/Docente, mas no
caso múltiplo sintético concedem ambos mesmo com atuação indicada. A análise
anterior que equiparava ausência na UI a impossibilidade de execução foi corrigida.
EmailClaim é seleção fixa; não escolhe alternativos automaticamente nem valida o
primário segundo a proposta. Zero dados extras de perfil em user_attribute e zero
tokens externos em federated_identity; contexto transitório nativo não foi declarado
sanitizado. Matriz/fontes/resultados em REVISAO-NATIVA.md e native-evidencias.jsonl.

31 testes unitários/estáticos e regressão T02/T55 na imagem oficial passaram.
Homologação --native-review/TLS/OFF e regressão anterior com Docente passaram;
esta última usa email primário preenchido e não aprova a nova política.
Limpeza de projetos próprios preserva recursos dos demais e volumes T55.

O usuário decidiu: **“Manter apenas a revisão nativa e a proposta, sem alterar
Java.”** Java/Maven/Dockerfile/evidências anteriores preservados, sem ampliação ou
remoção. Proposta mínima documentada e não implementada. Produção/Plano B OFF;
CT-001/003/005/TRN-05 BLOCKED integrais, CI remoto/CA-07/ociosidade longa A EXECUTAR.
Nenhum commit/push/merge/deploy ou alteração em outro repositório.

## Remoção posterior autorizada — 06/12/2026

O pedido posterior de remover as complexidades para utilizar o nativo substituiu
a decisão de preservar Java. Removidos módulo Java/Maven/target, Dockerfile e
.dockerignore próprios, instalador SPI e testes/fixtures exclusivos da extensão.
A suíte nativa foi consolidada em runtime.py; homologação tem um modo só; CI sem
compilação da extensão e com T33/T55 oficiais. Histórico de evidências preservado.
Compose de produção usa a imagem oficial 26.8.2 por digest; não houve deploy ou
remoção de configurações/dados no servidor. As limitações comprovadas de email e
papéis continuam explícitas e os casos institucionais integrais permanecem BLOCKED.
