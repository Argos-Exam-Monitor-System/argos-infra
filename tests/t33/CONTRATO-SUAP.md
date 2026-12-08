# T33 — Contrato SUAP vigente

07/12/2026. Aplicação ARGOS Confidential/Authorization Code, OAuth2 genérico,
sem suporte OIDC. Nenhum secret, token ou perfil pessoal integra o repositório.

## Dados confirmados e origem

| Item | Contrato / origem |
| --- | --- |
| Perfil | GET https://suap.ifrn.edu.br/api/rh/eu/, OAuth2 Bearer; documentação informada pelo responsável |
| tipo_usuario | String na documentação e consulta real; SUAP informa o vínculo da identidade autenticada |
| Aluno | Observado diretamente pelo responsável |
| Docente | Informado pela equipe com experiência em integrações anteriores; Code docente real pendente |
| identificacao | Matrícula String observada; usada para ID externo e username |
| Nome | nome / primeiro_nome / ultimo_nome |
| E-mail | email_academico observado; selecionado diretamente, opcional, sem verificação automática/fallback |
| Login Code real local | Responsável relatou sucesso e acesso aos dados; registrado em 07/12/2026, antes dos novos grupos |

Escopos identificacao email, método client_secret_post e endpoint de perfil foram
usados pelo roteiro do login local confirmado. Isso não prova o conjunto mínimo
de escopos formalmente autorizado ou garantia de que identificacao seja imutável
em todos os cenários institucionais. O template mantém essas ressalvas.

[Contrato versionado](../../keycloak/suap/contract.example.json),
[provider](../../keycloak/suap/provider.json), [grupos/mappers](../../keycloak/suap/roles.json).
Não é necessário criar outro arquivo de contrato para repetir o ensaio local.

## Política adotada

- Aluno → /suap-alunos → participante.
- Docente → /suap-docentes → professor.
- Strings desconhecidas e ausência → sem concessão automática; não remover grants administrativos.
- Coordenador → exclusivamente administrativo.

FORCE atualiza somente as associações dos dois grupos exclusivos. Não selecionar
múltiplos vínculos: arrays não representam o contrato legítimo do SUAP. Não criar
role direta no usuário para contornar preservação de grants.

## Limitações nativas comprovadas

Advanced Claim to Group é um mapper nativo OIDC, não declarado compatível com
OAuth2 genérico. Executa quando instalado por Admin API na imagem fixa 26.8.2.
O runtime é testado; compatibilidade oficial genérica não é afirmada.

A igualdade nativa aceita elementos de arrays, podendo conceder ambos os grupos
em respostas que violem o contrato String. A extração ainda faz trim em escalares,
logo "Aluno " também pode receber participante. Esses cenários não são seguros
nem satisfazem igualdade literal com o JSON bruto. Não há validação customizada
ou declaração de PASS para esses contraexemplos. [Fontes e detalhes](REVISAO-NATIVA.md).

## Operação e pendências institucionais

[HOMOLOGACAO](HOMOLOGACAO.md) é o procedimento atual, com callback localhost
autorizado, .env privado e dois comandos; produção continua OFF. O agente não
realiza login institucional, recebe tokens ou armazena dados reais.

Confirmar separadamente o Code docente, papéis após os novos mappers, segundo login
real sem duplicação, garantia institucional do ID e aplicações integradas.
O login real informado não comprova esses cenários. Fontes e diagnósticos antigos
ficam como histórico em [RESULTADOS](RESULTADOS.md) e [AUDITORIA](AUDITORIA.md).
O coletor suap_contract_probe.py é complementar/histórico e não é necessário para
o teste de login nativo atual; não usar seu roteiro TLS como pré-requisito.
