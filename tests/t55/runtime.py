#!/usr/bin/env python3
"""T55: importação, OIDC real, atualização e indisponibilidade em projetos novos.

Sem --idle-seconds o teste temporal fica A EXECUTAR. --idle-seconds 1860
aguarda realmente 31 minutos, sem chamadas na sessão durante o intervalo.
Requer Python 3 e cryptography; credenciais/tokens ficam apenas em memória.
"""
import argparse
import base64
import copy
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import http.cookiejar
import json
import os
from pathlib import Path
import secrets
import subprocess
import signal
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tools'))
from keycloak_t55_update import Admin, update  # noqa: E402


def evidence(name, **values):
    print(json.dumps(dict(test=name, **values), ensure_ascii=False), flush=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def decode(value):
    return base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))


def verify(token, jwks, issuer, client, matricula=None, roles=()):
    head, body, signature = token.split('.')
    header, claims = json.loads(decode(head)), json.loads(decode(body))
    require(header['alg'] == 'RS256', 'Algoritmo inesperado')
    key = next(k for k in jwks['keys'] if k['kid'] == header['kid'] and k.get('use') == 'sig')
    public = rsa.RSAPublicNumbers(int.from_bytes(decode(key['e']), 'big'),
                                  int.from_bytes(decode(key['n']), 'big')).public_key()
    public.verify(decode(signature), (head + '.' + body).encode(), padding.PKCS1v15(), hashes.SHA256())
    now = time.time()
    require(claims['iss'] == issuer and claims['azp'] == client, 'Issuer/azp divergentes')
    require(claims['iat'] <= now < claims['exp'], 'Token expirado ou emitido no futuro')
    require(claims.get('nbf', 0) <= now, 'Token ainda não válido')
    if matricula is not None:
        require(claims.get('matricula') == matricula and isinstance(claims['matricula'], str), 'Matrícula divergente')
    actual_roles = set(claims.get('realm_access', {}).get('roles', []))
    functional = actual_roles & {'professor', 'coordenador', 'participante'}
    require(functional == set(roles), 'Papéis funcionais divergentes')
    require(not any('realm-management' == k for k in claims.get('resource_access', {})), 'Privilégio administrativo inesperado')
    return claims


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LoopbackCookiePolicy(http.cookiejar.DefaultCookiePolicy):
    """Navegadores tratam loopback como contexto confiável, ao contrário de urllib."""
    def return_ok_secure(self, cookie, req):
        url = urllib.parse.urlsplit(req.full_url)
        if url.scheme == 'http' and url.hostname == '127.0.0.1':
            return True
        return super().return_ok_secure(cookie, req)


class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'form' and attrs.get('id') == 'kc-form-login':
            self.action = attrs.get('action')


def request(url, data=None, opener=None):
    req = urllib.request.Request(url, data=None if data is None else urllib.parse.urlencode(data).encode())
    try:
        with (opener or urllib.request.build_opener(NoRedirect())).open(req, timeout=30) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as response:
        return response.code, response.headers, response.read()


