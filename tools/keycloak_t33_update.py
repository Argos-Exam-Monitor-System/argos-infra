#!/usr/bin/env python3
"""Prepara o Plano B da T33 no realm existente. Dry-run padrão; não ativa SUAP.

O login local foi informado pelo responsável; habilitação de produção continua
fora deste programa. Mesmo com credenciais, SUAP_ENABLED=true é recusado. Grupos
e mappers são aplicados pelo helper nativo. Não importa nem apaga realms.
"""
import argparse
import copy
import getpass
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse

from keycloak_t55_update import Admin, PreflightError

ROOT = Path(__file__).resolve().parents[1]
REALM = '/realms/argos'
BROWSER = 't33-institucional'
FIRST = 't33-primeiro-login'
MARKER = 'T33 v1: recurso gerenciado pelo Plano B; nao editar manualmente'


def read_environment(path):
    """Lê somente SUAP_* de arquivo privado, sem executar shell ou expandir $.

    Valores de uma linha; aspas simples/duplas externas são removidas literalmente.
    Outras variáveis do .env não são retornadas nem encaminhadas ao Keycloak.
    """
    if path.stat().st_mode & 0o077:
        raise PreflightError('O arquivo de ambiente deve ter permissão 600 ou mais restrita.')
    result = {}
    allowed = {'SUAP_ENABLED', 'SUAP_CLIENT_ID', 'SUAP_CLIENT_SECRET'}
    for line in path.read_text().splitlines():
        key, separator, value = line.partition('=')
        key = key.strip()
        if not separator or key not in allowed:
            continue
        if key in result:
            raise PreflightError('Variável SUAP repetida no arquivo; revisar sem imprimir valores.')
        value = value.strip()
        if value.startswith(('"', "'")):
            if len(value) < 2 or value[-1] != value[0]:
                raise PreflightError('Variável SUAP com aspas inválidas; usar valor em uma linha.')
            value = value[1:-1]
        result[key] = value
    return result


def provider(environment):
    enabled = environment.get('SUAP_ENABLED', 'false').strip().lower()
    if enabled not in ('true', 'false'):
        raise PreflightError('SUAP_ENABLED deve ser true ou false.')
    client_id = environment.get('SUAP_CLIENT_ID', '')
    secret = environment.get('SUAP_CLIENT_SECRET', '')
    if bool(client_id) != bool(secret):
        raise PreflightError('Forneça ambas as credenciais ou deixe ambas vazias no Plano B.')
    if enabled == 'true':
        if not client_id or not secret:
            raise PreflightError('Ativação recusada: credenciais obrigatórias ausentes.')
        raise PreflightError('Ativação BLOCKED: contrato e homologação de produção exigem autorização separada; ver SPEC-014.')
    result = json.loads((ROOT / 'keycloak/suap/provider.json').read_text())
    # A preparação sempre começa desabilitada, mesmo se o template divergir.
    result['enabled'] = False
    # Substituição explícita em memória: não é importação com placeholders.
    result['config']['clientId'] = client_id
    result['config']['clientSecret'] = secret
    return result


def executions(admin, alias, realm=REALM):
    return admin.request('GET', realm + '/authentication/flows/' + alias + '/executions')


def profile_target(current, names=None):
    """Preserva o perfil existente e protege apenas os atributos da identidade."""
    result = copy.deepcopy(current)
    if names is None:
        policy = json.loads((ROOT / 'keycloak/suap/protected-attributes.json').read_text())
        names = policy['institutional'] + policy['standard']
    attributes = result.setdefault('attributes', [])
    for name in names:
        attribute = next((a for a in attributes if a['name'] == name), None)
        if attribute is None:
            attribute = {'name': name, 'displayName': name, 'multivalued': False,
                         'permissions': {'view': ['admin', 'user'], 'edit': ['admin']}}
            attributes.append(attribute)
        attribute.setdefault('permissions', {})['edit'] = ['admin']
    return result


def private_backup(path, data):
    if path is None:
        raise PreflightError('--backup obrigatório para aplicação; use caminho novo fora do Git.')
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as out:
        json.dump(data, out, ensure_ascii=False, indent=2)


def prepare_profile(admin, apply=False, backup=None, realm=REALM):
    """Executar antes do upgrade: atributos não declarados são ocultados em versões novas."""
    version = admin.request('GET', '/serverinfo')['systemInfo']['version']
    if version not in ('26.0.7', '26.8.2'):
        raise PreflightError('Preparação de perfil validada somente em 26.0.7 e 26.8.2.')
    current = admin.request('GET', realm + '/users/profile')
    target = profile_target(current)
    if apply:
        private_backup(backup, {'realm': realm.rsplit('/', 1)[-1], 'user_profile': current, 'version': version})
        admin.request('PUT', realm + '/users/profile', target)
        observed = admin.request('GET', realm + '/users/profile')
        if profile_target(observed) != observed:
            raise RuntimeError('Read-back do perfil divergente; revisar antes do upgrade.')
    return {'realm': realm.rsplit('/', 1)[-1], 'mode': 'APPLIED' if apply else 'DRY-RUN', 'keycloak': version,
            'profile_changed': target != current, 'institutional_attributes': 'declarados, editáveis somente por admin',
            'unrelated_profile_configuration': 'preservada'}


