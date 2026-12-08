"""Configuração local, transporte sem redirecionamento e estado privado da T38."""

import base64
import json
import os
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DIR = Path(__file__).resolve().parent
PRIVATE = DIR / ".local"
CONFIG = PRIVATE / "config.json"
ACCOUNTS = PRIVATE / "accounts.json"
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
RUN_ID = re.compile(r"t38-[0-9]{8}t[0-9]{6}-[a-f0-9]{8}\Z")
MODES = {
    "smoke": (1, 2, 20),
    "LOAD-001": (1, 50, 1800),
    "LOAD-002": (3, 50, 300),
    "LOAD-003": (1, 50, 20),
    "LOAD-004": (1, 50, 60),
}
DEFAULTS = {
    "reserved": False,
    "api": "http://127.0.0.1:8080",
    "keycloak": "http://localhost:8081",
    "dashboard": "http://localhost:5173",
    "evidence": "http://127.0.0.1:8082",
    "report": "http://127.0.0.1:8083",
    "minio": "http://127.0.0.1:9000",
    "rabbit": "http://127.0.0.1:15672",
    "prometheus": "http://127.0.0.1:9090",
    "grafana": "http://127.0.0.1:3000",
    "postgres_port": 5432,
    "amqp_port": 5672,
    "load002_seconds": 300,
    "batch_seconds": 10,
    "events_per_batch": 1,
}
URL_KEYS = tuple(k for k, v in DEFAULTS.items() if isinstance(v, str))


class Blocked(Exception):
    """Mensagem curta, adequada para o relatório sanitizado."""


def require(condition, message):
    if not condition:
        raise Blocked(message)


def millis():
    return time.time_ns() // 1_000_000


def url_parts(url):
    require(isinstance(url, str) and re.fullmatch(
        r"http://(?:localhost|127\.0\.0\.1):[1-9][0-9]{0,4}(?:/[^\x00-\x20\\]*)?", url
    ), "Destino deve ser HTTP loopback explícito.")
    parsed = urllib.parse.urlsplit(url)
    require(int(parsed.netloc.rsplit(":", 1)[1]) <= 65535 and not parsed.fragment, "URL local inválida.")
    return parsed


def origin(url):
    u = url_parts(url)
    return f"{u.scheme}://{u.netloc}"


def config(raw):
    require(isinstance(raw, dict) and set(raw) <= set(DEFAULTS), "Chave de configuração desconhecida.")
    cfg = DEFAULTS | raw
    require(cfg["reserved"] is True, "Confirme reserved=true em carga/.local/config.json após reservar o ambiente.")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo("localhost", None, type=socket.SOCK_STREAM)}
    except socket.gaierror:
        addresses = set()
    require(addresses and addresses <= {"127.0.0.1", "::1"}, "localhost precisa resolver exclusivamente para loopback.")
    for key in URL_KEYS:
        require(origin(cfg[key]) == cfg[key], f"{key}: informe somente a origem local.")
    require(cfg["dashboard"] == DEFAULTS["dashboard"], "O redirect do Dashboard exige http://localhost:5173.")
    require(urllib.parse.urlsplit(cfg["keycloak"]).hostname == "localhost",
            "Use localhost no Keycloak, como no issuer do profile local.")
    require(len({url_parts(cfg[key]).port for key in URL_KEYS}) == len(URL_KEYS),
            "Cada serviço deve usar uma porta própria.")
    limits = {"postgres_port": (1, 65535), "amqp_port": (1, 65535), "load002_seconds": (60, 1800),
              "batch_seconds": (5, 60), "events_per_batch": (1, 5)}
    for key, (lower, upper) in limits.items():
        require(type(cfg[key]) is int and lower <= cfg[key] <= upper, f"{key} fora do intervalo {lower}–{upper}.")
    return cfg


def scenario(cfg, mode):
    groups, members, seconds = MODES[mode]
    return {"mode": mode, "groups": groups, "members": members,
            "seconds": cfg["load002_seconds"] if mode == "LOAD-002" else seconds,
            "batch_seconds": min(cfg["batch_seconds"], 10) if mode == "smoke" else cfg["batch_seconds"],
            "events_per_batch": cfg["events_per_batch"], "heartbeat_ms": 4000}


def private_dir(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not path.is_symlink() and path.stat().st_uid == os.getuid() and
            path.stat().st_mode & 0o077 == 0, f"{path.name} precisa pertencer ao usuário e ter modo 700.")


def save(path, value):
    temp = path.with_suffix(".tmp")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as target:
        json.dump(value, target, ensure_ascii=False, indent=2)
        target.write("\n")
    temp.replace(path)


def read_private(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_uid == os.getuid() and
            path.stat().st_mode & 0o077 == 0, f"{path.name} precisa pertencer ao usuário e ter modo 600.")
    return json.loads(path.read_text())


def identifier(value):
    require(isinstance(value, str) and UUID.fullmatch(value), "Identificador UUID inválido.")
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class LocalHTTP:
    def __init__(self, allowed, cookies=None):
        self.allowed = frozenset(allowed)
        handlers = [urllib.request.ProxyHandler({}), NoRedirect()]
        if cookies is not None:
            handlers.append(urllib.request.HTTPCookieProcessor(cookies))
        self.opener = urllib.request.build_opener(*handlers)

    def call(self, url, method="GET", *, body=None, form=None, token=None, headers=None,
             timeout=5, limit=16 * 1024 * 1024):
        require(origin(url) in self.allowed, "Destino fora da lista local do serviço.")
        headers = dict(headers or {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        if form is not None:
            data = urllib.parse.urlencode(form).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        try:
            response = self.opener.open(urllib.request.Request(url, data, headers, method=method), timeout=timeout)
        except urllib.error.HTTPError as error:
            response = error
        except (OSError, urllib.error.URLError):
            return 0, {}, b""
        try:
            with response:
                raw = response.read(limit + 1)
                require(len(raw) <= limit, "Resposta maior que o limite do ensaio.")
                return response.code, response.headers, raw
        except (OSError, TimeoutError):
            return 0, {}, b""

    def expect(self, label, url, method="GET", *, status=200, **kwargs):
        got, _, raw = self.call(url, method, **kwargs)
        require(got == status, f"{label}: HTTP {got}, esperado {status}.")
        return json.loads(raw) if raw else None


def tcp_check(label, port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            pass
    except OSError:
        raise Blocked(f"{label} local indisponível na porta {port}.") from None


def basic(creds):
    return {"Authorization": "Basic " + base64.b64encode(
        (creds["username"] + ":" + creds["password"]).encode()).decode()}
