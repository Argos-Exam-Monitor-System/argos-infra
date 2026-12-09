# T38 • Testes de carga do ARGOS

Para o ensaio de escala do Serviço de Relatórios, consulte a [T39 · LOAD-007](load-007/README.md).

Execute a partir de `argos-infra`, em Linux, com o ambiente local reservado. Os scripts usam o Compose habitual para PostgreSQL, RabbitMQ, MinIO e Keycloak. API, Dashboard, Evidências e Relatórios podem rodar nos respectivos repositórios. O [diagnóstico para a T42](resultados/README.md) registra as revisões encontradas e o estado inicial dos casos.

## Instalar o gerador e o navegador

A versão de referência e de validação é **k6 v2.4.0**, commit `dd9395906d`. Use Python 3.10 ou superior para a preparação e o observador. Os comandos abaixo instalam o binário oficial no Linux.

```bash
case "$(uname -m)" in
  x86_64) t38_arch=amd64 ;;
  aarch64) t38_arch=arm64 ;;
  *) printf 'Arquitetura sem binário neste roteiro.\n' >&2; exit 1 ;;
esac
t38_install_dir="$(mktemp -d)"
t38_archive="k6-v2.4.0-linux-${t38_arch}.tar.gz"
curl --fail --silent --show-error --location \
  "https://github.com/grafana/k6/releases/download/v2.4.0/${t38_archive}" \
  --output "${t38_install_dir}/${t38_archive}"
tar -xzf "${t38_install_dir}/${t38_archive}" -C "$t38_install_dir"
install -D "${t38_install_dir}/k6-v2.4.0-linux-${t38_arch}/k6" "$HOME/.local/bin/k6"
export PATH="$HOME/.local/bin:$PATH"
k6 version

bash carga/prepare.sh --init-config
python3 -m venv carga/.venv
carga/.venv/bin/pip install -r carga/requirements.txt
carga/.venv/bin/python -m playwright install chromium
```