def login(base, realm, client, username, password, redirect, method='S256', bad_verifier=False):
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    state = secrets.token_urlsafe(24)
    issuer = base + '/realms/' + realm
    params = dict(client_id=client, response_type='code', scope='openid', redirect_uri=redirect,
                  state=state, prompt='login')
    if method:
        params.update(code_challenge=challenge, code_challenge_method=method)
    jar = http.cookiejar.CookieJar(policy=LoopbackCookiePolicy())
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect())
    status, headers, body = request(issuer + '/protocol/openid-connect/auth?' + urllib.parse.urlencode(params), opener=opener)
    if method != 'S256' or redirect == 'https://unauthorized.invalid/callback':
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(headers.get('Location', '')).query)
        require(status == 400 or (status in (302, 303) and 'error' in query), 'Pedido inválido não rejeitado')
        return None
    require(status == 200, 'Página de login indisponível')
    form = LoginForm()
    form.feed(body.decode())
    require(form.action is not None and form.action.startswith(base + '/'), 'Formulário inesperado')
    status, headers, body = request(form.action, dict(username=username, password=password, credentialId=''), opener)
    if status not in (302, 303):
        evidence('login-diagnostico', status=status,
                 invalid_credentials=b'Invalid username or password' in body,
                 update_profile=b'kc-update-profile-form' in body,
                 cookies_required=b'Cookie not found' in body,
                 cookie_flags=[{'name': c.name, 'secure': c.secure, 'domain': c.domain} for c in jar],
                 login_form=b'kc-form-login' in body)
        raise AssertionError('Login não completou Authorization Code Flow')
    location = urllib.parse.urlsplit(headers['Location'])
    expected = urllib.parse.urlsplit(redirect)
    require((location.scheme, location.netloc, location.path) == (expected.scheme, expected.netloc, expected.path), 'Callback divergente')
    query = urllib.parse.parse_qs(location.query)
    require(query.get('state') == [state] and 'code' in query, 'State/code inválidos')
    status, _, body = request(issuer + '/protocol/openid-connect/token', dict(
        client_id=client, grant_type='authorization_code', code=query['code'][0],
        redirect_uri=redirect, code_verifier='invalid' if bad_verifier else verifier))
    require(status == (400 if bad_verifier else 200), 'Troca do code divergiu do esperado')
    return None if bad_verifier else json.loads(body)


