# T33 — Resultados e evidências para T42

## Papéis nativos por tipo_usuario String — 07/12/2026

Contrato vigente: vínculo da identidade autenticada informado pelo SUAP, sem
seleção própria entre vínculos. Aluno observado diretamente; Docente informado
pela equipe. Grupos exclusivos /suap-alunos → participante e /suap-docentes →
professor, mapper nativo Advanced Claim to Group, igualdade sem regex e FORCE.
Email fixo em email_academico. Produção permanece OFF.

| Caso solicitado | Resultado atual |
| --- | --- |
| Aluno recebe participante | PASS, argos-client e argos-dashboard; somente grupo /suap-alunos, sem role direta |
| Docente recebe professor | PASS sintético nos dois clients; Code docente real ainda pendente |
| Vínculo desconhecido | PASS para Strings canônicas desconhecidas, caixa diferente, string composta, vazio e ausência; sem grupo SUAP ou concessão automática |
| Mudança de vínculo | PASS Aluno → Docente → desconhecido; FORCE remove grupo inativo e adiciona correspondente |
| Preservação administrativa | PASS professor/coordenador diretos e grupo externo preservados após mudanças |
| Coordenador exclusivamente administrativo | PASS sem grant automático, incluindo String Coordenador e tipos inválidos; roles manuais preservadas |
| Matrícula no access token | PASS String com zeros iniciais, sub Keycloak, assinatura/issuer/azp/validade verificados; nome e email_academico corretos |
| Reaplicação nativa | PASS dry-run sem escrita, backup, read-back e configuração idempotente; provider permanece OFF |
| Arrays inválidos | LIMITATION: [Aluno], [Docente] e [Aluno, Docente] autenticam e concedem papéis; não são seguros nem vínculos legítimos |
| String com espaços externos | LIMITATION: extração nativa aplica trim; igualdade literal bruta não garantida e Aluno/Docente com espaços recebem papel |
| Outros tipos inválidos | null, número, booleano, objeto e array vazio: login observado sem grant; não há validação nativa de tipo comprovada |
| Compatibilidade OAuth2 | LIMITATION: /mapper-types não anuncia Advanced Claim to Group; configuração por Admin API executa na imagem oficial fixa |
| Regressões T02/T55 | PASS suíte padrão: realms/fixtures separados, PKCE/redirects, tempos, migração, restart/preservação, offline e expiração complementar |
| Compose | PASS base/dev/prod/localhost com arquivos de exemplo; nenhuma leitura de credencial real |
| CI local | PASS Actionlint 1.7.7, ShellCheck 0.11.0, Nginx TLS/bootstrap, sintaxe shell/Python/JSON/YAML; testes 8 + 18 + 5 |
| Recursos habituais | PASS contêineres/redes anteriores idênticos e volumes existentes preservados; T33/local sem persistência; 4 volumes novos próprios T55 preservados por política |
| Login SUAP real | Responsável informou sucesso no login local e acesso aos dados, registrado em 07/12; anterior aos grupos desta revisão, sem dados pessoais armazenados |

Evidências atuais: [T33 e contraexemplos](native-roles-evidencias.jsonl),
[T02/T55](native-roles-t55.jsonl), [localhost](native-roles-localhost.jsonl),
[conferência final](native-roles-verificacoes.json).
A primeira execução revelou o trim não previsto; o caso foi mantido como
contraexemplo documentado, sem alterar a configuração ou declarar igualdade
literal estrita atendida. A evidência atual inclui explicitamente o grant indevido.

O PASS da suíte significa execução bem sucedida dos casos canônicos e registro
dos contraexemplos; não significa segurança diante de respostas fora do contrato,
compatibilidade OIDC oficialmente estendida a OAuth2 ou conclusão de toda a issue.
Não foi adicionado validador próprio, SPI ou política de seleção de múltiplos vínculos.

CI remoto e CA-07 da SPEC-016 não executados (PR separado); ociosidade de 31 min
continua A EXECUTAR; CT-001/CT-003/CT-005/TRN-05 integrados permanecem pendentes.
Novos papéis no SUAP real e segundo login sem duplicação ainda precisam da
conferência do responsável. Nenhum commit/push/merge/deploy/ativação em produção.

