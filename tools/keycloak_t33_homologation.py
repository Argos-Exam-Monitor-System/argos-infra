#!/usr/bin/env python3
"""Aplica a T33 nativa somente no Compose localhost argos-suap-local já iniciado.

Reutiliza .env de desenvolvimento e templates; não aceita URL remota. Sem
--enable-for-test, SUAP fica OFF. --smoke-test usa somente dados sintéticos.
"""
import argparse
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from keycloak_t55_update import Admin, PreflightError
from keycloak_t33_update import prepare_profile, read_environment, update, snapshot, REALM
from keycloak_t33_native import (IMAGE, REGISTRATION, install as install_native, security_baseline,
                                 validate_contract, desired_provider, role_definitions, verify_roles)

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = ROOT / 'tests/compose.t33-homologation.yaml'
PROJECT = 'argos-suap-local'
LOCAL_REALM = '/realms/argos-dev'
ISSUER = 'http://localhost:8081' + LOCAL_REALM
CALLBACK = ISSUER + '/broker/suap/endpoint'
MARKER = 't33.local-test-project'


def emit(test, **values):
    print(json.dumps(dict(test=test, **values), ensure_ascii=False), flush=True)


def local_endpoint(endpoint):
    if not isinstance(endpoint, str) or not endpoint.startswith('unix:///'):
        raise PreflightError('Ensaio exige Docker local via socket Unix.')


class LocalRealmAdmin:
    """Reutiliza helpers de produção, limitando suas chamadas ao realm do ensaio."""
    def __init__(self, admin):
        self.admin = admin

    def request(self, method, path, data=None):
        if path == REALM or path.startswith(REALM + '/'):
            path = LOCAL_REALM + path[len(REALM):]
        elif path != '/serverinfo' or method != 'GET':
            raise PreflightError('Helper tentou acessar recurso fora do realm de ensaio.')
        return self.admin.request(method, path, data)


