# SPEC-012 — Dockerfiles, Compose de produção e deploy

## Metadados

| Campo | Valor |
| --- | --- |
| Identificador da spec | SPEC-012 |
| Repositório | argos-infra (e um `Dockerfile` em cada serviço) |
| Issue: número e título | #12 — T34 · Dockerfiles, Compose do sistema e deploy (build no servidor) |
| Identificador da tarefa | T34 |
| Link da issue | https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12 |
| Tipo | Feature |
| Status | EM REVISÃO |
| Versão | 1.1 |
| Responsável | @murlokfs (assumiu a T34 em 05/12/2026) |
| Sprint | Sprint 6 |
| Estimativa | 8 SP |
| Dificuldade | Alta |
| Dependências | #7 (T03-infra), #29 (T55, realm `argos`, PR #41), #10 (T50, domínio) |
| Branch / destino | `feature/compose-producao-deploy` → `develop` |
| Fontes documentais | `docs/project/decisoes.md` (`INF-I1` a `INF-I4`, `INF-I7`, `INF-I8`, `0312-Q13`, `007-R-02`), `docs/project/contratos/evidencias.md`, `docs/project/arquitetura/README.md`, versão de 05/12/2026 |

Aprovação: escopo e organização decididos pelo Murilo em 05/12/2026 e registrados na `INF-I8` (PR #39).

Correção do JWKS: autorizada pelo Murilo em 10/12/2026 ao solicitar PR próprio
na infraestrutura para desbloquear a homologação do MSI (argos-client#33),
dentro do roteamento da T34 e do contrato vigente de identidade (`API-Q-07`).

## 1. Contexto

O sistema precisa rodar inteiro numa máquina Linux com Docker Compose, atrás de um domínio com HTTPS (`INF-I1` a `INF-I3`), com as imagens construídas no próprio servidor a partir de uma versão fixa de cada repositório (`INF-I4`). A `INF-I8` definiu a organização: base comum em `compose.yaml`, desenvolvimento em `compose.override.yaml`, produção em `compose.prod.yaml`, servidor em `/opt/argos/argos-infra` e deploy por serviço com `scripts/deploy.sh`.

## 2. Objetivo

Deixar no repositório tudo o que o servidor precisa para subir o sistema e atualizar cada serviço com um comando, e um `Dockerfile` em cada serviço.

## 3. Escopo

- `compose.prod.yaml`: Keycloak de produção em `/auth` com o realm `argos`; API, Serviço de Evidências, Serviço de Relatórios e dashboard construídos pela URL do Git na versão do `.env`; Nginx com certbot; reinício automático e limites de memória; só as portas 80 e 443 publicadas.
- `.env.prod.example`: todas as variáveis, com valores fictícios para o CI.
- `nginx/templates/`: proxy público com os ajustes da `INF-I3`; `nginx/bootstrap/`: Nginx temporário para o primeiro certificado.
- `scripts/deploy.sh`: `status`, deploy por serviço, deploy da infra e emissão do certificado, com trava e registro.
- CI: Compose de produção com todos os perfis, `nginx -t` dos dois templates na imagem usada em produção e `shellcheck` dos scripts.
- `docs/infra/deploy.md`: passo a passo do servidor.
- Um `Dockerfile` multi-stage na raiz de argos-backend, argos-report, argos-dashboard e argos-evidence, em PRs próprios.

## 4. Fora do escopo

- Domínio e DNS (T50), federação SUAP (T33), Prometheus e Grafana (T35-infra).
- Código do Serviço de Evidências (T22) e do Serviço de Relatórios (T48): os dois ficam atrás dos perfis `evidencias` e `relatorios` até existirem.
- Chave do token da prova (T15) e API key interna (T51): ficaram fora desta entrega e entraram no Compose em 06/12, com a chave de assinatura, o segredo HMAC e as duas API keys internas (T48 e T51) gerados no servidor ([deploy](../deploy.md#segredos-da-api)).
- Deploy automático por workflow (registrado na `INF-I8` como passo seguinte): T56, [SPEC-051](051-deploy-automatico-por-release.md).
- Tornar obrigatória a existência do `compose.prod.yaml` no CI: ficou para depois do merge, em PR próprio, para não conflitar com o PR #41, e foi feito em 06/12 (SPEC-016, RT-06).

## 5. Rastreabilidade

| Tipo | Identificador oficial | Fonte e relação |
| --- | --- | --- |
| Decisões | `INF-I1`, `INF-I2`, `INF-I3`, `INF-I4`, `INF-I7`, `INF-I8` | `docs/project/decisoes.md`: máquina, domínio e caminhos, Nginx, build no servidor, escala dos relatórios, organização |
| Decisões | `0312-Q13`, `007-R-02` | Realm `argos` só em produção; API não sobe sem `KEYCLOAK_ISSUER_URI` |
| Contrato | `API-Q-07` | `docs/project/contratos/identidade.md`: JWKS público da API em `/.well-known/jwks.json` para token da prova e blacklist |
| RNF | RNF-14, RNF-20, RNF-28 | Cliente e dashboard não acessam MinIO, RabbitMQ nem banco; print de até 2 MB |
| Caso de teste | NFR-01 | Proteção de comunicação (issue #12) |
| Issue | #12, #29, #10 | T34, T55, T50 |

## 6. Regras de negócio

- Nenhuma porta além de 80 e 443 é publicada; MinIO, RabbitMQ, banco e as rotas `/api/v1/internal/` não passam pelo proxy (RNF-14, RNF-20).
- O realm de desenvolvimento e suas contas fictícias nunca sobem em produção (`0312-Q13`).
- Cada serviço roda numa versão fixa e registrada (`INF-I4`, `INF-I8`).

## 7. Requisitos técnicos

- **RT-01 — Arquivos e ambiente.** O servidor usa `COMPOSE_FILE=compose.yaml:compose.prod.yaml` no `.env` (`chmod 600`). Sem isso o `deploy.sh` recusa rodar. O override de desenvolvimento exige `ARGOS_DEV_PASSWORD` e falha se for carregado por engano.
- **RT-02 — Keycloak.** `start --import-realm`, `KC_HOSTNAME=https://<domínio>/auth`, `KC_HTTP_RELATIVE_PATH=/auth`, `KC_HTTP_ENABLED=true`, `KC_PROXY_HEADERS=xforwarded`, `KC_HTTP_MANAGEMENT_RELATIVE_PATH=/` (o healthcheck da base continua em `/health/ready`) e `ARGOS_DASHBOARD_ORIGIN`. Monta só `keycloak/realms/argos.json` em `/opt/keycloak/data/import/argos-realm.json`, como pede a SPEC-029.
- **RT-03 — Aplicações.** Cada uma é construída de `https://github.com/Argos-Exam-Monitor-System/<repositório>.git#<versão>`, com a imagem marcada com a versão. A API recebe banco, emissor `https://<domínio>/auth/realms/argos` e RabbitMQ; tem healthcheck em `/actuator/health`. A dashboard recebe a URL do Keycloak, o realm e o client como argumentos de build. Evidências e relatórios recebem as variáveis propostas no próprio Compose. O Serviço de Relatórios não tem porta e escala por `REPORT_REPLICAS` (`INF-I7`).
- **RT-04 — Nginx.** `/` dashboard, `/api` API, `/auth` Keycloak, `/evidence` Serviço de Evidências com corpo de 3 MB; a rota exata `/.well-known/jwks.json` encaminha à API, preservando o URI (`API-Q-07`); SSE em `/api/v1/sessions/{id}/stream` sem buffer e com 1 h de leitura; `/api/v1/internal/` responde 404; HTTP redireciona para HTTPS, exceto o desafio do Let's Encrypt. Os nomes dos serviços são resolvidos pelo DNS do Docker a cada requisição, então um contêiner recriado volta a responder sem recarregar o proxy. O Nginx recarrega a cada 6 h para pegar o certificado renovado.
- **RT-05 — Certificado.** O certbot renova a cada 12 h. O primeiro certificado sai com `deploy.sh certificado`, que sobe o Nginx temporário na porta 80, roda `certbot certonly --webroot` e devolve a porta ao Nginx principal.
- **RT-06 — deploy.sh.** Recusa root e usuário diferente de `deploy`; aceita tag `vX.Y.Z`, SHA completo, e `develop` ou `main` com aviso; usa `flock`; registra cada mudança em `/opt/argos/deploy.log`; no deploy de serviço, troca a versão no `.env`, constrói e só então recria o contêiner, e volta a versão anterior se o build falhar; no deploy da infra, recusa mudanças locais, faz checkout da versão e sobe tudo; o corpo fica em funções chamadas na última linha.
- **RT-07 — Dockerfiles.** Multi-stage, usuário sem privilégios na imagem final, cache de dependências do BuildKit. API e relatórios em Eclipse Temurin 21 (JDK no build, JRE na execução, jar em camadas); dashboard com Node 24 no build e Nginx sem privilégios servindo a SPA na porta 8080; evidências com Rust no build e Debian slim na execução, porta 8082.

## 8. Critérios de aceitação

- CA-01: Dado o `.env.prod.example`, quando o CI valida a base com o `compose.prod.yaml` e todos os perfis, então a configuração é aceita.
- CA-02: Dado o template do Nginx, quando o CI roda `nginx -t` na imagem de produção com um certificado de teste, então a configuração é aceita; o mesmo vale para o bootstrap.
- CA-03: Dado um build que falha, quando `deploy.sh <serviço> <versão>` roda, então o `.env` volta à versão anterior e o contêiner em execução não é tocado.
- CA-04: Dado o domínio apontando para a máquina, quando `deploy.sh certificado` e `deploy.sh infra <versão>` rodam, então o sistema responde na URL pública com HTTPS (critério da issue).
- CA-05: Dado o sistema no ar, quando o login é feito pela dashboard publicada, então o Keycloak autentica no realm `argos` (critério da issue).

## 9. Estratégia de testes

| Cenário | Caso oficial | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Compose de produção com todos os perfis | — | aceito; só o Nginx publica portas | PASS |
| Compose de desenvolvimento inalterado | — | aceito | PASS |
| `nginx -t` dos templates (Nginx 1.24 local, sem `http2 on`) | — | aceito | PASS |
| `nginx -t` na imagem `nginx:1.28-alpine` | — | aceito | PASS (CI do PR #43) |
| JWKS HTTPS com API/dashboard sintéticas e templates reais | `API-Q-07` / RT-04 | JSON da API; rotas vizinhas e bloqueios preservados | PASS local em 10/12/2026; detalhes em 12.1 |
| Imagem da API e da dashboard | — | constrói | PASS (workflow `Docker` em argos-backend#44 e argos-dashboard#24) |
| Imagem de evidências e de relatórios | — | constrói | BLOCKED (sem código: T22 e T48) |
| `deploy.sh` com Docker simulado: uso, versão inválida, deploy, falha de build, certificado, infra, repositório sujo, `.env` sem 600, `COMPOSE_FILE` errado, root | — | comportamento do RT-06 | PASS |
| Primeiro deploy na máquina | NFR-01 | HTTPS, login, `/api`, upload de 2 MB em `/evidence` e SSE | BLOCKED (domínio, Dockerfiles integrados e realm `argos`) |

## 10. Plano de implementação

- [x] `compose.prod.yaml`, `.env.prod.example`, `nginx/` e `scripts/deploy.sh`.
- [x] CI, `docs/infra/deploy.md`, README e índice de specs.
- [x] Dockerfiles nos quatro serviços (PRs próprios).
- [ ] Primeiro deploy e casos da issue, depois do domínio.

## 11. Dependências e decisões pendentes

| Item | Dependência/bloqueador | Estado e responsável |
| --- | --- | --- |
| Domínio | T50 (#10) | Pendente, Murilo |
| Realm `argos` | PR #41 (T55) | Em revisão, Vitor |
| Código de evidências e relatórios | T22 e T48 | Em andamento; perfis desligados até lá |
| Bit de execução do `deploy.sh` | Commit pela web não grava o modo | Usar `bash scripts/deploy.sh`; marcar `+x` num commit local depois |
| Console de administração do Keycloak em `/auth/admin` | Exposto publicamente | Avaliar restrição depois do primeiro deploy |

## 12. Registro de implementação e validação

| Arquivos/configuração | Comando/teste | Esperado | Observado | Status | Evidência/defeito/limitação |
| --- | --- | --- | --- | --- | --- |
| `compose.prod.yaml`, `.env.prod.example` | `docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet` | saída 0 | saída 0 | PASS | só `nginx` (80, 443) e `nginx-bootstrap` (80) publicam portas |
| `nginx/templates`, `nginx/bootstrap` | `envsubst` + `nginx -t` (1.24 local) | sintaxe aceita | aceita | PASS | `http2 on` exige 1.25+; validado no CI com 1.28 |
| `scripts/deploy.sh` | `shellcheck` e 13 cenários com `docker` simulado | RT-06 | conforme | PASS | sem Docker real neste ambiente |
| Workflow `Infra CI` | PR #43 | Compose de produção, `nginx -t` em 1.28 e `shellcheck` | verde | PASS | — |
| `Dockerfile` da API e da dashboard | workflow `Docker` | imagem construída | construída | PASS | argos-backend#44, argos-dashboard#24 |

### 12.1. Correção da rota pública do JWKS — 10/12/2026

Na homologação do MSI, `https://argos.murlok.dev/.well-known/jwks.json`
respondeu HTTP 200 com `text/html` da dashboard. O template versionado não
possuía uma rota para o JWKS na raiz e aplicava o fallback da SPA. Isso contraria
o endereço já definido no contrato de identidade; não requer mudar o contrato
nem a URL consumida pelo cliente. A configuração efetiva do servidor não foi
inspecionada nesta correção.

Plano e implementação: usar `location = /.well-known/jwks.json` com o mesmo
upstream dinâmico `api:8080` de `/api/`, preservar caminho/query e classificar a
requisição como `api` no log JSON. O match é exato, sem ampliar o prefixo
`/.well-known/`. Acrescentar teste de transporte no `Infra CI` e check público
ao guia de deploy. Branch: `fix/encaminhar-jwks-publico` → `develop`.

| Comando/verificação | Observado | Status |
| --- | --- | --- |
| `python tests/t34/check-jwks.py`, antes da correção | `nginx -t` aceito, mas corpo HTML da dashboard no JWKS; falha ao interpretar JSON | FAIL esperado, regressão reproduzida |
| Mesmo comando, após a correção | `nginx -t` em `nginx:1.28-alpine`; duas consultas anônimas ao JWKS com JSON da API e URI/query íntegros | PASS |
| Mesmo teste: `/`, `/.well-known/other.json`, `/.well-known/jwks.json/extra` | fallback da dashboard preservado | PASS |
| Mesmo teste: `/api/v1/sessions` sem token e cinco rotas bloqueadas | 401; 404 em `/api/v1/internal/test`, `/metrics`, `/prometheus/`, `/actuator/prometheus`, `/health` | PASS |
| Mesmo teste: logs do proxy | ambas as consultas JWKS com `route=api`, HTTP 200 | PASS |
| `docker compose --env-file .env.example -f compose.yaml config --quiet` e variante com `-f compose.override.yaml`, `ARGOS_DEV_PASSWORD` fictícia | base e desenvolvimento aceitos, saída 0 | PASS |
| `docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet` | produção com todos os perfis aceita, saída 0 | PASS |
| `docker run --rm -e ARGOS_DOMAIN=argos.example.invalid -v <nginx/bootstrap>:/etc/nginx/templates:ro nginx:1.28-alpine nginx -t` | bootstrap aceito, saída 0 | PASS |

Ensaio local no Windows com Python 3.13, OpenSSL do Git no `PATH`, Docker Desktop,
certificado e respostas sintéticas, rede e
contêineres descartáveis, sem volumes persistentes. A fixture JWKS verifica
roteamento; assinatura, backend real e login do cliente ficam fora desse ensaio.
Revisão humana, integração e deploy continuam pendentes. Após o deploy, validar
HTTP 200 com JSON `keys` e chave pública vigente no domínio publicado e retomar
a homologação do argos-client#33. Este PR não publica alterações no servidor.

## 13. Definition of Done

- [x] Implementação dos arquivos do escopo.
- [ ] Critérios de aceitação CA-04 e CA-05, que dependem do domínio.
- [x] Documentação e rastreabilidade atualizadas.
- [x] CI aplicável aprovado.
- [ ] Revisão humana concluída.

## 14. Referências

- `docs/project/decisoes.md` (`INF-I1` a `INF-I8`), versão de 05/12/2026.
- SPEC-016 (CI) e SPEC-029 (realms, PR #41).
- Keycloak: guias de proxy reverso, hostname e interface de gestão (26.x).
