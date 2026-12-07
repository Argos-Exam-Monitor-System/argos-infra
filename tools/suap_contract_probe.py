#!/usr/bin/env python3
"""OAuth2 Code probe for the responsible operator, never executed against real SUAP by CI.

The registered HTTPS callback must resolve to this isolated local TLS listener.
No production broker changes, raw profiles, credentials, tokens or codes in output.
"""
import argparse
import base64
import getpass
import hmac
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from keycloak_t33_native import validate_contract
from keycloak_t33_update import read_environment

HOST = 'argos.murlok.dev'
CALLBACK = 'https://' + HOST + '/auth/realms/argos/broker/suap/endpoint'
ENTRY = '/t33/contract-probe/'
SAFE_FIELDS = {'id', 'identificacao', 'matricula', 'nome', 'email', 'primeiro_nome', 'ultimo_nome',
               'tipo_usuario', 'vinculo', 'vinculos', 'tipo', 'identificador', 'atuacao_institucional'}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward credentials/bearer token to a redirected destination.


class ProbeSession:
    def __init__(self):
        self.state = secrets.token_urlsafe(32)
        self.cookie = secrets.token_urlsafe(32)
        self.consumed = False

    def callback_code(self, query, cookie):
        if (self.consumed or not hmac.compare_digest(cookie.encode(), self.cookie.encode())
                or len(query.get('state', [])) != 1
                or not hmac.compare_digest(query['state'][0].encode(), self.state.encode())
                or len(query.get('code', [])) != 1 or not query['code'][0]
                or len(query['code'][0]) > 2048 or 'error' in query):
            raise ValueError('CALLBACK_REJECTED')
        self.consumed = True
        return query['code'][0]


def profile_structure(value, allowed_fields):
    """Do not echo scalar values, unknown object keys or array cardinality."""
    if isinstance(value, dict):
        known = {k: profile_structure(v, allowed_fields) for k, v in value.items() if k in allowed_fields}
        result = {'type': 'object', 'properties': known}
        if any(k not in allowed_fields for k in value): result['additionalProperties'] = 'withheld'
        return result
    if isinstance(value, list):
        shapes = {json.dumps(profile_structure(v, allowed_fields), sort_keys=True) for v in value}
        return {'type': 'array', 'items': [json.loads(s) for s in sorted(shapes)]}
    if value is None: return {'type': 'null'}
    if isinstance(value, bool): return {'type': 'boolean'}
    if isinstance(value, int): return {'type': 'integer'}
    if isinstance(value, float): return {'type': 'number'}
    return {'type': 'string'}


def sanitized_profile(profile, contract):
    fields = contract['fields']
    allowed = SAFE_FIELDS | {v[1:] for k, v in fields.items() if isinstance(v, str) and v.startswith('/')}
    observed = set()
    known_enums = set(contract['studentValues']) | set(contract['staffValues'])
    # Only exact explicitly supplied institution enum values can be displayed.
    for key in ('affiliationField', 'actingAffiliationField'):
        name = fields.get(key, '').removeprefix('/')
        value = profile.get(name) if isinstance(profile, dict) else None
        values = value if isinstance(value, list) else [value]
        for item in values:
            if isinstance(item, dict): item = item.get(fields.get('affiliationValueField', ''))
            if isinstance(item, str) and item in known_enums: observed.add(item)
    return {'schema': profile_structure(profile, allowed), 'recognizedAffiliations': sorted(observed),
            'stableIdentifier': 'REQUIRES_INSTITUTIONAL_CONFIRMATION', 'rawValues': 'NOT_RECORDED'}


def read_json_response(response):
    if response.headers.get_content_type() != 'application/json': raise ValueError('JSON_REQUIRED')
    data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024: raise ValueError('RESPONSE_TOO_LARGE')
    return json.loads(data)


def exchange_and_inspect(contract, client_id, client_secret, code, opener=None):
    opener = opener or urllib.request.build_opener(NoRedirect())
    form = {'grant_type': 'authorization_code', 'code': code, 'redirect_uri': CALLBACK}
    headers = {'Accept': 'application/json'}
    if contract['clientAuthMethod'] == 'client_secret_basic':
        # RFC 6749 section 2.3.1: encode client credentials before HTTP Basic.
        credentials = urllib.parse.quote(client_id, safe='') + ':' + urllib.parse.quote(client_secret, safe='')
        headers['Authorization'] = 'Basic ' + base64.b64encode(credentials.encode()).decode()
    else:
        form.update(client_id=client_id, client_secret=client_secret)
    request = urllib.request.Request(contract['tokenUrl'], urllib.parse.urlencode(form).encode(), headers)
    with opener.open(request, timeout=25) as response: token = read_json_response(response)
    if not isinstance(token.get('access_token'), str) or token.get('token_type', '').lower() != 'bearer':
        raise ValueError('BEARER_TOKEN_REQUIRED')
    requested = set(contract['scopes'])
    granted = set(token.get('scope', '').split())
    if granted != requested:
        # Avoid a profile call with omitted, reduced or unexpectedly broader scope.
        raise ValueError('GRANTED_SCOPE_DIFFERS_CONFIRM_WITH_INSTITUTION')
    url = contract['userInfoUrl']
    if contract['profileScopeParameter']:
        url += '?' + urllib.parse.urlencode({'scope': ' '.join(contract['scopes'])})
    request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token['access_token'], 'Accept': 'application/json'})
    with opener.open(request, timeout=25) as response: profile = read_json_response(response)
    result = sanitized_profile(profile, contract)
    result.update(oauthFlow='authorization_code', scopeMatch=True, clientAuthMethod=contract['clientAuthMethod'])
    return result


