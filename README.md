# ARGOS · Infraestrutura

O ARGOS apoia o acompanhamento de avaliações presenciais. Durante uma sessão autorizada, o Cliente registra sinais da estação do participante. O docente acompanha a sessão no Dashboard e avalia os alertas no contexto da prova.

O `argos-infra` reúne as dependências compartilhadas do sistema e define como elas são configuradas em desenvolvimento e produção. É o ponto de partida para quem precisa integrar um componente, entender o caminho de um evento ou operar uma instalação do ARGOS.

## O que a infraestrutura oferece

- **Ambiente local reproduzível.** O Docker Compose prepara banco, autenticação, mensageria e armazenamento para conectar as aplicações executadas no host. O realm de desenvolvimento do Keycloak inclui contas fictícias para testar os fluxos dos papéis da aplicação.
- **Provisionamento de filas e armazenamento.** Jobs do Compose configuram filas, filas de mensagens com falha (DLQs), buckets privados e credenciais por serviço. Isso dá aos componentes um conjunto comum de dependências para trocar eventos e armazenar evidências e relatórios.
- **Deploy e atualização por versão.** A configuração de produção reúne as aplicações atrás do Nginx, com HTTPS e renovação de certificados pelo Certbot. O script de deploy permite atualizar um serviço pela versão aprovada.
- **Diagnóstico da instalação.** Healthchecks, logs e métricas ajudam a verificar a saúde dos serviços, o volume de mensagens nas filas e o processamento de relatórios.

## Arquitetura

O Nginx recebe tráfego HTTPS e encaminha as requisições ao Dashboard, à API, ao Keycloak e, quando ativo, ao Serviço de Evidências. Dashboard e Cliente usam o Keycloak para autenticação. O Backend usa PostgreSQL para os registros relacionais, RabbitMQ para o processamento assíncrono e MinIO para a consulta de evidências e relatórios. Evidências recebe arquivos do Cliente e Relatórios processa pedidos em segundo plano. Prometheus coleta métricas, que o Grafana exibe.