class Environment:
    def __init__(self, realm, source, origin):
        self.realm = realm
        self.project = 'argos-t55-' + realm + '-' + secrets.token_hex(4)
        self.env = {k: v for k, v in os.environ.items() if k in ('PATH', 'HOME', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'XDG_RUNTIME_DIR')}
        self.password = secrets.token_urlsafe(24)
        self.env.update(T55_DB_PASSWORD=secrets.token_urlsafe(24), T55_ADMIN_PASSWORD=secrets.token_urlsafe(24),
                        T55_USER_PASSWORD=self.password, T55_REALM_FILE=str(source), T55_REALM_NAME=realm,
                        ARGOS_DASHBOARD_ORIGIN=origin,
                        T55_KEYCLOAK_IMAGE=os.environ.get('T55_KEYCLOAK_IMAGE', 'quay.io/keycloak/keycloak:26.0.7'))
        self.base = None

    def compose(self, *args):
        # --env-file /dev/null impede leitura implícita do .env habitual.
        result = subprocess.run(['docker', 'compose', '--env-file', '/dev/null', '-p', self.project,
                                 '-f', str(ROOT / 'tests/compose.t55-isolated.yaml'), *args],
                                env=self.env, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode:
            raise RuntimeError('Docker Compose falhou: ' + args[0] + '; saída omitida para proteger credenciais')
        return result.stdout.strip()

    def wait(self):
        # Docker pode realocar uma publicação dinâmica após stop/start/restart.
        # Resolver novamente antes de consultar o serviço e autenticar o admin.
        self.base = 'http://' + self.compose('port', 'keycloak', '8080')
        if hasattr(self, 'admin'):
            self.admin.base = self.base
        deadline = time.monotonic() + 240
        while time.monotonic() < deadline:
            try:
                if request(self.base + '/realms/' + self.realm + '/.well-known/openid-configuration')[0] == 200:
                    return
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                pass
            time.sleep(2)
        raise RuntimeError('Keycloak não ficou pronto em 240 s')

    def start(self):
        self.compose('config', '--quiet')
        self.compose('up', '-d')
        address = self.compose('port', 'keycloak', '8080')
        self.base = 'http://' + address
        self.wait()
        self.admin = Admin(self.base, 't55-admin', self.env['T55_ADMIN_PASSWORD'])
        evidence('ambiente', project=self.project, realm=self.realm, keycloak=self.env['T55_KEYCLOAK_IMAGE'], compose='PASS', url=self.base,
                 realm_file=self.env['T55_REALM_FILE'])

    def api(self, method, path='', data=None):
        return self.admin.request(method, '/realms/' + self.realm + path, data)

    def clients(self):
        clients = {c['clientId']: c for c in self.api('GET', '/clients') if c['clientId'].startswith('argos-')}
        # A Admin API 26.8.2 retorna associações de scopes em ordem variável.
        # São conjuntos: comparar todos os valores/cardinalidade, sem depender
        # da ordem de leitura. Nenhum campo de configuração é descartado.
        for client in clients.values():
            for field in ('defaultClientScopes', 'optionalClientScopes'):
                if field in client:
                    client[field] = sorted(client[field])
        return clients

    def jwks(self):
        status, _, body = request(self.base + '/realms/' + self.realm + '/protocol/openid-connect/certs')
        require(status == 200, 'JWKS indisponível')
        return json.loads(body)

    def inspect(self, origin, expected_users):
        realm = self.api('GET')
        require((realm['ssoSessionIdleTimeout'], realm['ssoSessionMaxLifespan']) == (18000, 36000), 'SSO incorreto')
        require(realm['accessTokenLifespan'] == 300, 'Padrão global alterado')
        for key in ('clientSessionIdleTimeout', 'clientSessionMaxLifespan'):
            require(int(realm.get(key) or 0) == 0 or int(realm[key]) >= 18000, 'Limite de client encurta sessão')
        clients = self.clients()
        require(set(clients) == {'argos-client', 'argos-dashboard'}, 'Clients divergentes')
        native, dashboard = clients['argos-client'], clients['argos-dashboard']
        require(native['attributes']['access.token.lifespan'] == '18000', 'Override não importado')
        require('access.token.lifespan' not in dashboard['attributes'], 'Dashboard com override')
        for key in ('client.session.idle.timeout', 'client.session.max.lifespan'):
            require(int(native['attributes'].get(key) or 0) == 0 or int(native['attributes'][key]) >= 18000, 'Override de sessão reduz duração')
        evidence('urls-observadas', realm=self.realm, redirects=dashboard['redirectUris'],
                 origins=dashboard['webOrigins'], logout=dashboard['attributes'].get('post.logout.redirect.uris'))
        require(set(dashboard['redirectUris']) == {origin + '/sessoes', origin + '/login'}, 'Redirects não resolvidos')
        require(dashboard['webOrigins'] == [origin], 'Web Origins não resolvidas')
        require(dashboard['attributes']['post.logout.redirect.uris'] == origin + '/login', 'Logout não resolvido')
        users = self.api('GET', '/users?max=100')
        require(len(users) == expected_users, 'Quantidade de usuários incorreta')
        names = {r['name'] for r in self.api('GET', '/roles')}
        require({'professor', 'coordenador', 'participante'} <= names, 'Papéis ausentes')
        evidence('importacao-e-configuracao', realm=self.realm, users=len(users), cross_import='ausente',
                 sso_idle=18000, sso_max=36000, dashboard_default=realm['accessTokenLifespan'],
                 client_session_idle=realm.get('clientSessionIdleTimeout', 0),
                 client_session_max=realm.get('clientSessionMaxLifespan', 0), urls='PASS')
        return clients


def native_login(env, username='participante-1', password=None):
    return login(env.base, env.realm, 'argos-client', username, password or env.password, 'http://127.0.0.1:18123/callback')


def assert_token(env, tokens, client='argos-client', matricula='90000004', roles=('participante',), lifespan=18000, jwks=None):
    claims = verify(tokens['access_token'], jwks or env.jwks(), env.base + '/realms/' + env.realm, client, matricula, roles)
    require(claims['exp'] - claims['iat'] == lifespan, 'exp - iat divergente')
    evidence('token', realm=env.realm, client=client, exp_minus_iat=claims['exp'] - claims['iat'],
             iat=claims['iat'], exp=claims['exp'], signature='PASS', claims='PASS')
    return claims


def migration(env):
    # Simula parâmetros anteriores em realm já provisionado; nada é apagado.
    existing_session = native_login(env, 'participante-1' if env.realm == 'argos-dev' else 't55-synthetic')
    existing_claims = json.loads(decode(existing_session['access_token'].split('.')[1]))
    clients = env.clients()
    path = '/clients/' + clients['argos-client']['id']
    attrs = clients['argos-client']['attributes'].copy()
    # PUT de ClientRepresentation mescla atributos: omissão não os remove.
    # String vazia herda lifespan global; zero herda o timeout SSO.
    attrs['access.token.lifespan'] = ''
    attrs['client.session.idle.timeout'] = '0'
    attrs['t55.preserve'] = 'synthetic-marker'
    env.api('PUT', path, dict(attributes=attrs))
    env.api('PUT', '', dict(ssoSessionIdleTimeout=1800, ssoSessionMaxLifespan=36000))
    users_before = env.api('GET', '/users?max=100')
    roles_before = env.api('GET', '/roles')
    clients_before = env.clients()
    realm_before = env.api('GET')
    keys_before = env.jwks()
    credentials_before = {u['id']: env.api('GET', '/users/' + u['id'] + '/credentials') for u in users_before}
    mappings_before = {u['id']: env.api('GET', '/users/' + u['id'] + '/role-mappings') for u in users_before}
    dry = update(env.admin, env.realm)
    realm_after_dry, clients_after_dry = env.api('GET'), env.clients()
    if realm_after_dry != realm_before or clients_after_dry != clients_before:
        fd, diagnostic = tempfile.mkstemp(prefix=env.project + '-dry-run-', suffix='.json')
        with os.fdopen(fd, 'w') as output:
            json.dump({'realm_before': realm_before, 'realm_after': realm_after_dry,
                       'clients_before': clients_before, 'clients_after': clients_after_dry}, output, indent=2)
        evidence('atualizacao-diagnostico', realm=env.realm, configuration_snapshot=diagnostic)
    require(realm_after_dry == realm_before and clients_after_dry == clients_before, 'Dry-run alterou configuração')
    evidence('atualizacao-dry-run', **dry)
    # Prova bloqueio antes de qualquer escrita quando um override encurta a sessão.
    short = attrs | {'client.session.idle.timeout': '600'}
    env.api('PUT', path, dict(attributes=short))
    try:
        update(env.admin, env.realm, True)
    except ValueError:
        require(env.api('GET') == realm_before, 'Falha de preflight alterou realm')
    else:
        raise AssertionError('Override curto foi aceito')
    env.api('PUT', path, dict(attributes=attrs))
    evidence('atualizacao-apply', **update(env.admin, env.realm, True))
    require(env.api('GET', '/users?max=100') == users_before, 'Usuários alterados')
    require(env.api('GET', '/roles') == roles_before, 'Papéis alterados')
    require(env.jwks() == keys_before, 'Chaves alteradas')
    for u in users_before:
        require(env.api('GET', '/users/' + u['id'] + '/credentials') == credentials_before[u['id']], 'Credenciais alteradas')
        require(env.api('GET', '/users/' + u['id'] + '/role-mappings') == mappings_before[u['id']], 'Atribuições alteradas')
    expected = copy.deepcopy(clients_before)
    expected['argos-client']['attributes']['access.token.lifespan'] = '18000'
    require(env.clients() == expected, 'Clients/mappers/atributos alterados indevidamente')
    expected_realm = realm_before | dict(ssoSessionIdleTimeout=18000, ssoSessionMaxLifespan=36000)
    require(env.api('GET') == expected_realm, 'Outros parâmetros do realm alterados')
    update(env.admin, env.realm, True)
    require(env.clients() == expected, 'Atualização não idempotente')
    status, _, body = request(env.base + '/realms/' + env.realm + '/protocol/openid-connect/token',
                             dict(grant_type='refresh_token', client_id='argos-client', refresh_token=existing_session['refresh_token']))
    require(status == 200, 'Sessão preexistente não renovou após atualização')
    renewed_claims = verify(json.loads(body)['access_token'], keys_before,
                            env.base + '/realms/' + env.realm, 'argos-client', '90000004', ('participante',))
    require(renewed_claims['sid'] == existing_claims['sid'], 'Sessão preexistente substituída')
    evidence('atualizacao-preservacao', realm=env.realm, users='PASS', credentials='PASS', roles='PASS', clients='PASS', mappers='PASS', keys='PASS', sessions='PASS', idempotence='PASS')


def offline(env, tokens):
    keys = env.jwks()  # Obtidas antes da interrupção.
    env.compose('stop', 'keycloak')
    try:
        unavailable = False
        try:
            unavailable = request(env.base + '/realms/' + env.realm + '/.well-known/openid-configuration')[0] != 200
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            unavailable = True
        require(unavailable, 'Indisponibilidade não confirmada')
        assert_token(env, tokens, jwks=keys)
        # Alteração do payload preservando assinatura deve ser recusada.
        head, body, sig = tokens['access_token'].split('.')
        payload = json.loads(decode(body))
        payload['exp'] += 1
        changed = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip('=')
        try:
            verify(head + '.' + changed + '.' + sig, keys, env.base + '/realms/' + env.realm, 'argos-client')
        except InvalidSignature:
            pass
        else:
            raise AssertionError('Token adulterado aceito')
        evidence('CT-098-infra', status='PASS', keycloak='indisponível', offline_signature='PASS', tampering_rejected='PASS', integrated='BLOCKED')
    finally:
        env.compose('start', 'keycloak')
        env.wait()


def expired_complement(env):
    # Realm separado, sem tocar os prazos dos dois realms definitivos.
    fixture = json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text())
    fixture['realm'] = 'argos-t55-expiration'
    # Fixture exclusiva de validade; o tema ARGOS libera formulário só em argos-dev.
    fixture['loginTheme'] = 'keycloak'
    fixture['users'] = [fixture['users'][3]]
    fixture['users'][0]['credentials'][0]['value'] = env.password
    fixture['clients'][1]['attributes']['access.token.lifespan'] = '3'
    env.admin.request('POST', '/realms', fixture)
    tokens = login(env.base, fixture['realm'], 'argos-client', 'participante-1', env.password, 'http://127.0.0.1:18123/callback')
    status, _, body = request(env.base + '/realms/' + fixture['realm'] + '/protocol/openid-connect/certs')
    require(status == 200, 'JWKS de fixture indisponível')
    keys = json.loads(body)
    claims = verify(tokens['access_token'], keys, env.base + '/realms/' + fixture['realm'], 'argos-client', '90000004', ('participante',))
    require(claims['exp'] - claims['iat'] == 3, 'Prazo complementar divergente')
    time.sleep(max(0, claims['exp'] - time.time()) + 1)
    try:
        verify(tokens['access_token'], keys, env.base + '/realms/' + fixture['realm'], 'argos-client', '90000004', ('participante',))
    except AssertionError as error:
        require(str(error) == 'Token expirado ou emitido no futuro', 'Rejeição por motivo inesperado')
    else:
        raise AssertionError('Token expirado aceito')
    req = urllib.request.Request(env.base + '/realms/' + fixture['realm'] + '/protocol/openid-connect/userinfo',
                                 headers={'Authorization': 'Bearer ' + tokens['access_token']})
    try:
        urllib.request.urlopen(req, timeout=30)
    except urllib.error.HTTPError as response:
        require(response.code == 401, 'Userinfo não rejeitou com 401')
    else:
        raise AssertionError('Keycloak aceitou token expirado')
    evidence('CT-099-expiracao-complementar', status='PASS', lifespan=3, local_rejection='PASS', keycloak_status=401)