class Homologation:
    def __init__(self, directory, env_file=None, smoke=False):
        self.project = PROJECT if not smoke else 'argos-t33-homolog-' + secrets.token_hex(6)
        self.directory = directory
        self.smoke = smoke
        self.env_file = str(env_file.resolve()) if env_file else '/dev/null'
        self.environment = {k: v for k, v in os.environ.items() if k in
                            ('PATH', 'HOME', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'XDG_RUNTIME_DIR')}
        if smoke:
            self.environment.update(KEYCLOAK_DB_NAME='keycloak', KEYCLOAK_DB_USER='keycloak',
                                    KEYCLOAK_DB_PASSWORD=secrets.token_urlsafe(32),
                                    KEYCLOAK_ADMIN='t33-local-admin',
                                    KEYCLOAK_ADMIN_PASSWORD=secrets.token_urlsafe(32),
                                    T33_HOMOLOG_HTTP_PORT='0')
        self.admin = None
        self.base = None

    def docker(self, *args):
        result = subprocess.run(['docker', *args], cwd=ROOT, env=self.environment, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError('Operação Docker não concluída; saída privada omitida. Confira se o Compose do ensaio está iniciado.')
        return result.stdout.strip()

    def compose(self, *args):
        return self.docker('compose', '--env-file', self.env_file, '-p', self.project, '-f', str(COMPOSE), *args)

    def check_local(self):
        # DOCKER_CONTEXT tem precedência sobre DOCKER_HOST no cliente Docker.
        endpoint = None if self.environment.get('DOCKER_CONTEXT') else self.environment.get('DOCKER_HOST')
        if not endpoint:
            endpoint = json.loads(self.docker('context', 'inspect'))[0]['Endpoints']['docker']['Host']
        local_endpoint(endpoint)

    def owned_containers(self):
        if self.project != PROJECT and not re.fullmatch(r'argos-t33-homolog-[0-9a-f]{12}', self.project):
            raise PreflightError('Projeto de ensaio inválido.')
        details = {}
        for service, target in (('keycloak', '/opt/keycloak/data'), ('postgres', '/var/lib/postgresql/data')):
            container = self.compose('ps', '-q', service)
            if not container or '\n' in container:
                raise PreflightError('Inicie os dois serviços do Compose exclusivo do ensaio.')
            info = json.loads(self.docker('inspect', container))[0]
            labels = info['Config'].get('Labels', {})
            # Única montagem adicional admitida: assets/templates públicos do tema,
            # somente leitura, no caminho exato do repositório. Dados seguem em tmpfs.
            def allowed_mount(mount):
                return mount['Type'] == 'tmpfs' or (
                    service == 'keycloak' and mount['Type'] == 'bind'
                    and mount['Destination'] == '/opt/keycloak/themes/argos'
                    and mount['Source'] == str(ROOT / 'keycloak/themes/argos')
                    and mount.get('RW') is False)
            if (labels.get('com.docker.compose.project') != self.project
                    or labels.get('com.docker.compose.service') != service
                    or set(info['NetworkSettings']['Networks']) != {self.project + '_default'}
                    or (target not in info.get('HostConfig', {}).get('Tmpfs', {})
                        and not any(m['Destination'] == target and m['Type'] == 'tmpfs' for m in info.get('Mounts', [])))
                    or any(not allowed_mount(m) for m in info.get('Mounts', []))):
                raise PreflightError('Contêiner/rede/dados não pertencem ao ensaio descartável.')
            if service == 'keycloak' and info['Config']['Image'] != IMAGE:
                raise PreflightError('O ensaio exige a imagem oficial 26.8.2 fixada por digest.')
            details[service] = info
        return details

    def connect(self):
        details = self.owned_containers()
        address = self.compose('port', 'keycloak', '8080')
        if (not re.fullmatch(r'127\.0\.0\.1:[0-9]+', address)
                or (not self.smoke and address != '127.0.0.1:8081')):
            raise PreflightError('O ensaio manual exige somente loopback na porta 8081.')
        config = dict(v.split('=', 1) for v in details['keycloak']['Config']['Env'])
        if config.get('KC_DB_URL_HOST') != 'postgres' or config.get('KC_DB_URL_PORT') != '5432':
            raise PreflightError('Banco deve ser o PostgreSQL interno do ensaio.')
        self.base = 'http://' + address
        # Credenciais já resolvidas pelo Compose, somente em memória; nunca imprimir inspect.
        self.raw_admin = Admin(self.base, config['KC_BOOTSTRAP_ADMIN_USERNAME'], config['KC_BOOTSTRAP_ADMIN_PASSWORD'])
        self.admin = LocalRealmAdmin(self.raw_admin)
        deadline = time.monotonic() + 300
        while True:
            try:
                version = self.raw_admin.request('GET', '/serverinfo')['systemInfo']['version']
                if version != '26.8.2': raise PreflightError('Versão inesperada no ensaio.')
                return
            except (OSError, urllib.error.URLError) as error:
                if isinstance(error, urllib.error.HTTPError) and error.code in (400, 401, 403):
                    raise PreflightError('Credenciais administrativas do ensaio recusadas.') from None
                if time.monotonic() >= deadline: raise RuntimeError('Keycloak não ficou pronto em 300 s.')
                time.sleep(2)

    def ensure_realm(self):
        try:
            realm = self.admin.request('GET', REALM)
        except urllib.error.HTTPError as error:
            if error.code != 404: raise
            realm = json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text())
            # Aproveita clients/PKCE/tempos; não importa as seis contas fictícias.
            realm.pop('users', None)
            realm.update(sslRequired='none', eventsEnabled=False, adminEventsEnabled=False)
            realm.setdefault('attributes', {})[MARKER] = self.project
            self.raw_admin.request('POST', '/realms', realm)
        self.assert_owned()

    def assert_owned(self):
        self.owned_containers()
        if (not self.base or not self.base.startswith('http://127.0.0.1:')
                or self.admin.request('GET', REALM).get('attributes', {}).get(MARKER) != self.project):
            raise PreflightError('Realm/origem não pertencem ao ensaio; recusar alterações.')

    def prepare(self, contract, credentials):
        self.connect()
        self.ensure_realm()
        providers = self.admin.request('GET', REALM + '/identity-provider/instances')
        current = next((p for p in providers if p['alias'] == 'suap'), None)
        if current:
            if (current.get('providerId') != 'oauth2'
                    or current.get('config', {}).get('t33.managed.version') != '1'):
                raise PreflightError('Preservar provider não gerenciado.')
            if current.get('enabled'):
                self.admin.request('PUT', REALM + '/identity-provider/instances/suap', dict(current, enabled=False))
        prepare_profile(self.admin, True, self.directory / 'profile.json')
        if current is None:
            update(self.admin, credentials, True, self.directory / 'plan-b.json')
        else:
            snapshot(self.admin, [*role_definitions()['identityProviderMappers'], REGISTRATION])
        current = self.admin.request('GET', REALM + '/identity-provider/instances/suap')
        desired = desired_provider(current, contract, credentials)
        self.admin.request('PUT', REALM + '/identity-provider/instances/suap', desired)
        observed = self.admin.request('GET', REALM + '/identity-provider/instances/suap')
        for field, value in desired['config'].items():
            if field != 'clientSecret' and observed['config'].get(field, '') != value:
                raise RuntimeError('Contrato nativo não confirmado no campo: ' + field)
        install_native(self.admin, True, self.directory / 'native.json')
        self.verify_role_policy()

    def verify_role_policy(self):
        realm = self.admin.request('GET', REALM)
        role = realm.get('defaultRole', {}).get('name', 'default-roles-argos-dev')
        grants = self.admin.request('GET', REALM + '/roles/' + urllib.parse.quote(role, safe='') + '/composites')
        privileged = {'professor', 'coordenador', 'participante'}
        if (any(r.get('name') in privileged and not r.get('clientRole') for r in grants)
                or self.admin.request('GET', REALM + '/default-groups')):
            raise PreflightError('Não conceder papéis ARGOS/grupos incondicionalmente no ensaio.')
        verify_roles(self.admin)

    def enable_for_test(self):
        self.assert_owned()
        self.verify_role_policy()
        realm = self.admin.request('GET', REALM)
        provider = self.admin.request('GET', REALM + '/identity-provider/instances/suap')
        security_baseline({'realm': realm, 'provider': provider})
        if not provider['config'].get('clientId') or not provider['config'].get('clientSecret'):
            raise PreflightError('Credenciais privadas obrigatórias para o ensaio real.')
        self.admin.request('PUT', REALM + '/identity-provider/instances/suap', dict(provider, enabled=True))
        if not self.admin.request('GET', REALM + '/identity-provider/instances/suap')['enabled']:
            raise RuntimeError('Habilitação do ensaio não confirmada.')

    def check_local_configuration(self):
        with urllib.request.urlopen(self.base + LOCAL_REALM + '/.well-known/openid-configuration', timeout=15) as response:
            if json.load(response)['issuer'] != ISSUER: raise PreflightError('Issuer local divergente.')
        if self.admin.request('GET', REALM + '/users?max=1'):
            raise RuntimeError('Smoke deve começar sem contas fictícias.')
        self.verify_role_policy()
        # Confirma redirect_uri real gerado pelo broker, sem seguir redirect ao SUAP.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args): return None
        class LoopbackCookiePolicy(http.cookiejar.DefaultCookiePolicy):
            # Navegadores aceitam cookies Secure em loopback confiável; urllib não.
            def return_ok_secure(self, cookie, request):
                url = urllib.parse.urlsplit(request.full_url)
                if url.scheme == 'http' and url.hostname == '127.0.0.1': return True
                return super().return_ok_secure(cookie, request)
        query = urllib.parse.urlencode(dict(client_id='argos-client', response_type='code',
                                            redirect_uri='http://127.0.0.1:18123/callback', scope='openid',
                                            state=secrets.token_urlsafe(16), code_challenge='a' * 43,
                                            code_challenge_method='S256'))
        jar = http.cookiejar.CookieJar(policy=LoopbackCookiePolicy())
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect())
        url = self.base + LOCAL_REALM + '/protocol/openid-connect/auth?' + query
        for _ in range(8):
            try:
                with opener.open(url, timeout=15):
                    raise RuntimeError('Redirecionamento institucional ausente.')
            except urllib.error.HTTPError as error:
                location = urllib.parse.urlsplit(urllib.parse.urljoin(url, error.headers.get('Location', '')))
                if error.code not in (302, 303):
                    raise RuntimeError('Redirecionamento institucional inesperado.') from None
                if location.scheme == 'https' and location.hostname == 'suap.ifrn.edu.br':
                    if urllib.parse.parse_qs(location.query).get('redirect_uri') != [CALLBACK]:
                        raise RuntimeError('Callback localhost divergente.')
                    return  # Nunca acessar SUAP no smoke.
                if (location.scheme != 'http' or location.netloc != 'localhost:8081'
                        or not location.path.startswith(LOCAL_REALM + '/')):
                    raise RuntimeError('Redirect fora do realm local recusado.')
                # O hostname público é fixo; o smoke usa outra porta loopback.
                url = self.base + location.path + ('?' + location.query if location.query else '')
        raise RuntimeError('Loop de redirecionamento no ensaio.')

    def cleanup(self):
        self.compose('down', '--timeout', '10')
        containers = self.docker('ps', '-aq', '--filter', 'label=com.docker.compose.project=' + self.project)
        networks = self.docker('network', 'ls', '-q', '--filter', 'label=com.docker.compose.project=' + self.project)
        if containers or networks: raise RuntimeError('Limpeza dos recursos próprios incompleta.')
        emit('homologation-cleanup', status='PASS', containers=0, networks=0, persistent_volumes=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', type=Path)
    parser.add_argument('--enable-for-test', action='store_true', help='Habilita somente o ensaio localhost descartável')
    parser.add_argument('--smoke-test', action='store_true', help='Compose/instalação/redirect com dados sintéticos; encerra sozinho')
    args = parser.parse_args()
    if args.smoke_test and (args.enable_for_test or args.env_file): parser.error('Smoke não aceita credenciais nem habilitação real.')
    env_file = None if args.smoke_test else args.env_file or ROOT / '.env'
    credentials = read_environment(env_file) if env_file else {
        'SUAP_CLIENT_ID': 'synthetic-local-client', 'SUAP_CLIENT_SECRET': secrets.token_urlsafe(32)}
    if credentials.get('SUAP_ENABLED', 'false').lower() != 'false': parser.error('Manter SUAP_ENABLED=false; habilitar só com --enable-for-test.')
    if args.enable_for_test and not all(credentials.get(k) for k in ('SUAP_CLIENT_ID', 'SUAP_CLIENT_SECRET')):
        parser.error('Preencher SUAP_CLIENT_ID e SUAP_CLIENT_SECRET no .env privado.')
    contract = json.loads((ROOT / 'keycloak/suap/contract.example.json').read_text())
    contract['fields']['emailField'] = '/email_academico'
    validate_contract(contract)
    with tempfile.TemporaryDirectory(prefix='argos-t33-local-private-') as raw:
        env = Homologation(Path(raw), env_file, args.smoke_test)
        env.check_local()
        try:
            if args.smoke_test:
                env.compose('up', '-d')
            env.prepare(contract, credentials)
            if args.enable_for_test or args.smoke_test: env.enable_for_test()
            if args.smoke_test:
                env.check_local_configuration()
                # Repetição verifica que aplicar novamente preserva a configuração nativa.
                with tempfile.TemporaryDirectory(prefix='argos-t33-local-repeat-') as repeat:
                    env.directory = Path(repeat)
                    env.prepare(contract, credentials)
            emit('homologation-ready', status='PASS', project=env.project, issuer=ISSUER,
                 callback=CALLBACK, provider_enabled=args.enable_for_test, native_only=True,
                 email_claim='email_academico', automatic_argos_roles=True,
                 invalid_arrays='contract violation; native mapper may grant roles',
                 raw_string_equality='native extraction trims scalar Strings',
                 real_suap_login='NOT_EXECUTED_BY_AGENT; prior success reported by responsible')
        finally:
            if args.smoke_test: env.cleanup()


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try: main()
    except (ValueError, RuntimeError, OSError, KeyError, urllib.error.URLError, KeyboardInterrupt) as error:
        print('FAIL: ensaio não concluído; detalhes privados omitidos.', file=sys.stderr)
        if isinstance(error, (PreflightError, RuntimeError)): print(str(error), file=sys.stderr)
        sys.exit(1)
