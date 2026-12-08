"""Interface da T38. Execute pelos scripts Bash no ambiente local reservado."""

import argparse
import fcntl
import getpass
import hashlib
import importlib.util
import json
import os
import platform
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timezone

from browser import Dashboard, admin_login
from common import (ACCOUNTS, CONFIG, DEFAULTS, DIR, MODES, PRIVATE, RUN_ID, Blocked, LocalHTTP,
                    config, millis, private_dir, read_private, require, save, scenario, tcp_check)
from identity import Admin, PARTICIPANT, TEACHER, Tokens, load_accounts, new_accounts
from results import (QUEUES, concurrency, dependency_state, epoch, percentiles, persist_events,
                     queue_sample, queue_totals, reconcile, traces, visual)
from service import Service, online_snapshot

ROOT = DIR.parent
SETTINGS = PRIVATE / "monitoring.json"
INPUT = PRIVATE / "execution.json"
ACTIVE = PRIVATE / "lock"
PRESET = "ca7a1060-0000-4000-8000-000000000901"
K6_CONFIG = PRIVATE / "k6.json"


def k6_env():
    # O plano é a única entrada do k6. Omitir proxies, K6_OUT, debug e configurações herdadas.
    return {"PATH": os.environ["PATH"], "K6_NO_USAGE_REPORT": "true",
            "K6_NO_COLOR": "true", "K6_NO_THRESHOLDS": "false"}


def silent(command, **kwargs):
    return subprocess.run(command, check=False, text=True, capture_output=True, timeout=12, **kwargs)


def preflight(cfg, *, browser=True):
    if browser:
        require(importlib.util.find_spec("playwright") and importlib.util.find_spec("cryptography"),
                "Instale Playwright, Chromium e cryptography com os comandos do README.")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            require(os.path.isfile(playwright.chromium.executable_path), "Chromium do Playwright indisponível.")
    require(shutil.which("k6"), "Instale o k6 v2.4.0 conforme o README.")
    version = silent(["k6", "version"], env=k6_env()).stdout.strip()
    require("k6 v2.4.0 " in version, "Use a versão de referência k6 v2.4.0.")
    require(silent(["k6", "run", "--config", str(K6_CONFIG), "--quiet", "tests/vector.js"],
                   cwd=DIR, env=k6_env()).returncode == 0, "Vetor oficial T16 ou validação do plano falhou.")
    http = LocalHTTP([cfg["api"], cfg["keycloak"], cfg["dashboard"], cfg["minio"]])
    tcp_check("PostgreSQL", cfg["postgres_port"])
    tcp_check("AMQP", cfg["amqp_port"])
    for label, address in (
        ("API", cfg["api"] + "/actuator/health"), ("Dashboard", cfg["dashboard"] + "/login"),
        ("MinIO", cfg["minio"] + "/minio/health/ready"),
    ):
        status, _, _ = http.call(address)
        require(status == 200, f"{label} local indisponível (HTTP {status}).")
    verify_dashboard_config(cfg, http)
    issuer = cfg["keycloak"] + "/realms/argos-dev"
    discovery = http.expect("Realm argos-dev", issuer + "/.well-known/openid-configuration")
    require(discovery.get("issuer") == issuer and {"S256"} <= set(discovery.get("code_challenge_methods_supported", [])),
            "O emissor local ou suporte a PKCE S256 diverge.")
    require(discovery.get("token_endpoint") == issuer + "/protocol/openid-connect/token"
            and discovery.get("authorization_endpoint") == issuer + "/protocol/openid-connect/auth",
            "Endpoints OIDC diferem dos locais autorizados.")
    return version


def verify_dashboard_config(cfg, http):
    status, _, raw = http.call(cfg["dashboard"] + "/src/config/env.ts", limit=128 * 1024)
    marker = b"import.meta.env = "
    require(status == 200 and marker in raw, "Inicie o Dashboard em modo Vite de desenvolvimento.")
    just_env = raw.split(marker, 1)[1].decode()
    try:
        published, _ = json.JSONDecoder().raw_decode(just_env)
    except ValueError:
        raise Blocked("Configuração pública da Vite não pôde ser verificada.") from None
    require(isinstance(published, dict) and published.get("VITE_DATA_SOURCE") == "api"
            and published.get("VITE_API_BASE_URL", DEFAULTS["api"]) == cfg["api"]
            and published.get("VITE_KEYCLOAK_URL", DEFAULTS["keycloak"]) == cfg["keycloak"]
            and published.get("VITE_KEYCLOAK_REALM", "argos-dev") == "argos-dev"
            and published.get("VITE_KEYCLOAK_CLIENT_ID", "argos-dashboard") == "argos-dashboard",
            "Configure VITE_DATA_SOURCE=api e revise as origens locais do Dashboard.")