| Repositório | Responsabilidade |
| --- | --- |
| [argos-dashboard](https://github.com/Argos-Exam-Monitor-System/argos-dashboard) | Acompanhamento e análise das sessões |
| [argos-backend](https://github.com/Argos-Exam-Monitor-System/argos-backend) | API, autorização, eventos e orquestração |
| [argos-client](https://github.com/Argos-Exam-Monitor-System/argos-client) | Aplicação Windows do participante |
| [argos-evidence](https://github.com/Argos-Exam-Monitor-System/argos-evidence) | Recepção e armazenamento de evidências |
| [argos-report](https://github.com/Argos-Exam-Monitor-System/argos-report) | Geração assíncrona de PDFs |

Consulte a [arquitetura C4](docs/project/arquitetura/README.md) para os limites e as comunicações entre componentes.

## Documentação

| Local | Conteúdo |
| --- | --- |
| [docs/project](docs/project/README.md) | Fonte de verdade do projeto. Inclui [LGPD](docs/project/lgpd.md) e o [Plano de Testes 5.6](docs/project/testes/plano-de-testes.md) |
| [docs/infra](docs/infra/README.md) | Documentação técnica interna. Inclui [desenvolvimento](docs/infra/servicos-locais.md), [deploy](docs/infra/deploy.md), [observabilidade](docs/infra/observability.md) e [operação](docs/infra/operacao.md) |
| [SPECs](docs/infra/specs/README.md) e [ADRs](docs/infra/adr/README.md) | Especificações por issue e registro técnico de decisões arquiteturais |

## Desenvolvimento

Use Git, Docker Engine e Docker Compose 2.24.4 ou posterior. Em Docker Desktop 4.34+, habilite a [rede do host](https://docs.docker.com/engine/network/drivers/host/#docker-desktop) para os coletores e confira o acesso por loopback. Reserve as portas locais listadas abaixo.

```bash
git clone https://github.com/Argos-Exam-Monitor-System/argos-infra.git
cd argos-infra
git switch develop
cp -n .env.example .env
```

Preencha `ARGOS_DEV_PASSWORD`, `ARGOS_METRICS_API_KEY` e as credenciais do Grafana (`GRAFANA_ADMIN_USER` e `GRAFANA_ADMIN_PASSWORD`) no `.env`. Substitua as demais credenciais e chaves de exemplo. O Compose combina a base compartilhada com o override local, que publica as portas da infraestrutura apenas em loopback. Execute na raiz do clone.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
```

| Execução | Serviço | Endereço padrão | Finalidade e acesso |
| --- | --- | --- | --- |
| Compose | PostgreSQL | `127.0.0.1:5432` | Banco da aplicação. Credenciais `POSTGRES_*` |
| Compose | RabbitMQ | `127.0.0.1:5672`, console em `http://127.0.0.1:15672`, métricas em `127.0.0.1:15692` | Filas AMQP. Credenciais por serviço e administração separada |
| Compose | MinIO | `http://127.0.0.1:9000`, console em `http://127.0.0.1:9001` | Objetos privados. Identidades S3 por serviço e administração separada |
| Compose | Keycloak | `http://localhost:8081` | Autenticação. Realm `argos-dev` e contas fictícias para testes |
| Compose | Prometheus e Grafana | `http://127.0.0.1:9090` e `http://127.0.0.1:3000` | Métricas em loopback. Grafana com credencial própria |
| Host | API e Dashboard | `http://127.0.0.1:8080` e `http://localhost:5173/login` | API e interface web via Keycloak |
| Host | Evidências e Relatórios | `127.0.0.1:8082` e `127.0.0.1:8083` no roteiro local | Upload autenticado e worker AMQP com endpoint de saúde |
| Host Windows | Cliente | Aplicativo na bandeja | Login institucional ou realm local de teste e ingresso na sessão |

Desenvolvimento e produção usam Keycloak 26.8.2 fixado por digest. Para configurar a federação SUAP, consulte a [homologação local](tests/t33/HOMOLOGACAO.md) e a [atualização de papéis em produção](docs/infra/deploy.md#atualizar-os-papéis-suap).

Em `docker compose ps -a`, verifique a saúde dos serviços permanentes e confirme que os jobs `rabbitmq-init` e `minio-init` terminaram com código 0. Para executar uma aplicação no host, siga o README do repositório correspondente e use as portas acima para configurar suas dependências.

Use `docker compose logs --tail=100 <serviço>` para diagnóstico e `docker compose stop` ao encerrar. `docker compose down` também preserva os volumes quando executado sem opções de remoção de volumes.

## Produção

O login atual oferece SUAP ou email/senha pelo tema do Keycloak, conforme a
autorização de 09/12/2026 para a apresentação. Em realms existentes, o deploy da
dashboard não troca o fluxo: siga a [aplicação da escolha de login](docs/infra/tema-login-keycloak.md#aplicar-a-escolha-no-realm-de-produção-existente).

Na primeira instalação, prepare o servidor Linux, configure o domínio e preencha o `.env` protegido com os perfis e as versões dos serviços. O servidor constrói as imagens das aplicações a partir das referências Git configuradas no Compose de produção. O comando `bash scripts/deploy.sh certificado` emite o certificado e `bash scripts/deploy.sh infra <versão>` constrói e sobe a stack. O Nginx redireciona HTTP para HTTPS e recarrega o certificado renovado pelo Certbot.

Em uma instalação existente, consulte as versões ativas e o estado dos serviços com `bash scripts/deploy.sh status`. Para atualizar um componente, informe o serviço e a versão aprovada ao script. O guia detalha as verificações de saúde, o procedimento de rollback e os cuidados com os volumes. [Guia de deploy](docs/infra/deploy.md)

## Observabilidade e proteção de dados

Prometheus e Grafana iniciam com o Compose padrão. No desenvolvimento, o Prometheus coleta métricas das aplicações no host e do RabbitMQ em loopback. Em produção, acesse `https://<domínio>/grafana/` com uma conta do Grafana. O Prometheus fica na rede interna do Docker. Consulte os alvos e o acesso administrativo no [guia de observabilidade](docs/infra/observability.md).

O sistema usa HTTPS na borda, papéis e escopo de sessão no Backend, segredos fora do Git e buckets privados com proteção de evidências. A meta de retenção para eventos, evidências e relatórios é de 180 dias. A [documentação de LGPD](docs/project/lgpd.md) registra o alcance do expurgo, o aviso provisório e a base legal pendente.