[Repetir login e verificar participante no access token](HOMOLOGACAO.md).
Os resultados abaixo são históricos, anteriores à política String e aos grupos.

## Ensaio localhost simplificado — 06/12/2026

Adaptados o Compose e a ferramenta existentes, sem criar outro instalador,
contrato ou ambiente TLS. Roteiro atual: [dois comandos](HOMOLOGACAO.md).

| Verificação atual | Resultado |
| --- | --- |
| Preparação/contrato/T55 estáticos | PASS, 8 + 16 + 5 testes |
| Compose do ensaio/base/dev/prod com exemplos | PASS; nenhum .env real utilizado |
| Keycloak oficial 26.8.2 / argos-dev sem fixtures | PASS em PostgreSQL/tmpfs e rede próprios |
| Contrato e e-mail | PASS read-back: identificacao, nomes, email_academico, endpoint /api/rh/eu/ configurado |
| Redirect Code/PKCE | PASS: callback localhost exato; saída para SUAP interceptada, sem acesso institucional |
| Habilitação sintética / reaplicação | PASS; habilitado só no ensaio sintético, reaplicação retorna OFF |
| Papéis ARGOS automáticos | Nenhum mapper de vínculo/role, grupo padrão ou grant ARGOS padrão instalado |
| Limpeza e preservação | PASS: zero recursos próprios; IDs de contêineres/redes/volumes existentes iguais ao snapshot |
| Login real SUAP / dados pessoais | NÃO EXECUTADO; exclusivamente pelo usuário no navegador |

[Evidência atual](localhost-evidencias.jsonl). Foram corrigidas a leitura de tmpfs
no Docker inspect e a simulação de cookies Secure em loopback do cliente de teste;
autorização institucional/TLS do SUAP não foram contornados. Registros abaixo são
históricos; a homologação atual usa HTTP localhost e não exige TLS ou hosts locais.
As limitações de papéis/fallback e os casos integrais BLOCKED permanecem.
Nenhuma produção, banco habitual, outro repositório ou credencial real foi alterado.
Não houve commit/push/merge/deploy.

## Remoção do caminho Java — 06/12/2026

O usuário escolheu usar somente o nativo e autorizou excluir a extensão. Java/POM/
target, Dockerfile/.dockerignore próprios, instalador SPI, fixture/suíte duplicados
e respectivas etapas de CI foram removidos. Runtime canônico e homologação usam
imagem oficial 26.8.2 por digest; a flag --native-review deixou de existir. Arquivos
históricos abaixo preservam os resultados nas datas/etapas em que foram obtidos,
sem indicar que a extensão ainda faça parte da implementação.

Comandos atuais: [README](README.md), [homologação](HOMOLOGACAO.md).
As limitações de email/papéis e os quatro casos oficiais BLOCKED não foram
convertidos em PASS pela remoção do Java. Nenhuma produção ou dado persistente
foi removido/migrado, nem houve commit/push/merge/deploy.

### Verificação depois da remoção

| Verificação | Resultado |
| --- | --- |
| Preparação/contrato/T02-T55 estáticos | PASS, 8 + 14 + 5 testes; removidos somente testes exclusivos de funcionalidades eliminadas |
| T33 oficial canônica | PASS como suíte nativa/experimento com limitações; zero JAR próprio, campos/claims/tempos e guardas preservados |
| Falha controlada | Retorno 1 esperado, cleanup PASS e demais projetos preservados |
| Homologação TLS | PASS, imagem oficial/OFF/zero usuários e cleanup PASS, sem flag de modo alternativo |
| T02/T55 oficial | PASS; duas importações/PKCE/tempos/preservação/restart/patch/expiração |
| Compose base/dev/prod | Validado com exemplos; produção sem build e imagem oficial por digest |
| Java e instalador antigo | Ausentes do código atual; CI sem compilação/artefatos da extensão |

