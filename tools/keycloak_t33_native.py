#!/usr/bin/env python3
"""Instalação da T33 e atualização dos papéis SUAP por Admin REST API."""
import argparse
import copy
import getpass
import json
import re
from pathlib import Path
import sys
import urllib.error
import urllib.parse

from keycloak_t55_update import Admin, PreflightError
from keycloak_t33_update import (
    REALM, BROWSER, FIRST, ROOT, ensure_flow, private_backup, snapshot, check_mappers,
    profile_target, provider, read_environment,
)

IMAGE = 'quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3'
SUAP = '/identity-provider/instances/suap'
LOCAL_REALM = '/realms/argos-dev'
LOCAL_REGISTRATION = {
    'name': 't33-suap-matricula-dev',
    'identityProviderAlias': 'suap',
    'identityProviderMapper': 'oidc-user-attribute-idp-mapper',
    'config': {'claim': 'identificacao', 'user.attribute': 'matricula', 'syncMode': 'FORCE'},
}



def validate_contract(contract):
    if (contract.get('schemaVersion') != 1 or contract.get('affiliationType') != 'String'
            or contract.get('affiliationPolicy') != 'suap-authenticated-identity'):
        raise PreflightError('Contrato/decisão de vínculos incompatível.')
    if not isinstance(contract.get('verification'), dict) or contract['verification'].get('level') not in ('provisional', 'institutional'):
        raise PreflightError('Origem/verificação do contrato deve ser explícita.')
    if not isinstance(contract.get('profileScopeParameter'), bool):
        raise PreflightError('Uso de scope no perfil deve ser explicitamente confirmado.')
    for key in ('authorizationUrl', 'tokenUrl', 'userInfoUrl'):
        url = urllib.parse.urlsplit(contract.get(key, ''))
        if (url.scheme != 'https' or url.hostname != 'suap.ifrn.edu.br'
                or url.username or url.password or url.query or url.fragment):
            raise PreflightError('Endpoint institucional inválido: ' + key)
    if contract.get('clientAuthMethod') not in ('client_secret_post', 'client_secret_basic'):
        raise PreflightError('Método confidencial deve ser explicitamente post ou basic.')
    scopes = contract.get('scopes')
    if (not isinstance(scopes, list)
            or any(not isinstance(s, str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_:.-]{0,79}', s) for s in scopes)
            or len(scopes) != len(set(scopes))):
        raise PreflightError('Lista explícita de escopos inválida.')
    fields = contract.get('fields', {})
    for key in ('idField', 'registrationField', 'nameField', 'emailField', 'affiliationField'):
        if not isinstance(fields.get(key), str) or not re.fullmatch(r'/[A-Za-z_][A-Za-z0-9_]*', fields[key]):
            raise PreflightError('Esta versão requer campos principais na raiz do perfil: ' + key)
    for key in ('givenNameField', 'familyNameField'):
        value = fields.get(key, '')
        pattern = r'/[A-Za-z_][A-Za-z0-9_]*'
        if not isinstance(value, str) or (value and not re.fullmatch(pattern, value)):
            raise PreflightError('Campo de vínculo inválido: ' + key)
    for key in ('studentValues', 'staffValues'):
        values = contract.get(key)
        if not isinstance(values, list) or len(values) > 32 or any(not isinstance(v, str) or not v.strip() or len(v) > 80 for v in values):
            raise PreflightError('Enumerações institucionais inválidas.')
    if set(contract['studentValues']) & set(contract['staffValues']):
        raise PreflightError('Enumerações de aluno/servidor não podem coincidir.')
    if (fields['affiliationField'] != '/tipo_usuario' or contract['studentValues'] != ['Aluno']
            or contract['staffValues'] != ['Docente']):
        raise PreflightError('Política adotada: tipo_usuario String, Aluno e Docente, sem seleção própria.')


def security_baseline(before):
    provider = before['provider']
    if (provider is None or before['realm'].get('browserFlow') != BROWSER
            or provider.get('firstBrokerLoginFlowAlias') != FIRST or provider.get('linkOnly')
            or any(provider.get(k) for k in ('storeToken', 'trustEmail', 'addReadTokenRoleOnCreate'))):
        raise PreflightError('Fluxos/flags da preparação T33 divergentes; revisar antes de instalar ou ativar.')

def desired_provider(current, contract, environment):
    result = copy.deepcopy(current)
    config = result['config']
    for key in ('authorizationUrl', 'tokenUrl', 'userInfoUrl', 'clientAuthMethod'):
        config[key] = contract[key]
    config['defaultScope'] = ' '.join(contract['scopes'])
    if contract.get('profileScopeParameter') is True:
        config['userInfoUrl'] += '?' + urllib.parse.urlencode({'scope': config['defaultScope']})
    for native, source in [('userIDClaim', 'idField'), ('userNameClaim', 'registrationField'),
                           ('fullNameClaim', 'nameField'), ('emailClaim', 'emailField')]:
        config[native] = contract['fields'][source][1:]
    for native, source in [('givenNameClaim', 'givenNameField'), ('familyNameClaim', 'familyNameField')]:
        config[native] = contract['fields'].get(source, '').removeprefix('/')
    client_id, secret = environment.get('SUAP_CLIENT_ID', ''), environment.get('SUAP_CLIENT_SECRET', '')
    if bool(client_id) != bool(secret):
        raise PreflightError('Fornecer ambas as credenciais externas ou nenhuma.')
    destination_changed = any(config.get(k) != current['config'].get(k) for k in ('tokenUrl', 'clientAuthMethod'))
    if destination_changed and current['config'].get('clientId') and not secret:
        raise PreflightError('Troca de destino/método exige credenciais no arquivo privado; não reutilizar secret mascarado.')
    if client_id:
        config.update(clientId=client_id, clientSecret=secret)
    result.update(enabled=False, storeToken=False, trustEmail=False, addReadTokenRoleOnCreate=False)
    return result


def optional_email_profile(profile):
    """The project does not require email; keep all edit permissions/validators."""
    target = copy.deepcopy(profile)
    email = [a for a in target['attributes'] if a['name'] == 'email']
    if len(email) != 1: raise PreflightError('Atributo email ausente/ambíguo; revisar perfil.')
    email[0].pop('required', None)
    return target


def matricula_target(client):
    mappings = [m for m in client.get('protocolMappers', []) if m.get('config', {}).get('claim.name') == 'matricula']
    if len(mappings) != 1: raise PreflightError('Mapper matricula ausente/ambíguo; nenhuma sobrescrita.')
    current = mappings[0]
    config = current['config']
    original = current['protocolMapper'] == 'oidc-usermodel-attribute-mapper' and config.get('user.attribute') == 'matricula'
    owned = (current['protocolMapper'] == 'oidc-usermodel-property-mapper'
             and config.get('user.attribute') == 'username' and config.get('t33.native.version') == '1')
    if not (original or owned) or config.get('jsonType.label') != 'String' or config.get('access.token.claim') != 'true':
        raise PreflightError('Mapper matricula personalizado/incompatível; preservar e revisar.')
    target = copy.deepcopy(current)
    target['protocolMapper'] = 'oidc-usermodel-property-mapper'
    target['config'].update({'user.attribute': 'username', 't33.native.version': '1'})
    # 26.8.2 injects a property-mapper introspection default when omitted.
    target['config'].setdefault('introspection.token.claim', 'false')
    return target


def role_definitions():
    return json.loads((ROOT / 'keycloak/suap/roles.json').read_text())


def role_plan(admin, realm=REALM):
    """Preflight: grupos exclusivos, sem adotar grupos alheios ou apagar grants."""
    result = []
    for target in role_definitions()['groups']:
        role = admin.request('GET', realm + '/roles/' + target['realmRoles'][0])
        if role.get('composite'):
            raise PreflightError('Role SUAP não pode herdar privilégios por composição.')
        path = realm + '/group-by-path/' + target['name']
        try:
            current = admin.request('GET', path)
        except urllib.error.HTTPError as error:
            if error.code != 404: raise
            current = None
        grants = {'realmMappings': []}
        if current:
            grants = admin.request('GET', realm + '/groups/' + current['id'] + '/role-mappings')
            if (current.get('attributes', {}).get('t33.roles.version') != ['1']
                    or current.get('path') != '/' + target['name'] or current.get('subGroups')
                    or grants.get('clientMappings')
                    or any(r['name'] not in target['realmRoles'] for r in grants.get('realmMappings', []))):
                raise PreflightError('Grupo SUAP ocupado/divergente; preservar e revisar: ' + target['name'])
        result.append({'target': target, 'current': current, 'grants': grants, 'role': role})
    return result


def apply_groups(admin, realm, groups):
    for item in groups:
        target, current = item['target'], item['current']
        if current is None:
            admin.request('POST', realm + '/groups', {'name': target['name'], 'attributes': target['attributes']})
            current = admin.request('GET', realm + '/group-by-path/' + target['name'])
        if not item['grants'].get('realmMappings'):
            admin.request('POST', realm + '/groups/' + current['id'] + '/role-mappings/realm', [item['role']])


def mapper_plan(current, expected):
    targets = []
    for target in expected:
        matches = [m for m in current if m['name'] == target['name']]
        if not matches:
            targets.append((None, target))
            continue
        observed = matches[0]
        config = observed['config']
        mapper_keys = target['config'].keys()
        same_policy = all(config.get(key) == target['config'][key]
                          for key in mapper_keys - {'t33.roles.version', 'syncMode'})
        managed = config.get('t33.roles.version') == target['config'].get('t33.roles.version') == '1'
        known_policy = 't33.roles.version' in mapper_keys and 't33.roles.version' not in config and same_policy
        if (len(matches) != 1 or any(observed.get(key) != target[key]
                                     for key in ('identityProviderAlias', 'identityProviderMapper'))
                or (config != target['config']
                    and (not (managed or known_policy) or config.keys() - mapper_keys))):
            raise PreflightError('Mapper SUAP ocupado/divergente: ' + target['name'])
        if config != target['config']:
            targets.append((observed, target))
    return targets


def apply_mappers(admin, path, changes):
    for current, target in changes:
        if current is None:
            admin.request('POST', path, target)
        else:
            admin.request('PUT', path + '/' + current['id'], dict(target, id=current['id']))


def sync_roles(admin, realm, apply=False, backup=None, local_credentials=None):
    """Reconcilia somente recursos da T33. O IdP existente é consultado, sem PUT."""
    if local_credentials is not None and realm != LOCAL_REALM:
        raise PreflightError('A preparação do provedor local exige argos-dev.')
    version = admin.request('GET', '/serverinfo')['systemInfo']['version']
    if version != '26.8.2':
        raise PreflightError('Mappers OAuth2 validados no Keycloak 26.8.2; versão observada: ' + version)
    definitions = role_definitions()
    p = next((item for item in admin.request('GET', realm + '/identity-provider/instances')
              if item['alias'] == 'suap'), None)
    if p is not None and p['providerId'] != 'oauth2':
        raise PreflightError('Alias suap ocupado por um provedor diferente de OAuth v2.')
    if p is None and local_credentials is None:
        raise PreflightError('Cadastre primeiro o provedor SUAP da T33 neste realm.')
    mappers_path = realm + SUAP + '/mappers'
    current = admin.request('GET', mappers_path) if p else []
    expected = definitions['identityProviderMappers']
    if local_credentials is not None:
        expected = [*expected, LOCAL_REGISTRATION]
    changes = mapper_plan(current, expected)
    groups = role_plan(admin, realm)
    pending_groups = [item for item in groups if not item['current'] or not item['grants'].get('realmMappings')]
    managed_paths = {m['config']['group'] for m in definitions['identityProviderMappers']}
    if any(g['path'] in managed_paths for g in admin.request('GET', realm + '/default-groups')):
        raise PreflightError('Grupo SUAP configurado como padrão do realm. Revise a atribuição automática.')

    profile = target_profile = None
    if local_credentials is not None:
        profile = admin.request('GET', realm + '/users/profile')
        target_profile = optional_email_profile(profile_target(profile))
    create_provider = p is None
    initial_provider = provider(local_credentials) if create_provider else None
    pending = bool(changes or pending_groups or create_provider or profile != target_profile)
    if apply and pending:
        private_backup(backup, {'realm': realm, 'groups': pending_groups,
                                'mappers': [m for m, _ in changes if m], 'user_profile': profile})
        if create_provider:
            ensure_flow(admin, FIRST, 'idp-create-user-if-unique', realm=realm)
            admin.request('POST', realm + '/identity-provider/instances', initial_provider)
        if profile != target_profile:
            admin.request('PUT', realm + '/users/profile', target_profile)
        apply_groups(admin, realm, pending_groups)
        apply_mappers(admin, mappers_path, changes)
        if (mapper_plan(admin.request('GET', mappers_path), expected)
                or any(not item['current'] or not item['grants'].get('realmMappings')
                       for item in role_plan(admin, realm))):
            raise RuntimeError('Read-back de grupos/mappers SUAP divergente.')
        if profile != target_profile and admin.request('GET', realm + '/users/profile') != target_profile:
            raise RuntimeError('Read-back de perfil local divergente.')
    return {'realm': realm.rsplit('/', 1)[-1], 'mode': 'APPLIED' if apply else 'DRY-RUN',
            'provider_enabled': bool(p and p['enabled']), 'provider_to_create': create_provider,
            'profile_changed': profile != target_profile,
            'groups_to_update': [item['target']['name'] for item in pending_groups],
            'mappers_to_update': [target['name'] for _, target in changes],
            'changed': apply and pending}


def verify_roles(admin):
    definitions = role_definitions()
    mappers = admin.request('GET', REALM + '/identity-provider/instances/suap/mappers')
    check_mappers(mappers, definitions['identityProviderMappers'])
    if len(mappers) != len(definitions['identityProviderMappers']):
        raise PreflightError('Mappers SUAP incompletos; aplicar configuração nativa.')
    for item in role_plan(admin):
        if not item['current'] or {r['name'] for r in item['grants'].get('realmMappings', [])} != set(item['target']['realmRoles']):
            raise PreflightError('Associação grupo/role SUAP incompleta.')


def install(admin, apply=False, backup=None):
    definitions = role_definitions()
    before = snapshot(admin, definitions['identityProviderMappers'])
    p = before['provider']
    if not p or before['realm'].get('browserFlow') != 't33-institucional':
        raise PreflightError('Preparar o Plano B antes da configuração nativa.')
    security_baseline(before)
    profile = optional_email_profile(before['user_profile'])
    targets = [(client, matricula_target(client)) for client in before['clients']]
    groups = role_plan(admin)
    desired = copy.deepcopy(p)
    desired['config'].update(emailClaim='email_academico', syncMode='FORCE')
    if apply:
        safe = copy.deepcopy(before); safe['provider']['config'].pop('clientSecret', None)
        safe['role_groups'] = groups
        private_backup(backup, safe)
        admin.request('PUT', REALM + '/users/profile', profile)
        for client, target in targets:
            path = REALM + '/clients/' + client['id'] + '/protocol-mappers/models/' + target['id']
            admin.request('PUT', path, target)
            if admin.request('GET', path) != target: raise RuntimeError('Read-back de matricula nativa divergente.')
        apply_groups(admin, REALM, groups)
        changes = mapper_plan(before['broker_mappers'], definitions['identityProviderMappers'])
        apply_mappers(admin, REALM + SUAP + '/mappers', changes)
        admin.request('PUT', REALM + '/identity-provider/instances/suap', desired)
        verify_roles(admin)
        if admin.request('GET', REALM + '/users/profile') != profile:
            raise RuntimeError('Read-back de email opcional divergente.')
        if admin.request('GET', REALM + '/identity-provider/instances/suap')['enabled']:
            raise RuntimeError('Provider não permaneceu OFF.')
    return {'mode': 'APPLIED' if apply else 'DRY-RUN', 'native_only': True,
            'matricula_source': 'username', 'email_required': False, 'provider_enabled': False,
            'conditional_roles': {'Aluno': 'participante', 'Docente': 'professor'},
            'email_claim': 'email_academico', 'affiliation_contract': 'String',
            'mapper_compatibility': 'OIDC declared; generic OAuth2 runtime tested only on fixed image',
            'invalid_arrays': 'not rejected by native mapper; contract violation may grant roles',
            'raw_string_equality': 'not guaranteed: native claim extraction trims scalar Strings',
            'activation': 'OFF; production not authorized'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--username', required=True)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--backup', type=Path)
    parser.add_argument('--roles-only', action='store_true', help='Atualizar grupos e mappers no IdP existente')
    parser.add_argument('--realm', choices=('argos', 'argos-dev'), default='argos')
    parser.add_argument('--prepare-local', type=Path, metavar='ENV_FILE',
                        help='Preparar SUAP em argos-dev, incluindo matrícula e cadastro inicial do IdP OFF')
    args = parser.parse_args()
    url = urllib.parse.urlsplit(args.url)
    if (url.scheme != 'https' and not (url.scheme == 'http' and url.hostname in ('localhost', '127.0.0.1'))
            or not url.hostname or url.username or url.password or url.query or url.fragment): parser.error('HTTPS ou HTTP loopback, sem credenciais na URL.')
    local_credentials = None
    if args.prepare_local:
        if args.roles_only or args.realm != 'argos-dev' or url.hostname not in ('localhost', '127.0.0.1'):
            parser.error('--prepare-local exige argos-dev e URL loopback. Use apenas um modo.')
        local_credentials = read_environment(args.prepare_local)
        if not provider(local_credentials)['config']['clientId']:
            parser.error('Preencha SUAP_CLIENT_ID e SUAP_CLIENT_SECRET no arquivo privado.')
    if args.realm != 'argos' and not (args.roles_only or args.prepare_local):
        parser.error('Para argos-dev, use --roles-only ou --prepare-local.')
    if not sys.stdin.isatty(): parser.error('Usar terminal interativo para a senha administrativa sem eco.')
    admin = Admin(args.url, args.username, getpass.getpass('Senha administrativa master: '))
    result = (sync_roles(admin, '/realms/' + args.realm, args.apply, args.backup, local_credentials)
              if args.roles_only or args.prepare_local else install(admin, args.apply, args.backup))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try: main()
    except (ValueError, RuntimeError, OSError, urllib.error.URLError) as error:
        print('FAIL: configuração nativa não concluída (' + type(error).__name__ + ').', file=sys.stderr)
        if isinstance(error, PreflightError): print(str(error), file=sys.stderr)
        sys.exit(1)
