"""Login real do Keycloak e administração restrita às contas sintéticas da T38."""

import base64
import hashlib
from http.cookiejar import CookieJar, DefaultCookiePolicy
import json
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

from common import ACCOUNTS, Blocked, LocalHTTP, identifier, origin, read_private, require, save

PARTICIPANT = "participante"
TEACHER = "professor"
CLIENTS = {PARTICIPANT: "argos-client", TEACHER: "argos-dashboard"}


class LoopbackCookies(DefaultCookiePolicy):
    def return_ok_secure(self, cookie, req):
        if origin(req.full_url).startswith(("http://127.0.0.1:", "http://localhost:")):
            return True
        return super().return_ok_secure(cookie, req)


class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form" and attrs.get("id") == "kc-form-login":
            self.action = attrs.get("action")


def decode(value):
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def jwt_claims(token, jwks, issuer, client, account, minimum):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

    try:
        head, body, signature = token.split(".")
        header = json.loads(decode(head))
        claims = json.loads(decode(body))
        key = next(k for k in jwks["keys"] if k["kid"] == header["kid"] and k["kty"] == "RSA"
                   and k.get("use") == "sig")
        require(header["alg"] == "RS256", "Algoritmo inesperado no access token.")
        public = rsa.RSAPublicNumbers(int.from_bytes(decode(key["e"]), "big"),
                                      int.from_bytes(decode(key["n"]), "big")).public_key()
        public.verify(decode(signature), (head + "." + body).encode(), padding.PKCS1v15(), hashes.SHA256())
        require(claims["iss"] == issuer and claims["azp"] == client, "Issuer ou azp divergente.")
        require(claims["sub"] == account["id"] and claims["matricula"] == account["matricula"]
                and account["role"] in claims["realm_access"]["roles"], "Identidade ou papel divergente.")
        require(claims["exp"] >= time.time() + minimum, "Access token sem validade suficiente.")
        return claims
    except Blocked:
        raise
    except Exception:
        raise Blocked("Falha na validação de assinatura ou claims do Keycloak.") from None


def authorization_code(cfg, account):
    client = CLIENTS[account["role"]]
    redirect = "http://127.0.0.1:49152/" if client == "argos-client" else cfg["dashboard"] + "/sessoes"
    issuer = cfg["keycloak"] + "/realms/argos-dev"
    flow = issuer + "/protocol/openid-connect"
    http = LocalHTTP([cfg["keycloak"]], CookieJar(policy=LoopbackCookies()))
    verifier, state = secrets.token_urlsafe(48), secrets.token_urlsafe(24)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    url = flow + "/auth?" + urlencode(dict(client_id=client, response_type="code", scope="openid",
                                          redirect_uri=redirect, state=state, prompt="login",
                                          code_challenge=challenge, code_challenge_method="S256"))
    status, _, raw = http.call(url)
    require(status == 200, f"Página de login PKCE indisponível para {client} (HTTP {status}).")
    form = LoginForm()
    form.feed(raw.decode())
    require(form.action, "Formulário local do Keycloak ausente.")
    action = urljoin(url, form.action)
    require(origin(action) == cfg["keycloak"] and urlsplit(action).path == "/realms/argos-dev/login-actions/authenticate",
            "Ação do formulário fora do login autorizado.")
    status, headers, _ = http.call(action, "POST", form={
        "username": account["username"], "password": account["password"], "credentialId": "",
    })
    require(status in (302, 303), f"Login PKCE não concluiu para {client} (HTTP {status}).")
    callback = urlsplit(headers.get("Location", ""))
    require(callback._replace(query="").geturl() == redirect, "Callback PKCE divergente.")
    query = parse_qs(callback.query)
    require(query.get("state") == [state] and len(query.get("code", [])) == 1 and "error" not in query
            and query.get("iss", [issuer]) == [issuer], "State ou code inválido.")
    return http.expect("Troca PKCE", flow + "/token", "POST", form=dict(
        client_id=client, grant_type="authorization_code", code=query["code"][0],
        redirect_uri=redirect, code_verifier=verifier))


class Tokens:
    def __init__(self, cfg):
        self.cfg = cfg
        self.issuer = cfg["keycloak"] + "/realms/argos-dev"
        self.http = LocalHTTP([cfg["keycloak"]])
        self.jwks = self.http.expect("JWKS Keycloak", self.issuer + "/protocol/openid-connect/certs")
        self.teachers = {}
        self.lock = threading.Lock()

    def login(self, account, minimum):
        data = authorization_code(self.cfg, account)
        client = CLIENTS[account["role"]]
        claims = jwt_claims(data["access_token"], self.jwks, self.issuer, client, account, minimum)
        return data, claims

    def participants(self, accounts, minimum):
        with ThreadPoolExecutor(max_workers=6) as pool:
            return list(pool.map(lambda a: self.login(a, minimum)[0]["access_token"], accounts))

    def teacher(self, account, minimum=25):
        with self.lock:
            item = self.teachers.get(account["id"])
            if item and item[1]["exp"] >= time.time() + minimum:
                return item[0]["access_token"]
            if item and item[0].get("refresh_token"):
                try:
                    data = self.http.expect("Refresh do professor", self.issuer + "/protocol/openid-connect/token",
                                            "POST", form=dict(client_id=CLIENTS[TEACHER], grant_type="refresh_token",
                                                              refresh_token=item[0]["refresh_token"]))
                    claims = jwt_claims(data["access_token"], self.jwks, self.issuer, CLIENTS[TEACHER], account, minimum)
                    self.teachers[account["id"]] = (data, claims)
                    return data["access_token"]
                except Blocked:
                    pass
            item = self.login(account, minimum)
            self.teachers[account["id"]] = item
            return item[0]["access_token"]