Evidências novas: [T33](native-only-evidencias.jsonl),
[falha controlada](native-only-falha-controlada.jsonl),
[homologação](native-only-homologacao.jsonl), [T55](native-only-t55.jsonl).
[Conferência final](native-only-verificacoes.json): imagem oficial consistente,
27 testes unitários/estáticos e zero recursos de teste remanescentes.
São testes sintéticos. Os limites e os casos oficiais BLOCKED permanecem.

## Revisão anterior sem extensão — 06/12/2026

Imagem **oficial 26.8.2 por digest**, zero JAR próprio. Perfil observado reproduzido
com valores sintéticos; Aluno observado pelo responsável, Docente informado pela
equipe. Nenhuma consulta Code institucional, credencial real ou alteração no
servidor foi executada pelo agente. A SPI antiga continua preservada e sem ampliação.

| Verificação | Resultado efetivo |
| --- | --- |
| Configuração/contrato/T02-T55 estáticos | PASS: 8 + 18 + 5 testes |
| Native-review | PASS como experimento concluído, com limitações funcionais registradas |
| Primeiro/segundo login | PASS nativo, mesmo sub/vínculo, sem duplicação |
| Matrícula/username | PASS nativo, propriedade username → claim matricula String com zeros iniciais; ID do mapper mantido |
| Nome/PKCE/token | PASS no perfil observado; assinatura/issuer/azp, 18000 s desktop e 300 s dashboard |
| Email opcional | PASS nativo: ausência total permite login sem endereço inventado/verificado |
| Seleção fixa email_academico / email_preferencial | PASS quando o campo configurado está preenchido |
| Prioridade dos três e-mails/validação do primário | NÃO ATENDIDA nativamente: primário vazio não seleciona alternativo; primário inválido pode ser importado; lista de campos não é fallback |
| Aluno/Docente automáticos com mappers compatíveis anunciados | NÃO ATENDIDO: compatibilidade anunciada só para hardcoded attribute/session/group/role |
| OIDC Claim→Role via API (diagnóstico) | Executa para Aluno/Docente; perde professor administrativo após mudança de vínculo; não adotado em produção |
| OIDC Advanced Claim→Group via API (diagnóstico) | Executa e preserva grants diretos para vínculo simples; caso múltiplo sintético recebe ambos os grupos mesmo com atuação Aluno indicada; não atende à regra restritiva |
| Dados extras / token externo | PASS: banco sem atributos pessoais extras e federated_identity sem token; não se afirma que o contexto transitório nativo seja sanitizado |
| SUAP obrigatório | PASS isolado; sem alternativa local; provider termina OFF |
| Preparação nativa | PASS dry-run/apply/repetição, sem duplicação e com backup; lacunas explícitas/sem ativação |
| Homologação oficial sem extensão | PASS TLS/issuer/zero usuários/OFF e limpeza |
| T02/T55 na imagem oficial 26.8.2 | PASS; importação separada, claims/roles/PKCE/tempos/restart/patch/preservação/expiração |
| Regressão SPI 1.0.2 preservada com Docente | PASS com email primário preenchido; não comprova novo contrato de email vazio/fallback |
| Limpeza | PASS em sucesso/falhas intermediárias: zero contêineres/redes próprios; tmpfs sem volume persistente, volumes T55 preservados |
| CT-001/CT-003/CT-005/TRN-05 | BLOCKED integralmente; simulação não é login institucional real |
| CI remoto/CA-07/ociosidade 31 min | A EXECUTAR; nenhum push/PR/espera longa executado |

Evidências: [nativo](native-evidencias.jsonl), [homologação oficial](native-homologacao.jsonl),
[T55 oficial](native-t55.jsonl), [regressão preservada Docente](native-spi-preservada-docente.jsonl).
[Contrato configurável na homologação](native-homologacao-configuravel.jsonl) e
[conferência final](native-verificacoes.json): emailClaim acadêmico confirmado por
read-back, zero contêineres/redes próprios e decisão de não alterar Java registrada.
[Tentativas](native-tentativas.jsonl) distinguem a normalização REST de introspection,
um erro do escritor de evidência e o formato incorreto inicial de claims de grupo.
Não interpretar a falha de configuração intermediária como incapacidade do mapper:
a execução final corrigida mostra que ele executa, mas não satisfaz a regra de múltiplos.