def idle(env, seconds):
    if not seconds:
        evidence('CT-099-inatividade', status='A EXECUTAR', command='python3 tests/t55/runtime.py --idle-seconds 1860')
        return
    tokens = native_login(env)
    keys = env.jwks()
    claims = assert_token(env, tokens, jwks=keys)
    start_wall = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    evidence('inatividade-inicio', status='RUNNING', utc=start_wall, requested_seconds=seconds,
             note='Nenhuma chamada ou renovação nesta sessão durante a espera')
    while time.monotonic() - start < seconds:
        time.sleep(max(0, min(30, seconds - (time.monotonic() - start))))
    elapsed = time.monotonic() - start
    verify(tokens['access_token'], keys, env.base + '/realms/' + env.realm, 'argos-client', '90000004', ('participante',))
    status, _, body = request(env.base + '/realms/' + env.realm + '/protocol/openid-connect/token',
                             dict(grant_type='refresh_token', client_id='argos-client', refresh_token=tokens['refresh_token']))
    require(status == 200, 'Renovação após inatividade falhou')
    renewed = json.loads(body)
    new_claims = verify(renewed['access_token'], keys, env.base + '/realms/' + env.realm, 'argos-client', '90000004', ('participante',))
    require(new_claims['sid'] == claims['sid'], 'Renovação mudou a sessão')
    evidence('CT-099-inatividade', status='PASS', start_utc=start_wall,
             end_utc=datetime.now(timezone.utc).isoformat(), elapsed_seconds=round(elapsed, 3), original_valid=True, refresh='PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--idle-seconds', type=int, default=0)
    parser.add_argument('--dashboard-origin', default='https://dashboard.t55.example.invalid')
    args = parser.parse_args()
    if args.idle_seconds and not 1800 < args.idle_seconds < 17000:
        parser.error('--idle-seconds deve ser >1800 e <17000; não há teste acelerado de inatividade')
    origin = urllib.parse.urlsplit(args.dashboard_origin)
    if (origin.scheme != 'https' or not origin.hostname or origin.hostname in ('localhost', '127.0.0.1')
            or origin.path or origin.query or origin.fragment or origin.username or origin.password or '*' in args.dashboard_origin):
        parser.error('A origem deve ser HTTPS sem caminho, credenciais, query, fragmento ou wildcard')
    environments = []
    try:
        dev = Environment('argos-dev', ROOT / 'keycloak/realms/argos-dev.json', args.dashboard_origin)
        environments.append(dev)
        dev.start()
        prod = Environment('argos', ROOT / 'keycloak/realms/argos.json', args.dashboard_origin)
        environments.append(prod)
        prod.start()
        # Ausência cruzada verificada antes da criação do realm complementar.
        for env, unexpected, count, dashboard_origin in ((dev, 'argos', 6, 'http://localhost:5173'),
                                                         (prod, 'argos-dev', 0, args.dashboard_origin)):
            names = {r['realm'] for r in env.admin.request('GET', '/realms')}
            require(names == {'master', env.realm} and unexpected not in names, 'Importação cruzada')
            env.inspect(dashboard_origin, count)
        dev_clients, prod_clients = dev.clients(), prod.clients()
        for client_id in dev_clients:
            def functional_mappers(client):
                return [{k: v for k, v in m.items() if k != 'id'} for m in client['protocolMappers']]
            require(functional_mappers(dev_clients[client_id]) == functional_mappers(prod_clients[client_id]), 'Mappers divergentes')
        require({r['name'] for r in dev.api('GET', '/roles')} - {'default-roles-argos-dev'} ==
                {r['name'] for r in prod.api('GET', '/roles')} - {'default-roles-argos'}, 'Papéis divergentes')
        evidence('equivalencia-funcional', status='PASS')
        for user in json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text())['users']:
            assert_token(dev, native_login(dev, user['username']), matricula=user['attributes']['matricula'][0], roles=user['realmRoles'])
        dashboard_tokens = login(dev.base, dev.realm, 'argos-dashboard', 'professor-a', dev.password, 'http://localhost:5173/sessoes')
        assert_token(dev, dashboard_tokens, 'argos-dashboard', '90000001', ('professor',), 300)
        for client_id, redirect in (('argos-client', 'http://127.0.0.1:18123/callback'),
                                    ('argos-dashboard', 'http://localhost:5173/sessoes')):
            for method in (None, 'plain'):
                login(dev.base, dev.realm, client_id, 'participante-1', dev.password, redirect, method)
            login(dev.base, dev.realm, client_id, 'participante-1', dev.password, 'https://unauthorized.invalid/callback')
            login(dev.base, dev.realm, client_id, 'participante-1', dev.password, redirect, bad_verifier=True)
        evidence('regressao-PKCE-redirects', status='PASS')
        # Produção era vazia acima. Usuário sintético criado só neste projeto descartável.
        # Exercitar validade de tokens por senha sintética não é login institucional.
        # A UI de produção sem alternativa local é validada em tests/keycloak-theme.
        prod.api('PUT', '', dict(loginTheme='keycloak'))
        synthetic = copy.deepcopy(json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text())['users'][3])
        synthetic['username'] = 't55-synthetic'
        synthetic['credentials'][0]['value'] = prod.password
        synthetic.pop('realmRoles')
        # Mesma semântica de importação do dev: Users REST descarta atributos
        # não declarados no User Profile padrão do 26.0.7. Não alterar o perfil
        # definitivo ou antecipar a federação para criar uma fixture de teste.
        prod.api('POST', '/partialImport', dict(ifResourceExists='FAIL', users=[synthetic]))
        uid = prod.api('GET', '/users?username=t55-synthetic&exact=true')[0]['id']
        role = next(r for r in prod.api('GET', '/roles') if r['name'] == 'participante')
        prod.api('POST', '/users/' + uid + '/role-mappings/realm', [role])
        assert_token(prod, native_login(prod, 't55-synthetic'))
        assert_token(prod, login(prod.base, prod.realm, 'argos-dashboard', 't55-synthetic', prod.password,
                                args.dashboard_origin + '/sessoes'), 'argos-dashboard', roles=('participante',), lifespan=300)
        for env in (dev, prod):
            migration(env)
            before_clients = env.clients()
            before_users = env.api('GET', '/users?max=100')
            env.compose('restart', 'keycloak')
            env.wait()
            require(env.clients() == before_clients and env.api('GET', '/users?max=100') == before_users, 'Reinício alterou dados')
            assert_token(env, native_login(env, 'participante-1' if env is dev else 't55-synthetic'))
            evidence('reinicializacao', realm=env.realm, status='PASS', import_existing='ignorado; marcador administrativo preservado')
        offline(dev, native_login(dev))
        expired_complement(dev)
        idle(dev, args.idle_seconds)
        evidence('suite', status='PASS', integrated_CT098='BLOCKED', integrated_CT099='BLOCKED')
    finally:
        cleanup_errors = []
        for env in environments:
            try:
                # Evidências sintéticas antes de remover contêineres/rede próprios.
                # Volumes continuam preservados, sem down -v ou limpeza global.
                fd, logfile = tempfile.mkstemp(prefix=env.project + '-', suffix='.log')
                try:
                    with os.fdopen(fd, 'w') as output:
                        output.write(env.compose('logs', '--no-color'))
                finally:
                    env.compose('down', '--timeout', '10')
                evidence('preservacao', project=env.project, containers='removidos',
                         volumes='preservados', network='removida', logs=logfile)
            except Exception:
                # Prosseguir com a limpeza dos demais projetos, mesmo se um falhar.
                cleanup_errors.append(env.project)
        if cleanup_errors:
            raise RuntimeError('Falha na limpeza dos projetos próprios: ' + ', '.join(cleanup_errors))


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        main()
    except (AssertionError, RuntimeError, urllib.error.URLError, KeyError, ValueError, InvalidSignature) as error:
        evidence('suite', status='FAIL', error_type=type(error).__name__,
                 reason=str(error) if isinstance(error, (AssertionError, RuntimeError)) else 'Detalhes omitidos para proteger credenciais')
        sys.exit(1)
