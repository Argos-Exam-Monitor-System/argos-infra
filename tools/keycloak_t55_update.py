#!/usr/bin/env python3
"""Atualização administrativa restrita da T55; dry-run por padrão, sem reimportação."""
import argparse
import getpass
import json
import os
import urllib.error
import urllib.parse
import urllib.request


class PreflightError(ValueError):
    """Diagnóstico de configuração seguro para exibir ao operador."""


class Admin:
    def __init__(self, base, username, password):
        self.base = base.rstrip('/')
        self.username = username
        self.password = password

    def request(self, method, path, data=None):
        # Nova autenticação administrativa por chamada evita expirar durante testes longos.
        form = urllib.parse.urlencode(dict(client_id='admin-cli', grant_type='password',
                                          username=self.username, password=self.password)).encode()
        req = urllib.request.Request(self.base + '/realms/master/protocol/openid-connect/token',
                                     data=form)
        with urllib.request.urlopen(req, timeout=30) as response:
            token = json.load(response)['access_token']
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(self.base + '/admin' + path,
                                     data=None if data is None else json.dumps(data).encode(),
                                     headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=30) as response:
            body = response.read()
            return json.loads(body) if body else None


def update(admin, realm, apply=False):
    path = '/realms/' + urllib.parse.quote(realm, safe='')
    config = admin.request('GET', path)
    clients = admin.request('GET', path + '/clients?clientId=argos-client')
    if len(clients) != 1:
        raise PreflightError('Esperado exatamente um argos-client; nenhuma alteração aplicada')
    client_path = path + '/clients/' + clients[0]['id']
    client = admin.request('GET', client_path)
    attributes = client.get('attributes', {}).copy()
    # Não apagar overrides preexistentes ou ampliar outros timeouts silenciosamente.
    for source, keys in ((config, ('clientSessionIdleTimeout', 'clientSessionMaxLifespan')),
                         (attributes, ('client.session.idle.timeout', 'client.session.max.lifespan'))):
        for key in keys:
            if 0 < int(source.get(key) or 0) < 18000:
                raise PreflightError('Limite de sessão inferior a 18000: ' + key + '; revisar antes de aplicar')
    before = dict(ssoSessionIdleTimeout=config['ssoSessionIdleTimeout'],
                  ssoSessionMaxLifespan=config['ssoSessionMaxLifespan'],
                  clientAccessTokenLifespan=attributes.get('access.token.lifespan'))
    if apply:
        # PUT parcial de realm preserva usuários, credenciais, chaves e demais recursos.
        admin.request('PUT', path, dict(ssoSessionIdleTimeout=18000, ssoSessionMaxLifespan=36000))
        attributes['access.token.lifespan'] = '18000'
        # Preservar explicitamente todos os atributos; não depender da mesclagem
        # implícita do Keycloak 26.0.7 nem enviar senhas/usuários na atualização.
        admin.request('PUT', client_path, dict(attributes=attributes))
        actual = admin.request('GET', path)
        actual_client = admin.request('GET', client_path)
        if (actual['ssoSessionIdleTimeout'], actual['ssoSessionMaxLifespan'],
                actual_client['attributes']['access.token.lifespan']) != (18000, 36000, '18000'):
            raise RuntimeError('Read-back divergente; conferir estado parcial antes de repetir')
    return {'realm': realm, 'mode': 'APPLIED' if apply else 'DRY-RUN', 'before': before,
            'after': {'ssoSessionIdleTimeout': 18000, 'ssoSessionMaxLifespan': 36000,
                      'clientAccessTokenLifespan': '18000'}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--realm', choices=['argos-dev', 'argos'], required=True)
    parser.add_argument('--username', required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    url = urllib.parse.urlsplit(args.url)
    if (url.scheme != 'https' and not (url.scheme == 'http' and url.hostname in ('localhost', '127.0.0.1'))
            or url.username or url.password or url.query or url.fragment):
        parser.error('Use HTTPS ou HTTP loopback; não inclua credenciais, query ou fragmento')
    password = os.environ.get('T55_ADMIN_PASSWORD') or getpass.getpass('Senha administrativa: ')
    print(json.dumps(update(Admin(args.url, args.username, password), args.realm, args.apply), indent=2))


if __name__ == '__main__':
    try:
        main()
    except (urllib.error.URLError, ValueError, RuntimeError) as error:
        # URLs de erro podem carregar parâmetros sensíveis; não imprimir exceção completa.
        print('FAIL: atualização não concluída (' + type(error).__name__ + '). Verifique o estado antes de repetir.')
        if isinstance(error, PreflightError):
            print(str(error))
        raise SystemExit(1)