def admin(cfg):
    username = input("Usuário administrador local do Keycloak: ").strip()
    require(username, "Informe um usuário administrador local.")
    password = getpass.getpass("Senha do administrador: ")
    return Admin(cfg, admin_login(cfg, username, password))


def queue_names(mode):
    active = [QUEUES[0]]
    if mode == "LOAD-003":
        active.append(QUEUES[1])
    if mode == "LOAD-004":
        active.extend(QUEUES[2:])
    return active + [name + ".dlq" for name in active]


def prepare(cfg, smoke_only):
    preflight(cfg)
    if SETTINGS.exists():
        settings = read_private(SETTINGS)
    else:
        settings = {"rabbit": {"username": input("Usuário de monitoramento RabbitMQ local: ").strip(),
                               "password": getpass.getpass("Senha RabbitMQ: ")},
                    "metrics_key": getpass.getpass("X-API-Key de métricas da API (Enter para profile local): ")}
    queue_sample(cfg, LocalHTTP([cfg["rabbit"]]), settings["rabbit"], queue_names("smoke"))
    save(SETTINGS, settings)
    state = load_accounts(cfg) if ACCOUNTS.exists() else new_accounts(cfg)
    save(ACCOUNTS, state)
    limit = {TEACHER: 1 if smoke_only else 3, PARTICIPANT: 2 if smoke_only else 150}
    admin(cfg).sync(state, limit)
    tokens = Tokens(cfg)
    for role, count in limit.items():
        account = next(a for a in state["accounts"] if a["role"] == role and "id" in a)
        data, _ = tokens.login(account, 25)
        if role == TEACHER:
            http = LocalHTTP([cfg["api"]])
            http.expect("Catálogo com professor via PKCE", cfg["api"] + "/api/v1/catalog", token=data["access_token"])
        print(f"{count} conta(s) de {role} provisionada(s). PKCE verificado com uma conta.")
    print("Preparação registrada em carga/.local/.")


def cleanup(cfg):
    if not ACCOUNTS.exists():
        print("Nenhuma identidade T38 registrada.")
        return
    state = load_accounts(cfg)
    teachers = {a["id"]: a for a in state["accounts"] if "id" in a and a["role"] == TEACHER}
    service = Service(cfg, Tokens(cfg))
    pending = []
    for path in sorted(PRIVATE.glob("t38-*.json")):
        if not RUN_ID.fullmatch(path.stem):
            continue
        journal = read_private(path)
        require(journal["run_id"] == path.stem and journal["api"] == cfg["api"], "Diário de limpeza incompatível.")
        for registered in journal["sessions"]:
            teacher = teachers.get(registered["teacher_id"])
            require(teacher is not None, "Professor do diário de execução indisponível.")
            service.end_registered(registered | {"teacher": teacher})
        if journal.get("preset_teacher"):
            teacher = teachers[journal["preset_teacher"]]
            preset = journal.get("preset") or service.find_preset(path.stem, teacher)
            if not preset:
                pending.append(path)
                continue
            address = service.api + "/presets/" + preset
            token = service.tokens.teacher(teacher)
            status, _, raw = service.http.call(address, token=token)
            require(status == 404 or (status == 200 and json.loads(raw)["name"] == path.stem),
                    "Preset do diário de execução divergente.")
            if status == 200:
                service.http.expect("Excluir preset T38", address, "DELETE", status=204, token=token)
        pending.append(path)
    admin(cfg).remove(state)
    for path in pending:
        path.unlink()
    for path in (ACCOUNTS, INPUT, SETTINGS):
        path.unlink(missing_ok=True)
    print("Sessões T38 encerradas, presets temporários e contas sintéticas limpos. Resultados locais preservados.")


class Monitor(threading.Thread):
    def __init__(self, cfg, settings, names, mode):
        super().__init__(daemon=True)
        self.cfg, self.settings, self.names, self.mode = cfg, settings, names, mode
        self.stop = threading.Event()
        self.samples, self.metrics = [], []
        self.errors = Counter()
        enabled = ["api"] + (["evidence"] if mode == "LOAD-003" else [])
        self.enabled = enabled + (["report"] if mode == "LOAD-004" else [])
        self.http = LocalHTTP([cfg[key] for key in self.enabled + ["rabbit", "prometheus", "grafana"]])

    def queue(self):
        sample = queue_sample(self.cfg, self.http, self.settings["rabbit"], self.names)
        self.samples.append(sample)
        return sample

    def observe_metrics(self):
        self.metrics.append(dependency_state(self.cfg, self.http, self.settings, self.enabled))

    def run(self):
        next_metrics = time.monotonic()
        while not self.stop.is_set():
            try:
                self.queue()
            except Exception:
                self.errors["rabbit"] += 1
            if time.monotonic() >= next_metrics:
                try:
                    self.observe_metrics()
                except Exception:
                    self.errors["scrape"] += 1
                next_metrics = time.monotonic() + 5
            self.stop.wait(0.4 if self.mode == "LOAD-003" else 1)

    def drain(self, baseline, *, excluded=()):
        end = time.monotonic() + 60
        stable = 0
        while time.monotonic() < end:
            sample = self.queue()["queues"]
            empty = all(row["ready"] + row["unacked"] == (
                baseline[name]["ready"] + baseline[name]["unacked"] if name.endswith(".dlq") else 0
            ) for name, row in sample.items() if name not in excluded)
            stable = stable + 1 if empty else 0
            if stable >= 3:
                return True
            time.sleep(1)
        return False