[Revisão/proposta para aprovação](REVISAO-NATIVA.md), [relatório atual](RELATORIO.md),
[homologação atual em oito etapas](HOMOLOGACAO.md). O que foi corrigido sem
Java é email opcional e matrícula nativa; a prioridade de e-mail na SPI antiga
não foi implementada por decisão explícita de manter somente revisão/proposta,
sem alterar Java, e está bloqueada no instalador/ativador.
Nenhum arquivo Java/Maven/Dockerfile foi removido ou ampliado antes dessa decisão.

## Consolidação anterior — 06/12/2026, perfil documentado /api/rh/eu/

Imagem final proposta **argos-keycloak:26.8.2-t33.3**, SPI **1.0.2** sobre base
Keycloak **26.8.2** por digest. Nenhuma atualização/ativação no servidor, login
institucional Code ou credencial real utilizados pelo agente. As seções posteriores
preservam as execuções anteriores; seus bloqueios de implementação não são o
estado atual do código.

| Verificação final | Resultado | Evidência / limite |
| --- | --- | --- |
| Estáticos/preparação/regressão | PASS | 8 check_config.py + 15 test_contract_tools.py + 5 check_realms.py |
| SPI Java / build | PASS | 9 testes, dois clean verify com SHA idêntico; consolidacao-build-final.json; JAR da imagem conferido |
| Configuração candidata | PASS configuração | /o/authorize/, /o/token/, /api/rh/eu/ sem parâmetros, scopes identificacao email; template provisório, enums reais não inventados |
| Keycloak e migração | PASS isolado | Mesmo banco exclusivo 26.0.7→26.8.2, realm inicial vazio e dados/keys/clients/credenciais preservados |
| Broker Code e primeiro/segundo login | PASS sintético | Mesma identidade/sub Keycloak, sem duplicação/autolink por email |
| Matrícula e nomes | PASS sintético | Identificacao textual como ID/matrícula candidato, zeros iniciais; primeiro_nome/ultimo_nome separados; nome integral com nomes do meio via suap_nome→name no mapper nativo |
| Papéis/vínculos/atuação | PASS sintético | Participante/professor por valores exatos configurados; coordenador administrativo preservado; desconhecido/ausente/múltiplo sem atuação válida não concede; mudança remove só concessões gerenciadas |
| Identidade/elevação | PASS sintético | Conflitos de username/email/ID/matrícula e dados ausentes recusados; roles do cliente/perfil ignoradas; acesso administrativo recusado |
| Dados adicionais | PASS sintético | CPF/passaporte/nascimento/sexo/foto/emails extras não importados ou emitidos; valores extras ausentes nos logs; JSON do contexto minimizado antes do primeiro login, testado em Java |
| SUAP obrigatório / disponibilidade | PASS isolado | Hints, senha local/password grant e provider indisponível não permitem alternativa de login |
| Tempos/assinatura/claims | PASS | Code/PKCE S256, token argos-client 18000 s, dashboard 300 s; RSA/issuer/sub/azp/roles/matrícula verificados |
| Instalador/nome completo | PASS isolado | Dry-run, repetição, IDs mantidos; demais mappers de profile e clients intactos; somente full name migrado para mapper nativo de atributo com backup; provider termina OFF |
| Regressão T02/T55 na imagem final | PASS | Ambos realms, seis fixtures dev/zero produção inicial, PKCE, tempos, restart, patch/idempotência, preservação e expiração |
| Homologação pronta | PASS infraestrutura | Novo projeto local, argos vazio, instalação OFF, TLS verificado/issuer exato; nenhuma autenticação SUAP real |
| TLS inválido / limpeza em falha | PASS recusa | Imagem intermediária t33.2: SAN inválido recusado, retorno 1 esperado e limpeza PASS; sem desativar TLS |
| Limpeza final | PASS | Suítes finais removem contêineres/redes próprios; T33/homologação sem volumes persistentes, T55 preserva volumes; outros projetos preservados |
| Compose/CI declarativo | PASS local | Base/dev/prod e todos os perfis; YAML/JSON/AST/diff; mesmo validate-infrastructure e timeout 20 min, produção obrigatória e sem exceção temporária |
| CI remoto / CA-07 SPEC-016 | A EXECUTAR | Sem push/PR; procedimento em PR separado já documentado, sem YAML inválido nesta branch |
| Ociosidade 31 min / CT-098/099 integrados | A EXECUTAR / BLOCKED | Não executados integralmente; expiração acelerada não substitui espera real |
| CT-001 / CT-003 / CT-005 / TRN-05 | BLOCKED integral | Automação parcial de broker/identidade/roles; conta SUAP real, aplicações/ingresso e transição de sessões ainda pendentes |

