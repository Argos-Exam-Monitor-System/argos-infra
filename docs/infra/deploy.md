# Deploy em produção

Passo a passo do servidor do ARGOS. A organização está na decisão `INF-I8` de [docs/project/decisoes.md](../project/decisoes.md), e os requisitos na [SPEC-012](../specs/012-compose-producao-deploy.md).

## Como o servidor está organizado

```
/opt/argos/
├── argos-infra/   clone deste repositório, na versão do deploy (dono: deploy)
│   └── .env       segredos, domínio e versões (chmod 600, fora do Git)
├── deploy.log     registro de cada deploy
└── .deploy.lock   trava para um deploy esperar o outro
```

- Só o `.env` é editado à mão; o resto vem do Git.
- O código dos serviços não é clonado: o Compose constrói cada imagem direto da URL do Git, na versão do `.env` (`BACKEND_REF`, `DASHBOARD_REF`, `EVIDENCE_REF`, `REPORT_REF`).
- Os dados ficam em volumes do Docker: banco, filas, objetos, Keycloak e certificados.
- Só o Nginx publica portas (80 e 443). O firewall libera 22, 80 e 443.
- Tudo é feito como o usuário `deploy`: `sudo -iu deploy`, depois `cd /opt/argos/argos-infra`.

Os comandos abaixo usam `bash scripts/deploy.sh`, porque o arquivo foi criado pela web e ainda não tem o bit de execução.

## Primeira subida

Antes, é preciso ter:

- o domínio apontando para o IP da máquina (registro A, T50);
- os `Dockerfile`s integrados no `develop` (ou na tag) do argos-backend e do argos-dashboard;
- o realm `argos` integrado (`keycloak/realms/argos.json`, T55).

1. **Criar o `.env` a partir do exemplo e gerar as senhas no próprio servidor.** O comando troca cada valor `troque-...` por um segredo aleatório diferente, sem mostrá-lo na tela. Isso inclui as duas API keys das rotas internas:

   ```bash
   cp .env.prod.example .env && chmod 600 .env
   sed -i 's/=troque-.*/=GERAR/' .env
   while grep -q '=GERAR$' .env; do sed -i "0,/=GERAR$/s//=$(openssl rand -hex 24)/" .env; done
   ```