class Presence(threading.Thread):
    def __init__(self, sessions, clients, service, plan):
        super().__init__(daemon=True)
        self.sessions, self.clients, self.service, self.plan = sessions, clients, service, plan
        self.stop = threading.Event()
        self.steady, self.selected, self.errors = [], {}, 0
        self.wanted = {i for i in range(0, len(clients), plan["members"])} if plan["mode"] == "LOAD-002" else set()

    def run(self):
        begin = self.plan["start"]
        end = begin + self.plan["seconds"] * 1000
        while not self.stop.is_set():
            now = millis()
            if now < begin + 5000:
                self.stop.wait(0.20)
                continue
            try:
                counts, rows = online_snapshot(self.sessions, self.clients, self.service)
                if now < end - 5000:
                    self.steady.append({"at": now, "online": counts})
                for i in self.wanted:
                    row = rows.get(i)
                    if not row or now < end - 6000:
                        continue
                    entry = self.selected.setdefault(i, {})
                    if row["status"] == "online" and "offline" not in entry:
                        entry["online"] = row
                    if row["status"] == "offline" and now >= end:
                        entry.setdefault("offline", row)
            except Exception:
                self.errors += 1
            if now > end and not self.wanted:
                break
            interval = 0.30 if self.wanted and now >= end - 8000 else min(10, self.plan["seconds"] / 5)
            self.stop.wait(interval)


def run_k6(plan, target):
    save(INPUT, plan)
    process = subprocess.Popen(
        ["k6", "run", "--config", str(K6_CONFIG), "--quiet", "--log-format", "raw",
         "--summary-export", str(target.with_suffix(".summary.json")),
         "--console-output", str(target), str(DIR / "workload.js")],
        env=k6_env() | {"T38_INPUT": str(INPUT)}, cwd=DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        return process.wait(timeout=plan["seconds"] + 100 if plan["phase"] == "clients" else 60)
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        INPUT.unlink(missing_ok=True)


def versions():
    names = ("infra", "backend", "dashboard", "client", "evidence", "report")
    result = {}
    for name in names:
        checkout = ROOT.parent / ("argos-" + name)
        if shutil.which("git") and checkout.is_dir():
            revision = silent(["git", "-C", str(checkout), "rev-parse", "HEAD"])
            branch = silent(["git", "-C", str(checkout), "branch", "--show-current"])
            changes = silent(["git", "-C", str(checkout), "status", "--porcelain"])
            result[name] = {"commit": revision.stdout.strip() if revision.returncode == 0 else None,
                            "branch": branch.stdout.strip(), "dirty": bool(changes.stdout)}
    return result


def metadata():
    mem_bytes = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    cpu_model = next((line.split(":", 1)[1].strip() for line in open("/proc/cpuinfo")
                      if line.startswith("model name")), platform.machine())
    return {"kernel": platform.release(), "architecture": platform.machine(),
            "cpu_threads": os.cpu_count(), "cpu_model": cpu_model, "ram_bytes": mem_bytes}


def tool_versions():
    result = {"python": platform.python_version()}
    for tool, flag in (("java", "-version"), ("node", "--version"), ("rustc", "--version")):
        if shutil.which(tool):
            try:
                command = silent([tool, flag], env=k6_env())
                text = (command.stdout.strip() or command.stderr.strip()).splitlines()
                if command.returncode == 0 and text:
                    result[tool] = text[0]
            except (OSError, subprocess.TimeoutExpired):
                continue
    return result


def compose_metadata():
    if not shutil.which("docker"):
        return {}
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "")}
    try:
        command = ["docker", "--host", "unix:///var/run/docker.sock", "compose", "--env-file", ".env",
                   "-f", "compose.yaml", "-f", "compose.override.yaml", "--profile", "observabilidade"]
        info = silent(command + ["ps", "--format", "json"], cwd=ROOT, env=env)
        if info.returncode != 0:
            return {"note": "Socket local do Docker indisponível."}
        services = {"postgres", "rabbitmq", "minio", "keycloak", "prometheus", "grafana"}
        lines = [json.loads(line) for line in info.stdout.splitlines() if line.strip()]
        rows = lines[0] if len(lines) == 1 and isinstance(lines[0], list) else lines
        return {row["Service"]: {"image": row["Image"], "state": row["State"], "health": row["Health"]}
                for row in rows if row["Service"] in services}
    except (OSError, subprocess.TimeoutExpired, KeyError, ValueError):
        return {"note": "Metadados do Compose local indisponíveis."}