def validate_flow(admin, flow, authenticator, default=None, realm=REALM):
    if flow.get('builtIn') or flow.get('description') != MARKER or not flow.get('topLevel'):
        raise PreflightError('Alias de fluxo ocupado por configuração não gerenciada: ' + flow['alias'])
    steps = executions(admin, flow['alias'], realm)
    if len(steps) != 1 or steps[0].get('providerId') != authenticator or steps[0]['requirement'] != 'REQUIRED':
        raise PreflightError('Fluxo T33 divergente; revisar sem sobrescrever: ' + flow['alias'])
    if default:
        config_id = steps[0].get('authenticationConfig')
        config = admin.request('GET', realm + '/authentication/config/' + config_id) if config_id else {}
        if config.get('config') != {'defaultProvider': default}:
            raise PreflightError('Redirecionamento institucional divergente; nenhuma escrita aplicada.')


def ensure_flow(admin, alias, authenticator, default=None, realm=REALM):
    flows = admin.request('GET', realm + '/authentication/flows')
    found = next((f for f in flows if f['alias'] == alias), None)
    if found:
        validate_flow(admin, found, authenticator, default, realm)
        return
    admin.request('POST', realm + '/authentication/flows', {
        'alias': alias, 'description': MARKER, 'providerId': 'basic-flow',
        'topLevel': True, 'builtIn': False})
    endpoint = realm + '/authentication/flows/' + alias + '/executions'
    admin.request('POST', endpoint + '/execution', {'provider': authenticator})
    step = executions(admin, alias, realm)[0]
    admin.request('PUT', endpoint, dict(step, requirement='REQUIRED'))
    if default:
        admin.request('POST', realm + '/authentication/executions/' + step['id'] + '/config', {
            'alias': 't33-suap-default', 'config': {'defaultProvider': default}})


def check_mappers(mappers, expected=()):
    """Aceita só os mappers exatos declarados; nunca adota configuração alheia."""
    names = [m.get('name') for m in mappers]
    if len(names) != len(set(names)) or any(not any(
            all(m.get(k) == wanted[k] for k in ('name', 'identityProviderAlias', 'identityProviderMapper', 'config'))
            for wanted in expected) for m in mappers):
        raise PreflightError('Provider com mapeadores não gerenciados/divergentes; preservar e revisar.')


def snapshot(admin, expected_mappers=()):
    realm = admin.request('GET', REALM)
    clients = admin.request('GET', REALM + '/clients')
    application = [c for c in clients if c['clientId'] in ('argos-client', 'argos-dashboard')]
    if {c['clientId'] for c in application} != {'argos-client', 'argos-dashboard'} or len(application) != 2:
        raise PreflightError('Esperados exatamente os dois clients ARGOS; nenhuma escrita aplicada.')
    for client in application:
        if (not client.get('publicClient') or not client.get('standardFlowEnabled')
                or any(client.get(k) for k in ('directAccessGrantsEnabled', 'implicitFlowEnabled', 'serviceAccountsEnabled'))
                or client.get('attributes', {}).get('pkce.code.challenge.method') != 'S256'
                or client.get('authenticationFlowBindingOverrides')):
            raise PreflightError('Client com fluxo incompatível/override: ' + client['clientId'])
    if realm.get('registrationAllowed'):
        raise PreflightError('Autocadastro ativo: revisar antes de aplicar T33.')
    profile = admin.request('GET', REALM + '/users/profile')
    if profile_target(profile) != profile:
        raise PreflightError('Preparar atributos protegidos com --prepare-profile antes de aplicar T33.')
    providers = admin.request('GET', REALM + '/identity-provider/instances')
    if any(p['alias'] != 'suap' and p.get('enabled') for p in providers):
        # O redirector nativo aceita kc_idp_hint: outro IdP ativo poderia contornar SUAP.
        raise PreflightError('Outro IdP ativo permitiria kc_idp_hint alternativo; revisar administrativamente.')
    current = next((p for p in providers if p['alias'] == 'suap'), None)
    if current and (current['providerId'] != 'oauth2' or current.get('enabled')):
        raise PreflightError('Provider existente ativo/incompatível: não sobrescrever pela preparação do Plano B.')
    if current and current.get('config', {}).get('t33.managed.version') != '1':
        raise PreflightError('Alias suap já configurado fora desta ferramenta; preservar e revisar antes de aplicar.')
    mappers = admin.request('GET', REALM + '/identity-provider/instances/suap/mappers') if current else []
    check_mappers(mappers, expected_mappers)
    flows = admin.request('GET', REALM + '/authentication/flows')
    for alias, authenticator, default in ((FIRST, 'idp-create-user-if-unique', None),
                                           (BROWSER, 'identity-provider-redirector', 'suap')):
        found = next((f for f in flows if f['alias'] == alias), None)
        if found:
            validate_flow(admin, found, authenticator, default)
    info = admin.request('GET', '/serverinfo')
    version = info['systemInfo']['version']
    if version != '26.8.2':
        raise PreflightError('Executar somente após validar atualização para Keycloak 26.8.2; versão detectada: ' + version)
    return {'realm': realm, 'clients': application, 'provider': current, 'version': version,
            'user_profile': profile, 'broker_mappers': mappers}


