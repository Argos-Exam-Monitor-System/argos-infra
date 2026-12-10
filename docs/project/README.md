# ARGOS · Fonte de verdade do projeto

Esta pasta guarda o que vale para todos os repositórios do ARGOS: escopo, requisitos, decisões, contratos comuns, arquitetura, modelo de dados, privacidade e testes. Os demais repositórios não copiam estes documentos; eles apontam para cá.

## Regras

1. **Um lugar para cada coisa.** O que vale para mais de um repositório fica aqui. O que é interno de um repositório (specs de issue, ADRs, decisões de implementação) fica nele.
2. **Precedência.** Em conflito entre um documento de outro repositório, uma issue ou o Drive e esta pasta, vale esta pasta. Dentro dela, o [registro de decisões](decisoes.md) vale sobre os documentos convertidos até eles serem revisados.
3. **Originais em markdown.** Os arquivos daqui são os originais. O Drive guarda só exportações, e quem exporta cita o commit (`0312-Q16`).
4. **Mudança por PR.** Toda mudança entra por PR no argos-infra, com revisão do Murilo. Decisão nova entra no registro com origem e data.
5. **Divergência se registra, não se contorna.** Quem achar um documento, issue ou código que contradiz esta pasta abre PR aqui (se a pasta estiver errada) ou corrige o outro lado, citando o ID da decisão.

## Conteúdo

| Documento | Versão | Conteúdo |
| --- | --- | --- |
| [Registro de decisões](decisoes.md) | Vivo | Todas as decisões que valem para mais de um repositório, com o ID de origem, e o que segue em aberto |
| [Glossário](glossario.md) | Vivo | Nomes a usar e termos em desuso |
| [Declaração do Escopo](requisitos/escopo.md) | 01/12/2026 | Objetivos, limites, entregas, premissas e critérios de aceitação |
| [Documento de Requisitos](requisitos/requisitos.md) | 01/12/2026 | RF-01 a RF-53, RNF-01 a RNF-36, RN-01 a RN-23 e questões em aberto |
| [Arquitetura](arquitetura/README.md) | Vivo | Componentes, comunicação, ambientes e o [C4](arquitetura/c4.drawio) |
| [Modelo de dados](modelo-de-dados/README.md) | DER rev. 3, 01/12/2026 | DBML do DER |
| [Contratos comuns](contratos/README.md) | Vivo | Onde fica cada contrato; eventos e HMAC, blacklist, evidências e identidade |
| [Proteção de dados pessoais](lgpd.md) | Vivo | Inventário de tratamento, retenção, controles e pendências institucionais |
| [NFR-04 · Minimização](testes/nfr-04-minimizacao.md) | Plano 5.6 | Verificação técnica e rastreabilidade para a T42 |
| [Plano de Testes](testes/plano-de-testes.md) | 5.6, 01/12/2026 | Casos, dados, critérios e rastreabilidade |
| [Estratégia de Testes](testes/estrategia-de-testes.md) | 5.5, 01/12/2026 | Abordagem, níveis, riscos e critérios |

Os documentos convertidos levam no topo a origem e o aviso de que decisões posteriores estão no registro.

## Organização da documentação

| Onde | O quê |
| --- | --- |
| `argos-infra/docs/project` | Esta pasta: fonte de verdade universal |
| [`argos-infra/docs/infra`](../infra/README.md) | Desenvolvimento, implantação, operação, SPECs e ADRs da infraestrutura, conforme `0312-Q15` |
| `<repositório>/docs` | Specs de issue, ADRs e documentos internos de cada repositório, com link para cá |

## Para agentes

Antes de implementar uma issue em qualquer repositório, leia o [registro de decisões](decisoes.md) e o contrato do assunto em [contratos](contratos/README.md). Se a issue contradiz esta pasta, siga esta pasta e registre a divergência no PR.