Em Debian/Ubuntu, instale também as bibliotecas de sistema do Chromium se o Playwright indicar que estão ausentes. [Release v2.4.0](https://github.com/grafana/k6/releases/tag/v2.4.0) · [Instalação oficial do k6](https://grafana.com/docs/k6/latest/set-up/install-k6/) · [Instalação do Playwright](https://playwright.dev/python/docs/intro).

Os scripts Bash usam automaticamente `carga/.venv/bin/python` quando disponível. A configuração `carga/.local/config.json` nasce privada e com `reserved: false`. Depois de reservar o ambiente, ajuste as origens e portas locais e confirme `reserved: true`. Use `http://localhost:<porta>` para Keycloak, `http://localhost:5173` para o Dashboard e portas distintas para os demais serviços. O gerador recusa destinos fora de loopback, bloqueia o seguimento de redirecionamentos pelo transporte e limita o Chromium às origens configuradas. Use a configuração do Dashboard abaixo para que o proxy da Vite também aponte à API local.

## Iniciar a infraestrutura habitual

Use seu `.env` de desenvolvimento. Em um clone novo, parta de `.env.example` e preencha as credenciais conforme o README da infraestrutura.

```bash
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps -a
```

Para coletar métricas das aplicações executadas diretamente no host Linux, use o complemento opcional de observabilidade. Ele liga o Prometheus e o Grafana do mesmo projeto e usa os volumes habituais.

```bash
docker compose -f compose.yaml -f compose.override.yaml -f compose.observability-host.yaml \
  --profile observabilidade up -d --build --wait
```

Por padrão, o arquivo de scrape usa API `8080`, Evidências `8082`, Relatórios `8083` e RabbitMQ `15692`. Se alterar uma dessas portas, alinhe [a configuração de scrape](../observability/prometheus/prometheus.host.yml). A API e o Prometheus usam a mesma `ARGOS_METRICS_API_KEY` do `.env` local.

## Iniciar as aplicações

Use um terminal por serviço, partindo de `argos-infra`. Preserve os checkouts e use os commits registrados para comparar as execuções.

Gere uma vez as duas chaves internas distintas para API e Relatórios. Esse arquivo precisa existir antes dos dois comandos de inicialização.

```bash
if [ ! -f carga/.local/report.env ]; then
  (umask 077; set -C
   printf 'ARGOS_REPORT_DATA_API_KEY=%s\nARGOS_REPORT_RESERVATION_API_KEY=%s\n' \
     "$(openssl rand -hex 32)" "$(openssl rand -hex 32)" > carga/.local/report.env)
fi
```

### API

```bash
set -a
source .env
source carga/.local/report.env
set +a
export DB_HOST=127.0.0.1 DB_PORT="$POSTGRES_PORT" DB_NAME="$POSTGRES_DB"
export DB_USERNAME="$POSTGRES_USER" DB_PASSWORD="$POSTGRES_PASSWORD"
export KEYCLOAK_ISSUER_URI="http://localhost:${KEYCLOAK_PORT}/realms/argos-dev"
export MINIO_ENDPOINT="http://127.0.0.1:${MINIO_API_PORT}"
cd ../argos-backend
./mvnw -DskipTests package
java -jar application/target/application-0.0.1-SNAPSHOT.jar --spring.profiles.active=local
```

### Dashboard

```bash
set -a
source .env
set +a
cd ../argos-dashboard
npm ci
VITE_DATA_SOURCE=api VITE_API_BASE_URL=http://127.0.0.1:8080 \
  VITE_KEYCLOAK_URL="http://localhost:${KEYCLOAK_PORT}" \
  VITE_KEYCLOAK_REALM=argos-dev VITE_KEYCLOAK_CLIENT_ID=argos-dashboard \
  npm run dev -- --host localhost --port 5173 --strictPort
```

### Serviço de Evidências

```bash
set -a
source .env
set +a
export ARGOS_EVIDENCE_LISTEN=127.0.0.1:8082
export ARGOS_EVIDENCE_JWKS_URL=http://127.0.0.1:8080/.well-known/jwks.json
export ARGOS_EVIDENCE_STATE_DIR="$PWD/carga/.local/evidence-state"
export MINIO_ENDPOINT="http://127.0.0.1:${MINIO_API_PORT}" MINIO_BUCKET="$MINIO_EVIDENCE_BUCKET"
export MINIO_ACCESS_KEY="$MINIO_EVIDENCIAS_ACCESS_KEY" MINIO_SECRET_KEY="$MINIO_EVIDENCIAS_SECRET_KEY"
export RABBITMQ_USER="$RABBITMQ_EVIDENCIAS_USER" RABBITMQ_PASSWORD="$RABBITMQ_EVIDENCIAS_PASSWORD"
cd ../argos-evidence
cargo run --locked -p argos-evidence
```

### Serviço de Relatórios

Use o checkout de `main` como referência da T38. Confira a revisão com `git -C ../argos-report status -sb` e `git -C ../argos-report log -1 --oneline` antes do build. O comando abaixo pressupõe que `../argos-report` está na revisão que será ensaiada.

```bash
set -a
source .env
source carga/.local/report.env
set +a
export SERVER_ADDRESS=127.0.0.1 SERVER_PORT=8083
export ARGOS_REPORT_CONSUMER_ENABLED=true ARGOS_API_URL=http://127.0.0.1:8080
export SPRING_RABBITMQ_HOST=127.0.0.1 SPRING_RABBITMQ_PORT="$RABBITMQ_PORT"
export SPRING_RABBITMQ_USERNAME="$RABBITMQ_RELATORIOS_USER"
export SPRING_RABBITMQ_PASSWORD="$RABBITMQ_RELATORIOS_PASSWORD"
export MINIO_ENDPOINT="http://127.0.0.1:${MINIO_API_PORT}"
cd ../argos-report
./mvnw -DskipTests package
java -jar target/argos-report-0.0.1-SNAPSHOT.jar
```

## Preparar as contas e rodar

No Keycloak local, consulte **Realm settings → User profile** em `argos-dev`. O formulário de administração precisa reconhecer `matricula`, atributo que os dois clients já mapeiam para o access token. Caso o realm tenha sido importado sem a definição gerenciada, cadastre somente o atributo `matricula`, opcional e editável pela administração. Preserve a política de atributos não gerenciados, o cadastro fechado e as configurações dos clients. O provisionador verifica essa definição antes de criar contas. [Identidade e acesso do ARGOS](../docs/project/contratos/identidade.md) · [User Profiles no Keycloak](https://www.keycloak.org/docs/26.7.5/server_admin/#_user-profile).

```bash
bash carga/prepare.sh --smoke
bash carga/run.sh smoke

bash carga/prepare.sh
bash carga/run.sh LOAD-001
bash carga/run.sh LOAD-002
bash carga/run.sh LOAD-003
bash carga/run.sh LOAD-004
```

`prepare.sh` pede as credenciais de monitoramento do RabbitMQ e, quando usada, a chave de métricas. Elas ficam em `carga/.local/monitoring.json`. Informe um usuário local com visibilidade de filas. O script abre o console administrativo do Keycloak em Chromium e usa o login autorizado para criar apenas contas T38. A preparação é idempotente. O modo `--smoke` prepara dois participantes e um professor. A preparação completa reaproveita essas contas e completa 150 participantes e três professores.

Cada participante usa `argos-client`, Authorization Code com PKCE S256 e o callback loopback registrado. Os professores usam `argos-dashboard` com o callback registrado em `/sessoes`. O gerador segue o formulário local com até seis autenticações em paralelo, valida `state`, assinatura, emissor, `azp`, validade, matrícula, papel e sujeito, e faz o ingresso e aprovação via API antes da carga. Os participantes entram com token suficiente para toda a execução. Os professores renovam com refresh token ou repetem o fluxo PKCE. O observador usa o login normal do Dashboard. As senhas sintéticas, a configuração privada e o diário de limpeza ficam em `carga/.local/`, com permissões restritas. O plano temporário do k6 é removido no final e cada VU mantém sua chave HMAC e token da prova em memória.

| Caso | Carga e interpretação |
|---|---|
| smoke | 2 participantes por 20 s. Verifica login, vínculo, presença, HMAC, ingestão, persistência e observação visual. |
| LOAD-001 | 50 participantes em uma sessão por 30 min completos, sem perda e com p95 visual ≤ 2.000 ms. |
| LOAD-002 | 3 sessões simultâneas com exatamente 50 participantes cada, sem perda. O Plano 5.6 não fixa a duração. O roteiro adota 300 s, ajustável em `load002_seconds` entre 60 e 1.800 s. Na fase seguinte, o primeiro cliente de cada sessão para de enviar heartbeat. Backend e Dashboard são medidos separadamente. Confirmação do backend exige evidência dentro dos 15 s. Uma janela de observação que cruza o limite deixa o critério `BLOCKED`. |
| LOAD-003 | 50 alertas assinados para o programa do catálogo selecionado, com disparo na mesma barreira. A janela operacional de dispersão é de 1 s. Confere eventos, classificação, evidências, picos e drenagem. O JPEG sintético de 8×8 é a fixture pública da T22. Se T22 ou T23 estiver indisponível, o pico e os eventos continuam e a evidência fica `BLOCKED`. |
| LOAD-004 | 50 participantes geram dados por 60 s antes do encerramento. O k6 dispara uma única vez 51 pedidos distintos na mesma barreira, 50 individuais e um geral. Verifica associação, estados finais, SHA-256 e leitura de cada PDF. A observação da interface continua durante o processamento. |

O heartbeat é programado a cada 4 s e as fases usam horários absolutos. A referência do cliente inspecionada antecede a T24. O perfil usa um lote a cada 10 s com um evento por padrão. Ajuste `batch_seconds` de 5 a 60 e `events_per_batch` de 1 a 5. Cada VU tem fase própria. Um reenvio de transporte conserva bytes, IDs, sequência e assinatura e usa uma única tentativa adicional dentro da janela, respeitando `Retry-After`. O registro contabiliza lacunas e atrasos.

## Consultar evidências e limpar

```bash
bash carga/resultados.sh
jq '{outcome,criteria,reconciliation,dashboard,queues}' carga/resultados/t38-*/resultado.json
curl --noproxy '*' --fail --silent 'http://127.0.0.1:9090/api/v1/targets?state=active' \
  | jq '.data.activeTargets[] | {job: .labels.job, health}'
bash carga/check.sh
bash carga/cleanup.sh
```

A saída informa o identificador de cada execução. Abra o Grafana em `http://127.0.0.1:3000` e selecione o intervalo do ensaio. Para inspeção visual paralela, use `http://localhost:5173/sessoes` com o professor da sessão sintética e acesse **Sessão ao vivo**. As contas estão em `carga/.local/accounts.json`. Evite alterar filtros e sessão no navegador automatizado. O [roteiro T35 do Insomnia](../../argos-backend/docs/testing/020-insomnia.md) cobre a inspeção pontual de login, heartbeat, ingestão e métricas.

O observador usa o SSE e o snapshot oficiais. Ele correlaciona o ID sintético inserido na descrição visível de cada evento com `received_at` da API ou, na ausência desse timestamp, com o envio registrado pelo k6. O timestamp visual vem da segunda animação de quadro após atualização do DOM. A medição inclui atraso de renderização e depende do relógio do host. A ausência de uma linha ou de relógios coerentes fica registrada. Para presença, a consulta do backend registra o último estado online e o primeiro offline, separados do instante em que a conexão aparece como desconectada no Dashboard. Durante os relatórios, o Chromium exercita os filtros da linha do tempo e mede a resposta visual.

A reconciliação consulta as páginas de eventos pelo professor e apenas nas sessões do ensaio. Compara ID, conexão, participação, tipo e sequência. Para NFR-19, sonde eventos após o `202` e compare com a persistência final. O resultado fica bloqueado quando a consulta já encontra todos os eventos sondados. Para NFR-30, são exigidos os dados reais de participação e integridade dos dois cenários sustentados. A coleta amostra RabbitMQ diretamente e registra o pico observado, a situação das DLQs e o prazo de drenagem. O scrape de 15 s e o intervalo interno das estatísticas do RabbitMQ podem perder picos curtos.

Cada pasta privada tem `resultado.json`, resumo do k6, trilha sanitizada de operações e amostras de filas. O consolidado `t42.json` resume o resultado mais recente de cada caso e as evidências dos NFRs. As pastas de execução e o consolidado automático são ignorados pelo Git. Use o [registro versionável para T42](resultados/README.md) para registrar evidências revisadas. Interrompa com Ctrl+C para preservar resultados parciais. A limpeza encerra sessões sintéticas, exclui seus presets e suas contas, e preserva a infraestrutura, o histórico persistido e os objetos sujeitos à retenção.
