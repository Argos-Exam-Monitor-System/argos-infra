# SPEC-089 — Alinhar o CI do tema Keycloak ao login por email e senha

| Campo | Valor |
| --- | --- |
| Repositório / issue | [argos-infra #89](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/89) |
| Tipo | Correção de regressão de testes |
| Status | EM TESTES |
| Versão | 1.0 |
| Base | `b10c592ab9d3c6c49d3d99d2f63f539617c21ddc` (develop) |
| Branch / destino | `fix/ci-tema-keycloak-login-local` → develop |
| Escopo | Preservar a opção de email/senha em produção conforme solicitação de 11/12/2026 e PR #82; revisão humana pendente |

## 1. Contexto e objetivo

O [PR #82](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/82)
substituiu a restrição por nome do realm por `realm.password` no tema.
O CI da develop e do [PR #88](https://github.com/Argos-Exam-Monitor-System/argos-infra/pull/88)
falha no teste que exige ausência do formulário em produção. Evidências:
[48546419397](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48546419397),
[48621397086](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48621397086)
e [48788172502](https://github.com/Argos-Exam-Monitor-System/argos-infra/actions/runs/48788172502).
Erro: `AssertionError: Produção expõe opção local`.

## 2. Escopo e limites

Atualizar apenas o executor do tema, seu guia e esta documentação técnica.
Não mudar template, JSON dos realms, fluxo real, usuários, papéis, tokens, clientes,
CI, deploy, Direct Access Grants ou autocadastro. Usar fixture sintética em
contêiner descartável, sem acesso ao SUAP real ou à produção.

## 3. Rastreabilidade e decisão pendente

- PR #82: formulário local quando o fluxo permite senha.
- SPEC-014 RT-10/CA-14, CT-001, CT-003, TRN-05: política institucional anterior
  prevê SUAP obrigatório. A solicitação atual preserva o comportamento já
  implantado, mas não constitui ratificação coletiva dessa mudança de política.
  Conciliar a documentação comum e a SPEC-014 em revisão própria da equipe.
- SPEC-029: validade dos tokens 300/18000 s; manter PKCE S256.
- SPEC-016: Infra CI obrigatório; não suprimir testes.

## 4. Critérios de aceitação

| ID | Critério | Estado |
| --- | --- | --- |
| CA-01 | Realm argos isolado com fluxo de senha: formulário e alternância disponíveis, sem link ativo se IdP ausente | A EXECUTAR |
| CA-02 | IdP SUAP sintético habilitado: link do broker e formulário coexistem | A EXECUTAR |
| CA-03 | Login nativo por email com Authorization Code + PKCE nos dois clients, azp e tempos preservados | A EXECUTAR |
| CA-04 | Fluxo exclusivamente institucional REQUIRED redireciona ou rejeita hint vazio sem abrir formulário | A EXECUTAR |
| CA-05 | Suite nas imagens 26.0.7 e 26.8.2, demais checks e revisão humana | A EXECUTAR |

## 5. Plano e registro de validação

1. Conferir a falha preexistente e o diff do #88; confirmada nos logs citados.
2. Atualizar as duas asserções obsoletas, acrescentar login real por email em
   fixture descartável e manter as verificações negativas do fluxo REQUIRED.
3. Atualizar guia e índice; não alterar fontes comuns.
4. Executar `python tests/keycloak-theme/runtime.py` e o mesmo comando com
   `--image quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3`
   pelo Infra CI. Execução Docker local não disponível nesta intervenção.
5. Revisar o PR, conferir CI e integrar somente após aprovação. Reexecutar o CI
   da T42 sobre a develop corrigida.

## 6. Definition of Done

- [x] Causa localizada e escopo documentado.
- [x] Testes atualizados sem alterar configuração real ou desativar checks.
- [ ] CI aprovado nas duas versões.
- [ ] Revisão humana e integração.
- [ ] Política institucional conciliada em entrega própria (dependência externa).