def update(admin, environment, apply=False, backup=None):
    desired = provider(environment)  # Recusar ativação antes de qualquer chamada administrativa.
    before = snapshot(admin)
    current = before['provider']
    if current:
        for key, value in desired['config'].items():
            # A REST API omite entradas vazias (p.ex. defaultScope="").
            if key not in ('clientId', 'clientSecret') and current.get('config', {}).get(key, '') != value:
                raise PreflightError('Configuração gerenciada divergente; preservar e revisar antes de aplicar: ' + key)
        if not desired['config']['clientId'] and current['config'].get('clientId'):
            # Uma repetição sem SUAP_* não apaga credenciais já configuradas. O
            # Keycloak reutiliza o secret mascarado somente para o mesmo destino.
            desired['config']['clientId'] = current['config']['clientId']
            desired['config']['clientSecret'] = current['config'].get('clientSecret', '')
    report = {'realm': 'argos', 'mode': 'APPLIED' if apply else 'DRY-RUN',
              'keycloak': before['version'], 'provider_enabled': False,
              'credentials_configured': bool(desired['config']['clientId']),
              'browserFlow_before': before['realm']['browserFlow'], 'browserFlow_after': BROWSER,
              'activation': 'OFF; produção não autorizada; habilitação local somente na homologação isolada'}
    if not apply:
        return report
    # O_EXCL recusa sobrescrever evidência/backup existente. A API mascara secrets;
    # isto é um registro de configuração para rollback, não substitui pg_dump.
    saved = copy.deepcopy(before)
    if saved['provider']:
        saved['provider'].get('config', {}).pop('clientSecret', None)
    private_backup(backup, saved)
    ensure_flow(admin, FIRST, 'idp-create-user-if-unique')
    ensure_flow(admin, BROWSER, 'identity-provider-redirector', 'suap')
    if current:
        merged = dict(current, **desired)
        merged['config'] = dict(current.get('config', {}), **desired['config'])
        admin.request('PUT', REALM + '/identity-provider/instances/suap', merged)
    else:
        admin.request('POST', REALM + '/identity-provider/instances', desired)
    # Última escrita: só trocar o binding depois dos fluxos e provider prontos.
    admin.request('PUT', REALM, {'browserFlow': BROWSER})
    actual = snapshot(admin)
    observed = actual['provider']
    if (actual['realm']['browserFlow'] != BROWSER or observed is None
            or observed.get('enabled') or observed.get('storeToken') or observed.get('trustEmail')
            or observed.get('firstBrokerLoginFlowAlias') != FIRST
            or observed['config'].get('clientId', '') != desired['config']['clientId']):
        raise RuntimeError('Read-back divergente; verificar configuração parcial antes de repetir.')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True, help='Origem do Keycloak, incluindo /auth em produção')
    parser.add_argument('--username', required=True, help='Administrador autorizado do realm master')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--prepare-profile', action='store_true', help='Preparação anterior ao upgrade, sem criar provider/fluxos')
    parser.add_argument('--realm', choices=('argos', 'argos-dev'), default='argos',
                        help='Realm para --prepare-profile')
    parser.add_argument('--backup', type=Path)
    parser.add_argument('--env-file', type=Path, help='Arquivo privado com SUAP_*; valores literais em uma linha')
    args = parser.parse_args()
    if args.realm != 'argos' and not args.prepare_profile:
        parser.error('Use --prepare-profile para selecionar argos-dev.')
    url = urllib.parse.urlsplit(args.url)
    if (url.scheme != 'https' and not (url.scheme == 'http' and url.hostname in ('localhost', '127.0.0.1'))
            or not url.hostname or url.username or url.password or url.query or url.fragment):
        parser.error('Use HTTPS ou HTTP loopback, sem credenciais, query ou fragmento.')
    environment = dict(os.environ)
    if args.env_file:
        environment.update(read_environment(args.env_file))
    provider(environment)  # Validar inclusive antes de solicitar senha.
    password = getpass.getpass('Senha administrativa master (não será exibida): ')
    admin = Admin(args.url, args.username, password)
    result = (prepare_profile(admin, args.apply, args.backup, '/realms/' + args.realm) if args.prepare_profile
              else update(admin, environment, args.apply, args.backup))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (urllib.error.URLError, ValueError, RuntimeError, OSError, KeyError) as error:
        print('FAIL: T33 não concluída (' + type(error).__name__ + '); confira estado parcial.', file=sys.stderr)
        if isinstance(error, PreflightError):
            print(str(error), file=sys.stderr)
        sys.exit(1)