Evidências atuais: [T33](consolidacao-evidencias.jsonl),
[T55](consolidacao-t55.jsonl), [build](consolidacao-build-final.json),
[homologação TLS/OFF](consolidacao-homologacao.jsonl),
[limpeza após falha TLS](consolidacao-homologacao-falha.jsonl),
[tentativa intermediária](consolidacao-tentativas.jsonl).

[Conferência final](consolidacao-verificacoes.json): 37 testes unitários/estáticos,
hash do JAR correspondente à imagem e zero contêineres/redes próprios remanescentes.

A tentativa intermediária falhou por uma expectativa que omitia participante
quando havia professor/coordenador administrativos legítimos; corrigida a
expectativa sem retirar permissões administrativas. Depois foi incluído o caso
de nome completo com nomes do meio: mapper nativo de atributo preserva nome
integral sem alterar primeiro/último nome. A suíte final passou com os cenários
ampliados. O build intermediário 1.0.1 permanece em consolidacao-build.json;
o artefato definitivo é consolidacao-build-final.json (1.0.2/t33.3).

O [roteiro de 19 etapas](HOMOLOGACAO.md) contém comandos/esperados, configuração
privada, ensaio institucional isolado, Insomnia, aplicações, servidor, ativação e
rollback. Plano A tecnicamente preparado para esse ensaio; Plano B preservado/OFF.
Somente ativação/aprovação integral continuam dependentes da validação real e
autorização da equipe. Outros repositórios, GitHub e produção não foram alterados.

## Continuação — 06/12/2026, após confirmação do formulário

Cadastro ativo, Confidential/Code, **No OIDC support** e callback exato confirmados
pelo responsável. A SPI foi implementada e exercitada na imagem real; nenhum
login SUAP real foi executado. Resultados anteriores abaixo são históricos e
permanecem preservados, inclusive seus bloqueios naquele momento.

| Verificação nova | Resultado | Evidência / limite |
| --- | --- | --- |
| Preparação administrativa / estáticos T02/T55 | PASS | 8 testes check_config.py e 5 check_realms.py |
| Contrato, bloqueio de ativação e coletor | PASS | 11 testes test_contract_tools.py; callback TLS local, state/cookie/uso único, transportes simulados; nenhum acesso SUAP real |
| Java / build reproduzível | PASS | 6 testes; dois clean verify com mesmo SHA; build-continuacao.json. Dependências/bases fixadas, compilação da imagem aprovada |
| Compose base/dev/prod | PASS | config --quiet, ambiente limpo e arquivos exemplo; dev/base inalterados |
| Upgrade e Plano B | PASS isolado | continuacao-evidencias.jsonl; mesmo banco exclusivo 26.0.7→imagem SPI 26.8.2, identidades/keys/clients/credenciais preservados |
| Primeiro/segundo login, matrícula, nome/email | PASS sintético | Mesmo sub; matrícula textual com zeros iniciais; sincronização; protocol mapper existente |
| Aluno/servidor/coordenador | PASS sintético | Participante/professor por grupos exclusivos; coordenador administrativo preservado e nunca importado do perfil |
| Ausente/desconhecido/mudança de vínculo | PASS sintético | Remove apenas associações gerenciadas; não remove roles administrativas diretas/outros grupos |
| Vínculos múltiplos / atuação | PASS sintético | Campo institucional escolhe atuação; sem indicação válida não concede; parâmetros do cliente não decidem papel. Política respondida pelo responsável; campo real pendente |
| Conflitos e dados obrigatórios | PASS sintético | ID/matrícula/email/username conflitantes recusados; ID/nome/email/matrícula ausentes e matrícula numérica recusados, sem criação indevida |
| SUAP obrigatório / elevação | PASS isolado | Hints/formulário/password grant não abrem login local; campos de privilégios ignorados; indisponibilidade do mock impede login |
| Code/PKCE e validade | PASS sintético | Assinatura RSA/issuer/claims, argos-client 18000 s e dashboard 300 s |
| Instalador / ativação | PASS técnico | Dry-run, aplicação repetida sem duplicar; provider OFF ao concluir. Contrato provisório/sintético e falta de autorização recusados; ativação institucional não executada |
| T02/T55 na imagem SPI | PASS | continuacao-t55.jsonl; seis fixtures dev/zero produção, Code/S256, claims/tempos, restart/patch/preservação e expiração |
| Limpeza em sucesso e falha intermediária | PASS | Zero contêineres/redes T33, zero volumes persistentes T33; demais projetos preservados; T55 remove contêineres/redes próprios e preserva volumes |
| Compatibilidade SUAP / casos oficiais | BLOCKED | Perfil/scopes/método/ID estável/atuação reais não confirmados; CT-001/003/005/TRN-05 sem execução integral |
| Ociosidade 31 min / CI remoto / CA-07 | A EXECUTAR | Não substituídos por teste acelerado ou reprodução local |

