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

## Revisão 1.2 · 09/12/2026

Foram executados `git status`, `git branch --show-current`, `git remote -v`,
`git fetch origin`, `git switch develop` e `git pull --ff-only origin develop` nos
seis clones. Os HEADs já correspondiam a `origin/develop` após a atualização.

| Repositório | Branch anterior | SHA de `develop` e `origin/develop` | Branch de trabalho |
| --- | --- | --- | --- |
| argos-infra | `develop` | `b4791e8c9bfe5e9671be920b08d80ce4e31619e9` | `fix/observabilidade-dev-prod` |
| argos-backend | `develop` | `9286fe37e8c3aa2f838c44b51a08ada1335c0ec8` | Consulta e execução do JAR |
| argos-dashboard | `develop` | `0fe8b727a332da5e7f7c6f169c4d92b6d20730ce` | Consulta e execução de Vite |
| argos-client | `develop` | `5da8cfff68d2b540467358fc8fbc373d0a1f5612` | Consulta dos contratos |
| argos-evidence | `develop` | `ccb8fa7df9034111866e526a6e65bff53a788431` | Consulta e execução do binário T22 |
| argos-report | `develop` | `6a57a370582dc753041f670d780ecd50da11a9cc` | Consulta e execução do JAR T48 |

A T35-infra e a chave da API constam nos merges #59 e #58. A T35-backend
consta no #52. A T22 de Evidências consta no #8, com complemento AMQP no #10.
O fluxo integrado usou a T23 e a T27 no backend. O domínio
`argos.murlok.dev` consta na evidência NFR-01 anexada à issue da T34 e no
[guia de deploy](../../docs/infra/deploy.md).

### Ambiente habitual executado

- `docker compose up -d --build` e `docker compose ps -a` no Linux com Docker
  Engine 29.8.2 e Compose 5.5.1. Seis serviços `healthy`, incluindo Prometheus e
  Grafana iniciados no comando padrão. Dois jobs encerrados com código 0.
- Builds de API e Relatórios com `./mvnw -B -ntp -DskipTests package` e Evidências
  com `cargo build --locked --bin argos-evidence`. Saúde/disponibilidade local
  com HTTP 200 em 8080, 8081, 8082, 8083, 5173, 9090 e 3000.
- Quatro jobs em `UP`. A API respondeu 403 sem chave ou com chave incorreta
  e 200 com a chave local. O RabbitMQ informou 8 filas (4 DLQs) com labels
  individuais, incluindo consumidores. Na amostra local, Grafana ocupou
  107,4 MiB e Prometheus 31,31 MiB, com uso de CPU abaixo de 1% no instante.
- Requisições equivalentes ao roteiro Insomnia foram executadas via Python
  com contas fictícias, PKCE do Keycloak real, HMAC e o JPEG sintético do
  repositório. O lote respondeu 202 inclusive no reenvio, o lote vazio voltou
  400 e o upload retornou 201 e depois 200 na repetição. A solicitação pública
  do relatório geral retornou 202 e o download do PDF retornou 200.
- Diferenças observadas por uma execução sintética com linha de base:

  | Série | Diferença |
  | --- | --- |
  | `argos_events_accepted_total` | +2 |
  | `argos_alerts_generated_total` | +3 no fluxo completo, incluindo demais eventos da sessão |
  | `argos_batches_rejected_total` | +1 |
  | `argos_evidence_http_requests_total{status_class="2xx"}` | +3, incluindo a coleta entre os dois uploads |
  | `argos_reports_generated_total{type="general"}` | +1 |
  | `argos_reports_stored_total{type="general"}` | +1 |
  | `argos_reports_pdf_size_bytes_count` e `argos_reports_generation_seconds_count` | Observações presentes no Prometheus |

- Todas as 23 expressões do painel foram executadas pela API do datasource
  do Grafana, com séries reais para cada uma na janela do teste. A pausa de
  Evidências mostrou `up=0` e a retomada `up=1`. Após `docker compose restart
  prometheus grafana`, 20 amostras de RabbitMQ anteriores ao reinício estavam
  disponíveis e o painel voltou com o mesmo UID e 28 painéis/seções.

### Configuração de produção executada localmente

- Validação das duas configurações Prometheus com `promtool check config` e das
  23 expressões com `promtool check rules`. Configuração Compose conferida com
  os exemplos, sem portas de aplicação publicadas na composição oficial de produção.
- `T35_TEST_DOMAIN=argos.murlok.dev bash tests/t35/check-provisioning.sh` exercitou
  TLS local com certificado sintético, `nginx -t`, rota com barra final, login,
  CSS, JavaScript, cookie seguro, upgrade WebSocket (101), datasource e
  dashboard. Senha padrão recusada. A API do Grafana retornou 401
  para requisições anônimas do dashboard e datasource. Os endpoints internos
  testados pelo proxy retornaram 404. As 23 consultas passaram pelo
  datasource e o Prometheus respondeu ao teste de alvo ausente.
- Duas réplicas sintéticas de Relatórios foram descobertas com instâncias
  distintas pelo DNS Docker. Ambas retornaram um zero numérico real.
- ShellCheck dos scripts, actionlint de `infra-ci.yml` e `nginx -t` do proxy,
  bootstrap e Dashboard passaram. A leitura de 11 fontes de logs locais
  encontrou JSON em todas, sem correspondência com as chaves do `.env` nem com
  o padrão de JWT pesquisado. O teste do proxy usou um marcador sintético no
  header de autorização e na query string e verificou a ausência nos logs.
- Validação do T38 com `bash carga/check.sh` aprovou 8 testes e o vetor do k6 em
  1 iteração. T33 estática aprovou 8 checks e 19 testes de ferramentas com
  `python3 tests/t33/check_config.py` e `python3 tests/t33/test_contract_tools.py`.
  O smoke localhost da T33 registrou 2 resultados PASS.
- A execução pelo aplicativo gráfico Insomnia, a implantação com o
  certificado real, a verificação de capacidade do servidor e o CI remoto do
  PR ficam para revisão. O ensaio não alterou o servidor publicado.
