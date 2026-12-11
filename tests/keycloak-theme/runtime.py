#!/usr/bin/env python3
"""Tema real em Keycloak descartável; sem .env ou contato com SUAP.

Python padrão valida HTTP/PKCE. --browser-channel msedge (ou chromium) acrescenta
Playwright já instalado, navegação por teclado, JavaScript e capturas de tela.
"""
import argparse
import base64
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tests/t55'))
from keycloak_t55_update import Admin
from runtime import login


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def record(test, **values):
    print(json.dumps(dict(test=test, **values), ensure_ascii=False), flush=True)


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = {}
        self.resources = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids[attrs['id']] = attrs
        if tag in ('link', 'script', 'img'):
            resource = attrs.get('src', attrs.get('href'))
            if resource:
                self.resources.append(resource)


def fetch(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        return response.read().decode('utf-8')


def command(*args, env=None):
    result = subprocess.run(['docker', *args], cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('Docker falhou: ' + args[0] + '; consultar contêiner isolado, sem imprimir credenciais')
    return result.stdout.strip()


def auth_url(base, realm='argos-dev', **extra):
    challenge = base64.urlsafe_b64encode(hashlib.sha256(b'synthetic-theme-verifier-123456789012345678901234567890').digest()).decode().rstrip('=')
    params = dict(client_id='argos-dashboard', response_type='code', scope='openid',
                  redirect_uri='http://localhost:5173/sessoes', code_challenge=challenge,
                  code_challenge_method='S256', state=secrets.token_urlsafe(20), **extra)
    return base + '/realms/' + realm + '/protocol/openid-connect/auth?' + urllib.parse.urlencode(params)


def provider():
    # OIDC sintético funciona nas duas versões; apenas o link do broker é exercitado.
    return dict(alias='suap', displayName='SUAP', providerId='oidc', enabled=True,
                trustEmail=False, storeToken=False, config=dict(
                    clientId='synthetic-theme', clientSecret='synthetic-theme',
                    authorizationUrl='https://suap.example.invalid/authorize',
                    tokenUrl='https://suap.example.invalid/token',
                    jwksUrl='https://suap.example.invalid/keys',
                    userInfoUrl='https://suap.example.invalid/profile',
                    validateSignature='true', useJwksUrl='true'))


def browser_checks(base, password, channel, output):
    from playwright.sync_api import sync_playwright
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(**({} if channel == 'chromium' else {'channel': channel}))
        context = browser.new_context(viewport=dict(width=1440, height=900))
        # Nenhum pedido externo, inclusive o provedor sintético, sai do teste.
        context.route('**/*', lambda route: route.continue_() if urllib.parse.urlsplit(route.request.url).hostname in ('127.0.0.1', 'localhost') else route.abort())
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(auth_url(base))
        page.wait_for_selector('#show-local-login')
        require(page.locator('#local-login').is_hidden(), 'Formulário não começa recolhido')
        require(page.locator('#social-suap').is_visible(), 'Botão SUAP ausente')
        page.evaluate('document.fonts.ready')
        require(page.locator('body').evaluate("el => getComputedStyle(el).fontFamily.includes('Outfit')"), 'Fonte incorreta')
        page.screenshot(path=str(output / 'login-desktop.png'), full_page=True)
        page.locator('#show-local-login').focus()
        page.keyboard.press('Enter')
        require(page.locator('#username').evaluate('el => el === document.activeElement'), 'Foco não chegou ao email')
        page.locator('#password').fill('synthetic-wrong-password')
        page.locator('#show-institutional-login').click()
        require(page.locator('#local-login').is_hidden(), 'Retorno não esconde formulário')
        require(page.locator('#password').input_value() == '', 'Senha permaneceu ao voltar')
        page.locator('#show-local-login').click()
        page.locator('#username').fill('professor-a@example.invalid')
        page.locator('#password').fill('synthetic-wrong-password')
        page.locator('#kc-login').click()
        page.wait_for_selector('#input-error')
        require(page.locator('#local-login').is_visible(), 'Erro escondeu formulário')
        require(page.locator('#username').input_value() == 'professor-a@example.invalid', 'Email não preservado')
        require(page.locator('#password').input_value() == '', 'Senha foi renderizada após erro')
        page.goto(auth_url(base))
        page.locator('#show-local-login').click()
        page.screenshot(path=str(output / 'login-email-desktop.png'), full_page=True)
        page.set_viewport_size(dict(width=390, height=844))
        page.screenshot(path=str(output / 'login-email-mobile.png'), full_page=True)
        require(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Overflow horizontal no celular')
        page.locator('#show-institutional-login').click()
        page.screenshot(path=str(output / 'login-mobile.png'), full_page=True)
        # Verifica o link real emitido pelo broker sem seguir para a instituição.
        with page.expect_request('https://suap.example.invalid/authorize*'):
            page.locator('#social-suap').click()
        page.goto(auth_url(base))
        page.locator('#show-local-login').click()
        page.locator('#username').fill('professor-a@example.invalid')
        page.locator('#password').fill(password)
        with page.expect_request('http://localhost:5173/sessoes*'):
            page.locator('#kc-login').click()
        context.close()
        context = browser.new_context(java_script_enabled=False)
        page = context.new_page()
        page.goto(auth_url(base))
        require(page.locator('#username').is_visible(), 'Sem JS o formulário está escondido')
        require(page.locator('#social-suap').is_visible(), 'Sem JS o SUAP está escondido')
        context.close()
        # Recuperação nativa herda o layout e o contexto do Keycloak.
        context = browser.new_context()
        page = context.new_page()
        page.goto(auth_url(base))
        page.locator('#show-local-login').click()
        page.get_by_text('Esqueceu sua senha?', exact=True).click()
        require(page.locator('.login-brand').is_visible(), 'Recuperação perdeu a marca')
        require(page.locator('#username').is_visible(), 'Recuperação nativa não renderizou')
        page.screenshot(path=str(output / 'login-recuperacao.png'), full_page=True)
        require(not errors, 'Erros JavaScript no login')
        browser.close()
    record('browser', status='PASS', desktop='1440x900', mobile='390x844', keyboard=True,
           invalid_password=True, email_login=True, no_js=True, native_reset=True, screenshots=str(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', default='quay.io/keycloak/keycloak:26.0.7')
    parser.add_argument('--browser-channel')
    parser.add_argument('--screenshots', type=Path, default=Path(tempfile.gettempdir()) / 'argos-theme-screenshots')
    args = parser.parse_args()
    name = 'argos-theme-' + secrets.token_hex(5)
    initial = set(command('ps', '-aq').splitlines())
    password = secrets.token_urlsafe(28)
    admin_password = secrets.token_urlsafe(28)
    with tempfile.TemporaryDirectory(prefix=name) as folder:
        fixture = json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text(encoding='utf-8'))
        fixture['resetPasswordAllowed'] = True
        for user in fixture['users']:
            user['credentials'][0]['value'] = password
        source = Path(folder) / 'argos-dev-realm.json'
        source.write_text(json.dumps(fixture), encoding='utf-8')
        env = dict(os.environ, KC_BOOTSTRAP_ADMIN_PASSWORD=admin_password)
        command('network', 'create', name)
        try:
            command('run', '-d', '--name', name, '--network', name,
                    '--publish', '127.0.0.1::8080', '--tmpfs', '/opt/keycloak/data:uid=1000,gid=0,mode=0770',
                    '--mount', f'type=bind,src={source},dst=/opt/keycloak/data/import/argos-dev-realm.json,readonly',
                    '--mount', f'type=bind,src={ROOT / "keycloak/themes/argos"},dst=/opt/keycloak/themes/argos,readonly',
                    '--env', 'KC_BOOTSTRAP_ADMIN_USERNAME=theme-admin', '--env', 'KC_BOOTSTRAP_ADMIN_PASSWORD',
                    args.image, 'start-dev', '--hostname-strict=false', '--http-relative-path=/auth', '--import-realm', env=env)
            base = 'http://' + command('port', name, '8080/tcp') + '/auth'
            deadline = time.monotonic() + 180
            while True:
                try:
                    fetch(base + '/realms/argos-dev/.well-known/openid-configuration')
                    break
                except (urllib.error.URLError, TimeoutError, ConnectionError):
                    if time.monotonic() > deadline:
                        raise RuntimeError('Keycloak não ficou pronto')
                    time.sleep(2)
            html = fetch(auth_url(base))
            page = Page(html)
            require('kc-form-login' in page.ids and 'social-suap' not in page.ids, 'SUAP desabilitado/formulário incorreto')
            require('não está disponível' in html, 'Estado de indisponibilidade ausente')
            require(page.ids['kc-form-login']['action'].startswith(base), 'Formulário não usa contexto nativo')
            for resource in page.resources:
                resource = urllib.parse.urljoin(base, resource)
                require(urllib.parse.urlsplit(resource).hostname in ('127.0.0.1', 'localhost'), 'Recurso externo')
                with urllib.request.urlopen(resource, timeout=15) as response:
                    require(response.status == 200, 'Recurso do tema indisponível')
            record('theme-resources', status='PASS', image=args.image, native_form=True, unavailable_provider=True)
            admin = Admin(base, 'theme-admin', admin_password)
            admin.request('POST', '/realms/argos-dev/identity-provider/instances', provider())
            html = fetch(auth_url(base))
            page = Page(html)
            require('/broker/suap/' in page.ids['social-suap']['href'], 'Link não é do broker nativo')
            for client, redirect, expected in (('argos-dashboard', 'http://localhost:5173/sessoes', 300),
                                               ('argos-client', 'http://127.0.0.1:18123/callback', 18000)):
                tokens = login(base, 'argos-dev', client, 'professor-a@example.invalid', password, redirect)
                claims = json.loads(base64.urlsafe_b64decode(tokens['access_token'].split('.')[1] + '=='))
                require(claims['azp'] == client and claims['exp'] - claims['iat'] == expected, 'Contrato de token alterado')
            record('email-code-pkce', status='PASS', clients=2, dashboard_lifespan=300, native_lifespan=18000)
            if args.browser_channel:
                browser_checks(base, password, args.browser_channel, args.screenshots)
            prod = json.loads((ROOT / 'keycloak/realms/argos.json').read_text(encoding='utf-8'))
            for client in prod['clients']:
                if client['clientId'] == 'argos-dashboard':
                    client['redirectUris'] = ['http://localhost:5173/sessoes']
                    client['webOrigins'] = ['http://localhost:5173']
                    client['attributes']['post.logout.redirect.uris'] = 'http://localhost:5173/login'
            # PR #82: o tema segue realm.password, independentemente do nome do realm.
            # Não incluir contas no JSON versionado de produção: somente na fixture
            # descartável, com a mesma senha aleatória do ensaio de desenvolvimento.
            require(not prod.get('users'), 'Realm versionado de produção contém usuários')
            prod['users'] = [fixture['users'][0]]
            admin.request('POST', '/realms', prod)
            page = Page(fetch(auth_url(base, 'argos')))
            require('kc-form-login' in page.ids and 'show-local-login' in page.ids,
                    'Produção com fluxo de senha não oferece formulário nativo')
            require('social-suap' not in page.ids, 'SUAP ausente não deve oferecer link ativo')
            require(page.ids['kc-form-login']['action'].startswith(base),
                    'Formulário de produção não usa contexto nativo')
            admin.request('POST', '/realms/argos/identity-provider/instances', provider())
            page = Page(fetch(auth_url(base, 'argos')))
            require('social-suap' in page.ids and '/broker/suap/' in page.ids['social-suap']['href'],
                    'Escolha institucional não usa broker nativo')
            require('kc-form-login' in page.ids and 'show-local-login' in page.ids,
                    'SUAP habilitado removeu a alternativa de senha')
            require(page.ids['kc-form-login']['action'].startswith(base),
                    'Formulário de produção não usa contexto nativo')
            for client, redirect, expected in (('argos-dashboard', 'http://localhost:5173/sessoes', 300),
                                               ('argos-client', 'http://127.0.0.1:18123/callback', 18000)):
                tokens = login(base, 'argos', client, fixture['users'][0]['email'], password, redirect)
                claims = json.loads(base64.urlsafe_b64decode(tokens['access_token'].split('.')[1] + '=='))
                require(claims['azp'] == client and claims['exp'] - claims['iat'] == expected,
                        'Contrato de token de produção alterado')
            record('production-local-email-pkce', status='PASS', clients=2, suap_choice=True,
                   dashboard_lifespan=300, native_lifespan=18000, synthetic_only=True)
            # A proteção de um fluxo explicitamente institucional REQUIRED continua
            # sendo exercitada em separado; o tema não decide a política de acesso.
            flow = 'theme-institutional-test'
            admin.request('POST', '/realms/argos/authentication/flows', dict(alias=flow, providerId='basic-flow', topLevel=True, builtIn=False))
            admin.request('POST', f'/realms/argos/authentication/flows/{flow}/executions/execution', dict(provider='identity-provider-redirector'))
            execution = admin.request('GET', f'/realms/argos/authentication/flows/{flow}/executions')[0]
            admin.request('PUT', f'/realms/argos/authentication/flows/{flow}/executions', dict(id=execution['id'], requirement='REQUIRED'))
            admin.request('POST', f'/realms/argos/authentication/executions/{execution["id"]}/config', dict(alias='suap', config=dict(defaultProvider='suap')))
            admin.request('PUT', '/realms/argos', dict(browserFlow=flow))
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *args):
                    return None
            opener = urllib.request.build_opener(NoRedirect())
            for hint in ({}, {'kc_idp_hint': ''}):
                try:
                    opener.open(auth_url(base, 'argos', **hint), timeout=15)
                    raise AssertionError('Fluxo institucional exibiu página em vez de redirecionar/rejeitar')
                except urllib.error.HTTPError as response:
                    if hint and response.code == 400:
                        require('kc-form-login' not in Page(response.read().decode('utf-8')).ids, 'Hint vazio abriu formulário')
                    else:
                        require(response.code in (302, 303), 'Fluxo institucional não redirecionou')
                        require('/broker/suap/' in response.headers['Location'], 'Redirecionamento não institucional')
            record('production-institutional', status='PASS', local_form=False, required_redirect=True, real_suap='NOT_TESTED')
            logs = command('logs', name)
            require('Failed to process template' not in logs and 'Failed to load theme' not in logs, 'Erro de template/tema nos logs')
            record('suite', status='PASS')
        except Exception:
            # Apenas mensagens de inicialização/erro de fixtures sintéticas.
            # Não imprimir logs brutos ou URLs contendo códigos/tokens.
            if name in command('ps', '-a', '--format', '{{.Names}}').splitlines():
                logs = command('logs', name)
                diagnostics = [line for line in logs.splitlines() if 'Caused by:' in line]
                record('failure-diagnostics', causes=diagnostics)
            raise
        finally:
            if name in command('ps', '-a', '--format', '{{.Names}}').splitlines():
                command('rm', '-f', name)
            command('network', 'rm', name)
            require(set(command('ps', '-aq').splitlines()) == initial, 'Contêineres preexistentes mudaram')
            record('cleanup', status='PASS', existing_containers_preserved=True, persistent_volumes_used=False)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    main()