2. **Gerar a chave de assinatura e o segredo HMAC da API**, também no servidor e sem mostrá-los. Os dois têm formato próprio, por isso não saem do comando anterior (veja [Segredos da API](#segredos-da-api)). A chave vai numa linha só, sem as quebras do PEM, e a API aceita assim:

   ```bash
   sed -i '/=gerar-no-servidor$/d' .env
   printf 'ARGOS_SIGNING_KEY=%s\n' "$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 | tr -d '\n')" >> .env
   printf 'ARGOS_HMAC_SECRET=%s\n' "$(openssl rand -base64 32)" >> .env
   ```

3. **Editar o domínio e o e-mail** com `nano .env`: `ARGOS_DOMAIN` e `LETSENCRYPT_EMAIL`. Enquanto não houver tags, as versões ficam em `develop`.

4. **Emitir o certificado.** Ao rodar, você aceita os termos do Let's Encrypt para o domínio:

   ```bash
   bash scripts/deploy.sh certificado
   ```

5. **Subir tudo.** Constrói a API e a dashboard e sobe banco, filas, MinIO, Keycloak, Nginx e certbot:

   ```bash
   bash scripts/deploy.sh infra develop
   ```

6. **Conferir.** `bash scripts/deploy.sh status` mostra versões e contêineres. Pelo navegador ou por `curl`:
   - `https://<domínio>/` abre a dashboard;
   - `https://<domínio>/auth/realms/argos/.well-known/openid-configuration` responde o Keycloak;
   - `https://<domínio>/api/v1/...` responde a API (401 sem token).

## Atualizar um serviço

```bash
bash scripts/deploy.sh api v1.3.0
```

Serve para `api`, `dashboard`, `evidence` e `report`. O script troca a versão no `.env`, constrói a imagem e só então recria o contêiner; se o build falhar, a versão anterior volta para o `.env` e nada é reiniciado. Banco, filas, MinIO e Keycloak não são tocados.

Mudanças do próprio infra (Compose, Nginx, Keycloak) entram por PR e sobem com `bash scripts/deploy.sh infra <tag do infra>`. Esse comando recusa rodar se houver arquivos editados à mão no servidor.

## Voltar uma versão

O mesmo comando com a versão anterior, que está em `/opt/argos/deploy.log`:

```bash
bash scripts/deploy.sh api v1.2.0
```

A migração do Flyway não é desfeita: se a versão nova da API mudou o banco, voltar pode exigir uma correção para frente.

## Segredos da API

| Variável | O que é | Como gerar |
| --- | --- | --- |
| `ARGOS_SIGNING_KEY` | Chave privada EC P-256, em PEM PKCS#8, que assina o token da prova e a blacklist. A chave pública sai no JWKS (`014-Q-11`). | `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 \| tr -d '\n'` |
| `ARGOS_HMAC_SECRET` | Segredo de onde sai a chave HMAC de cada entrega ao cliente, em base64 com pelo menos 32 bytes (`014-P-01`). | `openssl rand -base64 32` |
| `ARGOS_REPORT_DATA_API_KEY` | API key das rotas de dados da sessão (T51). | `openssl rand -hex 24` |
| `ARGOS_REPORT_RESERVATION_API_KEY` | API key da reserva da geração de relatórios (T48), diferente da anterior. | `openssl rand -hex 24` |

As quatro vão para a API, e as duas API keys também para o Serviço de Relatórios (`0612-chaves-internas`). Sem a chave ou o segredo, ou com eles inválidos, a API não sobe e o `status` não a mostra saudável. Sem as API keys, ou com as duas iguais, as rotas internas respondem 503.

**Servidor que já está no ar.** Antes do `bash scripts/deploy.sh infra <tag>` que traz estas variáveis, acrescente ao `.env` as que faltam. Cada linha só grava se a variável ainda não existir:

```bash
grep -q '^ARGOS_SIGNING_KEY=' .env || printf 'ARGOS_SIGNING_KEY=%s\n' "$(openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 | tr -d '\n')" >> .env
grep -q '^ARGOS_HMAC_SECRET=' .env || printf 'ARGOS_HMAC_SECRET=%s\n' "$(openssl rand -base64 32)" >> .env
grep -q '^ARGOS_REPORT_DATA_API_KEY=' .env || printf 'ARGOS_REPORT_DATA_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
grep -q '^ARGOS_REPORT_RESERVATION_API_KEY=' .env || printf 'ARGOS_REPORT_RESERVATION_API_KEY=%s\n' "$(openssl rand -hex 24)" >> .env
```

Para conferir sem mostrar os valores, liste só os nomes:

```bash
grep -oE '^ARGOS_(SIGNING_KEY|HMAC_SECRET|REPORT_DATA_API_KEY|REPORT_RESERVATION_API_KEY)=' .env
```

**Trocar um segredo:**

- `ARGOS_SIGNING_KEY`: os tokens da prova já entregues deixam de valer no Serviço de Evidências, porque o JWKS passa a ter só a chave nova. A blacklist é assinada de novo na entrega seguinte. Troque sem sessão em andamento.
- `ARGOS_HMAC_SECRET`: a API deixa de conferir os eventos assinados com as chaves já entregues e grava `event_chain_broken`. Troque sem sessão em andamento.
- API keys: troque no `.env` e recrie a API e o Serviço de Relatórios juntos, com `docker compose up -d api report`.

## Ligar o Serviço de Evidências e o de Relatórios

Os dois ficam desligados até terem código (T22 e T48). Quando estiverem prontos, no `.env`:

```bash
COMPOSE_PROFILES=evidencias,relatorios
```

Depois, `bash scripts/deploy.sh evidence <versão>` e `bash scripts/deploy.sh report <versão>`. O número de instâncias do Serviço de Relatórios fica em `REPORT_REPLICAS` (`INF-I7`).

## Logs e espaço em disco

```bash
docker compose logs -f --tail=100 api
docker system df
```

Os logs dos contêineres são limitados pelo Docker (10 MB por arquivo, 3 arquivos). As imagens antigas ficam para o rollback; para liberar espaço, apague só imagens sem uso e o cache de build, nunca volumes:

```bash
docker image prune -a --filter "until=168h"
docker builder prune --keep-storage 5GB
```

## Segurança

- O `.env` tem `chmod 600` e pertence ao `deploy`. Os segredos são gerados no servidor e não passam por chat, issue ou repositório.
- O root não entra por SSH; o acesso é pelo usuário `argos`, com `sudo`.
- As rotas `/api/v1/internal/` respondem 404 no proxy; só o Serviço de Relatórios as usa, pela rede interna.
- O console de administração do Keycloak não fica na internet (`0612-admin-keycloak`): o Nginx responde 404 em `/auth/admin` e `/auth/realms/master`, e o Keycloak publica a porta 8081 só no loopback do servidor. Para administrar, abra um túnel SSH a partir do seu computador e acesse `http://localhost:8081/auth/admin/` no navegador:

  ```bash
  ssh -L 8081:127.0.0.1:8081 argos@<servidor>
  ```

  O login é o `KEYCLOAK_ADMIN` do `.env`. O túnel vale enquanto a sessão SSH estiver aberta.
