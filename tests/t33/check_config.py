#!/usr/bin/env python3
"""Invariantes do Plano B: ativação fail-closed e material versionado sem segredos."""
import json
from pathlib import Path
import sys
import os
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from keycloak_t33_update import provider, update, read_environment, profile_target, PreflightError  # noqa: E402


class NoCalls:
    def request(self, *args):
        raise AssertionError('Não deve acessar Admin API em configuração inválida')


class Configuration(unittest.TestCase):
    def test_default_disabled_and_no_storage_or_trusted_email(self):
        p = provider({})
        self.assertEqual(p['alias'], 'suap')
        self.assertEqual(p['providerId'], 'oauth2')
        for field in ('enabled', 'storeToken', 'trustEmail', 'addReadTokenRoleOnCreate'):
            self.assertIs(p[field], False)
        self.assertEqual(p['config']['clientSecret'], '')

    def test_credentials_resolved_literally_in_memory(self):
        # Pontuação, Unicode e $ não passam por shell/interpolação recursiva.
        env = {'SUAP_CLIENT_ID': 'synthetic-id', 'SUAP_CLIENT_SECRET': 'fake-$(x)${x}"á\\'}
        p = provider(env)
        self.assertEqual(p['config']['clientId'], env['SUAP_CLIENT_ID'])
        self.assertEqual(p['config']['clientSecret'], env['SUAP_CLIENT_SECRET'])
        self.assertFalse(p['enabled'])

    def test_enabled_template_does_not_activate_preparation(self):
        relative_path = Path('keycloak/suap/provider.json')
        template = json.loads((ROOT / relative_path).read_text())
        template['enabled'] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / relative_path
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(template))
            with patch('keycloak_t33_update.ROOT', Path(directory)):
                self.assertIs(provider({})['enabled'], False)
                self.assertIs(provider({'SUAP_ENABLED': 'false', 'SUAP_CLIENT_ID': 'synthetic-id',
                                        'SUAP_CLIENT_SECRET': 'synthetic-secret'})['enabled'], False)

    def test_activation_without_credentials_rejected_before_network(self):
        with self.assertRaisesRegex(PreflightError, 'credenciais'):
            update(NoCalls(), {'SUAP_ENABLED': 'true'})

    def test_activation_even_with_credentials_blocked_by_contract(self):
        with self.assertRaisesRegex(PreflightError, 'contrato'):
            update(NoCalls(), {'SUAP_ENABLED': 'true', 'SUAP_CLIENT_ID': 'fake', 'SUAP_CLIENT_SECRET': 'fake'})

    def test_invalid_flag_or_partial_credentials_rejected(self):
        for env in ({'SUAP_ENABLED': 'yes'}, {'SUAP_CLIENT_ID': 'fake'}, {'SUAP_CLIENT_SECRET': 'fake'}):
            with self.assertRaises(PreflightError):
                update(NoCalls(), env)

    def test_no_business_role_mapper_or_identity_claims_invented(self):
        p = json.loads((ROOT / 'keycloak/suap/provider.json').read_text())
        self.assertNotIn('mappers', p)
        self.assertNotIn('openid', p['config']['defaultScope'])
        for realm in ('argos', 'argos-dev'):
            r = json.loads((ROOT / 'keycloak/realms' / (realm + '.json')).read_text())
            self.assertNotIn('identityProviders', r)
            if realm == 'argos':
                self.assertNotIn('users', r)

    def test_private_environment_file_is_literal_and_limited(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'environment'
            path.write_text("UNRELATED=ignored\nSUAP_ENABLED=false\nSUAP_CLIENT_ID=fake\nSUAP_CLIENT_SECRET='fake-$(x)${x}#'\n")
            os.chmod(path, 0o600)
            self.assertEqual(read_environment(path), {
                'SUAP_ENABLED': 'false', 'SUAP_CLIENT_ID': 'fake', 'SUAP_CLIENT_SECRET': 'fake-$(x)${x}#'})
            os.chmod(path, 0o644)
            with self.assertRaises(PreflightError):
                read_environment(path)
            os.chmod(path, 0o600)
            path.write_text('SUAP_ENABLED=false\nSUAP_ENABLED=true\n')
            with self.assertRaises(PreflightError):
                read_environment(path)

    def test_identity_profile_protected_without_overwriting_unrelated_attributes(self):
        custom = {'name': 'unrelated', 'permissions': {'view': ['admin'], 'edit': ['admin']}}
        current = {'attributes': [custom], 'groups': [{'name': 'preserved'}]}
        target = profile_target(current)
        self.assertEqual(current['attributes'], [custom])
        self.assertEqual(target['groups'], current['groups'])
        self.assertIn(custom, target['attributes'])
        self.assertEqual(profile_target(target), target)
        for attribute in target['attributes'][1:]:
            self.assertEqual(attribute['permissions']['edit'], ['admin'])


if __name__ == '__main__':
    unittest.main()
