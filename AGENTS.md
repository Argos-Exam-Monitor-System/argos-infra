# Orientações permanentes — ARGOS Infra

O ARGOS apoia o acompanhamento de avaliações presenciais, com análise humana dos alertas. Este repositório organiza a infraestrutura local dos componentes; o backend e os demais componentes ficam em repositórios próprios. A fonte de verdade de todo o projeto (escopo, requisitos, registro de decisões, contratos comuns, arquitetura, modelo de dados e testes) está em [docs/project](docs/project/README.md) e vale sobre qualquer outro documento, issue ou cópia no Drive. Documentos internos da infraestrutura: [serviços locais](docs/infra/servicos-locais.md), specs em [specs](docs/specs/README.md), template em [TEMPLATE](docs/specs/TEMPLATE.md) e ADRs em [adr](docs/adr/README.md).

Hoje há Compose com PostgreSQL, RabbitMQ, `rabbitmq-init`, MinIO, `minio-init` e Keycloak, organizado conforme a decisão `INF-I8`: `compose.yaml` é a base comum, sem portas; `compose.override.yaml` é o desenvolvimento local, carregado automaticamente pelo `docker compose`; `compose.prod.yaml` é a produção, com `.env.prod.example`, `nginx/` e `scripts/deploy.sh` (issue #12, [deploy](docs/infra/deploy.md)). Ao combinar arquivos com `-f`, inclua `compose.yaml` e `compose.override.yaml`. `postgres/` inicializa o banco do Keycloak; `rabbitmq/` e `minio/` constroem os jobs de provisionamento; `keycloak/realms/` guarda os realms; `.env.example` documenta variáveis. O README descreve uso local. Não suponha que outros componentes planejados estejam provisionados.

## Protocolo obrigatório

1. Leia este arquivo; identifique a issue e sua spec `docs/specs/NNN-descricao-curta.md` e leia-a integralmente.
2. Confirme aprovação explícita da spec antes de implementar. Se ausente, não aprovada ou bloqueada, não implemente; registre a pendência para a equipe.
3. Consulte `docs/project`, em especial o [registro de decisões](docs/project/decisoes.md) e os [contratos comuns](docs/project/contratos/README.md), além das dependências; analise infraestrutura, serviços e arquivos afetados.
4. Elabore plano técnico, implemente apenas o escopo autorizado, execute verificações aplicáveis e registre comandos, resultados, evidências e limitações.
5. Atualize o progresso da spec e prepare alterações para revisão humana. Em conflitos entre issue, spec e `docs/project`, vale `docs/project`; registre a divergência para a equipe e não altere requisitos ou critérios para acomodar falhas. Mudanças em `docs/project` entram por PR próprio, com revisão do Murilo.

## Infraestrutura, segurança e dados

- Preserve padrões Compose, redes, volumes, configuração, limites dos serviços e compatibilidade. Use imagens e versões compatíveis; não atualize outros serviços ou introduza ferramentas/dependências sem necessidade justificada e autorizada.
- Prefira ambientes declarativos e reproduzíveis; documente mudanças de configuração. Não exponha portas ou interfaces administrativas desnecessárias nem substitua autenticação por configurações inseguras. Desenvolvimento local não define configuração de produção.
- Proteja `.env`, credenciais administrativas, tokens e chaves; não versione segredos ou dados sensíveis. Credenciais fictícias só podem ser documentadas quando a spec e convenções da equipe permitirem. Use apenas dados sintéticos em testes; minimize dados em logs e preserve permissões e fronteiras de acesso. Não teste segurança de sistemas externos ou ambientes sem autorização.
- Não remova volumes persistentes, bancos, buckets, objetos ou realms, nem limpe recursos Docker indiscriminadamente ou altere destrutivamente ambientes compartilhados sem autorização. Nunca execute automaticamente `docker compose down -v`, `docker volume prune` ou equivalentes. Testes que precisem de ambiente limpo usam recursos isolados e descartáveis.

## Comandos confirmados

Execute na raiz, com configuração apropriada, sem expor segredos:

```sh
docker compose config --quiet       # valida configuração
docker compose up -d --build        # inicia e constrói imagens locais
docker compose ps -a                # estado e health checks
docker compose logs                 # logs; tratar possível conteúdo sensível
docker compose stop                 # encerra execução, preserva dados
docker compose down                 # remove contêineres e rede; preserva volumes
sh -n postgres/init-keycloak-db.sh  # sintaxe do script
```

O README documenta verificações adicionais e o procedimento para banco já existente. O workflow `Infra CI` valida a base, os Compose de desenvolvimento e de produção e os JSON em todo PR (job `validate-infrastructure`, check obrigatório); a T33 testa o broker OAuth2 nativo e a regressão T55 na imagem oficial 26.8.2, sem extensão Java ou build próprio (`tests/t33/`). Usa somente dados sintéticos em projetos isolados e registra as limitações em `tests/t33/REVISAO-NATIVA.md`. `docker compose config --quiet` pode validar com `--env-file .env.example` sem imprimir valores.

## Git e revisão

Preserve alterações locais. Branch `tipo/descricao-curta` (ex.: `docs/adotar-spec-driven-development`); commit `tipo: descrição curta`, com `feat`, `fix`, `refactor`, `chore`, `docs`, `test` e hotfix conforme convenção existente. PR: `[Tipo] Ação no infinitivo + contexto`; descreva o que foi feito, por quê e como testar. Não execute operações destrutivas Git nem faça commit, push, merge ou fechamento de issue automaticamente. Toda implementação exige revisão humana.