def consolidate(*, write=True):
    latest = {}
    for folder in sorted((DIR / "resultados").iterdir()):
        if not RUN_ID.fullmatch(folder.name) or not (folder / "resultado.json").is_file():
            continue
        row = read_private(folder / "resultado.json")
        latest[row["mode"]] = {"run": row["run"], "outcome": row["outcome"],
                               "criteria": row["criteria"], "parameters": row["parameters"]}
    official = [latest.get(case, {"outcome": "A EXECUTAR", "criteria": {}}) for case in ("LOAD-001", "LOAD-002")]
    evidence = ("participantes_e_janela", "integridade")
    capacity = ("A EXECUTAR" if any(row["outcome"] == "A EXECUTAR" for row in official) else
                "PASS" if all(row["criteria"].get(key) == "PASS" for row in official for key in evidence) else
                "FAIL" if any(row["criteria"].get(key) == "FAIL" for row in official for key in evidence) else "BLOCKED")
    nfr19 = [case for case, row in latest.items() if case != "smoke" and row["criteria"].get("NFR-19") == "PASS"]
    result = {
        "cases": {case: latest.get(case, {"outcome": "A EXECUTAR"}) for case in MODES},
        "NFR-19": {"status": "PASS" if nfr19 else ("BLOCKED" if any(key != "smoke" for key in latest) else "A EXECUTAR"),
                   "cases": nfr19},
        "NFR-30": {"status": capacity, "cases": ["LOAD-001", "LOAD-002"]},
    }
    if write:
        save(DIR / "resultados" / "t42.json", result)
    return result


def probe_health(cfg, http, mode):
    evidence = False
    if mode == "LOAD-003":
        status, _, _ = http.call(cfg["evidence"] + "/health")
        evidence = status == 200
    if mode == "LOAD-004":
        status, _, _ = http.call(cfg["report"] + "/actuator/health")
        require(status == 200, f"T27/T48: Serviço de Relatórios indisponível (HTTP {status}).")
    return evidence


def report_results(sent, session, service):
    valid = [row for row in sent if row["status"] == 202 and row["id"] and row["association"]]
    observed = {}
    terminal = {}
    deadline = time.monotonic() + 300
    pending = {row["id"]: row for row in valid}
    while pending and time.monotonic() < deadline:
        for report_id, row in list(pending.items()):
            if time.monotonic() >= deadline:
                break
            try:
                report = service.report_health(report_id, session["teacher"])
            except Blocked:
                observed.setdefault(report_id, set()).add("consultation_error")
                continue
            status = report["status"]
            observed.setdefault(report_id, set()).add(status)
            if status not in ("ready", "failed"):
                continue
            requested_at, generated_at = epoch(report.get("requested_at")), epoch(report.get("generated_at"))
            terminal[report_id] = {"type": row["type"], "target": row["target"], "status": status,
                                   "association": report["session_id"] == session["id"]
                                   and report["type"] == row["type"]
                                   and report.get("participation_id") == row["target"],
                                   "requested_at": requested_at, "generated_at": generated_at,
                                   "duration_ms": generated_at - requested_at if requested_at and generated_at else None,
                                   "pages": report.get("pages"), "sha256": report.get("sha256")}
            del pending[report_id]
        if pending:
            time.sleep(1)

    def download_report(report_id, item):
        status, headers, body = service.download("/reports/" + report_id + "/download", session["teacher"])
        digest = hashlib.sha256(body).hexdigest()
        return {"bytes": len(body), "http": status,
                "valid": (status == 200 and headers.get("Content-Type", "").startswith("application/pdf")
                          and body.startswith(b"%PDF-") and b"%%EOF" in body[-1024:]
                          and digest == item["sha256"] and isinstance(item["pages"], int) and item["pages"] > 0)}

    download_end = time.monotonic() + 120
    for report_id, item in terminal.items():
        item["states"] = sorted(observed[report_id])
        if item["status"] == "ready" and time.monotonic() < download_end:
            item.update(download_report(report_id, item))
    return {"requests": sent, "concurrency": concurrency(sent), "accepted": len(valid),
            "pending": sorted(pending), "terminal": terminal,
            "duration_ms": percentiles([row["duration_ms"] for row in terminal.values() if row["duration_ms"] is not None]),
            "size_bytes": percentiles([row["bytes"] for row in terminal.values() if "bytes" in row])}


