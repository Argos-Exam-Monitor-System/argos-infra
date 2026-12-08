# Resultados e evidências T35-infra

Validação local em 07/12/2026, Linux AMD64 e Docker Compose 5.5.1, no projeto isolado `argos-t35-validation`. A árvore de Infra já continha a SPEC-015 na feature. A API está no merge da T35-backend, Evidências ainda não tem código no `develop`, e a T48 está na `main` de Relatórios. O dashboard de aplicação foi atualizado para a base remota antes do ajuste de Nginx.

## Bases e artefatos

| Componente | Base no Git | Imagem e ID no daemon |
| --- | --- | --- |
| Infra | `develop ce254f8cae909e1505a2e3faed9f9d03ebcdd661`; feature `536ebaa3e101f50171ff56b437da07ac6c764a12` com diff local | Compose local |
| API | `develop e58ac6e3ec845970f4a33d79e4649029ce461626` | `argos-t35-api:e58ac6e3ec84` · `sha256:ed59a62815992f8a5be53e75ba61b20a276a98118ed8355038e26ad4649f540d` |
| Relatórios | `main efc14d928370d228f7b24d2bdcb4aa2324e786b6` com diff da T35 | `argos-t35-report:efc14d928370` · `sha256:49b42b73bc2eb440631d0a199417eca7dcd2ce1cb813b85b510fea38d3d727e4` |
| Dashboard | `develop 8af1430917f341b2a4e3c1b2f554084c3ef42add` com diff de Nginx | `argos-t35-dashboard:8af1430917f3` · `sha256:95623f3ab26696628eb3565eca1af56a938ce10dc1160449072bf2dc83e3d476` |
| Evidências | `develop ea98cadf0a6e6f7ef4bdbc2fdd8a720d2a2ed592` | T22 sem binário ou imagem para validação |
| Prometheus | `prom/prometheus:v3.5.5` | `sha256:332c2f43e7e389d74d3893b55bb02fbbd684208e681eeb604641d5d769c0fe2a` |
| Grafana | `grafana/grafana:12.4.16` | `sha256:982fa6bf18cc38280a30bf08c3b673486067d4805b25a9d4756688a689a993c7` |
| RabbitMQ | `rabbitmq:3.13.7-management-alpine` | `sha256:606d8c0d6b3c18d1da9afc53bc7cdb2a8d5486df91b5a9830e9e07626c9ae281` |
| PostgreSQL | `postgres:16.6-alpine` | `sha256:1d04b9ba1d4996401f2552b51beda8187f175c0645c091e4781134fc9c9a3eef` |
| MinIO | `argos-local-minio:2025-09-06` | `sha256:f9dc8d006b2ec38854efbeed8a5a52e49b1a174162d8abc6ab964335e083f11c` |
| Keycloak | `quay.io/keycloak/keycloak:26.0.7` | `sha256:4388e2379b7e870a447adbe7b80bd61f5fbf04e925832b19669fda4957f05a81` |
| Nginx | `nginx:1.28-alpine` | `sha256:a8b39bd9cf0f83869a2162827a0caf6137ddf759d50a171451b335cecc87d236` |

## Ensaios executados

- **Infra.** `docker compose config --quiet` na base, desenvolvimento, produção com todos os perfis e homologação. `bash tests/t35/check-config.sh` aprovou o scrape e 18 expressões PromQL com o próprio promtool. `bash tests/t35/check-provisioning.sh` aprovou datasource, conectividade, dashboard e amostras JSON de Prometheus e Grafana. `nginx -t` no proxy, bootstrap e Dashboard. Análise ShellCheck 0.11.0 e sintaxe dos scripts passaram.
- **Relatórios.** `./mvnw -B -ntp clean verify` em snapshot isolado no Java 21, com Testcontainers RabbitMQ e MinIO. **99 testes, 0 falhas, 0 erros e 0 ignorados**, incluindo 16 em `ReportFlowTest`. Spotless em 48 fontes, zero violações Checkstyle. JaCoCo **86,86% de linhas** e **64,37% de branches**. A suíte verifica sucesso/falha, observações e buckets, idempotência, retomada concorrente, tamanho e estrutura da mensagem. O IT `ReportComposeIT` não faz parte do Surefire padrão. A rodada integrada abaixo foi feita separadamente com as imagens locais.
- **Dashboard.** `npm ci`, `npm run build`, `npm run lint`, `npm run format:check` e `npm test -- --coverage`. **44 testes em cinco arquivos**, todos aprovados. Cobertura de linhas **81,8%** e de branches **68,37%**. Node 22.22.2 no snapshot e Node 24 no build do Dockerfile. A requisição com marcador sintético em query e `Authorization` gerou acesso JSON sem o marcador.
- **Git.** `git diff --check` limpo em Infra, Report e Dashboard. Backend, Evidências e Cliente não têm diffs da tarefa.

