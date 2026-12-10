# Tema de login ARGOS

O tema `argos` acompanha a dashboard: fonte Outfit local, marca ARGOS, cores
papiro e tinta e duas áreas que se empilham no celular. Os arquivos ficam em
`keycloak/themes/argos/login/`; a base Compose monta o tema como somente leitura.
Não há imagem customizada, CDN ou compilação adicional.

## Comportamento

No realm `argos-dev`, **Logar com SUAP** usa o link emitido pelo broker nativo
quando o IdP `suap` estiver habilitado e disponível para login. Abaixo,
**Entrar com email e senha** revela o formulário nativo. A alternância permite
voltar para o SUAP; um erro de credenciais mantém o formulário aberto. Sem
JavaScript, as duas opções ficam disponíveis e o formulário continua utilizável.

O campo Email aceita os emails sintéticos do realm, como
`professor-a@example.invalid`, e preserva o suporte aos usernames existentes.
A senha continua sendo a definida localmente em `ARGOS_DEV_PASSWORD`, sem nova
credencial embutida no tema. O POST vai para a ação de login fornecida pelo
Keycloak; a dashboard não recebe as credenciais.

O SUAP não é provisionado nem habilitado por este tema. Se estiver indisponível,
o botão fica desabilitado e uma mensagem informa o estado. A configuração
institucional continua seguindo a T33.

Em `argos`, por autorização explícita do Murilo em 09/12/2026, o tema também
oferece **Logar com SUAP** e **Entrar com email e senha**. O acesso sem sessão deve
abrir essa escolha. A conta local de professor permite a demonstração da
apresentação; o SUAP continua disponível pelo link nativo do broker.

