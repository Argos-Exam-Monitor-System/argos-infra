#!/usr/bin/env python3
"""Keycloak oficial com OAuth2 sintético: identidade/matrícula nativas e limites.

Não utiliza extensões próprias ou credenciais SUAP reais. Projetos exclusivos,
portas loopback, tmpfs e limpeza em sucesso/falha, sem apagar volumes alheios.
"""
import argparse
import base64
import hashlib
import http.cookiejar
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
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tests/t55'))
from keycloak_t55_update import Admin  # noqa: E402
from keycloak_t33_update import prepare_profile, update  # noqa: E402
import keycloak_t33_update as t33  # noqa: E402
import keycloak_t33_native as native  # noqa: E402
from keycloak_t33_native import IMAGE, install as install_native  # noqa: E402
from runtime import NoRedirect, LoopbackCookiePolicy, login, request, require, verify  # noqa: E402

FIXTURE = json.loads((ROOT / 'tests/t33/profile-observed.synthetic.json').read_text())
APP_ROLES = {'participante', 'professor', 'coordenador'}


def evidence(name, **values):
    print(json.dumps({'test': name, **values}, ensure_ascii=False), flush=True)


class Environment:
    def __init__(self, realm):
        self.realm = realm
        self.realm_path = '/realms/' + realm
        self.project = 'argos-t33-' + secrets.token_hex(6)
        self.env = {k: v for k, v in os.environ.items() if k in (
            'PATH', 'HOME', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'XDG_RUNTIME_DIR')}
        self.env.update(T33_DB_PASSWORD=secrets.token_urlsafe(24), T33_COMMAND='start-dev',
                        T33_ADMIN_PASSWORD=secrets.token_urlsafe(24),
                        T33_IMAGE='quay.io/keycloak/keycloak:26.0.7' if realm == 'argos-dev' else IMAGE,
                        T33_REALM=realm, T33_HTTP_PATH='/' if realm == 'argos-dev' else '/auth',
                        T33_DEV_PASSWORD=secrets.token_urlsafe(24), T33_MOCK_ID='synthetic-' + secrets.token_hex(8),
                        T33_MOCK_SECRET=secrets.token_urlsafe(32))
        self.directory = Path(tempfile.mkdtemp(prefix=self.project + '-'))
        self.base = None
        self.admin = None

    def docker(self, *args):
        result = subprocess.run(['docker', *args], capture_output=True, text=True, env=self.env, cwd=ROOT)
        if result.returncode:
            raise RuntimeError('Docker falhou em ' + args[0] + '; detalhes omitidos para proteger credenciais')
        return result.stdout.strip()

    def compose(self, *args):
        return self.docker('compose', '--env-file', '/dev/null', '-p', self.project,
                           '-f', str(ROOT / 'tests/compose.t33-isolated.yaml'), *args)

    def wait(self):
        self.base = 'http://' + self.compose('port', 'keycloak', '8080') + self.env['T33_HTTP_PATH'].rstrip('/')
        self.mock = 'http://' + self.compose('port', 'mock', '8000')
        self.admin = Admin(self.base, 't33-admin', self.env['T33_ADMIN_PASSWORD'])
        until = time.monotonic() + 300
        while time.monotonic() < until:
            try:
                if request(self.base + self.realm_path + '/.well-known/openid-configuration')[0] == 200:
                    return
            except (urllib.error.URLError, OSError):
                pass
            time.sleep(2)
        raise RuntimeError('Keycloak não ficou pronto em 300 s')

    def api(self, method, path='', data=None):
        return self.admin.request(method, self.realm_path + path, data)

    def mock_provider(self, values):
        result = t33.provider(values)
        result['config'].update(authorizationUrl='http://mock:8000/authorize',
                                tokenUrl='http://mock:8000/token', userInfoUrl='http://mock:8000/api/rh/eu/')
        return result

    def mock_credentials(self):
        return {'SUAP_CLIENT_ID': self.env['T33_MOCK_ID'], 'SUAP_CLIENT_SECRET': self.env['T33_MOCK_SECRET']}

    def users(self):
        return self.api('GET', '/users?max=100')

    def scenario(self, **data):
        req = urllib.request.Request(self.mock + '/scenario', json.dumps(data).encode(),
                                     {'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(req, timeout=10):
            pass

    def capture(self, name):
        # Ambiente exclusivamente sintético. Logs brutos ficam locais, modo 600,
        # nunca enviados ao terminal ou versionados como evidência anonimizada.
        output = self.compose('logs', '--no-color', 'keycloak', 'postgres')
        fd = os.open(self.directory / (name + '.log'), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as stream:
            stream.write(output)

    def preserved(self):
        clients = self.api('GET', '/clients')
        for client in clients:
            if 'protocolMappers' in client:
                client['protocolMappers'].sort(key=lambda mapper: mapper['name'])
        return {
            'realm_id': self.api('GET')['id'],
            'users': [(u['id'], u['username'], u.get('attributes')) for u in self.users()],
            'clients': sorted([(c['id'], c['clientId'], c.get('attributes'), c.get('protocolMappers'))
                              for c in clients if c['clientId'].startswith('argos-')], key=lambda c: c[1]),
            'keys': sorted(k['kid'] for k in self.api('GET', '/keys')['keys']),
            'roles': sorted((r['id'], r['name']) for r in self.api('GET', '/roles')),
            'groups': self.api('GET', '/groups?briefRepresentation=false'),
            'broker_mappers': self.api('GET', '/identity-provider/instances/suap/mappers'),
            'links': {u['id']: self.api('GET', '/users/' + u['id'] + '/federated-identity')
                      for u in self.users()},
        }

    def cleanup(self):
        error = None
        try:
            self.capture('final')
        except Exception as exc:
            error = exc
        try:
            self.compose('down', '--timeout', '10')
            containers = self.docker('ps', '-aq', '--filter', 'label=com.docker.compose.project=' + self.project)
            networks = self.docker('network', 'ls', '-q', '--filter', 'label=com.docker.compose.project=' + self.project)
            require(not containers and not networks, 'Recursos próprios não liberados')
            evidence('limpeza', status='PASS', project=self.project, containers=0, networks=0,
                     persistent_volumes=0, logs=str(self.directory))
        finally:
            if error:
                raise error


def broker_login(env, client='argos-client', hints=None, expect_success=True):
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    state = secrets.token_urlsafe(24)
    dashboard = 'http://localhost:5173' if env.realm == 'argos-dev' else 'https://dashboard.t33.example.invalid'
    redirect = 'http://127.0.0.1:18123/callback' if client == 'argos-client' else dashboard + '/sessoes'
    params = dict(client_id=client, response_type='code', scope='openid', redirect_uri=redirect,
                  state=state, code_challenge=challenge, code_challenge_method='S256')
    if env.realm == 'argos-dev':
        params['kc_idp_hint'] = 'suap'
    if hints:
        params.update(hints)
    jar = http.cookiejar.CookieJar(policy=LoopbackCookiePolicy())
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect())
    issuer = env.base + env.realm_path
    url = issuer + '/protocol/openid-connect/auth?' + urllib.parse.urlencode(params)
    for _ in range(12):
        # Apenas o navegador sintético traduz DNS interno do mock para a porta
        # loopback publicada. O Keycloak chama /token e /profile na rede privada.
        if url.startswith('http://mock:8000/'):
            url = env.mock + url[len('http://mock:8000'):]
        require(url.startswith(env.base + '/') or url.startswith(env.mock + '/'), 'Redirect inesperado no teste')
        status, headers, body = request(url, opener=opener)
        require(b'kc-form-login' not in body, 'Formulário local apareceu na produção preparada')
        location = headers.get('Location', '')
        if status not in (302, 303):
            require(not expect_success, 'Broker sintético não completou login; HTTP ' + str(status))
            return None
        if location.startswith(redirect):
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(location).query)
            require(query.get('state') == [state], 'State do cliente divergente')
            if not expect_success:
                require('code' not in query, 'Autenticação que deveria falhar emitiu code')
                return None
            require('code' in query, 'Broker devolveu erro ao client')
            status, _, data = request(issuer + '/protocol/openid-connect/token', {
                'client_id': client, 'grant_type': 'authorization_code', 'redirect_uri': redirect,
                'code_verifier': verifier, 'code': query['code'][0]})
            require(status == 200, 'Troca PKCE falhou')
            return json.loads(data)
        url = urllib.parse.urljoin(url, location)
    raise AssertionError('Loop de redirecionamento')



def claims(env, profile, client='argos-client', check_registration=True):
    env.scenario(profile=profile, required_scopes=['identificacao', 'email'])
    try:
        tokens = broker_login(env, client)
    except AssertionError as error:
        # Only the known synthetic browser failure is observed; no profile/token values.
        if str(error).startswith(('Broker sintético não completou login', 'Broker devolveu erro')):
            return None
        raise
    payload = json.loads(base64.urlsafe_b64decode(tokens['access_token'].split('.')[1] + '=='))
    roles = set(payload.get('realm_access', {}).get('roles', [])) & APP_ROLES
    issuer = env.base + env.realm_path
    keys = json.loads(request(issuer + '/protocol/openid-connect/certs')[2])
    registration = profile['identificacao'] if check_registration else None
    verified = verify(tokens['access_token'], keys, issuer, client, registration, tuple(roles))
    require(verified['exp'] - verified['iat'] == (18000 if client == 'argos-client' else 300), 'Tempo T55 mudou')
    return verified


def require_registration(env, result, registration):
    user = env.api('GET', '/users/' + result['sub'])
    require(user['username'] == registration and user.get('attributes', {}).get('matricula') == [registration],
            'Username, atributo textual e matrícula institucional divergentes')


def registration_repair(env):
    path = native.SUAP + '/mappers'
    initial = next(m for m in env.api('GET', path) if m['name'] == native.REGISTRATION['name'])
    prod = env.realm == 'argos'
    if prod:
        env.api('DELETE', path + '/' + initial['id'])
        profile = env.api('GET', '/users/profile')
        next(a for a in profile['attributes'] if a['name'] == 'matricula')['permissions']['edit'] = ['admin', 'user']
        env.api('PUT', '/users/profile', profile)

    existing = []
    for index, (kind, client, roles) in enumerate([
            ('Aluno', 'argos-client', {'participante'}),
            ('Docente', 'argos-dashboard', {'professor', 'coordenador'})], start=700):
        profile = dict(FIXTURE, identificacao=str(index).zfill(14), tipo_usuario=kind,
                       email_academico=f'matricula-{index}@t33.example.invalid')
        before = claims(env, profile, client)
        require(before is not None, 'Conta sintética inicial não autenticou')
        user_path = '/users/' + before['sub']
        if not prod:
            user = env.api('GET', user_path)
            env.api('PUT', user_path, dict(user, attributes={}))
        require(not env.api('GET', user_path).get('attributes', {}).get('matricula'), 'Conta antiga deveria ter matrícula vazia')
        if kind == 'Docente':
            env.api('POST', user_path + '/role-mappings/realm', [env.api('GET', '/roles/coordenador')])
        existing.append((profile, client, roles, before['sub']))
    if not prod:
        env.api('PUT', path + '/' + initial['id'], dict(initial, name=native.LEGACY_REGISTRATION_NAME,
                config=dict(initial['config'], syncMode='IMPORT')))
    for profile, client, _, uid in existing:
        old = claims(env, profile, client, check_registration=prod)
        require(old and old['sub'] == uid and (prod or 'matricula' not in old),
                'Token anterior à atualização da matrícula divergente')
    evidence('suap-matricula-before-repair', status='REPRODUCED', realm=env.realm, empty_user_attribute=True,
             production_tokens_already_have_matricula=prod)

    def preserved():
        state = env.preserved()
        state['broker_mappers'] = sorted((m for m in state['broker_mappers'] if
                                          m['name'] not in (native.REGISTRATION['name'], native.LEGACY_REGISTRATION_NAME)),
                                         key=lambda m: m['name'])
        state['provider'] = env.api('GET', native.SUAP)
        state['sessions'] = {uid: sorted(s['id'] for s in env.api('GET', '/users/' + uid + '/sessions'))
                             for _, _, _, uid in existing}
        return state

    before = preserved()
    all_mappers = env.api('GET', path)
    plan = native.sync_registration(env.admin, env.realm_path)
    require(plan['provider_enabled'] and plan['mappers_to_update'] == [native.REGISTRATION['name']]
            and plan['profile_changed'] == prod and not plan['changed']
            and preserved() == before and env.api('GET', path) == all_mappers, 'Dry-run da matrícula divergente')
    backup = env.directory / 'matricula-before.json'
    require(native.sync_registration(env.admin, env.realm_path, True, backup)['changed'], 'Matrícula não aplicada')
    saved = json.loads(backup.read_text())
    require(backup.stat().st_mode & 0o777 == 0o600 and ('user_profile' in saved) == prod
            and saved['mappers'] == ([] if prod else [m for m in all_mappers if m['name'] == native.LEGACY_REGISTRATION_NAME]),
            'Backup da matrícula incompleto ou com permissões incorretas')
    require(preserved() == before, 'Matrícula alterou IdP, contas, vínculos, sessões, clients ou papéis')
    after = env.preserved()
    require(not native.sync_registration(env.admin, env.realm_path, True)['changed'] and env.preserved() == after,
            'Reaplicação da matrícula alterou recursos')
    mapper = next(m for m in env.api('GET', path) if m['name'] == native.REGISTRATION['name'])
    require(prod or mapper['id'] == initial['id'], 'Mapper local de matrícula foi recriado')
    attribute = next(a for a in env.api('GET', '/users/profile')['attributes'] if a['name'] == 'matricula')
    require(attribute['permissions']['edit'] == ['admin'], 'Matrícula editável pelo próprio usuário')

    for profile, client, roles, uid in existing:
        result = claims(env, profile, client)
        require(result and result['sub'] == uid and set(result['realm_access']['roles']) & APP_ROLES == roles,
                'Novo login alterou o sub ou os papéis')
        require_registration(env, result, profile['identificacao'])
    evidence('suap-matricula-repaired', status='PASS', realm=env.realm, provider_active=True,
             idempotent=True, backup_private=True, roles_and_subject_preserved=True,
             existing_users_backfilled_on_login=True, clients=['argos-client', 'argos-dashboard'])


def role_repair(env):
    path = native.SUAP + '/mappers'
    before_mappers = env.api('GET', path)
    mappers = {m['name']: m for m in before_mappers}
    student = mappers['t33-suap-alunos']
    teacher = mappers['t33-suap-docentes']
    env.api('DELETE', path + '/' + student['id'])
    env.api('PUT', path + '/' + teacher['id'], dict(teacher, config=dict(teacher['config'], syncMode='IMPORT')))
    group = env.api('GET', '/group-by-path/suap-alunos')
    grant_path = '/groups/' + group['id'] + '/role-mappings/realm'
    env.api('DELETE', grant_path, env.api('GET', grant_path))
    # Estado anterior: um mapper ausente e outro que só sincroniza no primeiro login.
    scenarios = [('Aluno', 'participante', 'argos-client'), ('Docente', 'professor', 'argos-dashboard')]
    existing = []
    for index, (kind, role, client) in enumerate(scenarios, start=901):
        profile = dict(FIXTURE, identificacao=str(index).zfill(14), tipo_usuario=kind,
                       email_academico=f'repair-{index}@t33.example.invalid')
        first_kind = 'Desconhecido' if kind == 'Docente' else kind
        first = claims(env, dict(profile, tipo_usuario=first_kind), client)
        old = claims(env, profile, client)
        require(old and first and old['sub'] == first['sub']
                and not set(old['realm_access']['roles']) & APP_ROLES, 'Regressão anterior não reproduzida')
        existing.append((profile, role, client, old['sub']))
    evidence('suap-roles-before-repair', status='REPRODUCED', realm=env.realm,
             student='no mapper', teacher='IMPORT on existing account')

    def preserved():
        state = env.preserved()
        state.pop('broker_mappers')
        state.pop('groups')
        state['provider'] = env.api('GET', native.SUAP)
        state['sessions'] = {uid: [s['id'] for s in env.api('GET', '/users/' + uid + '/sessions')]
                             for _, _, _, uid in existing}
        return state

    before = preserved()
    configuration_before = env.preserved()
    plan = native.sync_roles(env.admin, env.realm_path)
    require(set(plan['mappers_to_update']) == {student['name'], teacher['name']} and not plan['changed']
            and plan['groups_to_update'] == ['suap-alunos'] and env.preserved() == configuration_before,
            'Dry-run deveria detectar drift sem escrever')
    require(native.sync_roles(env.admin, env.realm_path, True, env.directory / 'roles.json')['changed'],
            'Atualização não aplicada')
    require(preserved() == before, 'Aplicação alterou o IdP, usuários, vínculos, sessões ou clients')
    once = env.preserved()
    require(not native.sync_roles(env.admin, env.realm_path, True)['changed'] and env.preserved() == once,
            'Atualização repetida produziu alterações')
    mappers = {m['name']: m for m in env.api('GET', path)}
    for definition in native.role_definitions()['identityProviderMappers']:
        require(mappers[definition['name']]['config'] == definition['config'], 'Mapper divergiu da política comum')
    require(mappers[teacher['name']]['id'] == teacher['id'], 'Mapper existente foi recriado')
    require(mappers[native.REGISTRATION['name']] == next(m for m in before_mappers
            if m['name'] == native.REGISTRATION['name']), 'Atualização de papéis mexeu na matrícula')

    for index, (profile, role, client, uid) in enumerate(existing, start=911):
        corrected = claims(env, profile, client)
        require(corrected and corrected['sub'] == uid
                and set(corrected['realm_access']['roles']) & APP_ROLES == {role}, 'Conta existente sem role corrigida')
        new_profile = dict(profile, identificacao=str(index).zfill(14),
                           email_academico=f'repair-{index}@t33.example.invalid')
        first = claims(env, new_profile, client)
        second = claims(env, new_profile, client)
        for result in (first, second):
            require(result and result['sub'] == first['sub']
                    and set(result['realm_access']['roles']) & APP_ROLES == {role}, 'Primeiro login/relogin sem role')
            require_registration(env, result, new_profile['identificacao'])
        user_path = '/users/' + second['sub']
        groups = env.api('GET', user_path + '/groups')
        require(len(groups) == 1 and groups[0]['path'] == mappers[
            student['name'] if role == 'participante' else teacher['name']]['config']['group'],
            'Grupos duplicados ou divergentes')
    evidence('suap-roles-repaired', status='PASS', realm=env.realm, retries='no changes',
             first_and_existing_logins=True, users_links_sessions_preserved=True, clients=['argos-client', 'argos-dashboard'])


def run_dev(env):
    require(len(env.users()) == 6, 'Realm habitual deve manter suas seis fixtures')
    users_before = {u['id'] for u in env.users()}
    realm_before = env.api('GET')['id']
    postgres_before = env.compose('ps', '-q', 'postgres')
    prepare_profile(env.admin, True, env.directory / 'dev-profile-before.json', env.realm_path)
    env.env['T33_IMAGE'] = IMAGE
    env.compose('up', '-d', '--no-deps', 'keycloak')
    env.wait()
    require({u['id'] for u in env.users()} == users_before and env.api('GET')['id'] == realm_before
            and env.compose('ps', '-q', 'postgres') == postgres_before,
            'Upgrade não preservou o realm, as contas ou o PostgreSQL')
    evidence('suap-local-upgrade', status='PASS', versions=['26.0.7', '26.8.2'], same_database=True)
    configured_provider = env.mock_provider(env.mock_credentials())
    with patch.object(native, 'provider', return_value=configured_provider):
        result = native.sync_roles(env.admin, env.realm_path, True, env.directory / 'dev-setup.json',
                                   env.mock_credentials())
    require(result['changed'] and not result['provider_enabled'], 'Preparação local inesperada')
    p = env.api('GET', native.SUAP)
    require(not p['enabled'] and p['firstBrokerLoginFlowAlias'] == t33.FIRST, 'IdP local não preparado')
    env.api('PUT', native.SUAP, dict(p, enabled=True))
    registration_repair(env)
    role_repair(env)
    tokens = login(env.base, env.realm, 'argos-client', 'participante-1', env.env['T33_DEV_PASSWORD'],
                   'http://127.0.0.1:18123/callback')
    issuer = env.base + env.realm_path
    keys = json.loads(request(issuer + '/protocol/openid-connect/certs')[2])
    verify(tokens['access_token'], keys, issuer, 'argos-client', '90000004', ('participante',))
    require(len(env.users()) == 12, 'Contas anteriores ou federadas duplicadas/perdidas')
    evidence('suap-local-fixtures', status='PASS', preserved=6, local_login='PKCE, matrícula and role unchanged')


def registration_input_contract(env):
    profile = dict(FIXTURE, email_academico='missing-registration@t33.example.invalid')
    profile.pop('identificacao')
    before = len(env.users())
    require(claims(env, profile, check_registration=False) is None and len(env.users()) == before,
            'Perfil sem identificacao autenticou ou criou um usuário')
    number = 801
    invalid = claims(env, dict(profile, identificacao=number), check_registration=False)
    if invalid:
        require(invalid.get('matricula') == str(number), 'JWT tornou a matrícula numérica')
        require_registration(env, invalid, str(number))
    evidence('suap-registration-input-contract', status='LIMITATION' if invalid else 'PASS',
             missing='login rejected', number='native scalar converted to String' if invalid else 'login rejected')


def run(env):
    require(not env.users(), 'Realm inicial deve ser vazio')
    container = env.compose('ps', '-q', 'keycloak')
    env.docker('exec', container, '/bin/bash', '-c', 'for item in /opt/keycloak/providers/*.jar; do [ ! -f "$item" ] || exit 1; done')
    prepare_profile(env.admin, True, env.directory / 'profile-native.json')
    configured_provider = env.mock_provider(env.mock_credentials())
    with patch.object(t33, 'provider', return_value=configured_provider):
        update(env.admin, env.mock_credentials(), True, env.directory / 'native-before.json')
    types = env.api('GET', '/identity-provider/instances/suap/mapper-types')
    require('oidc-advanced-group-idp-mapper' not in types, 'Reavaliar compatibilidade declarada na versão fixa')
    evidence('native-mapper-compatibility', status='LIMITATION', image=IMAGE, custom_jars=0,
             mapper='oidc-advanced-group-idp-mapper', declared_compatible_with_oauth2=False,
             configured_via='Admin REST API; actual runtime tested below')
    env.api('PUT', '', {'sslRequired': 'none'})
    before = env.preserved()
    install_native(env.admin)
    require(env.preserved() == before, 'Dry-run nativo escreveu dados')
    install_native(env.admin, True, env.directory / 'native-mapping.json')
    once = env.preserved()
    install_native(env.admin, True, env.directory / 'native-repeat.json')
    require(env.preserved() == once, 'Configuração nativa não idempotente')
    evidence('native-install', status='PASS', dry_run_read_only=True, idempotent=True, provider_enabled=False)
    p = env.api('GET', '/identity-provider/instances/suap')
    p['enabled'] = True  # Exclusivamente neste ambiente sintético descartável.
    env.api('PUT', '/identity-provider/instances/suap', p)
    observed = dict(FIXTURE)
    first = claims(env, observed)
    second = claims(env, observed)
    require(first is not None and second is not None, 'Login nativo básico falhou')
    require(second['sub'] == first['sub'], 'Segundo login duplicou identidade')
    require(second['matricula'] == observed['identificacao'] and isinstance(second['matricula'], str), 'Matrícula String divergente')
    require(second['name'] == observed['nome'], 'Nome observado divergente')
    require(second['email'] == observed['email_academico'] and not second.get('email_verified'), 'Email acadêmico/verificação divergente')
    require(second['sub'] != observed['identificacao'], 'Sub foi substituído pelo ID externo')
    require_registration(env, second, observed['identificacao'])
    uid = second['sub']
    require(len(env.users()) == 1, 'Primeiro/segundo login criou usuários extras')
    evidence('native-identity', status='PASS', first_second='same-sub', registration='matricula String; leading zeros kept',
             imported_name=True, email_claim='email_academico', email_verified=False, sub='Keycloak', lifespans=[18000, 300])
    missing = object()
    valid_cases = [('Aluno', 'Aluno', {'participante'}), ('Docente', 'Docente', {'professor'}),
                   ('unknown', 'Desconhecido', set()), ('coordinator-not-auto', 'Coordenador', set()),
                   ('case-sensitive', 'aluno', set()),
                   ('no-substring', 'Aluno,Docente', set()), ('empty', '', set()), ('absent', missing, set())]
    group_for_role = {'participante': '/suap-alunos', 'professor': '/suap-docentes'}
    for client in ('argos-client', 'argos-dashboard'):
        for label, kind, expected in valid_cases:
            profile = dict(observed)
            if kind is missing: profile.pop('tipo_usuario')
            else: profile['tipo_usuario'] = kind
            result = claims(env, profile, client)
            require(result is not None, 'Login nativo falhou: ' + label)
            roles = set(result.get('realm_access', {}).get('roles', [])) & APP_ROLES
            require(roles == expected, 'Papéis automáticos incorretos: ' + label)
            groups = {g['path'] for g in env.api('GET', '/users/' + uid + '/groups')}
            require(groups == {group_for_role[r] for r in expected}, 'FORCE não sincronizou os grupos: ' + label)
            direct = env.api('GET', '/users/' + uid + '/role-mappings/realm')
            require(not {r['name'] for r in direct} & APP_ROLES, 'Mapper concedeu role diretamente')
            evidence('native-roles', status='PASS', client=client, case=label, roles=sorted(roles),
                     coordinator_auto=False, direct_role_grants=False)
    evidence('native-affiliation-change', status='PASS', transitions='Aluno -> Docente -> unknown; both clients',
             sync_mode='FORCE', inactive_suap_membership_removed=True)
    # Atribuições administrativas são diretas ou em grupos fora dos dois grupos SUAP.
    admin_roles = [env.api('GET', '/roles/' + role) for role in ('professor', 'coordenador')]
    env.api('POST', '/users/' + uid + '/role-mappings/realm', admin_roles)
    env.api('POST', '/groups', {'name': 'equipe-administrativa'})
    manual_group = env.api('GET', '/group-by-path/equipe-administrativa')
    env.api('PUT', '/users/' + uid + '/groups/' + manual_group['id'])
    for kind, automatic in [('Aluno', {'participante'}), ('Docente', {'professor'}), ('Desconhecido', set())]:
        result = claims(env, dict(observed, tipo_usuario=kind))
        require(result is not None, 'Login administrativo falhou')
        effective = set(result.get('realm_access', {}).get('roles', [])) & APP_ROLES
        require(effective == {'professor', 'coordenador'} | automatic, 'Grant administrativo removido')
        direct = {r['name'] for r in env.api('GET', '/users/' + uid + '/role-mappings/realm')} & APP_ROLES
        require(direct == {'professor', 'coordenador'}, 'Atribuição administrativa direta alterada')
        groups = {g['path'] for g in env.api('GET', '/users/' + uid + '/groups')}
        require(groups == {'/equipe-administrativa'} | {group_for_role[r] for r in automatic}, 'Grupo administrativo alterado')
    evidence('native-administrative-preservation', status='PASS', professor_direct=True, coordinator_direct=True,
             unrelated_group_preserved=True, coordinator_granted_only_by_admin=True)
    # Formatos inválidos são violações do contrato String, não vínculos legítimos.
    invalid = [('array-student', ['Aluno']), ('array-teacher', ['Docente']),
               ('array-both', ['Aluno', 'Docente']), ('array-empty', []),
               ('null', None), ('number', 42), ('boolean', True), ('object', {'tipo': 'Aluno'}),
               ('whitespace-student', ' Aluno '), ('whitespace-teacher', 'Docente ')]
    for index, (label, value) in enumerate(invalid, start=100):
        profile = dict(observed, identificacao=str(index).zfill(14), tipo_usuario=value,
                       email_academico='invalid-' + str(index) + '@t33.example.invalid')
        result = claims(env, profile)
        roles = set(result.get('realm_access', {}).get('roles', [])) & APP_ROLES if result else set()
        require('coordenador' not in roles, 'Contrato inválido concedeu coordenador')
        evidence('native-invalid-affiliation', status='LIMITATION' if roles else 'NO_GRANT_OBSERVED', case=label,
                 contract='noncanonical String; raw exact-match limitation' if isinstance(value, str) else 'VIOLATION: expected String',
                 login=result is not None, roles=sorted(roles),
                 safe=False if roles else None, rejected_by_type_validation=False,
                 reason='Native extraction trims scalar Strings and equality accepts array elements; no custom validator')
        if result:
            recovered = claims(env, dict(profile, tipo_usuario='Desconhecido'))
            require(recovered is not None and not set(recovered.get('realm_access', {}).get('roles', [])) & APP_ROLES,
                    'FORCE não retirou concessão após retorno a String desconhecida')
    for index, (label, values) in enumerate([
            ('fixed-academic', {'email': 'ignored@t33.example.invalid'}),
            ('academic-absent-no-fallback', {'email_academico': '', 'email': 'ignored@t33.example.invalid'}),
            ('all-absent', {'email_academico': '', 'email': '', 'email_preferencial': ''})], start=300):
        profile = dict(observed, identificacao=str(index).zfill(14), **values)
        if profile.get('email_academico'): profile['email_academico'] = 'selected-' + str(index) + '@t33.example.invalid'
        result = claims(env, profile)
        require(result is not None, 'Email opcional impediu login')
        require(result.get('email', '') == profile.get('email_academico', ''), 'Seleção fixa de email divergente')
        require(not result.get('email_verified'), 'Email marcado verificado automaticamente')
        evidence('native-email-selection', status='PASS', case=label, selected='email_academico',
                 custom_fallback=False, email_required=False, email_verified=False)
    row = env.api('GET', '/users/' + uid)
    sensitive = ('cpf', 'data_nascimento', 'sexo', 'passaporte', 'foto', 'email_secundario', 'email_google_classroom', 'campus', 'nome_registro')
    require(not set(sensitive) & set(row.get('attributes', {})), 'Dado extra importado')
    db = env.compose('ps', '-q', 'postgres')
    count = env.docker('exec', db, 'psql', '-U', 'keycloak', '-d', 'keycloak', '-tAc',
                      "SELECT count(*) FROM user_attribute WHERE name IN ('cpf','data_nascimento','sexo','passaporte','foto','email_secundario','email_google_classroom','campus','nome_registro');")
    require(count == '0', 'Dado extra persistido fora da visão do User Profile')
    tokens = env.docker('exec', db, 'psql', '-U', 'keycloak', '-d', 'keycloak', '-tAc', 'SELECT count(*) FROM federated_identity WHERE token IS NOT NULL;')
    require(tokens == '0', 'Token externo foi persistido')
    evidence('native-data-minimization', status='PASS', extra_user_attributes=0, stored_external_tokens=0,
             transient_raw_broker_context='native behavior; not claimed scrubbed')
    for client in ('argos-client', 'argos-dashboard'):
        broker_login(env, client, hints={'kc_idp_hint': ''}, expect_success=False)
    registration_repair(env)
    role_repair(env)
    registration_input_contract(env)
    p['enabled'] = False
    env.api('PUT', '/identity-provider/instances/suap', p)
    evidence('native-mandatory-suap', status='PASS', local_fallback=False, provider_enabled=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fail-after-start', action='store_true', help='Falha controlada para conferir limpeza')
    parser.add_argument('--realm', choices=('argos', 'argos-dev'), default='argos')
    args = parser.parse_args()
    env = Environment(args.realm)
    baseline = env.docker('ps','-aq'); networks = env.docker('network','ls','-q')
    evidence('native-environment', project=env.project, realm=env.realm,
             image=env.env['T33_IMAGE'], synthetic_only=True)
    try:
        env.compose('up','-d'); env.wait()
        if args.fail_after_start: raise RuntimeError('Falha controlada para testar limpeza')
        (run_dev if args.realm == 'argos-dev' else run)(env)
    finally:
        env.cleanup()
        require(env.docker('ps','-aq') == baseline, 'Outros contêineres alterados')
        require(env.docker('network','ls','-q') == networks, 'Outras redes alteradas')
    evidence('suite-t33', status='PASS', realm=env.realm, official_tests='BLOCKED', production_access=False)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try: main()
    except (AssertionError, RuntimeError, OSError, ValueError, KeyError, urllib.error.URLError) as error:
        evidence('native-review',status='FAIL',error_type=type(error).__name__,
                 reason=str(error) if isinstance(error,(AssertionError,RuntimeError)) else 'private details withheld')
        sys.exit(1)