def status(value):
    return "PASS" if value else "FAIL"


def evaluate(mode, plan, result, rows, clients, sessions, persisted, dashboard, presence, service, evidence_up):
    criteria = result["criteria"]
    recon, generated, acks = reconcile(rows, clients, persisted, plan)
    result["reconciliation"] = recon
    data = dashboard.result if dashboard else {"events": {}, "disconnected": {}, "online": set(),
                                               "probes": [], "violations": [], "stream_http": {}, "snapshot_http": {}}
    result["dashboard"] = {"latency_ms": visual(generated, acks, data["events"], persisted), "online_observed": len(data["online"]),
                           "streams": data["stream_http"], "snapshots": data["snapshot_http"],
                           "blocked_requests": len(data["violations"]), "chromium": data.get("chromium"),
                           "error": dashboard.error if dashboard else "Observador não iniciado."}
    latency = result["dashboard"]["latency_ms"]
    observed = not (result["dashboard"]["error"] or data["violations"]) and (
        len(data["stream_http"]) == len(sessions) and len(data["snapshot_http"]) == len(sessions))
    done = {row["index"]: row for row in rows if row["kind"] == "client_done"}
    steady = presence.steady if presence else []
    result["client_counts"] = {"distinct": len({c["subject"] for c in clients}), "completed": len(done),
                               "sustained_online": steady, "heartbeat_errors": sum(
                                   row["kind"] == "operation_error" and row["op"] == "heartbeat" for row in rows),
                               "state_query_errors": presence.errors if presence else 0, "per_client": list(done.values())}
    end = plan["start"] + plan["seconds"] * 1000
    all_clients = len(done) == plan["groups"] * plan["members"]
    effective = all_clients and all(
        c["primed"] and c["at"] >= end and c["first"] and c["first"] <= plan["start"] + 5000
        and c["last"] and c["last"] >= end - 5000 and c["maxGap"] <= 5000 and not c["heartbeatMissed"]
        and c["heartbeats"] == c["plannedHeartbeats"] for c in done.values())
    state_verified = bool(steady) and presence.errors == 0 and all(
        point["online"] == [plan["members"]] * plan["groups"] for point in steady)
    criteria["participantes_e_janela"] = status(effective and state_verified)
    criteria["integridade"] = status(
        recon["planned"] == recon["generated"] == recon["persisted"] == recon["accepted"]
        and not recon["unexpected_or_misassociated"])
    proof = [key for row in rows if row["kind"] == "async_probe" and row["started"] >= row["acknowledged"]
             for key in row["absent"] if key in persisted and key in acks]
    criteria["NFR-19"] = "PASS" if proof else "BLOCKED"
    result["async_acceptance"] = {"confirmed_before_visible_persistence": sorted(set(proof)),
                                  "note": "202 antecedeu consulta que ainda não via o evento; persistência conferida ao final."}
    criteria["Dashboard_real"] = "PASS" if observed else "BLOCKED"

    if mode in ("LOAD-001", "smoke"):
        if not observed or not latency["count"] or latency["invalid_clock"]:
            criteria["latencia_visual"] = "BLOCKED"
        else:
            criteria["latencia_visual"] = status(not latency["unseen"] and
                                                  (mode == "smoke" or latency["p95"] <= 2000))

    if mode == "LOAD-002":
        durations = dropout(presence, rows, clients, data["disconnected"])
        result["disconnect"] = durations
        outcomes = [row["backend"] for row in durations]
        criteria["desconexao_15s"] = "FAIL" if "FAIL" in outcomes else (
            "PASS" if len(outcomes) == 3 and set(outcomes) == {"PASS"} else "BLOCKED")
        criteria["desconexao_visual"] = ("BLOCKED" if not observed else status(
            len(durations) == 3 and all(row["visual_ms"] is not None for row in durations)))

    if mode == "LOAD-003":
        alerts = {key: event for key, event in generated.items() if event.get("evidence")}
        result["alerts"] = {"count": len(alerts), "dispatch_spread_ms": (
            max(row["sent"] for row in alerts.values()) - min(row["sent"] for row in alerts.values()) if alerts else None)}
        valid_alerts = {key for key in alerts if persisted.get(key, {}).get("classification") == "alert"
                        and persisted[key].get("blacklist_item") == plan["catalog"]["name"]
                        and not persisted[key].get("classification_divergence")}
        criteria["alertas"] = status(len(valid_alerts) == plan["members"] and
                                     len({alerts[key]["index"] for key in valid_alerts}) == plan["members"])
        if mode == "LOAD-003":
            criteria["pico"] = status(len(alerts) == plan["members"] and
                                      all(row["sent"] >= plan["start"] for row in alerts.values()) and
                                      result["alerts"]["dispatch_spread_ms"] <= 1000)
        uploaded = {row["id"] for row in rows if row["kind"] == "upload" and row["ok"]}
        result["uploads"] = {"accepted": len(uploaded), "attempts": sum(row["kind"] == "upload" for row in rows)}
        if not evidence_up:
            criteria["evidencias"] = "BLOCKED"
        else:
            valid = verify_evidence(alerts, uploaded, persisted, sessions[0], service)
            result["uploads"]["verified"] = len(valid)
            criteria["evidencias"] = status(len(valid) == plan["members"])

    if mode == "LOAD-004" and "reports" in result:
        report = result["reports"]
        terminal = report["terminal"]
        criteria["51_relatorios"] = status(
            report["concurrency"]["count"] == report["accepted"] == len(terminal) == 51
            and report["concurrency"]["max_in_flight"] > 1
            and Counter(row["type"] for row in terminal.values()) == {"individual": 50, "general": 1}
            and len({row["target"] for row in terminal.values()}) == 51
            and all(row["status"] == "ready" and row["association"] and row.get("valid") for row in terminal.values()))
        criteria["geracao_assincrona"] = status(
            len(terminal) == 51 and all(row["pending"] for row in report["requests"]) and
            all(row.get("duration_ms") is not None and row["duration_ms"] >= 0 for row in terminal.values()))
        sent = [row["sent"] for row in report["requests"]]
        finished = [row["generated_at"] for row in terminal.values() if row["generated_at"] is not None]
        probes = [point for point in data["probes"] if sent and finished and point["at"] <= max(finished)
                  and point["at"] + point["ms"] >= min(sent)]
        result["dashboard"]["report_probes"] = {"duration_ms": percentiles([point["ms"] for point in probes]),
                                                "failures": sum(not point["ok"] for point in probes)}
        criteria["Dashboard_durante_relatorios"] = ("BLOCKED" if not observed or not probes else
                                                      status(all(point["ok"] for point in probes)))


