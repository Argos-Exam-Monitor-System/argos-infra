#!/usr/bin/env python3
"""Contract gates and private probe: synthetic transports only, no real OAuth accounts."""
import copy
from email.message import Message
import io
import html
import json
from pathlib import Path
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from keycloak_t33_native import validate_contract, security_baseline, desired_provider, PreflightError, BROWSER, FIRST  # noqa: E402
from suap_contract_probe import ProbeSession, sanitized_profile, exchange_and_inspect, CALLBACK  # noqa: E402
import suap_contract_probe as probe  # noqa: E402
from keycloak_t33_homologation import Homologation, LocalRealmAdmin, local_endpoint  # noqa: E402
from keycloak_t33_native import optional_email_profile, matricula_target  # noqa: E402
from keycloak_t33_update import check_mappers  # noqa: E402
import keycloak_t33_native as native  # noqa: E402


class NoCalls:
    def request(self, *args): raise AssertionError('Contract gate must reject before Admin API')


class Response(io.BytesIO):
    def __init__(self, data):
        super().__init__(json.dumps(data).encode())
        self.headers = Message(); self.headers['Content-Type'] = 'application/json'


class Transport:
    def __init__(self, granted='minimal.profile'):
        self.calls = []
        self.granted = granted
    def open(self, request, timeout):
        self.calls.append(request)
        if len(self.calls) == 1:
            return Response({'access_token': 'synthetic-access-token', 'token_type': 'Bearer', 'scope': self.granted})
        return Response({'id': 'private-id', 'identificacao': 'private-registration', 'nome': 'Private Name',
                         'email': 'private@example.invalid', 'tipo_usuario': 'Aluno',
                         'sensitive-unexpected-key': 'private-value'})


