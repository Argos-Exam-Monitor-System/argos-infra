# Documentação da infraestrutura

| Documento | Uso |
| --- | --- |
| [Desenvolvimento](servicos-locais.md) | Ambiente local, aplicações no host, Keycloak e diagnóstico |
| [Deploy em produção](deploy.md) | Primeira instalação, atualizações, saúde, certificados e rollback |
| [Operação](operacao.md) | Provisionamento, migrações e preservação de dados no RabbitMQ e no MinIO |
| [Observabilidade](observability.md) | Acesso, alvos, métricas, retenção e logs |
| [Tema de login do Keycloak](tema-login-keycloak.md) | Configuração e validação do tema |
| [SPECs](specs/README.md) e [ADRs](adr/README.md) | Especificações por issue e decisões arquiteturais |
| [CI de infraestrutura](specs/016-validacao-compose-ci.md#14-procedimentos-atuais) | Checks do Compose, scripts e JSON |

Requisitos, contratos, decisões compartilhadas e testes oficiais ficam na [fonte de verdade do projeto](../project/README.md). Resultados de ensaios permanecem nos respectivos roteiros em [tests](../../tests) e [carga](../../carga).
