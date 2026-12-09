# T33 — Revisão nativa, testes e homologação

O contrato de /api/rh/eu/ informa tipo_usuario String. A configuração nativa
atribui Aluno → /suap-alunos → participante e Docente → /suap-docentes → professor
com FORCE, preservando roles administrativas e outros grupos. Coordenador só
administrativo. Email fixo em email_academico, opcional e não verificado.

[Compatibilidade e contraexemplos](REVISAO-NATIVA.md): mapper OIDC não anunciado
para OAuth2 genérico, mas executado via API na imagem fixa; arrays inválidos e
Strings com espaços externos podem conceder papéis. Não declarar esses casos seguros.
Java próprio/Maven/SPI/imagem customizada permanecem removidos. Produção OFF.
Login real local confirmado pelo responsável antes dos grupos desta revisão.
[Repetir login e verificar token](HOMOLOGACAO.md), [relatório](RELATORIO.md),
[resultados](RESULTADOS.md), [SPEC-014](../../docs/infra/specs/014-federacao-keycloak-suap.md).

## Validação local sem credenciais reais

Na raiz de argos-infra:

```bash
python3 tests/t33/check_config.py
python3 tests/t33/test_contract_tools.py
python3 tests/t55/check_realms.py
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.example -f compose.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" ARGOS_DEV_PASSWORD=ci-only-fake-password docker compose --env-file .env.example -f compose.yaml -f compose.override.yaml config --quiet
env -i PATH="$PATH" HOME="$HOME" docker compose --env-file .env.prod.example -f compose.yaml -f compose.prod.yaml --profile '*' config --quiet
for file in keycloak/realms/*.json keycloak/suap/*.json tests/t33/profile-observed.synthetic.json rabbitmq/definitions.json; do
  jq -se 'length == 1 and (.[0] | type == "object")' "$file" >/dev/null || exit 1
done
bash -n scripts/deploy.sh
git diff --check
```

Esperado: 8 + 18 + 5 testes OK; configuração/sintaxe retorno 0. O teste de contrato
usa callback TLS em loopback/OpenSSL, sem SUAP real. CI continua
validate-infrastructure, timeout 20 min, Compose de produção obrigatório e sem
exceção temporária. CA-07 remoto: procedimento na SPEC-016, em PR separado.

## Imagem oficial sem extensão

Requer Docker/Compose, Python e cryptography 46.0.5. Se necessário:

```bash
python3 -m venv /tmp/argos-t33-native-venv
/tmp/argos-t33-native-venv/bin/pip install 'cryptography==46.0.5'
/tmp/argos-t33-native-venv/bin/python tests/t33/runtime.py
T55_KEYCLOAK_IMAGE=quay.io/keycloak/keycloak:26.8.2 /tmp/argos-t33-native-venv/bin/python tests/t55/runtime.py
```

Esperado: suite-t33 PASS nos casos canônicos String, grupos FORCE, preservação
administrativa e JWTs dos dois clients. LIMITATION em arrays, espaços externos e
compatibilidade declarada; suite T55 PASS. Não declarar os contraexemplos seguros. Ociosidade 31 min só com
`--idle-seconds 1860`; CT-098/099 integrados continuam BLOCKED.

Smoke do ensaio localhost, sem credenciais, certificado ou .env real:

```bash
python3 tools/keycloak_t33_homologation.py --smoke-test
```

Esperado: ready PASS/OFF, zero usuários, callback localhost confirmado, reaplicação
sem erro e cleanup PASS. O redirect gerado é inspecionado sem acessar o SUAP.
O ensaio manual reutiliza seu .env e exige só Compose up e um comando administrativo:
[roteiro de login real](HOMOLOGACAO.md). Não há Maven, imagem própria ou instalação
manual de campos do Identity Provider. Cada teste automático usa projeto próprio,
tmpfs e limpeza exclusiva; nenhum down -v/prune ou migração do banco habitual.

## Limpeza em falha

```bash
python3 tests/t33/runtime.py --fail-after-start
```

Esperado: retorno 1/falha controlada e limpeza PASS, sem recursos próprios.
Evidências históricas da extensão permanecem nesta pasta, mas o código e a suíte
que dependiam dela foram removidos. O workflow não compila Maven/Java.

## Servidor — somente administrador autorizado

Nenhuma ação executada no servidor. A base nativa parcial e seu instalador ficam
OFF. A [orientação de servidor para realms existentes](../../docs/infra/deploy.md#atualizar-os-papéis-suap)
descreve a atualização dos mappers também com o provedor ativo.
Backup/restore, perfil antes do upgrade e manutenção permanecem obrigatórios.
Detalhamento histórico: [servidor](README-CONSOLIDACAO.md#servidor--somente-administrador-autorizado).
Não há instalador SPI nem ativador de produção. A configuração nativa fica OFF,
com as limitações de arrays/trim e compatibilidade documentadas.

## Testes reais e Insomnia — A EXECUTAR depois do Plano A

Insomnia usa Code + PKCE S256 dos clients públicos, secret vazio, token Keycloak,
issuer público e callbacks já cadastrados; não token direto do SUAP/API JWT.
Tabela detalhada de endpoints/requests/corpo de ingresso:
[Insomnia](README-CONSOLIDACAO.md#testes-reais-e-insomnia--a-executar-depois-do-plano-a).
O [ensaio localhost](HOMOLOGACAO.md) valida somente identidade; suas chaves são
independentes das chaves dos demais ambientes.
Não enviar token de homologação à API publicada nem adicionar callbacks externos
para facilitar testes. Dashboard/desktop/ingresso somente no ambiente integrado
autorizado após homologação institucional e ativação aprovada.

## Rollback administrativo

Provider OFF/manutenção, backups e preservação de IDs/usuários/links/keys.
Não excluir realms/grupos/volumes. A imagem antiga exige banco correspondente,
não downgrade direto do schema. [Procedimento](README-CONSOLIDACAO.md#rollback-administrativo).
A configuração nativa salva o mapper original de matrícula e o User Profile no
backup privado; não remove nem migra silenciosamente a SPI já instalada.
