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

Em `argos`, não existe alternativa de email/senha no tema. O fluxo institucional
da T33, quando instalado, **redireciona diretamente para o SUAP**; por isso não
aparece uma etapa intermediária com o botão. O tema continua nas páginas nativas
exibidas pelo Keycloak, como erros. Não foi alterado esse fluxo para introduzir
uma escolha de login. Esconder campos não substitui a proteção do fluxo: a T33
continua responsável pela exigência institucional e suas pendências de produção.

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
3. Somente em `argos-dev`, em **Realm settings → Login**, conferir **Login with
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
Code + PKCE por email nos dois clients, tempos dos tokens, ausência do formulário
em produção e redirecionamento obrigatório do fluxo institucional. Remove apenas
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

A regressão T55 usa o tema nativo `keycloak` somente nas suas fixtures de
produção/expiração que precisam de autenticação sintética por senha para testar
tokens. Isso não valida login local de produção; a interface de produção é
exercitada separadamente pelo executor deste tema.

Ao atualizar as versões do Keycloak, repetir os testes dos templates e páginas
herdadas. Ao alterar marca/fonte na dashboard, sincronizar os três assets locais
do tema. [Spec e progresso](../specs/RASCUNHO-tema-login-keycloak.md).

Referências técnicas: [temas do Keycloak](https://www.keycloak.org/ui-customization/themes),
[template base 26.0.7](https://github.com/keycloak/keycloak/blob/26.0.7/themes/src/main/resources/theme/base/login/template.ftl)
e [login base 26.8.2](https://github.com/keycloak/keycloak/blob/26.8.2/themes/src/main/resources/theme/base/login/login.ftl).