class ContractTools(unittest.TestCase):
    def contract(self):
        c = json.loads((ROOT / 'keycloak/suap/contract.example.json').read_text())
        c['scopes'] = ['minimal.profile']
        return c



    def test_optional_email_keeps_permissions_validators_and_other_required_fields(self):
        schema = {'attributes': [
            {'name':'email','required':{'roles':['user']},'permissions':{'edit':['admin']},'validations':{'email':{}}},
            {'name':'username','required':{'roles':['user']},'permissions':{'edit':['admin']}}]}
        original = copy.deepcopy(schema)
        changed = optional_email_profile(schema)
        self.assertEqual(schema, original)
        self.assertNotIn('required', changed['attributes'][0])
        self.assertEqual(changed['attributes'][0]['permissions'], {'edit':['admin']})
        self.assertEqual(changed['attributes'][0]['validations'], {'email':{}})
        self.assertEqual(changed['attributes'][1], original['attributes'][1])

    def test_native_username_mapping_does_not_overwrite_custom_matricula(self):
        client = {'protocolMappers':[{'id':'synthetic-mapper','protocolMapper':'custom-mapper',
                  'config':{'claim.name':'matricula','user.attribute':'matricula','jsonType.label':'String','access.token.claim':'true'}}]}
        before = copy.deepcopy(client)
        with self.assertRaises(PreflightError): matricula_target(client)
        self.assertEqual(client, before)

    def test_registration_plan_installs_once_and_reuses_the_legacy_mapper(self):
        target = native.REGISTRATION
        self.assertEqual(native.registration_plan([]), [(None, target)])
        self.assertEqual(native.registration_plan([dict(target, id='synthetic-mapper')]), [])
        legacy = dict(target, name=native.LEGACY_REGISTRATION_NAME, id='legacy-mapper',
                      config=dict(target['config'], syncMode='IMPORT'))
        self.assertEqual(native.registration_plan([legacy]), [(legacy, target)])

    def test_registration_plan_rejects_conflicting_destinations(self):
        target = native.REGISTRATION
        custom = dict(target, name='custom', config=dict(target['config'], claim='untrusted'))
        for mappers in ([custom], [target, custom], [dict(target, config=custom['config'])]):
            with self.subTest(mappers=mappers), self.assertRaises(PreflightError):
                native.registration_plan(mappers)

    def test_matricula_profile_scope_preserves_other_fields(self):
        before = {'attributes': [{'name': 'email', 'permissions': {'edit': ['admin', 'user']}},
                                 {'name': 'matricula', 'validations': {'length': {'max': 30}},
                                  'permissions': {'view': ['admin', 'user'], 'edit': ['admin', 'user']}}]}
        result = native.profile_target(before, ('matricula',))
        self.assertEqual(result['attributes'][0], before['attributes'][0])
        self.assertEqual(result['attributes'][1]['validations'], before['attributes'][1]['validations'])
        self.assertEqual(result['attributes'][1]['permissions'], {'view': ['admin', 'user'], 'edit': ['admin']})

    def test_credentials_cannot_be_sent_to_other_institutions_or_http(self):
        for url in ('https://suap.other.example/token', 'http://suap.ifrn.edu.br/o/token/',
                    'https://user:password@suap.ifrn.edu.br/o/token/'):
            c = self.contract(); c['tokenUrl'] = url
            with self.assertRaises(PreflightError): validate_contract(c)

    def test_candidate_matches_documented_profile_without_enabling_production(self):
        c = json.loads((ROOT / 'keycloak/suap/contract.example.json').read_text())
        validate_contract(c)
        self.assertEqual(c['userInfoUrl'], 'https://suap.ifrn.edu.br/api/rh/eu/')
        self.assertEqual(c['scopes'], ['identificacao', 'email'])
        self.assertFalse(c['profileScopeParameter'])
        provider = desired_provider({'config': {}}, c, {})
        self.assertEqual(provider['config']['givenNameClaim'], 'primeiro_nome')
        self.assertEqual(provider['config']['familyNameClaim'], 'ultimo_nome')
        self.assertFalse(provider['enabled'])


    def test_remote_docker_cannot_be_used_for_disposable_homologation(self):
        local_endpoint('unix:///var/run/docker.sock')
        for endpoint in ('tcp://production:2376', 'ssh://production', '', None):
            with self.assertRaises(PreflightError): local_endpoint(endpoint)

    def test_remote_context_cannot_bypass_local_socket_guard(self):
        env = Homologation(Path('/tmp'))
        env.environment.update(DOCKER_HOST='unix:///var/run/docker.sock', DOCKER_CONTEXT='remote-synthetic')
        contexts = [{'Endpoints': {'docker': {'Host': 'ssh://remote-synthetic'}}}]
        with patch.object(env, 'docker', return_value=json.dumps(contexts)):
            with self.assertRaises(PreflightError): env.check_local()

    def test_homologation_refuses_foreign_container_or_realm_before_enable(self):
        env = Homologation(Path('/tmp'))
        env.base = 'http://127.0.0.1:8081'
        env.admin = NoCalls()
        with patch.object(env, 'compose', return_value='synthetic-container'), patch.object(env, 'docker', return_value='[{"Config":{"Labels":{}}}]'):
            with self.assertRaises(PreflightError): env.enable_for_test()
        class ForeignRealm:
            def request(self, method, path):
                if method != 'GET': raise AssertionError('Foreign realm must not be changed')
                return {'attributes': {'t33.local-test-project': 'different-project'}}
        env.admin = ForeignRealm()
        with patch.object(env, 'owned_containers'):
            with self.assertRaises(PreflightError): env.enable_for_test()

    def test_local_helpers_cannot_reach_production_or_master_realm(self):
        class RecordingAdmin:
            def __init__(self): self.calls = []
            def request(self, *args): self.calls.append(args)
        transport = RecordingAdmin()
        local = LocalRealmAdmin(transport)
        local.request('PUT', '/realms/argos/users/profile', {'attributes': []})
        self.assertEqual(transport.calls, [('PUT', '/realms/argos-dev/users/profile', {'attributes': []})])
        for method, path in [('PUT', '/realms/master'), ('POST', '/realms'),
                             ('DELETE', '/serverinfo'), ('GET', '/realms/argos-other')]:
            with self.assertRaises(PreflightError): local.request(method, path)
        self.assertEqual(len(transport.calls), 1)

    def test_homologation_allows_only_exact_readonly_theme_bind(self):
        env = Homologation(Path('/tmp'))
        containers = {}
        for service, target in (('keycloak', '/opt/keycloak/data'), ('postgres', '/var/lib/postgresql/data')):
            containers[service] = {
                'Config': {'Labels': {'com.docker.compose.project': env.project,
                                     'com.docker.compose.service': service},
                           'Image': 'quay.io/keycloak/keycloak:26.8.2@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3'},
                'NetworkSettings': {'Networks': {env.project + '_default': {}}},
                'HostConfig': {'Tmpfs': {target: ''}},
                'Mounts': [{'Type': 'tmpfs', 'Destination': target}],
            }
        theme = {'Type': 'bind', 'Destination': '/opt/keycloak/themes/argos',
                 'Source': str(ROOT / 'keycloak/themes/argos'), 'RW': False}
        containers['keycloak']['Mounts'].append(theme)
        with patch.object(env, 'compose', side_effect=lambda *args: args[-1]), patch.object(
                env, 'docker', side_effect=lambda *args: json.dumps([containers[args[-1]]])):
            self.assertEqual(set(env.owned_containers()), {'postgres', 'keycloak'})
            for change in ({'RW': True}, {'Source': '/foreign/theme'},
                           {'Destination': '/opt/keycloak/providers'}):
                original = copy.deepcopy(theme)
                theme.update(change)
                with self.assertRaises(PreflightError):
                    env.owned_containers()
                theme.clear()
                theme.update(original)

    def test_string_affiliation_contract_and_disjoint_enums_required(self):
        c = self.contract(); c['affiliationType'] = 'Array'
        with self.assertRaises(PreflightError): validate_contract(c)
        c = self.contract(); c['affiliationPolicy'] = 'custom-selection'
        with self.assertRaises(PreflightError): validate_contract(c)
        c = self.contract(); c['staffValues'] = ['Aluno']
        with self.assertRaises(PreflightError): validate_contract(c)

    def test_unmanaged_or_modified_broker_mappers_cannot_be_adopted(self):
        expected = native.role_definitions()['identityProviderMappers']
        check_mappers(copy.deepcopy(expected), expected)
        for field, value in [('identityProviderMapper', 'oidc-role-idp-mapper'),
                             ('config', {'group': '/administrators'})]:
            changed = copy.deepcopy(expected)
            changed[0][field] = value
            with self.assertRaises(PreflightError): check_mappers(changed, expected)
        with self.assertRaises(PreflightError): check_mappers(expected + [expected[0]], expected)

    def test_existing_unmanaged_group_is_preserved_before_writes(self):
        class ForeignGroup:
            def __init__(self, attributes, grants):
                self.attributes, self.grants = attributes, grants
            def request(self, method, path, data=None):
                if method != 'GET': raise AssertionError('Não modificar grupo alheio')
                if '/roles/' in path: return {'name': 'participante', 'composite': False}
                if '/role-mappings' in path: return self.grants
                return {'id': 'foreign', 'path': '/suap-alunos', 'attributes': self.attributes}
        for attributes, grants in [({}, {'realmMappings': []}),
                                   ({'t33.roles.version': ['1']}, {'realmMappings': [{'name': 'coordenador'}]}),
                                   ({'t33.roles.version': ['1']}, {'clientMappings': {'realm-management': {}}})]:
            with self.assertRaises(PreflightError): native.role_plan(ForeignGroup(attributes, grants))

    def test_native_configuration_must_preserve_mandatory_broker_flows(self):
        before = {'realm': {'browserFlow': BROWSER}, 'provider': {'firstBrokerLoginFlowAlias': FIRST}}
        security_baseline(before)
        for realm_flow, first_flow in [('browser', FIRST), (BROWSER, 'first broker login')]:
            altered = copy.deepcopy(before)
            altered['realm']['browserFlow'] = realm_flow
            altered['provider']['firstBrokerLoginFlowAlias'] = first_flow
            with self.assertRaises(PreflightError): security_baseline(altered)
            with patch.object(native, 'snapshot', return_value=altered):
                with self.assertRaises(PreflightError): native.install(NoCalls())

    def test_state_cookie_duplicate_parameters_and_replay_are_rejected(self):
        p = ProbeSession()
        for query, cookie in [({'state': ['wrong'], 'code': ['private-code']}, p.cookie),
                              ({'state': [p.state], 'code': ['private-code']}, 'wrong'),
                              ({'state': [p.state, p.state], 'code': ['private-code']}, p.cookie)]:
            with self.assertRaisesRegex(ValueError, 'CALLBACK_REJECTED'): p.callback_code(query, cookie)
        query = {'state': [p.state], 'code': ['private-code']}
        self.assertEqual(p.callback_code(query, p.cookie), 'private-code')
        with self.assertRaises(ValueError): p.callback_code(query, p.cookie)

    def test_sanitized_structure_has_no_personal_values_or_unknown_keys(self):
        c = self.contract()
        p = {'id': 'private-id', 'nome': 'Private Name', 'email': 'private@example.invalid',
             'tipo_usuario': 'Aluno', 'unrecognized-sensitive-name': {'value': 'private-data'}}
        output = json.dumps(sanitized_profile(p, c))
        for forbidden in ('private-id', 'Private Name', 'private@example', 'unrecognized-sensitive-name', 'private-data'):
            self.assertNotIn(forbidden, output)
        self.assertIn('Aluno', output)
        self.assertIn('REQUIRES_INSTITUTIONAL_CONFIRMATION', output)

    def test_code_flow_uses_registered_callback_and_bearer_only_in_header(self):
        transport = Transport(); c = self.contract(); c['profileScopeParameter'] = True
        result = exchange_and_inspect(c, 'synthetic-client', 'synthetic-secret', 'synthetic-code', transport)
        token, profile = transport.calls
        form = urllib.parse.parse_qs(token.data.decode())
        self.assertEqual(form['grant_type'], ['authorization_code'])
        self.assertEqual(form['redirect_uri'], [CALLBACK])
        self.assertEqual(profile.headers['Authorization'], 'Bearer synthetic-access-token')
        self.assertNotIn('synthetic-access-token', profile.full_url)
        output = json.dumps(result)
        for forbidden in ('synthetic-access-token', 'synthetic-secret', 'private-registration'):
            self.assertNotIn(forbidden, output)

    def test_unexpected_granted_scopes_prevent_profile_collection(self):
        transport = Transport('minimal.profile excessive.scope')
        with self.assertRaisesRegex(ValueError, 'GRANTED_SCOPE_DIFFERS'):
            exchange_and_inspect(self.contract(), 'synthetic-client', 'synthetic-secret', 'synthetic-code', transport)
        self.assertEqual(len(transport.calls), 1)

    def test_basic_auth_does_not_put_secret_in_body(self):
        c = self.contract(); c['clientAuthMethod'] = 'client_secret_basic'
        transport = Transport()
        exchange_and_inspect(c, 'synthetic-client', 'synthetic-secret', 'synthetic-code', transport)
        self.assertTrue(transport.calls[0].headers['Authorization'].startswith('Basic '))
        self.assertNotIn('synthetic-secret', transport.calls[0].data.decode())


    def test_local_tls_callback_with_state_and_cookie_without_real_suap(self):
        with tempfile.TemporaryDirectory(prefix='argos-t33-probe-tls-') as raw:
            directory = Path(raw); cert = directory / 'cert.pem'; key = directory / 'key.pem'
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                            '-subj', '/CN=argos.murlok.dev', '-addext', 'subjectAltName=DNS:argos.murlok.dev,IP:127.0.0.1',
                            '-keyout', str(key), '-out', str(cert)], check=True, capture_output=True)
            with socket.socket() as reserve:
                reserve.bind(('127.0.0.1', 0)); port = reserve.getsockname()[1]
            results = []; failures = []
            def run():
                try: results.append(probe.run_probe(self.contract(), 'synthetic-client', 'synthetic-secret', cert, key, port, timeout=5))
                except Exception as error: failures.append(type(error).__name__)
            with patch.object(probe, 'exchange_and_inspect', return_value={'schema': {'type': 'object'}, 'rawValues': 'NOT_RECORDED'}) as exchange:
                thread = threading.Thread(target=run, daemon=True); thread.start()
                context = ssl.create_default_context(cafile=str(cert))
                opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context))
                import time
                deadline = time.monotonic() + 3
                while True:
                    try:
                        request = urllib.request.Request('https://127.0.0.1:' + str(port) + probe.ENTRY, headers={'Host': probe.HOST})
                        with opener.open(request, timeout=1) as response:
                            page = response.read().decode(); cookie = response.headers['Set-Cookie'].split(';')[0]
                        break
                    except OSError:
                        if time.monotonic() >= deadline: raise
                        time.sleep(0.02)
                auth = html.unescape(re.search(r'href="([^"]+)"', page)[1])
                params = urllib.parse.parse_qs(urllib.parse.urlsplit(auth).query)
                self.assertEqual(params['redirect_uri'], [CALLBACK])
                callback = 'https://127.0.0.1:' + str(port) + urllib.parse.urlsplit(CALLBACK).path
                callback += '?' + urllib.parse.urlencode({'state': params['state'][0], 'code': 'synthetic-callback-code'})
                with opener.open(urllib.request.Request(callback, headers={'Host': probe.HOST, 'Cookie': cookie}), timeout=2) as response:
                    self.assertEqual(response.status, 200)
                thread.join(timeout=2)
                self.assertFalse(failures)
                self.assertEqual(len(results), 1)
                exchange.assert_called_once_with(self.contract(), 'synthetic-client', 'synthetic-secret', 'synthetic-callback-code')


if __name__ == '__main__': unittest.main()