def dropout(presence, rows, clients, visible):
    if not presence:
        return []
    last = {}
    for observation in rows:
        if observation["kind"] == "heartbeat_sample":
            last[observation["index"]] = observation["server"]
    output = []
    for i in sorted(presence.wanted):
        state = presence.selected.get(i, {})
        offline, online = state.get("offline"), state.get("online")
        reference = epoch(offline["last_seen"]) if offline else last.get(i)
        upper = offline["ended"] - reference if reference and offline else None
        lower = online["started"] - reference if reference and online else None
        if upper is not None and 0 <= upper <= 15_000:
            outcome = "PASS"
        elif lower is not None and lower > 15_000:
            outcome = "FAIL"
        else:
            outcome = "BLOCKED"
        view = next((at for at in visible.get(clients[i]["host"], []) if reference and at >= reference), None)
        output.append({"index": i, "last_heartbeat_ms": reference, "backend_lower_ms": lower,
                       "backend_upper_ms": upper, "backend": outcome,
                       "visual_ms": view - reference if view and reference and view >= reference else None})
    return output


def verify_evidence(alerts, uploaded, persisted, session, service):
    verified = set()
    until = time.monotonic() + 90
    for key, event in alerts.items():
        if time.monotonic() >= until:
            break
        evidence = persisted.get(key, {}).get("evidence") or {}
        eid, sha = event["evidence"], event["sha256"]
        if eid not in uploaded or evidence.get("id") != eid or evidence.get("status") not in ("received", "received_late") or evidence.get("sha256") != sha:
            continue
        code, headers, content = service.download("/evidence/" + eid + "/content", session["teacher"])
        if code == 200 and headers.get("Content-Type", "").startswith("image/jpeg") and hashlib.sha256(content).hexdigest() == sha:
            verified.add(eid)
    return verified