## Ensaio integrado

- Prometheus e Grafana saudáveis. Datasource `argos-prometheus` acessível e dashboard `argos-overview` retornado como provisionado, com 24 painéis/seções. As 18 consultas do navegador retornaram 200. Ausência de login devolveu 401 na API do Grafana. [Captura do painel](grafana-t35.png)
- Alvos UP no Prometheus: API, RabbitMQ e **dois IPs distintos** de Relatórios. Evidências DOWN por ausência da T22. O broker expôs as três famílias detalhadas para as oito filas do vhost `/`, incluindo as quatro DLQs.
- API com login PKCE local de professor e participante. Sessão 201, início 200, ingresso 201, aprovação 200, heartbeat 200, lote válido 202, reenvio 202, lote vazio 400 e encerramento 200. Após consumo, o Prometheus registrou **2 eventos aceitos** e **1 lote recusado**. O total de alertas do projeto era 2, incluindo tráfego de preparação. Métricas 403 sem chave ou com chave incorreta e 200 com a chave local. Uma nova amostra da API continuou UP depois de parar Keycloak.
- Worker real ligado a API, RabbitMQ e MinIO. O backend de referência ainda não publica pedidos reais pela rota pública da T27. O ensaio inseriu dois pedidos sintéticos válidos no banco isolado e os publicou no exchange existente. Os PDFs geral e individual foram autorizados na API de reserva com **35.012 e 36.508 bytes**, uma página cada. No geral, `argos_reports_generated_total` ficou em **1 após a reentrega**, `argos_reports_pdf_size_bytes_sum` registrou **35012**, e houve **1** observação de duração bem-sucedida. No individual, o contador registrou **1** com o template final. `api.relatorios.gerar` mostrou **1** mensagem pronta enquanto os workers estavam parados, e consumiu após a retomada.
- HTTPS de produção ensaiado com certificado sintético na mesma topologia Docker. O listener interno do Nginx em 8443 entregou a rota T51 com 200 e o listener público em 443 respondeu 404 para ela. Os dois workers ficaram saudáveis.
- Indisponibilidade da API deixou `up{job="api"}` em 0 enquanto RabbitMQ e os dois Reports permaneceram em 1. A API voltou a 1 após reinício sem reconfigurar Prometheus. Com Prometheus e Grafana ambos parados, a API continuou saudável. Após o reinício dos coletores, uma amostra anterior e a preferência persistida do Grafana continuaram acessíveis.
- Logs observados em API, Relatórios, RabbitMQ, MinIO, Keycloak, PostgreSQL, Dashboard, Nginx, Prometheus, Grafana, `rabbitmq-init` e `minio-init`. O PostgreSQL foi conferido em `PGDATA/log`. O [registro sanitizado](logs.jsonl) preserva campos selecionados. Bootstrap, renovação ACME e Evidências não tiveram execução real no ensaio. Limitações de stdout e logs de erro no [contrato](../../docs/infra/observability.md#logs).

## Aceite da SPEC-015

| ID | Estado | Evidência ou pendência |
| --- | --- | --- |
| CA-01 | PASS | Promtool e prontidão com volume. |
| CA-02 | PASS | Scrape de API autorizado com tráfego real. |
| CA-03 | BLOCKED | T22 ainda sem serviço. |
| CA-04 | PASS | Dois workers reais coletados, geração autorizada. |
| CA-05 | PASS | Três famílias de filas coletadas na imagem RabbitMQ 3.13.7. |
| CA-06 | PASS | Grafana saudável, datasource provisionado e conectado. |
| CA-07 | PASS | Dashboard provisionado automaticamente pelo volume novo. |
| CA-08 | BLOCKED | O painel lista os quatro jobs. Evidências permanece DOWN. |
| CA-09 | BLOCKED | Séries e painéis da API, do Report e do RabbitMQ verificados. Falta o painel de requisições, falhas e duração da T22 com séries reais. |
| CA-10 | PASS | Oito filas identificadas por nome e vhost. Ensaio de acúmulo e consumo na fila de Relatórios. |
| CA-11 | PASS | Geração autorizada e reentrega contabilizada uma vez. Validação pública da T27 é dependência externa. |
| CA-12 | PASS | Tamanho, duração e buckets expostos. Teste de retomada sem nova amostra de renderização. |
| CA-13 | PASS | Campos de mensageria preservados. Tamanho e duração consultáveis somente no Prometheus dentro do escopo do painel provisionado. |
| CA-14 | BLOCKED | JSON amostrado nos serviços disponíveis, limitações de bootstrap e erros registradas. Falta o serviço de Evidências. |
| CA-15 | A EXECUTAR | Marcador de query/header ausente no acesso do Dashboard, senha ausente no smoke de coletores e labels de Report testadas. Falta validação integral com T22 e dados sintéticos de todos os fluxos. |
| CA-16 | PASS | Amostra histórica do Prometheus e preferência do Grafana verificadas após reinício. |
| CA-17 | PASS | Falha da API não interrompeu os outros alvos disponíveis. As aplicações seguiram independentes dos coletores. |
| CA-18 | PASS | A coleta voltou após religar a API, sem reconfiguração. |
| CA-19 | PASS | Localmente, chave da API, autenticação do Grafana, ausência de portas públicas dos coletores em produção no Compose e isolamento da rota interna no teste Nginx. |
| CA-20 | PASS | Descoberta de dois endpoints independentes de Report. |
| CA-21 | PASS | Compose, scrape, PromQL, provisioning, sintaxe e Nginx. |
| CA-22 | PASS | Suítes locais e verificações estáticas dos três repositórios alterados. |
| CA-23 | PASS | Contrato, roteiro e evidências de execução disponíveis. |
| CA-24 | A EXECUTAR | CI remoto após abertura dos PRs. |
| CA-25 | A EXECUTAR | Revisão humana e integração. |

Para a T42, aproveitar a evidência de filas/degradação no recorte de MQ-009, retenção e retorno do worker em RPT-009, e renderização geral/individual em CT-086 e CT-087. O projeto isolado usou um pedido sintético válido para substituir apenas a publicação pública da T27. MQ-008 depende da T22. Este registro não aprova todos os passos dos casos do plano oficial.

## Commits e PRs sugeridos

Cada conjunto está na branch `feature/observabilidade-prometheus-grafana`. A revisão do Report e do Dashboard pode ocorrer em paralelo. A integração final em Infra depende de Report, Dashboard, T22 e da T27 para o aceite completo pela interface pública. O PR Infra pode ser revisado antes, com os critérios bloqueados identificados. Coordenar conflitos em Compose e Nginx com os PRs de federação SUAP e administração do Keycloak.

| Repositório e destino | Arquivos por commit | Mensagem sugerida |
| --- | --- | --- |
| `argos-report` → `main` | `ReservedReportGeneration.java`, `metrics/ReportMetrics.java`, `application.properties`, `ReportFlowTest.java`, `README.md` | `feat: medir finalizações e histogramas de relatórios` |
| `argos-dashboard` → `develop` | `docker/nginx.conf` | `feat: produzir logs de acesso JSON na dashboard` |
| `argos-infra` → `develop` | `compose*.yaml`, `.env*.example`, `observability/`, `rabbitmq/{enabled_plugins,observability.conf,provision.sh}`, `minio/provision.sh`, `nginx/`, `.github/workflows/infra-ci.yml`, `tests/t35/`, `README.md`, `docs/infra/observability.md`, SPEC-015 e índice | `feat: provisionar Prometheus e Grafana no Compose` |

- **Report — [Feature] Medir a finalização de Relatórios na T35-infra.** Registrar o primeiro `ready` autorizado, reaproveitar as distribuições, habilitar buckets e ECS. Validar reentrega, retomada e formato de mensagem com os testes existentes ampliados.
- **Dashboard — [Feature] Registrar acessos da Dashboard em JSON.** Configurar status, rota normalizada e correlação no Nginx. Referenciar testes do build Docker e requisição com marcador sintético.
- **Infra — [Feature] Provisionar a observabilidade da T35-infra.** Entregar Prometheus, Grafana, filas, logs, HTTPS interno de Report e CI. Anexar este registro e a matriz de critérios, com as dependências T22 e T27. Cada PR referencia argos-infra#15.