Evidências: [T33](continuacao-evidencias.jsonl),
[T55 na imagem SPI](continuacao-t55.jsonl), [build](build-continuacao.json),
[tentativa intermediária](continuacao-tentativas.jsonl),
[conferência final](continuacao-verificacoes.json).
A primeira execução da continuação falhou porque a Admin API omite config opcional
vazia. A configuração esperada foi corrigida para também omitir campos opcionais
vazios; a execução seguinte passou integralmente. Não se ignoram campos divergentes.
O teste unitário adicional da ativação em dry-run teve inicialmente uma fixture
incompleta de destino/credenciais; corrigida a fixture, os 11 testes passaram sem
relaxar a proteção contra reutilizar secret ao mudar destino/método.

[Relatório atual](RELATORIO.md), [comandos e esperados](README.md),
[contrato/coleta controlada/configuração do servidor](CONTRATO-SUAP.md).
Sem commit/push/merge/deploy ou ativação em produção.

## Primeira etapa — 06/12/2026, antes da SPI (histórico)

Escopo então executado: preparação do Plano B, Keycloak real em Docker e OAuth2
**sintético**. Os BLOCKED deste registro descrevem aquela etapa; a tabela atual
acima identifica o que a continuação resolveu. Artefatos T55 históricos intactos.

### Cobertura histórica

