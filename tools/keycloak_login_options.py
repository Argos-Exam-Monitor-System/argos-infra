#!/usr/bin/env python3
"""Escolha SUAP ou senha no tema ARGOS; autorização de 09/12/2026.

Configura apenas o binding browser, tema e login por email do realm argos.
Não cria usuários nem altera o provedor SUAP. Dry-run por padrão.
"""
import argparse
from datetime import datetime, timezone
import getpass
import json
from pathlib import Path
import secrets
import sys
import urllib.error
import urllib.parse

from keycloak_t55_update import Admin, PreflightError
from keycloak_t33_update import BROWSER, private_backup

ROOT = Path(__file__).resolve().parents[1]
REALM = '/realms/argos'
TARGET = dict(browserFlow='browser', loginTheme='argos', loginWithEmailAllowed=True)


def configure(admin, apply=False, backup=None):
    version = admin.request('GET', '/serverinfo')['systemInfo']['version']
    if version != '26.8.2':
        raise PreflightError('Escolha de login validada no Keycloak 26.8.2.')
    realm = admin.request('GET', REALM)
    if realm.get('browserFlow') not in ('browser', BROWSER):
        raise PreflightError('Fluxo personalizado: preservar e revisar antes de mudar o binding.')
    if realm.get('registrationAllowed'):
        raise PreflightError('Autocadastro ativo; revisar antes de aplicar.')
    flows = admin.request('GET', REALM + '/authentication/flows')
    browser = next((f for f in flows if f['alias'] == 'browser'), None)
    if not browser or not browser.get('builtIn') or not browser.get('topLevel'):
        raise PreflightError('Fluxo browser nativo ausente ou substituído.')
    steps = admin.request('GET', REALM + '/authentication/flows/browser/executions')
    redirectors = [s for s in steps if s.get('providerId') == 'identity-provider-redirector']
    passwords = [s for s in steps if s.get('providerId') == 'auth-username-password-form']
    if (len(redirectors) != 1 or redirectors[0]['requirement'] != 'ALTERNATIVE'
            or len(passwords) != 1 or passwords[0]['requirement'] != 'REQUIRED'):
        raise PreflightError('Execuções do browser divergentes; não sobrescrever fluxo personalizado.')
    # Não modificar o fluxo nativo compartilhado nem apagar configurações alheias.
    config_id = redirectors[0].get('authenticationConfig')
    config = admin.request('GET', REALM + '/authentication/config/' + config_id) if config_id else {}
    if config.get('config', {}).get('defaultProvider'):
        raise PreflightError('Browser já redireciona para um provedor; revisar essa configuração.')
    clients = admin.request('GET', REALM + '/clients')
    apps = [c for c in clients if c['clientId'] in ('argos-client', 'argos-dashboard')]
    if {c['clientId'] for c in apps} != {'argos-client', 'argos-dashboard'} or len(apps) != 2:
        raise PreflightError('Esperados os dois clients ARGOS.')
    for client in apps:
        if (client.get('authenticationFlowBindingOverrides') or not client.get('publicClient')
                or not client.get('standardFlowEnabled') or client.get('directAccessGrantsEnabled')
                or client.get('implicitFlowEnabled') or client.get('serviceAccountsEnabled')
                or client.get('attributes', {}).get('pkce.code.challenge.method') != 'S256'):
            raise PreflightError('Client com fluxo incompatível; preservar e revisar: ' + client['clientId'])
    providers = admin.request('GET', REALM + '/identity-provider/instances')
    suap = next((p for p in providers if p['alias'] == 'suap'), None)
    before = {key: realm.get(key) for key in TARGET}
    changed = before != TARGET
    report = dict(mode='APPLIED' if apply else 'DRY-RUN', realm='argos',
                  before=before, after=TARGET, changed=changed,
                  suap_enabled=bool(suap and suap.get('enabled')),
                  local_password_login=True, users_created=0)
    if apply and changed:
        if backup is None:
            folder = Path.home() / '.argos' / 'keycloak-backups'
            folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            backup = folder / ('login-options-' + stamp + '-' + secrets.token_hex(4) + '.json')
        backup = Path(backup).resolve()
        if backup.is_relative_to(ROOT):
            raise PreflightError('Guardar backup fora do repositório Git.')
        private_backup(backup, dict(realm='argos', before=before, after=TARGET))
        admin.request('PUT', REALM, TARGET)
        actual = admin.request('GET', REALM)
        if any(actual.get(key) != value for key, value in TARGET.items()):
            raise RuntimeError('Read-back divergente; conferir o binding no console. Backup preservado.')
        report['backup'] = str(backup)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True, help='Keycloak HTTPS com /auth, ou HTTP loopback')
    parser.add_argument('--username', required=True, help='Administrador autorizado do master')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--backup', type=Path)
    args = parser.parse_args()
    url = urllib.parse.urlsplit(args.url)
    if (not url.hostname or url.username or url.password or url.query or url.fragment
            or not (url.scheme == 'https' or url.scheme == 'http' and url.hostname in ('localhost', '127.0.0.1'))):
        parser.error('Use HTTPS ou HTTP loopback, sem credenciais, query ou fragmento.')
    if not sys.stdin.isatty():
        parser.error('Execute em terminal interativo para informar a senha administrativa sem eco.')
    admin = Admin(args.url, args.username, getpass.getpass('Senha administrativa master: '))
    print(json.dumps(configure(admin, args.apply, args.backup), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, RuntimeError, OSError, urllib.error.URLError, KeyError) as error:
        print('FAIL: escolha de login não configurada (' + type(error).__name__ + ').', file=sys.stderr)
        if isinstance(error, (PreflightError, RuntimeError)):
            print(str(error), file=sys.stderr)
        sys.exit(1)
