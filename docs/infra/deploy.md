# Deploy e operação em produção

O procedimento segue `INF-I8` e a T34. O servidor precisa de Linux, Git, Docker Engine com Compose v2 ou posterior, Bash, `flock`, OpenSSL e acesso ao GitHub e aos registries das imagens-base. A decisão `INF-I1` registra pelo menos 4 GB de RAM, com preferência por 8 GB. Reserve capacidade em disco para builds, logs e volumes persistentes. [Decisões](../project/decisoes.md) · [SPEC-012](specs/012-compose-producao-deploy.md)

Em `/opt/argos/argos-infra`, mantenha o clone da versão aprovada, de propriedade do usuário `deploy`. Execute os comandos abaixo nesse diretório como `deploy`, com acesso ao Docker. O script exige `.env` com permissão `600` e usa uma trava em `/opt/argos/.deploy.lock`. O registro de mudanças fica em `/opt/argos/deploy.log`.

## Primeira instalação

1. Aponte o DNS do domínio aprovado na T50 para o servidor. O registro da validação publicada da T34 usa `argos.murlok.dev`. [Evidência NFR-01 na issue #12](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/12) Garanta acesso público às portas 80 e 443 do Nginx para HTTP, HTTPS e o desafio ACME. Mantenha o acesso SSH administrativo conforme as regras do servidor.
2. Use a versão aprovada do clone e crie o `.env`, preservando qualquer configuração preexistente.

   ```bash
   cp -n .env.prod.example .env
   chmod 600 .env
   ```

3. Preencha `ARGOS_DOMAIN` com o nome DNS, sem esquema nem caminho, e `LETSENCRYPT_EMAIL` com a caixa de contato da operação. Mantenha `COMPOSE_FILE=compose.yaml:compose.prod.yaml` e o nome do projeto estável. Defina `BACKEND_REF`, `DASHBOARD_REF`, `EVIDENCE_REF` e `REPORT_REF` com tags aprovadas ou SHAs completos. O Compose constrói as quatro imagens de aplicação no servidor diretamente do Git, conforme os perfis ativos.
4. Substitua as credenciais fictícias de PostgreSQL, Keycloak, RabbitMQ e MinIO. Use valores próprios por identidade e preencha os [segredos da API](#segredos-da-api). Configure os [perfis de produção](#perfis-de-produção) de acordo com os serviços aprovados para a instalação.
5. Valide e emita o certificado antes de subir a stack. No último comando, use a tag ou SHA aprovado da infraestrutura.

   ```text
   docker compose config --quiet
   bash scripts/deploy.sh certificado
   bash scripts/deploy.sh infra <ref-aprovada>
   ```

O script usa o Nginx de bootstrap para responder ao desafio HTTP do Certbot via webroot. Depois da emissão, sobe Nginx e Certbot. O proxy redireciona HTTP para HTTPS, com exceção do desafio ACME. O job tenta renovar a cada 12 h e o Nginx recarrega a cada 6 h para ler o certificado renovado. Preserve os volumes `letsencrypt` e `certbot_www`.

## Perfis de produção

| Perfil | Comportamento da versão auditada |
| --- | --- |
| `evidencias` | Inclui o Serviço de Evidências, destino da rota `/evidence` do proxy com limite de 3 MB. O Dockerfile define o caminho do journal, porém o Compose auditado carece de volume dedicado. A recriação do contêiner pode perder esse estado. |
| `relatorios` | Inclui o Serviço de Relatórios com consumidor ligado e quantidade definida por `REPORT_REPLICAS`. Revise as pendências de limpeza do bucket temporário e recuperação de falhas antes de ativar. |
| `observabilidade` | Inclui Prometheus e Grafana. Configure credenciais próprias do Grafana e a chave de métricas. Use o acesso administrativo do [guia de observabilidade](observability.md#produção). |

Configure os perfis aprovados em `COMPOSE_PROFILES`, separados por vírgula. O perfil `certificado` é de uso temporário do script. O realm `argos` de produção é importado sem as contas fictícias de desenvolvimento. A integração SUAP tem instalação e ativação administrativas separadas. [Procedimento T33](../../tests/t33/README.md) · [Operação do armazenamento temporário](operacao.md#finalização-e-limpeza-de-temporários-da-t48)

## Segredos da API

| Variável | Formato e uso |
| --- | --- |
| `ARGOS_SIGNING_KEY` | Chave privada EC P-256 em PEM PKCS#8, em uma linha. Assina o token da prova e a blacklist. Gere com `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 \| tr -d '\n'`. |
| `ARGOS_HMAC_SECRET` | Base64 com pelo menos 32 bytes, derivação HMAC por entrega. Gere com `openssl rand -base64 32`. |
| `ARGOS_REPORT_DATA_API_KEY`, `ARGOS_REPORT_RESERVATION_API_KEY` | Valores distintos para dados e reserva. Gere cada valor com `openssl rand -hex 24`. O Compose fornece ambos ao Backend e a Relatórios. |
| `ARGOS_METRICS_API_KEY` | Valor próprio para o scrape autenticado da API. Gere com `openssl rand -hex 24`. |

Gere e grave os valores diretamente no arquivo protegido do servidor. Planeje rotação da assinatura ou do HMAC fora das sessões em andamento, pois tokens e chaves em uso dependem deles. Coordene as trocas de chaves internas entre os serviços envolvidos.

## Saúde e logs

```bash
bash scripts/deploy.sh status
docker compose ps -a
docker compose logs --tail=100 api nginx certbot
```

Confirme serviços esperados em execução, healthchecks saudáveis onde definidos e ambos os jobs de provisionamento com código 0. A saúde da API e de Relatórios é verificada na rede do contêiner. Na borda, substitua o domínio e valide o HTTP 301, o HTTPS da Dashboard, o emissor OIDC e a resposta 401 da API sem token. Esses checks reproduzem os alvos públicos do workflow de deploy.

```text
curl -sSI http://<domínio>/
curl -fsS -o /dev/null https://<domínio>/
curl -fsS https://<domínio>/auth/realms/argos/.well-known/openid-configuration
curl -sS -o /dev/null -w '%{http_code}\n' https://<domínio>/api/v1/sessions
```

Valide também o login e os fluxos dos perfis ativos conforme o [Plano de Testes](../project/testes/plano-de-testes.md). O Nginx reserva a entrada pública às rotas previstas, impede acesso público direto a métricas e rotas internas da API e mantém SSE sem buffer. O console do Keycloak depende da autenticação administrativa. Consulte a [política de logs](observability.md#logs) para rotação e acesso.

## Atualizações e rollback

1. Registre refs ativas, saúde e janela de manutenção. Verifique compatibilidade das migrações e confirme com a operação o backup aplicável.
2. Para atualizar um componente, execute `bash scripts/deploy.sh <api|dashboard|evidence|report> <ref-aprovada>`. O script troca a ref no `.env`, constrói a imagem e recria só o serviço solicitado. Se o build falhar, a ref anterior volta para o arquivo.
3. Para atualizar a própria infraestrutura, execute `bash scripts/deploy.sh infra <ref-aprovada>` a partir de um clone limpo. O script atualiza o checkout e reconcilia a stack. Verifique saúde e logs após cada atualização.
4. Para voltar, use o mesmo comando com a ref anterior registrada em `deploy.log`. Se houve migração Flyway ou mudança incompatível de estado, trate a reversão do banco separadamente com a equipe. Voltar a imagem não reverte a migração.

A T56 descreve a publicação por release semântica e aprovação no environment `production`. O workflow reutilizável encaminha a ordem por SSH restrito, consulta o status e verifica HTTPS. Para configurar uma instalação, use uma chave dedicada com comando forçado, verifique a impressão digital SSH do servidor e registre `DEPLOY_SSH_KEY`, `DEPLOY_HOST` e `DEPLOY_KNOWN_HOSTS` nos segredos autorizados. Configure `ARGOS_DOMAIN` e a aprovação do environment `production`. Confirme a presença do workflow no repositório e na ref da release antes de depender da automação. [SPEC-051](specs/051-deploy-automatico-por-release.md) · [Workflow](../../.github/workflows/deploy-servico.yml)

## Backup e volumes

Preserve PostgreSQL, RabbitMQ, MinIO, Keycloak, Prometheus, Grafana e certificados ao operar o Compose. Use `docker compose stop` se precisar interromper a stack sem remover contêineres, ou `docker compose down` para preservar volumes nomeados durante a desmontagem. Mantenha o mesmo nome de projeto para reusar os volumes.

O repositório registra backups administrativos específicos da [T33](../../tests/t33/README.md) e da [T55](../../tests/t55/README.md). A auditoria não encontrou um procedimento versionado completo de backup, periodicidade e restauração da instalação. Valide esses pontos com a operação antes de mudanças de estado.