| Cenário solicitado | Resultado | Limite / evidência |
| --- | --- | --- |
| Auditoria das dependências e colegas | PASS | AUDITORIA.md; consultas GitHub somente leitura |
| Configuração estática T33 | PASS | 8 testes em check_config.py, sem rede |
| Regressão estática T55/T02 | PASS | 5 testes em check_realms.py; realms originais preservados |
| Compose base/dev/prod, JSONs e sintaxe Python/Bash | PASS | comandos do README; configuração de produção com todos os perfis |
| ShellCheck | PASS | host não possui binário; executado via koalaman/shellcheck:v0.11.0, retorno 0 |
| Nginx normal e bootstrap | PASS | nginx:1.28-alpine, certificado sintético; nginx -t retorno 0 nos dois |
| Testes negativos declarativos | PASS | 7 rejeições em cópias temporárias, executando blocos reais do workflow; validacao-negativa.jsonl |
| Realm argos sem usuários/cross import | PASS isolado | Teste começa com master+argos, zero usuários antes de fixture |
| Importação e logins argos-dev | PASS em 26.0.7 e 26.8.2 | t55-base.jsonl e t55-candidata.jsonl; seis usuários, dois clients Code/S256, claims e roles |
| Migração 26.0.7→26.8.2 | PASS isolado | Mesmo PostgreSQL exclusivo; usuários, links, clients, roles, chaves, credenciais e matrícula preservados após preparação do perfil |
| Provider padrão OFF | PASS | Admin API confirma enabled/storeToken/trustEmail false |
| Rejeitar ativação sem credenciais | PASS | Recusa antes de qualquer Admin API |
| Rejeitar ativação com contrato incompleto | PASS | Mesmo com credenciais, ativação BLOCKED |
| Credenciais externas realmente aplicadas | PASS sintético | Client ID lido na Admin API e secret aceito na troca de code no mock; sem real secret em evidência |
| Primeiro login/segundo sem duplicar | PASS broker sintético | Mesmo sub e uma identidade suap; não é aprovação institucional |
| Nome/e-mail/ID externo | PASS broker sintético | Campos da fixture; não comprova garantia de ID institucional estável |
| Matrícula institucional / claim exata após federação | BLOCKED | Mapper OAuth2 e contrato T50 pendentes; mapper de token T02/T55 permanece intacto |
| Aluno→participante, servidor→professor | BLOCKED | Não há grants automáticos com perfil não confirmado |
| Coordenador administrativo preservado | PASS sintético | Admin atribui professor+coordenador; novos logins preservam; sem grants de admin Keycloak |
| Vínculo desconhecido/ausente/múltiplo | PASS segurança na simulação | Nenhum grant automático; não substitui definição da política de múltiplos vínculos |
| Mudança de vínculo e sincronização de grants gerenciados | BLOCKED | Extensão/alternativa a aprovar e implementar |
| Ausência de elevação de privilégios | PASS sintético | Tokens sem role administrativa; Admin API recusa com 401/403 |
| Coincidência de email de identidades distintas | PASS sintético | Fluxo único recusa conflito; não associa por email |
| ID obrigatório ausente | PASS sintético | Login falha sem criação de usuário |
| Outros campos obrigatórios ausentes | BLOCKED | Validação de matrícula/nome/email/vínculo faz parte do mapper/contrato pendentes |
| Perfil editável somente por administrador | PASS configuração real | User Profile declarado e lido na API; nenhum atributo institucional livre. Teste da UI de conta real não executado. |
| Login local/formulário, hints vazios/alternativos e password grant | PASS após aplicar Plano B isolado | Ambos clients recusam; sem cookie authenticator; master segue acessível |
| SUAP obrigatório no sistema real / sessões antigas | BLOCKED | Sem deploy ou transição/revogação; JWT antigo pode continuar válido offline |
| Tokens reais Code/S256 | PASS com OAuth2 sintético | Assinatura RSA, issuer isolado em /auth/realms/argos, azp, papéis e expiração verificados |
| Token argos-client 18000 e dashboard 300 | PASS | Broker sintético e regressão T55; sem aumento global |
| SSO Idle 18000 / Max 36000 | PASS configuração/runtime nas duas versões | Ambos os realms da T55, preservados |
| Sessão ociosa >30 min | A EXECUTAR | Teste 1860 s não executado; sem simular passagem do tempo |
| Indisponibilidade do provider | PASS mock | Mock retorna 503, sem login/token; não testa SUAP real |
| Aplicação idempotente e preservação de dados | PASS isolado | Dry-run, repetição, mesmo provider/fluxos, IDs/keys/clients/roles/users mantidos |
| Limpeza normal e demais projetos | PASS | T33 não deixa contêineres/redes/volumes; IDs de contêineres e redes anteriores preservados |
| Regressão funcional completa RabbitMQ/MinIO/aplicações | A EXECUTAR | Configuração preservada/validada; não foram iniciados para testes funcionais nesta T33 |
| Limpeza em falha controlada | PASS, retorno 1 esperado | limpeza-falha-controlada.jsonl: motivo controlado, zero contêineres/redes/volumes próprios e demais projetos preservados |
| CI remoto desta branch | A EXECUTAR | Workflow preparado e verificações reproduzidas localmente; sem push/PR |
| CA-07 SPEC-016 | A EXECUTAR | Procedimento em branch/PR separados na SPEC-016; sem Ruleset alterado |

## Casos oficiais do Plano v5.6

