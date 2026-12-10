#!/usr/bin/env python3
"""Teste de roteamento HTTPS com Nginx de producao e respostas sinteticas.

Requer Docker Compose e OpenSSL no PATH. Nao acessa o servidor publicado,
nao usa volumes persistentes e publica apenas uma porta efemera em loopback.
"""

import http.client
import json
import os
from pathlib import Path
import ssl
import subprocess
import tempfile
import time
import uuid


ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "argos.example.invalid"
# Fixture de transporte; nao exercita assinatura ou validacao criptografica.
JWKS = {"keys": [{"kid": "t34-synthetic"}]}


def run(*args, check=True):
    result = subprocess.run(
        args, cwd=ROOT, capture_output=True, text=True, timeout=180
    )
    if check and result.returncode:
        print(result.stderr, flush=True)
        result.check_returncode()
    return result


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    config = json.loads(run(
        "docker", "compose", "--env-file", ".env.prod.example",
        "-f", "compose.yaml", "-f", "compose.prod.yaml", "config", "--format", "json",
    ).stdout)
    image = config["services"]["nginx"]["image"]
    project = "argos-t34-jwks-" + uuid.uuid4().hex[:12]
    proxy, api, dashboard = (project + suffix for suffix in ("-proxy", "-api", "-dashboard"))
    containers = (proxy, api, dashboard)

    with tempfile.TemporaryDirectory(prefix=project + "-") as directory:
        work = Path(directory)
        certs = work / DOMAIN
        certs.mkdir()
        run(
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", "/CN=" + DOMAIN, "-addext", "subjectAltName=DNS:" + DOMAIN + ",IP:127.0.0.1",
            "-keyout", str(certs / "privkey.pem"), "-out", str(certs / "fullchain.pem"),
        )
        # O runner Linux e o daemon precisam conseguir ler o certificado descartavel.
        os.chmod(work, 0o755)
        os.chmod(certs, 0o755)
        os.chmod(certs / "privkey.pem", 0o644)
        api_config = work / "api.conf"
        api_config.write_text(
            "server { listen 8080;\n"
            "location = /.well-known/jwks.json {\n"
            "default_type application/json;\n"
            "add_header X-Test-Upstream api;\n"
            "add_header X-Test-Uri $request_uri;\n"
            "return 200 '" + json.dumps(JWKS) + "'; }\n"
            "location / { return 401; } }\n", encoding="utf-8",
        )
        dashboard_config = work / "dashboard.conf"
        dashboard_config.write_text(
            "server { listen 8080; default_type text/html;\n"
            "return 200 '<html>synthetic-dashboard</html>'; }\n", encoding="utf-8",
        )

        run("docker", "network", "create", project)
        try:
            for name, alias, fixture in ((api, "api", api_config), (dashboard, "dashboard", dashboard_config)):
                run(
                    "docker", "run", "-d", "--rm", "--name", name, "--network", project,
                    "--network-alias", alias, "-v", str(fixture) + ":/etc/nginx/conf.d/default.conf:ro", image,
                )
            run(
                "docker", "run", "-d", "--rm", "--name", proxy, "--network", project,
                "-p", "127.0.0.1::443", "-e", "ARGOS_DOMAIN=" + DOMAIN,
                "-v", str(ROOT / "nginx" / "templates") + ":/etc/nginx/templates:ro",
                "-v", str(work) + ":/etc/letsencrypt/live:ro", image,
            )
            port = int(run("docker", "port", proxy, "443/tcp").stdout.strip().rsplit(":", 1)[1])
            context = ssl.create_default_context(cafile=str(certs / "fullchain.pem"))

            def request(path):
                connection = http.client.HTTPSConnection("127.0.0.1", port, context=context, timeout=5)
                try:
                    connection.request("GET", path, headers={"Host": DOMAIN})
                    response = connection.getresponse()
                    return response.status, dict(response.getheaders()), response.read()
                finally:
                    connection.close()

            deadline = time.monotonic() + 30
            while True:
                try:
                    request("/")
                    break
                except (OSError, http.client.HTTPException):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.25)
            run("docker", "exec", proxy, "nginx", "-t")
            print("PASS: nginx -t em " + image, flush=True)

            for path in ("/.well-known/jwks.json", "/.well-known/jwks.json?test=synthetic"):
                status, headers, body = request(path)
                require(status == 200, f"JWKS respondeu {status}: {path}")
                require(headers.get("Content-Type", "").split(";")[0] == "application/json",
                        "JWKS nao retornou application/json (possivel fallback da SPA)")
                require(json.loads(body) == JWKS, "JWKS nao veio da API sintetica")
                require(headers.get("X-Test-Upstream") == "api", "Upstream incorreto")
                require(headers.get("X-Test-Uri") == path, "URI ou query alterada pelo proxy")
            print("PASS: JWKS anonimo, JSON e URI/query preservados", flush=True)

            for path in ("/", "/.well-known/other.json", "/.well-known/jwks.json/extra"):
                status, headers, body = request(path)
                require(status == 200 and body == b"<html>synthetic-dashboard</html>",
                        f"Fallback da dashboard alterado: {path}")
            require(request("/api/v1/sessions")[0] == 401, "API sem token deixou de retornar 401")
            for path in ("/api/v1/internal/test", "/metrics", "/prometheus/", "/actuator/prometheus", "/health"):
                require(request(path)[0] == 404, "Rota publica deveria estar bloqueada: " + path)
            print("PASS: fallback, 401 da API e cinco bloqueios publicos", flush=True)

            logs = run("docker", "logs", proxy).stdout.splitlines()
            records = [json.loads(line) for line in logs if line.startswith("{")]
            require(sum(row.get("route") == "api" and row.get("status") == 200 for row in records) == 2,
                    "As duas consultas JWKS nao foram classificadas como api no log JSON")
            print("PASS: JWKS classificado como api no log JSON", flush=True)
        except Exception:
            print(run("docker", "logs", proxy, check=False).stdout, flush=True)
            raise
        finally:
            run("docker", "rm", "-f", *containers, check=False)
            run("docker", "network", "rm", project, check=False)


if __name__ == "__main__":
    main()