def run_probe(contract, client_id, client_secret, certificate, key, port=8443, timeout=600, listen_host='127.0.0.1'):
    session = ProbeSession()
    finished = {'result': None, 'error': False}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass

        def respond(self, status, body, cookie=False):
            self.send_response(status)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', "default-src 'none'; base-uri 'none'; frame-ancestors 'none'")
            if cookie:
                self.send_header('Set-Cookie', 't33_probe=' + session.cookie + '; Path=/; Secure; HttpOnly; SameSite=Lax')
            self.end_headers()
            self.wfile.write(body.encode())

        def do_GET(self):
            if self.headers.get('Host') not in (HOST, HOST + ':443'):
                self.respond(400, 'Host recusado.'); return
            url = urllib.parse.urlsplit(self.path)
            if url.path == ENTRY:
                params = {'client_id': client_id, 'response_type': 'code', 'redirect_uri': CALLBACK,
                          'state': session.state, 'scope': ' '.join(contract['scopes'])}
                auth = contract['authorizationUrl'] + '?' + urllib.parse.urlencode(params)
                import html
                self.respond(200, '<a href="' + html.escape(auth, quote=True) + '">Autenticar no SUAP para verificar o contrato</a>', cookie=True)
            elif url.path == urllib.parse.urlsplit(CALLBACK).path:
                try:
                    cookies = SimpleCookie(self.headers.get('Cookie', ''))
                    cookie = cookies['t33_probe'].value if 't33_probe' in cookies else ''
                    code = session.callback_code(urllib.parse.parse_qs(url.query), cookie)
                    finished['result'] = exchange_and_inspect(contract, client_id, client_secret, code)
                    self.respond(200, 'Verificação concluída. Veja somente a estrutura na saída local.')
                except Exception:
                    finished['error'] = True
                    self.respond(400, 'Verificação recusada. Nenhuma credencial ou perfil foi registrado.')
            else: self.respond(404, 'Não encontrado.')

    # In Docker, bind only the published loopback port on the host (see runbook).
    server = HTTPServer((listen_host, port), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certificate, key)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.timeout = 1
    print('Abra https://' + HOST + ENTRY + ' no navegador isolado com DNS local e TLS confiável.', file=sys.stderr, flush=True)
    deadline = time.monotonic() + timeout
    try:
        while time.monotonic() < deadline and not finished['result'] and not finished['error']:
            server.handle_request()
    finally: server.server_close()
    if finished['result'] is None: raise ValueError('PROBE_NOT_COMPLETED')
    return finished['result']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', required=True, type=Path)
    parser.add_argument('--env-file', required=True, type=Path)
    parser.add_argument('--tls-cert', required=True, type=Path)
    parser.add_argument('--tls-key', required=True, type=Path)
    parser.add_argument('--port', default=8443, type=int)
    parser.add_argument('--listen-host', choices=['127.0.0.1', '0.0.0.0'], default='127.0.0.1',
                        help='0.0.0.0 somente dentro do contêiner publicado exclusivamente em loopback')
    args = parser.parse_args()
    contract = json.loads(args.contract.read_text())
    validate_contract(contract)
    if not contract['scopes'] or 'documentos_pessoais' in contract['scopes']:
        parser.error('Preencher somente escopos mínimos autorizados; não solicitar documentos pessoais para esta tarefa.')
    if args.tls_key.stat().st_mode & 0o077: parser.error('Chave TLS deve ter permissão 600 ou mais restrita.')
    environment = read_environment(args.env_file)
    if (not environment.get('SUAP_CLIENT_ID') or not environment.get('SUAP_CLIENT_SECRET')) and not sys.stdin.isatty():
        parser.error('Preencher as credenciais no arquivo privado ou usar terminal interativo; não solicitar segredo com eco.')
    client_id = environment.get('SUAP_CLIENT_ID') or getpass.getpass('Client ID (não será exibido): ')
    secret = environment.get('SUAP_CLIENT_SECRET') or getpass.getpass('Client Secret (não será exibido): ')
    if not client_id or not secret: parser.error('Credenciais obrigatórias ausentes.')
    result = run_probe(contract, client_id, secret, args.tls_cert, args.tls_key, args.port, listen_host=args.listen_host)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, KeyError, urllib.error.URLError):
        print('FAIL: verificação não concluída; revisar callback/state, escopos, método e endpoint com a instituição. Detalhes sensíveis omitidos.', file=sys.stderr)
        sys.exit(1)
