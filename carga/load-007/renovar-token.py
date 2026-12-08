"""Executa k6 com renovação OAuth centralizada e credenciais em memória."""

import base64
from hmac import compare_digest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from threading import Lock, Thread
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.parse import urlencode


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def expiration(token, issuer):
    payload = token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    if (claims["iss"] != issuer or claims["azp"] != "argos-dashboard"
            or "professor" not in claims.get("realm_access", {}).get("roles", ())):
        raise ValueError("Claims do token da T39 divergentes")
    return claims["exp"]


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python carga/load-007/renovar-token.py <k6> run <argumentos>")
    environment = dict(os.environ)
    issuer = environment["T39_ISSUER"]
    if not re.fullmatch(r"http://(?:127\.0\.0\.1|localhost):[0-9]+/realms/argos-dev", issuer):
        raise SystemExit("O emissor deve ser o realm argos-dev de loopback")
    initial = environment["T39_TOKEN"]
    renewal = environment.pop("T39_REFRESH_TOKEN")
    pid_file = environment.pop("T39_K6_PID_FILE", None)
    current = initial
    expires = expiration(initial, issuer)
    nonce = secrets.token_urlsafe(32)
    lock = Lock()
    opener = build_opener(NoRedirect())

    def access_token():
        nonlocal current, renewal, expires
        with lock:
            if expires - time.time() <= 30:
                body = urlencode({"grant_type": "refresh_token", "client_id": "argos-dashboard",
                                  "refresh_token": renewal}).encode()
                with opener.open(Request(issuer + "/protocol/openid-connect/token", data=body), timeout=1.5) as response:
                    result = json.load(response)
                expires = expiration(result["access_token"], issuer)
                current = result["access_token"]
                renewal = result.get("refresh_token", renewal)
                print("T39: access token renovado pelo client argos-dashboard", file=sys.stderr, flush=True)
            return current

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            if self.path != "/token" or not compare_digest(self.headers.get("X-T39-Nonce", ""), nonce):
                self.send_error(403)
                return
            try:
                payload = json.dumps({"access_token": access_token()}).encode()
            except (OSError, ValueError, KeyError, IndexError):
                self.send_error(503)
                return
            self.send_response(200)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        port = server.server_address[1]
        environment.update(T39_TOKEN_ENDPOINT=f"http://127.0.0.1:{port}/token", T39_TOKEN_NONCE=nonce)
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with subprocess.Popen(sys.argv[1:], env=environment) as process:
                if pid_file:
                    Path(pid_file).write_text(str(process.pid), encoding="ascii")
                return process.wait()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    raise SystemExit(main())
