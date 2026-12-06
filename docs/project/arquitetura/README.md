# Arquitetura

Visão dos componentes, de quem fala com quem e de onde cada um roda. O diagrama C4 (níveis 1 e 2) está em [`c4.drawio`](c4.drawio).

> **Divergência conhecida no C4.** O diagrama ainda mostra o Serviço de Relatórios lendo o PostgreSQL. Vale a decisão `BCK-B5`: ele busca os dados nas rotas internas da API, com API key própria, e não acessa o banco. O diagrama precisa ser corrigido.

## Componentes

| Componente | Repositório | Tecnologia | Frente (`PL-D6`) |
| --- | --- | --- | --- |
| Cliente ARGOS | argos-client | Rust, Windows 10 e 11 (serviço, agente de tela e bandeja; MSI por máquina) | Murilo |
| API / Serviços Centrais | argos-backend | Java 21, Spring Boot 4.x, Spring Modulith, Spring Data JPA, Flyway | Nathan e Vitor |
| Dashboard Web | argos-dashboard | React, TypeScript e Vite | Ayrton |
| Serviço de Evidências | argos-evidence | Rust com Axum | Murilo |
| Serviço de Relatórios | argos-report | Java, Spring Boot e JasperReports; várias instâncias | Ayrton |
| IAM | argos-infra | Keycloak 26, federado com o SUAP | Vitor |
| Mensageria | argos-infra | RabbitMQ 3.13 | Vitor |
| Banco | argos-infra | PostgreSQL 16 | Vitor |
| Objetos | argos-infra | MinIO com Object Lock | Vitor |
| Proxy e observabilidade | argos-infra | Nginx com certbot; Prometheus e Grafana | Vitor |

## Quem fala com quem

| De | Para | Como | Para quê |
| --- | --- | --- | --- |
| Cliente | Keycloak | OIDC com PKCE | Login do participante |
| Cliente | API | REST/HTTPS | Ingresso, heartbeat, blacklist, eventos, saída |
| Cliente | Serviço de Evidências | REST/HTTPS | Envio dos prints |
| Dashboard | Keycloak | OIDC com PKCE | Login de professor e coordenador |
| Dashboard | API | REST e SSE por `fetch` | Telas, alertas ao vivo, prints e PDFs |
| API | PostgreSQL | JPA | Domínio, eventos e metadados |
| API | RabbitMQ | AMQP | Publica `api.eventos.processar` e `api.relatorios.gerar`; consome `api.eventos.processar`, `api.evidencias.recebidas` e `api.relatorios.concluidos` |
| API | MinIO | S3, só leitura | Entregar prints e PDFs à dashboard |
| Serviço de Evidências | MinIO | S3, escrita em `argos-evidence/sessoes/` | Gravar o print |
| Serviço de Evidências | RabbitMQ | AMQP | Publicar `api.evidencias.recebidas` |
| Serviço de Relatórios | RabbitMQ | AMQP | Consumir `api.relatorios.gerar`; publicar `api.relatorios.concluidos` |
| Serviço de Relatórios | API | REST com duas API keys (`0612-chaves-internas`) | Dados da sessão (rotas internas, T51) e reserva da geração (T48) |
| Serviço de Relatórios | MinIO | S3, leitura em `argos-evidence`; leitura e escrita em `argos-relatorios/relatorios/` | Prints no PDF, gravação do PDF e consulta do PDF já gerado quando o pedido é reentregue (T48) |
| Keycloak | SUAP | Federação de identidade | Login institucional |

O cliente e a dashboard nunca acessam RabbitMQ, MinIO nem o banco (RNF-14, RNF-20). O MinIO não é exposto no proxy.

## Ambientes

### Local

`compose.yaml` deste repositório sobe só as dependências, com portas presas a `127.0.0.1`:

| Serviço | Porta |
| --- | --- |
| PostgreSQL | 5432 |
| RabbitMQ | 5672 e 15672 (painel) |
| MinIO | 9000 e 9001 (console) |
| Keycloak | 8081 |
| API | 8080 |
| Dashboard | 5173 |
| Serviço de Evidências | 8082 (proposta) |
| Serviço de Relatórios | 8083 (proposta) |

### Produção

- Uma máquina Linux com Docker Compose rodando o sistema inteiro, com pelo menos 4 GB de RAM (`INF-I1`).
- Um domínio com caminhos: `/` dashboard, `/api` API, `/auth` Keycloak e `/evidence` Serviço de Evidências (`INF-I2`).
- Nginx com certbot na frente, com os três ajustes de `INF-I3` (corpo de 3 MB em `/evidence`, SSE sem buffer, Keycloak em `/auth`).
- Imagens construídas na própria máquina, com cada repositório fixado na tag ou commit do deploy (`INF-I4`).
- Realm `argos` (`0312-Q13`).
- O Serviço de Relatórios escala com `docker compose up --scale` (`INF-I7`).
- Compose em base, desenvolvimento e produção; clone do argos-infra em `/opt/argos/argos-infra`, imagens construídas pela URL do Git na tag de cada serviço e deploy por serviço com `scripts/deploy.sh` (`INF-I8`).

## Modelo de dados

DER rev. 3 em [`../modelo-de-dados/der-rev3.dbml`](../modelo-de-dados/der-rev3.dbml).
