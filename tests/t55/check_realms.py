#!/usr/bin/env python3
"""Contratos estáticos e regressão contra a base anterior à T55."""
import copy
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
DEV = json.loads((ROOT / 'keycloak/realms/argos-dev.json').read_text())
PROD = json.loads((ROOT / 'keycloak/realms/argos.json').read_text())


class Realms(unittest.TestCase):
    def test_timeouts_and_flows(self):
        for realm in (DEV, PROD):
            self.assertEqual((realm['ssoSessionIdleTimeout'], realm['ssoSessionMaxLifespan']), (18000, 36000))
            self.assertNotIn('accessTokenLifespan', realm)
            for client in realm['clients']:
                self.assertTrue(client['standardFlowEnabled'])
                self.assertTrue(client['publicClient'])
                for key in ('implicitFlowEnabled', 'directAccessGrantsEnabled', 'serviceAccountsEnabled'):
                    self.assertFalse(client[key])
                self.assertEqual(client['attributes']['pkce.code.challenge.method'], 'S256')
                expected = '18000' if client['clientId'] == 'argos-client' else None
                self.assertEqual(client['attributes'].get('access.token.lifespan'), expected)

    def test_functional_equivalence(self):
        self.assertEqual(DEV['realm'], 'argos-dev')
        self.assertEqual(PROD['realm'], 'argos')
        self.assertEqual(DEV['roles'], PROD['roles'])
        self.assertEqual({r['name'] for r in PROD['roles']['realm']}, {'professor', 'coordenador', 'participante'})
        dev_clients = copy.deepcopy(DEV['clients'])
        prod_clients = copy.deepcopy(PROD['clients'])
        self.assertEqual({c['clientId'] for c in prod_clients}, {'argos-client', 'argos-dashboard'})
        for clients in (dev_clients, prod_clients):
            for c in clients:
                if c['clientId'] == 'argos-dashboard':
                    for key in ('redirectUris', 'webOrigins'):
                        c.pop(key)
                    c['attributes'].pop('post.logout.redirect.uris')
        self.assertEqual(dev_clients, prod_clients)

    def test_production_separation(self):
        self.assertNotIn('users', PROD)
        self.assertNotIn('federatedUsers', PROD)
        self.assertNotIn('components', PROD)
        serialized = json.dumps(PROD)
        for forbidden in ('ARGOS_DEV_PASSWORD', 'credentials', 'secret', 'privateKey', 'localhost', '9000000'):
            self.assertNotIn(forbidden, serialized)
        dashboard = PROD['clients'][0]
        self.assertEqual(dashboard['redirectUris'], ['${ARGOS_DASHBOARD_ORIGIN}/sessoes', '${ARGOS_DASHBOARD_ORIGIN}/login'])
        self.assertEqual(dashboard['webOrigins'], ['${ARGOS_DASHBOARD_ORIGIN}'])
        self.assertEqual(dashboard['attributes']['post.logout.redirect.uris'], '${ARGOS_DASHBOARD_ORIGIN}/login')
        self.assertEqual(PROD['clients'][1]['redirectUris'], ['http://127.0.0.1/*'])

    def test_development_regression(self):
        # Commit anterior à T55; referência fixa não depende do HEAD de quem executa.
        baseline = json.loads(subprocess.check_output(
            ['git', 'show', 'e2b2c30:keycloak/realm-argos.json'], cwd=ROOT))
        current = copy.deepcopy(DEV)
        current.pop('ssoSessionIdleTimeout')
        current.pop('ssoSessionMaxLifespan')
        current['clients'][1]['attributes'].pop('access.token.lifespan')
        # Personalização aprovada em 08/12; assertar os novos valores antes de
        # comparar o restante da configuração ao baseline anterior à T55.
        self.assertEqual(current.pop('loginTheme'), 'argos')
        self.assertIs(current.pop('loginWithEmailAllowed'), True)
        self.assertIs(current.pop('internationalizationEnabled'), True)
        self.assertEqual(current.pop('supportedLocales'), ['pt-BR'])
        self.assertEqual(current.pop('defaultLocale'), 'pt-BR')
        self.assertEqual(current, baseline)
        self.assertEqual(len(DEV['users']), 6)

    def test_development_compose_selection(self):
        env = {'PATH': os.environ['PATH'], 'HOME': os.environ['HOME'], 'ARGOS_DEV_PASSWORD': 't55-fake'}
        def render(*files):
            return json.loads(subprocess.check_output(
                ['docker', 'compose', '--env-file', '.env.example', *files,
                 'config', '--format', 'json'], cwd=ROOT, env=env))

        base = render('-f', 'compose.yaml')
        self.assertTrue(all(not service.get('ports') for service in base['services'].values()))
        self.assertIsNone(base['services']['keycloak'].get('command'))
        self.assertNotIn('ARGOS_DEV_PASSWORD', base['services']['keycloak']['environment'])
        self.assertFalse(any(v['target'].startswith('/opt/keycloak/data/import')
                             for v in base['services']['keycloak']['volumes']))
        self.assertEqual(set(base['volumes']), {'postgres_data', 'rabbitmq_data', 'minio_data', 'keycloak_data'})
        config = render('-f', 'compose.yaml', '-f', 'compose.override.yaml')
        self.assertEqual(render(), config)  # descoberta automática do override
        self.assertEqual(base['volumes'], config['volumes'])
        keycloak = config['services']['keycloak']
        self.assertEqual(keycloak['image'], 'quay.io/keycloak/keycloak:26.0.7')
        self.assertIn('--import-realm', keycloak['command'])
        imports = [v for v in keycloak['volumes'] if v['target'].startswith('/opt/keycloak/data/import')]
        self.assertEqual(len(imports), 1)
        self.assertEqual(imports[0]['source'], str(ROOT / 'keycloak/realms/argos-dev.json'))
        self.assertEqual(imports[0]['target'], '/opt/keycloak/data/import/argos-dev-realm.json')
        self.assertTrue(imports[0]['read_only'])


if __name__ == '__main__':
    unittest.main()