Essa decisão substitui a restrição anterior do tema ao desenvolvimento e diverge
da política institucional registrada anteriormente na SPEC-014 e em
`docs/project`. A autorização e a divergência estão registradas na
[spec do tema](specs/RASCUNHO-tema-login-keycloak.md#7-escolha-de-login-em-produção--autorização-de-09122026).
O contrato comum será atualizado em PR próprio com revisão do Murilo.

## Aplicar a escolha no realm de produção existente

O deploy da dashboard não altera o fluxo do Keycloak. Disponibilize esta versão
do tema em `keycloak/themes/argos/` no clone de infraestrutura do servidor e
recrie somente Keycloak para carregar os templates. Os arquivos já estão montados
como somente leitura pelo Compose. Não reimporte o realm ou recrie volumes.

```sh
docker compose up -d --no-deps --force-recreate keycloak
python3 tools/keycloak_login_options.py \
  --url https://argos.murlok.dev/auth --username argos-admin
python3 tools/keycloak_login_options.py \
  --url https://argos.murlok.dev/auth --username argos-admin --apply
```

Use a conta administrativa autorizada do **master** e digite sua senha sem eco
quando solicitado. Nenhuma senha administrativa ou SUAP é lida de `.env` ou
impressa. O primeiro comando Python é uma prévia, sem escrita. O segundo guarda
backup privado em `~/.argos/keycloak-backups/` e altera somente `browserFlow` para
`browser`, `loginTheme` para `argos` e `loginWithEmailAllowed` para `true`.
Uma repetição sem mudanças não escreve nem gera novo backup.

O comando confere a versão 26.8.2, os clients públicos/PKCE e o fluxo nativo sem
provedor padrão. Se encontrar override de client, fluxo personalizado ou
redirecionamento padrão no próprio `browser`, recusa a alteração para revisão.
O provedor SUAP, suas credenciais, primeiro login, mappers, usuários, chaves,
papéis, sessões e tempos dos tokens são preservados. Não cria contas.

Os preparadores legados da T33 continuam representando a política institucional
anterior; não reaplique um binding `t33-institucional` depois desta mudança.
A ferramenta de papéis `--roles-only` continua restrita aos mappers e grupos.

### Conta de professor da apresentação

No console administrativo, selecione o realm **argos**, não `argos-dev`. Use uma
conta sintética existente ou cadastre a conta da apresentação em **Users**. Defina
um username de matrícula sintética, como `90000001`, e o atributo `matricula` com
o mesmo texto, pois instalações T33 podem emitir essa claim do username ou do
atributo. Use email sintético, nome de demonstração, senha própria definida em
**Credentials** e atribua somente a realm role **professor**. Não conceda
`coordenador` ou administração do Keycloak. Defina a senha pelo console, sem
registrá-la no Git, em scripts ou na documentação. As seis contas de `argos-dev`
não são importadas ou copiadas automaticamente para `argos`.

Em janela privada, abra `https://argos.murlok.dev/login`: deve aparecer a tela
ARGOS do Keycloak. Confira o link SUAP e a alternativa por email/senha. Entre com
a conta sintética e confirme acesso a `/sessoes`. Após **Sair**, a dashboard
confirma a saída; **Entrar novamente** abre a escolha do Keycloak. Uma sessão
Keycloak já ativa pode ser reaproveitada normalmente pelo SSO.

### Rollback da escolha

Guarde o backup retornado pelo comando. No console de `argos`, restaure os três
valores da seção `before`: **Authentication → Bindings → Browser flow**,
**Realm settings → Themes → Login theme** e **Realm settings → Login → Login with
email**. O binding anterior `t33-institucional` retoma o redirecionamento ao SUAP.
Preserve usuários, senhas e o provedor; não é necessário excluir recursos.

## Instalação nova e ambientes existentes

As importações novas de `argos-dev` e `argos` já selecionam `loginTheme=argos` e
português do Brasil. Na raiz, valide a configuração e recrie somente o serviço
Keycloak para disponibilizar a montagem, usando a configuração local adequada:

```sh
docker compose config --quiet
docker compose up -d keycloak
```

Para visualizar o login sem iniciar a dashboard, abra
`http://localhost:8081/realms/argos-dev/account/` (ajuste a porta se necessário).
Sem sessão autenticada, o console de conta encaminha para o login do realm e
exibe o tema. Para testar o retorno à aplicação, inicie a dashboard e faça o
login por ela.

A importação de inicialização **não atualiza realms existentes**. Para eles,
entre no console administrativo autorizado, selecione o realm e ajuste:

1. **Realm settings → Themes → Login theme:** `argos`.
2. **Realm settings → Localization:** habilitar internacionalização, idioma
   suportado `pt-BR` e padrão `pt-BR`.
3. Em `argos-dev` e `argos`, em **Realm settings → Login**, conferir **Login with
   email** habilitado. Não habilitar **Email as username**: os usernames das contas
   existentes são preservados.

Não selecionar o tema no `master`. O tema não muda clients, papéis, tempos dos
tokens, chaves, fluxos, usuários ou senhas; a atualização administrativa acima
não requer reimportação ou exclusão de dados. Registre a configuração anterior
para rollback. Para reverter o visual, restaure o tema anterior no console;
preserve os fluxos de autenticação institucionais.

O Compose exclusivo de homologação da T33 também monta o tema como somente
leitura. Seu verificador admite apenas esse bind no caminho exato do repositório;
os dados do ensaio continuam exclusivamente em tmpfs. Realms do ensaio já
existentes precisam selecionar o tema pelo mesmo procedimento administrativo.

## Verificação reproduzível

```sh
python tests/keycloak-theme/runtime.py
python tests/keycloak-theme/runtime.py --image quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3
```

O executor cria um contêiner/rede exclusivos, H2 em tmpfs, contas sintéticas e
IdP OIDC sintético, sem ler `.env` nem acessar o SUAP. Valida recursos reais,
Code + PKCE por email nos dois clients, tempos dos tokens, escolha SUAP/senha
em produção e atualização do binding institucional existente. Remove apenas
seus contêineres/rede. Requer Docker e as dependências Python já utilizadas pela
T55 (`cryptography`); não instala ferramentas automaticamente.

Com Playwright e um navegador já disponíveis, acrescente a verificação visual:

```sh
python tests/keycloak-theme/runtime.py --browser-channel msedge --screenshots tests/keycloak-theme/screenshots/26.0.7
```

`--browser-channel chromium` usa o Chromium do Playwright; `msedge` usa uma
instância isolada do Edge, sem perfil pessoal. A verificação cobre desktop
1440×900, celular 390×844, foco por teclado, retorno entre opções, senha inválida,
login por email, ausência de JavaScript e recuperação nativa de senha. Recursos
externos são bloqueados. As capturas contêm somente dados sintéticos.

A regressão T55 usa o tema nativo `keycloak` nas fixtures sintéticas de tokens.
A escolha SUAP/senha no tema e o login de professor no realm `argos` são
exercitados separadamente pelo executor deste tema.

Ao atualizar as versões do Keycloak, repetir os testes dos templates e páginas
herdadas. Ao alterar marca/fonte na dashboard, sincronizar os três assets locais
do tema. [Spec e progresso](specs/RASCUNHO-tema-login-keycloak.md).

Referências técnicas: [temas do Keycloak](https://www.keycloak.org/ui-customization/themes),
[template base 26.0.7](https://github.com/keycloak/keycloak/blob/26.0.7/themes/src/main/resources/theme/base/login/template.ftl)
e [login base 26.8.2](https://github.com/keycloak/keycloak/blob/26.8.2/themes/src/main/resources/theme/base/login/login.ftl).