def new_accounts(cfg):
    marker = secrets.token_hex(10)
    accounts = []
    for role, count, prefix in ((TEACHER, 3, "p"), (PARTICIPANT, 150, "a")):
        for i in range(1, count + 1):
            username = f"t38-{marker}-{prefix}{i:03d}"
            accounts.append({"username": username, "matricula": f"938{int(marker[:16], 16):020d}{prefix == 'p':d}{i:03d}",
                             "role": role, "password": secrets.token_urlsafe(30)})
    return {"keycloak": cfg["keycloak"], "marker": marker, "accounts": accounts}


class Admin:
    def __init__(self, cfg, tokens):
        self.http = LocalHTTP([cfg["keycloak"]])
        self.base = cfg["keycloak"] + "/admin/realms/argos-dev"
        self.refresh_url = cfg["keycloak"] + "/realms/master/protocol/openid-connect/token"
        self.update_token(tokens)

    def update_token(self, tokens):
        self.tokens = tokens
        self.expires = time.monotonic() + tokens["expires_in"]

    def request(self, path, method="GET", status=200, **kwargs):
        if time.monotonic() + 10 >= self.expires:
            self.update_token(self.http.expect("Refresh do console administrativo", self.refresh_url, "POST",
                                               form=dict(client_id="security-admin-console", grant_type="refresh_token",
                                                         refresh_token=self.tokens["refresh_token"])))
        return self.http.expect("Administração argos-dev", self.base + path,
                                method, status=status, token=self.tokens["access_token"], **kwargs)

    def find(self, account, marker, *, recover=False):
        users = self.request("/users?" + urlencode(dict(username=account["username"], exact="true", briefRepresentation="false")))
        require(len(users) <= 1, "Busca retornou contas ambíguas.")
        if not users:
            return None
        user = users[0]
        attrs = user.get("attributes", {})
        require(user["username"] == account["username"] and user.get("email") == account["username"] + "@example.invalid"
                and account["username"].startswith(f"t38-{marker}-")
                and (attrs.get("matricula") == [account["matricula"]] or (recover and not attrs.get("matricula")))
                and ("id" not in account or user["id"] == account["id"]), "Conta existente fora da propriedade da T38.")
        return identifier(user["id"])

    def sync(self, state, role_counts):
        realm = self.request("")
        require(realm["realm"] == "argos-dev" and not realm["registrationAllowed"], "Realm local incompatível.")
        profile = self.request("/users/profile")
        field = next((a for a in profile.get("attributes", []) if a.get("name") == "matricula"), {})
        require("admin" in field.get("permissions", {}).get("edit", []),
                "Cadastre o atributo gerenciado matricula no User profile de argos-dev conforme o README.")
        roles = {role: self.request("/roles/" + role) for role in CLIENTS}
        client_specs = {client["clientId"]: client
                        for name in CLIENTS.values()
                        for client in self.request("/clients?" + urlencode({"clientId": name}))}
        for name in CLIENTS.values():
            client = client_specs.get(name, {})
            callback = "http://127.0.0.1/*" if name == "argos-client" else "http://localhost:5173/sessoes"
            require(client.get("publicClient") and client.get("standardFlowEnabled")
                    and not client.get("directAccessGrantsEnabled")
                    and client.get("attributes", {}).get("pkce.code.challenge.method") == "S256"
                    and callback in client.get("redirectUris", []), "Client PKCE do argos-dev incompatível.")
        counters = dict(role_counts)
        for account in state["accounts"]:
            role = account["role"]
            if not counters[role]:
                continue
            counters[role] -= 1
            user_id = self.find(account, state["marker"])
            if not user_id:
                account["intended"] = True
                save(ACCOUNTS, state)
                self.request("/users", "POST", 201, body={
                    "username": account["username"], "firstName": "Carga", "lastName": account["username"],
                    "email": account["username"] + "@example.invalid", "emailVerified": True,
                    "enabled": True, "attributes": {"matricula": [account["matricula"]]},
                    "credentials": [{"type": "password", "value": account["password"], "temporary": False}],
                })
                user_id = self.find(account, state["marker"])
                require(user_id, "Conta recém-provisionada ausente.")
            path = f"/users/{user_id}/role-mappings/realm"
            mapped = {role["name"] for role in self.request(path)}
            require(not (mapped & ({"professor", "participante", "coordenador"} - {role})),
                    "Conta T38 tem papel de negócio incompatível.")
            if role not in mapped:
                self.request(path, "POST", 204, body=[roles[role]])
            account["id"] = user_id
            save(ACCOUNTS, state)

    def remove(self, state):
        for account in state["accounts"]:
            if not account.get("intended") and "id" not in account:
                continue
            user_id = self.find(account, state["marker"], recover=True)
            if user_id:
                self.request(f"/users/{user_id}", "DELETE", 204)


def load_accounts(cfg):
    state = read_private(ACCOUNTS)
    require(state["keycloak"] == cfg["keycloak"], "O Keycloak difere do registrado na preparação.")
    return state