def execution(cfg, mode):
    launched = datetime.now(timezone.utc).strftime("%Y%m%dt%H%M%S")
    run_id = f"t38-{launched}-{secrets.token_hex(4)}"
    folder = DIR / "resultados" / run_id
    private_dir(folder)
    plan = scenario(cfg, mode)
    result = {"run": run_id, "mode": mode, "outcome": "BLOCKED", "parameters": plan.copy(),
              "criteria": {}, "messages": [], "worktrees": versions(), "hardware": metadata(),
              "tools_on_host": tool_versions(), "origins": {key: value for key, value in cfg.items()
                                                          if key in DEFAULTS and isinstance(value, str)}}
    state = {"run_id": run_id, "api": cfg["api"], "sessions": []}
    sessions, clients, stored, rows = [], [], {}, []
    dashboard = presence = monitor = service = None
    evidence_up = interrupted = False
    load_end = millis()
    print(f"T38 {mode}. Resultados em carga/resultados/{run_id}/", flush=True)

    try:
        result["k6"] = preflight(cfg)
        settings = read_private(SETTINGS)
        names = queue_names(mode)
        monitor = Monitor(cfg, settings, names, mode)
        baseline = monitor.queue()["queues"]
        evidence_up = probe_health(cfg, LocalHTTP([cfg["evidence"], cfg["report"]]), mode)
        excluded_queues = ()
        if mode == "LOAD-003":
            if not evidence_up:
                result["messages"].append("T22 bloqueada: serviço de Evidências sem health 200.")
            if not (baseline[QUEUES[1]]["consumers"] or 0):
                result["messages"].append("T23 bloqueada: fila de recebimentos de evidências sem consumidor.")
                evidence_up = False
            if not evidence_up:
                excluded_queues = (QUEUES[1], QUEUES[1] + ".dlq")
        for queue in names:
            if not queue.endswith(".dlq") and queue not in excluded_queues:
                item = baseline[queue]
                require(not item["ready"] and not item["unacked"], f"Fila {queue} contém mensagens anteriores à T38.")
                require((item["consumers"] or 0) > 0, f"Consumidor indisponível na fila {queue}.")
        accounts = load_accounts(cfg)["accounts"]
        teachers = [a for a in accounts if a["role"] == TEACHER and "id" in a][:plan["groups"]]
        participants = [a for a in accounts if a["role"] == PARTICIPANT and "id" in a][:plan["groups"] * plan["members"]]
        require(len(teachers) == plan["groups"] and len(participants) == plan["groups"] * plan["members"],
                "Contas insuficientes. Execute carga/prepare.sh com o perfil adequado.")
        require(len({a["id"] for a in teachers + participants}) == len(teachers + participants)
                and len({a["matricula"] for a in teachers + participants}) == len(teachers + participants),
                "Identidades ou matrículas repetidas.")
        tokens = Tokens(cfg)
        participant_tokens = tokens.participants(participants, plan["seconds"] + 600)
        service = Service(cfg, tokens)
        if mode == "LOAD-003":
            state["preset_teacher"] = teachers[0]["id"]
            save(PRIVATE / (run_id + ".json"), state)
            preset, catalog = service.catalog_preset(run_id, teachers[0])
            state["preset"] = preset
            save(PRIVATE / (run_id + ".json"), state)
            plan["catalog"] = catalog
        else:
            preset = PRESET
        for teacher in teachers:
            sessions.append(service.create(state, teacher, preset))
        clients = service.enroll_all(run_id, sessions, participants, participant_tokens, plan["members"])
        dashboard = Dashboard(cfg, sessions, mode)
        dashboard.start()
        require(dashboard.ready.wait(90), "Abertura do Dashboard não concluiu no prazo.")
        if dashboard.error:
            result["messages"].append(dashboard.error)
        for session in sessions:
            service.teacher(session, "/start", "POST")

        monitor.start()
        plan.update(start=millis() + 8000, phase="clients", api=cfg["api"],
                    evidence=cfg["evidence"] if evidence_up else None,
                    clients=clients, sessions=[s["id"] for s in sessions],
                    probeToken=tokens.teacher(teachers[0], 40))
        result["parameters"]["started_at_epoch_ms"] = plan["start"]
        presence = Presence(sessions, clients, service, plan)
        presence.start()
        result["k6_clients_exit"] = run_k6(plan, folder / "clients.ndjson")
        load_end = millis()
        presence.stop.set()
        presence.join(9)
        for session in sessions:
            service.end(session)
        if mode == "LOAD-004":
            require(result["k6_clients_exit"] == 0, "k6 interrompido na preparação da massa de relatórios.")
            require(monitor.drain(baseline), "Filas da massa de monitoramento ainda têm resíduo.")
            stored = persist_events(sessions, service, time.monotonic() + 40)
            rows = traces(folder / "clients.ndjson")
            evaluate(mode, plan, result, rows, clients, sessions, stored, dashboard, presence, service, evidence_up)
            require(all(result["criteria"].get(key) == "PASS" for key in ("participantes_e_janela", "integridade")),
                    "Massa de relatórios sem os 50 participantes e eventos reconciliados.")
            dashboard.probe_reports.set()
            report_plan = plan | {"start": millis() + 6000, "phase": "reports", "probeToken": tokens.teacher(teachers[0], 35)}
            result["k6_reports_exit"] = run_k6(report_plan, folder / "reports.ndjson")
            sent = [row for row in traces(folder / "reports.ndjson") if row["kind"] == "report_request"]
            result["reports"] = report_results(sent, sessions[0], service)
            dashboard.probe_reports.clear()
            load_end = max((row["acknowledged"] for row in sent), default=millis())

        result["criteria"]["filas"] = status(monitor.drain(baseline, excluded=excluded_queues))
        stored = persist_events(sessions, service, time.monotonic() + 90)
    except KeyboardInterrupt:
        result["messages"].append("Execução interrompida. Evidências parciais preservadas.")
        interrupted = True
    except (Blocked, FileNotFoundError) as error:
        result["messages"].append(str(error) if isinstance(error, Blocked) else
                                  "Configuração privada ou ferramenta ausente. Confira o README.")
    except Exception as error:
        result["messages"].append(f"Falha de execução ({type(error).__name__}).")
    finally:
        for worker in (dashboard, presence, monitor):
            if worker and worker.ident:
                worker.stop.set()
                worker.join(12)
        if monitor:
            result["queues"] = queue_totals(monitor.samples, load_end)
            result["monitor_errors"] = dict(monitor.errors)
            result["service_metrics"] = monitor.metrics
            if monitor.samples:
                save(folder / "queues.json", monitor.samples)
        for session in sessions:
            try:
                service.end(session)
            except Exception:
                result["messages"].append("Sessão T38 pendente de encerramento. Execute carga/cleanup.sh.")
        if clients and "start" in plan:
            try:
                if not stored:
                    try:
                        stored = persist_events(sessions, service, time.monotonic() + 25)
                    except Blocked as error:
                        result["messages"].append(str(error))
                rows = traces(folder / "clients.ndjson")
                evaluate(mode, plan, result, rows, clients, sessions, stored, dashboard, presence, service, evidence_up)
            except Exception as error:
                result["messages"].append(f"Reconciliação incompleta ({type(error).__name__}).")
        if mode == "LOAD-004" and "reports" not in result:
            result["criteria"].setdefault("51_relatorios", "BLOCKED")
            dispatched = traces(folder / "reports.ndjson")
            if dispatched:
                result["reports_partial"] = dispatched
        blocking_messages = bool(result["messages"])
        if result["criteria"].get("NFR-19") == "BLOCKED":
            result["messages"].append("A amostra após o HTTP 202 não registrou evento ainda ausente da API de consulta.")
        required = {k: v for k, v in result["criteria"].items() if k != "NFR-19"}
        if interrupted or blocking_messages or "BLOCKED" in required.values():
            result["outcome"] = "BLOCKED"
        elif "FAIL" in required.values():
            result["outcome"] = "FAIL"
        elif (required and result.get("k6_clients_exit") == 0 and (mode != "LOAD-004" or result.get("k6_reports_exit") == 0)
              and required.get("filas") == "PASS"):
            result["outcome"] = "PASS"
        result["sessions"] = [{"id": s["id"], "count": sum(c["session"] == s["id"] for c in clients)} for s in sessions]
        result["throughput"] = {
            "planned_events_per_second": round(result.get("reconciliation", {}).get("planned", 0) / plan["seconds"], 3),
            "accepted_events_per_second_nominal_window": round(
                result.get("reconciliation", {}).get("accepted", 0) / plan["seconds"], 3),
        }
        result["compose"] = compose_metadata()
        result["operations"] = dict(Counter(f'{row["op"]}:{row["status"]}' for row in rows if row["kind"] == "operation_error"))
        save(folder / "resultado.json", result)
        consolidate()
        print(f"{mode} {result['outcome']} — carga/resultados/{run_id}/resultado.json")
        for message in result["messages"]:
            print(message, file=sys.stderr)
    return 0 if result["outcome"] == "PASS" else 1


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("--init-config", action="store_true")
    prep.add_argument("--smoke", action="store_true")
    run = commands.add_parser("run")
    run.add_argument("mode", choices=MODES)
    commands.add_parser("cleanup")
    commands.add_parser("summary")
    args = parser.parse_args()
    os.umask(0o077)
    if args.command == "summary":
        print(json.dumps(consolidate(write=False), ensure_ascii=False, indent=2))
        return 0
    private_dir(PRIVATE)
    with ACTIVE.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Blocked("Outra operação T38 está em execução.") from None
        if args.command == "prepare" and args.init_config:
            if not CONFIG.exists():
                save(CONFIG, DEFAULTS)
            print("Revise carga/.local/config.json e confirme reserved=true quando o ambiente estiver reservado.")
            return 0
        require(CONFIG.exists(), "Execute bash carga/prepare.sh --init-config primeiro.")
        cfg = config(read_private(CONFIG))
        save(K6_CONFIG, {})
        if args.command == "prepare":
            prepare(cfg, args.smoke)
        elif args.command == "cleanup":
            cleanup(cfg)
        else:
            return execution(cfg, args.mode)
    return 0


def cancelled(number, frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, cancelled)
    try:
        sys.exit(main())
    except Blocked as error:
        sys.exit(f"BLOCKED — {error}")
    except KeyboardInterrupt:
        sys.exit("BLOCKED — Operação interrompida.")
    except Exception as error:
        sys.exit(f"BLOCKED — Falha de preparação ou configuração ({type(error).__name__}).")
