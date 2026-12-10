"""Guardas da atualização do binding de login; nenhuma conta ou IdP é escrito."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from keycloak_login_options import configure, TARGET
from keycloak_t55_update import PreflightError


class Admin:
    def __init__(self):
        self.realm = dict(browserFlow='t33-institucional', loginTheme='argos',
                          loginWithEmailAllowed=False, registrationAllowed=False)
        self.steps = [dict(providerId='identity-provider-redirector', requirement='ALTERNATIVE'),
                      dict(providerId='auth-username-password-form', requirement='REQUIRED')]
        self.clients = [dict(clientId=name, publicClient=True, standardFlowEnabled=True,
                             attributes={'pkce.code.challenge.method': 'S256'})
                        for name in ('argos-client', 'argos-dashboard')]
        self.config = {}
        self.writes = []

    def request(self, method, path, data=None):
        if method != 'GET':
            self.writes.append((method, path, copy.deepcopy(data)))
            if method != 'PUT' or path != '/realms/argos':
                raise AssertionError('Somente o realm pode ser atualizado')
            self.realm.update(data)
            return
        if path == '/serverinfo':
            return {'systemInfo': {'version': '26.8.2'}}
        if path.endswith('/executions'):
            return copy.deepcopy(self.steps)
        if path.endswith('/authentication/config/synthetic'):
            return self.config
        if path.endswith('/authentication/flows'):
            return [dict(alias='browser', builtIn=True, topLevel=True)]
        if path.endswith('/clients'):
            return copy.deepcopy(self.clients)
        if path.endswith('/identity-provider/instances'):
            return [dict(alias='suap', enabled=True)]
        if path == '/realms/argos':
            return copy.deepcopy(self.realm)
        raise AssertionError('Leitura inesperada')


class LoginOptions(unittest.TestCase):
    def test_dry_run_does_not_write_or_create_backup(self):
        admin = Admin()
        before = copy.deepcopy(admin.realm)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'backup.json'
            self.assertTrue(configure(admin, backup=path)['changed'])
            self.assertFalse(path.exists())
        self.assertEqual(admin.realm, before)
        self.assertEqual(admin.writes, [])

    def test_apply_only_changes_three_fields_and_reapply_does_not_write(self):
        admin = Admin()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'backup.json'
            self.assertTrue(configure(admin, True, path)['changed'])
            self.assertTrue(path.exists())
            self.assertEqual(admin.writes, [('PUT', '/realms/argos', TARGET)])
            self.assertFalse(configure(admin, True, path)['changed'])
            self.assertEqual(len(admin.writes), 1)

    def test_incompatible_client_and_custom_flow_are_refused_before_writes(self):
        for change in (lambda a: a.realm.update(browserFlow='custom'),
                       lambda a: a.realm.update(registrationAllowed=True),
                       lambda a: a.clients[0].update(authenticationFlowBindingOverrides={'browser': 'custom'}),
                       lambda a: a.clients[0].update(directAccessGrantsEnabled=True),
                       lambda a: a.steps[1].update(requirement='DISABLED')):
            admin = Admin()
            change(admin)
            with self.assertRaises(PreflightError):
                configure(admin, True)
            self.assertEqual(admin.writes, [])

    def test_existing_default_provider_is_preserved_and_refused(self):
        admin = Admin()
        admin.steps[0]['authenticationConfig'] = 'synthetic'
        admin.config = {'config': {'defaultProvider': 'suap'}}
        with self.assertRaises(PreflightError):
            configure(admin, True)
        self.assertEqual(admin.writes, [])

    def test_existing_backup_is_never_overwritten(self):
        admin = Admin()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'backup.json'
            path.write_text('original')
            with self.assertRaises(FileExistsError):
                configure(admin, True, path)
            self.assertEqual(path.read_text(), 'original')
        self.assertEqual(admin.writes, [])


if __name__ == '__main__':
    unittest.main()
