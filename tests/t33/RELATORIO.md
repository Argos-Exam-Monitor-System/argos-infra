# T33 / issue #14 — Papéis nativos por vínculo String

07/12/2026, feature/federacao-keycloak-suap. A configuração usa somente Keycloak
oficial 26.8.2 por digest. Java próprio, Maven, SPI e imagem customizada continuam
removidos. Não foram acrescentados serviços ou scripts administrativos.

## Configuração vigente

O contrato de GET /api/rh/eu/ tem tipo_usuario String. O SUAP informa o vínculo da
identidade autenticada; a aplicação não seleciona vínculos simultâneos. Aluno foi
observado diretamente e Docente informado pela equipe com experiência anterior.

| tipo_usuario | Grupo exclusivo FORCE | Realm role herdada |
| --- | --- | --- |
| Aluno | /suap-alunos | participante |
| Docente | /suap-docentes | professor |
| String desconhecida/ausente | Nenhum grupo SUAP | Nenhuma concessão automática |

[keycloak/suap/roles.json](../../keycloak/suap/roles.json) declara dois mappers
nativos oidc-advanced-group-idp-mapper, regex false e syncMode FORCE. Os helpers
existentes aplicam os grupos/role mappings/IdP por Admin REST API com backup,
preflight, read-back e reaplicação idempotente. Configurações alheias ou divergentes
são recusadas. Roles administrativas diretas e grupos externos são preservados.
As associações dos dois grupos SUAP pertencem à federação e não devem ser manuais.
Coordenador continua exclusivamente administrativo; nenhum mapper o concede.

Matrícula vem de identificacao → username → claim matricula String, com zeros
iniciais; sub permanece o ID do Keycloak. Nomes são importados pelo broker. Email
é selecionado em email_academico, opcional e não verificado automaticamente. Não
há cadeia de fallback ou importação de endereços extras/CPF/dados desnecessários.
Clients, PKCE S256, tempos 18000/300 e SSO 18000/36000 são preservados.

## Limites que permanecem explícitos

O mapper Advanced Claim to Group declara compatibilidade somente com OIDC, não
com OAuth2 genérico. Não é anunciado em /mapper-types do provider oauth2. A
instalação via API e execução funcionam na imagem fixa testada; não representam
compatibilidade oficial genérica. Cada atualização exige repetir a regressão.
Fontes: [mapper](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AdvancedClaimToGroupMapper.java)
e [extração](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AbstractJsonUserAttributeMapper.java).

Arrays são violações do contrato, não vínculos legítimos. O mapper pode conceder
um ou ambos os grupos diante de arrays contendo Aluno/Docente; esses casos não
são seguros. A extração também remove espaços nas pontas de Strings escalares:
"Aluno " pode conceder participante. A configuração usa igualdade sem regex,
mas não garante comparação literal do JSON bruto. Os testes registram esses
contraexemplos como LIMITATION, sem validadores próprios ou flexibilizar critérios.

## Login institucional real

O responsável relatou sucesso no login SUAP e acesso aos próprios dados após o
roteiro localhost. Registro em 07/12/2026, sem armazenar perfil/token/credenciais.
Esse teste ocorreu antes desta configuração de grupos. A role participante no
SUAP real precisa ser conferida no novo login; Docente real, segundo login sem
duplicação e aplicações integradas não são presumidos a partir do relato.

## Operação, testes e pendências

[HOMOLOGACAO](HOMOLOGACAO.md): mesmos dois comandos, sem certificado/hosts,
com reaplicação sobre o ensaio próprio; permite repetir login e verificar roles no
access token. [README](README.md) e [RESULTADOS](RESULTADOS.md): comandos e evidências
sintéticas, com separação entre casos válidos e contraexemplos.

Produção OFF; realm/banco/volumes habituais e outros repositórios não são alterados.
O comando manual só habilita o realm marcado do ensaio argos-suap-local. Os testes
criam outros projetos exclusivos e limpam somente recursos próprios. Instalações
que usaram a extensão antiga precisam da revisão/migração já documentada; nenhuma
migração foi executada aqui.

CT-001 (dashboard docente), CT-003 (desktop), CT-005 (ingresso/associação) e TRN-05
(integração/publicação/transição) permanecem pendentes de execução integrada.
CI remoto/CA-07 da SPEC-016, ociosidade longa e revisão/merge continuam A EXECUTAR.
Plano B de produção permanece OFF. Nenhum commit, push, merge ou deploy executado.

## Resultado da execução desta revisão

31 testes estáticos/de contrato PASS (8 + 18 + 5); suíte T33 passou para os casos
canônicos String nos dois clients e registrou os contraexemplos de arrays/trim
como LIMITATION. Grupos FORCE, preservação administrativa, coordenador manual e
matrícula String no JWT comprovados. Regressões T02/T55 padrão, localhost/reaplicação,
Compose e checks locais do CI (Actionlint/ShellCheck/Nginx/sintaxe) PASS.
[Evidências](native-roles-verificacoes.json), [detalhes](RESULTADOS.md).
Contêineres/redes habituais ficaram idênticos e volumes anteriores preservados;
4 volumes novos da T55 foram mantidos, sem down -v ou limpeza global.
