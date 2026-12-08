"""OAuth2 sintético privado. NÃO representa contrato autorizado do SUAP.

Sem OIDC/ID token, sem log de requisições ou credenciais, codes de uso único.
Não usar fora do Compose isolado. Perfil só com dados sintéticos .invalid.
"""
import copy
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import secrets
from urllib.parse import parse_qs, urlencode, urlsplit

PROFILE = {'identificacao': 'synthetic-001', 'nome': 'Pessoa Sintetica',
           'email': 'synthetic-001@t33.example.invalid', 'tipo_usuario': 'Aluno'}
state = {'profile': PROFILE, 'unavailable': False, 'codes': {}, 'tokens': {}, 'exchanges': 0,
         'required_scopes': []}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, data=None, location=None):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        if location:
            self.send_header('Location', location)
        self.end_headers()
        self.wfile.write(json.dumps(data or {}).encode())

    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        if url.path == '/authorize':
            if state['unavailable']:
                self.send(503, {'error': 'synthetic_unavailable'})
                return
            if query.get('client_id') != [os.environ['T33_MOCK_ID']] or query.get('response_type') != ['code']:
                self.send(400)
                return
            if state['required_scopes'] and set(query.get('scope', [''])[0].split()) != set(state['required_scopes']):
                self.send(400, {'error': 'invalid_scope'})
                return
            code = secrets.token_urlsafe(32)
            state['codes'][code] = (query['redirect_uri'][0], copy.deepcopy(state['profile']))
            self.send(302, location=query['redirect_uri'][0] + '?' + urlencode({
                'code': code, 'state': query['state'][0]}))
        elif url.path in ('/profile', '/api/rh/eu/'):
            if url.path == '/api/rh/eu/' and url.query:
                self.send(400)
                return
            token = self.headers.get('Authorization', '').removeprefix('Bearer ')
            profile = state['tokens'].get(token)
            self.send(200 if profile is not None else 401, profile)
        elif url.path == '/metrics':
            self.send(200, {'exchanges': state['exchanges']})
        else:
            self.send(404)

    def do_POST(self):
        data = self.rfile.read(int(self.headers.get('Content-Length', '0')))
        if self.path == '/scenario':
            body = json.loads(data)
            state['profile'] = body.get('profile', PROFILE)
            state['unavailable'] = body.get('unavailable', False)
            state['required_scopes'] = body.get('required_scopes', [])
            self.send(200)
        elif self.path == '/token':
            form = parse_qs(data.decode())
            if (form.get('client_id') != [os.environ['T33_MOCK_ID']]
                    or form.get('client_secret') != [os.environ['T33_MOCK_SECRET']]):
                self.send(401, {'error': 'invalid_client'})
                return
            item = state['codes'].pop(form.get('code', [''])[0], None)
            if (item is None or form.get('grant_type') != ['authorization_code']
                    or form.get('redirect_uri') != [item[0]]):
                self.send(400, {'error': 'invalid_grant'})
                return
            token = secrets.token_urlsafe(32)
            state['tokens'][token] = item[1]
            state['exchanges'] += 1
            self.send(200, {'access_token': token, 'token_type': 'Bearer', 'expires_in': 60, 'scope': ''})
        else:
            self.send(404)


if __name__ == '__main__':
    HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
