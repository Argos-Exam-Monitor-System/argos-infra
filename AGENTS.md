# Orientações permanentes — ARGOS Infra

O ARGOS apoia o acompanhamento de avaliações presenciais, com análise humana dos alertas. Este repositório mantém a infraestrutura de desenvolvimento e produção. O [índice oficial](docs/project/README.md) reúne as fontes comuns do projeto. O [índice técnico](docs/infra/README.md) reúne os guias, as [SPECs](docs/infra/specs/README.md), o [template](docs/infra/specs/TEMPLATE.md) e as [ADRs](docs/infra/adr/README.md).

Conforme `INF-I8`, `compose.yaml` é a base sem portas publicadas, `compose.override.yaml` é carregado automaticamente no desenvolvimento e `compose.prod.yaml` compõe a produção. Consulte os guias de [desenvolvimento](docs/infra/servicos-locais.md), [deploy](docs/infra/deploy.md) e [observabilidade](docs/infra/observability.md) para os serviços de cada ambiente.

## Protocolo obrigatório

1. Leia este arquivo; identifique a issue e sua spec `docs/infra/specs/NNN-descricao-curta.md` e leia-a integralmente.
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

O [guia de desenvolvimento](docs/infra/servicos-locais.md) documenta verificações adicionais e o procedimento para banco já existente. O workflow `Infra CI` valida a base, os Compose de desenvolvimento e de produção e os JSON em todo PR (job `validate-infrastructure`, check obrigatório); a T33 testa o broker OAuth2 nativo e a regressão T55 na imagem oficial 26.8.2, sem extensão Java ou build próprio (`tests/t33/`). Usa somente dados sintéticos em projetos isolados e registra as limitações em `tests/t33/REVISAO-NATIVA.md`. `docker compose config --quiet` pode validar com `--env-file .env.example` sem imprimir valores.

## Git e revisão

Preserve alterações locais. Branch `tipo/descricao-curta` (ex.: `docs/adotar-spec-driven-development`); commit `tipo: descrição curta`, com `feat`, `fix`, `refactor`, `chore`, `docs`, `test` e hotfix conforme convenção existente. PR: `[Tipo] Ação no infinitivo + contexto`; descreva o que foi feito, por quê e como testar. Não execute operações destrutivas Git nem faça commit, push, merge ou fechamento de issue automaticamente. Toda implementação exige revisão humana.
