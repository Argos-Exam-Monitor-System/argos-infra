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

1. **Criar o `.env` a partir do exemplo e gerar as senhas no próprio servidor.** O comando troca cada valor `troque-...` por um segredo aleatório diferente, sem mostrá-lo na tela:

   ```bash
   cp .env.prod.example .env && chmod 600 .env
   sed -i 's/=troque-.*/=GERAR/' .env
   while grep -q '=GERAR$' .env; do sed -i "0,/=GERAR$/s//=$(openssl rand -hex 24)/" .env; done
   ```

2. **Editar o domínio e o e-mail** com `nano .env`: `ARGOS_DOMAIN` e `LETSENCRYPT_EMAIL`. Enquanto não houver tags, as versões ficam em `develop`.

3. **Emitir o certificado.** Ao rodar, você aceita os termos do Let's Encrypt para o domínio:

   ```bash
   bash scripts/deploy.sh certificado
   ```

4. **Subir tudo.** Constrói a API e a dashboard e sobe banco, filas, MinIO, Keycloak, Nginx e certbot:

   ```bash
   bash scripts/deploy.sh infra develop
   ```

5. **Conferir.** `bash scripts/deploy.sh status` mostra versões e contêineres. Pelo navegador ou por `curl`:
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
- O console de administração do Keycloak fica em `https://<domínio>/auth/admin`. Restringir esse caminho fica para depois do primeiro deploy.