| Caso | Resultado integral | O que falta |
| --- | --- | --- |
| CT-001 | BLOCKED | Login real de professor, perfil/escopos confirmados e dashboard |
| CT-003 | BLOCKED | Participante real, SUAP e desktop/navegador do sistema |
| CT-005 | BLOCKED | Matrícula/identidade real, ingresso e associação da participação no backend |
| TRN-05 | BLOCKED | Validação do sistema publicado e transição de tokens/sessões preexistentes |

Insomnia, dashboard/desktop e APIs com identidade SUAP real continuam A EXECUTAR.
Apenas o discovery público do ARGOS foi consultado: HTTP 200 e issuer exato.
A execução negativa de limpeza termina com suite-t33=FAIL e retorno 1 por desenho;
essa falha esperada não é aprovação do cenário funcional, somente do cleanup.

## Execuções, falhas intermediárias e correções

- Interrupção externa inicial: contêineres próprios parados com código 255 e rede
  remanescente. Logs preservados em diretório privado; somente esses recursos
  foram removidos. Não computar como execução completa.
- Tentativas T33 2/3 detectaram matrícula oculta pela Admin API depois do upgrade
  sem declaração no User Profile. Corrigido com preparação explícita antes do
  upgrade, preservando o atributo e restringindo edição; não se relaxou a claim.
- Tentativa T33 4 passou migração/preparação, mas a asserção esperava exclusivamente
  403 na API administrativa. A versão nova pode recusar já por audience (401);
  o teste passou a exigir recusa 401/403, nunca sucesso.
- Execução T33 5 completou a suíte, incluindo cleanup, preservada em
  evidencias-anterior.jsonl. A execução final em evidencias.jsonl também validou
  modo start, configuração sem credenciais, preservação de credenciais em
  repetição sem SUAP_* e recusa de sobrescrita de provider não gerenciado.
- T55 baseline 26.0.7 completou com retorno 0. Na candidata, duas tentativas
  acusaram alteração no dry-run. Snapshot privado mostrou apenas **ordem variável
  das associações defaultClientScopes/optionalClientScopes** na Admin API.
  A suíte agora ordena esses conjuntos antes da comparação, preservando todos os
  valores, cardinalidade e demais campos. Não foi alterado o atualizador T55.

Evidências intermediárias: [tentativas.jsonl](tentativas.jsonl),
[tentativas-t55-candidata.jsonl](tentativas-t55-candidata.jsonl).
Evidências T55 reexecutadas: [t55-base.jsonl](t55-base.jsonl) (26.0.7) e
[t55-candidata.jsonl](t55-candidata.jsonl) (26.8.2), ambas retorno 0.
A tentativa T33 6 detectou que a API omite config vazia (`defaultScope`); o
preflight passou a tratar ausência e string vazia igualmente apenas nesse caso,
sem aceitar divergência de endpoint/claim ou sobrescrever configuração externa.
Logs brutos e backups são exclusivamente sintéticos, guardados em /tmp com modo
600 antes da limpeza e não versionados. JSONL versionado não contém tokens,
credenciais ou perfis reais; caminhos do repositório foram relativizados.

## Pendências administrativas ao encerrar a primeira etapa (histórico)

Evidência posterior enviada pelo usuário confirmou a aplicação OAuth2 ARGOS
ativa, Confidential / Authorization Code. A pendência de existência do cadastro
ativo foi resolvida, sem executar novo teste nem alterar resultados anteriores.
Callback, suporte OIDC, escopos, autenticação no token endpoint e perfil não são
exibidos na captura. Nenhum identificador real foi inserido nos arquivos versionados.

Contrato T50, aprovação do mapper, política de vínculos e casos reais não foram
resolvidos por um mock. O relatório e o roteiro descrevem responsáveis, manutenção,
backup/rollback e transição. Nenhum commit, push, merge, deploy, alteração de cadastro
SUAP ou Ruleset foi realizado.

A confirmação posterior do formulário e a implementação da SPI superaram as
pendências de OIDC/callback/mapper/política listadas na primeira etapa. O estado
atual está na primeira tabela deste arquivo; contrato e login reais continuam
pendentes. Nenhum resultado institucional foi convertido em PASS por simulação.
