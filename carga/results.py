"""Evidência por sessão, métricas e critérios de aceitação da T38."""

import collections
import json
import math
import re
import time
from datetime import datetime

from common import UUID, Blocked, basic, identifier, millis, require

QUEUES = ("api.eventos.processar", "api.evidencias.recebidas",
          "api.relatorios.gerar", "api.relatorios.concluidos")


def epoch(value):
    try:
        return round(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1000)
    except (AttributeError, TypeError, ValueError):
        return None


def percentiles(samples):
    values = sorted(samples)
    if not values:
        return {"count": 0}
    return {"count": len(values), "max": values[-1]} | {
        f"p{p}": values[math.ceil(len(values) * p / 100) - 1] for p in (50, 95, 99)
    }


TRACE_FIELDS = {
    "event_send": {"index", "sent", "attempt", "rows"},
    "event_ack": {"index", "ids", "attempt", "acknowledged", "status", "accepted", "received"},
    "async_probe": {"started", "checked", "acknowledged", "absent"},
    "operation_error": {"op", "status"},
    "upload": {"index", "id", "status", "attempt", "ok"},
    "heartbeat_sample": {"index", "server", "at"},
    "client_done": {"index", "plannedHeartbeats", "heartbeats", "planned", "slotsMissed",
                    "heartbeatMissed", "maxGap", "first", "last", "primed", "at", "sustainedEnd"},
    "report_request": {"index", "type", "target", "sent", "acknowledged", "status", "id", "association", "pending"},
}
EVENT_FIELDS = {"id", "sequence", "type", "classification", "evidence", "sha256"}
TEXT_FIELDS = {"op": {"heartbeat", "report_barrier"},
               "type": {"window_focus_changed", "process_started", "individual", "general"},
               "classification": {"record", "alert"}}


def audit_value(key, value):
    if key in ("id", "target", "evidence"):
        return value is None or isinstance(value, str) and UUID.fullmatch(value)
    if key == "sha256":
        return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)
    if key in ("ids", "absent"):
        return isinstance(value, list) and len(value) <= 5 and all(isinstance(x, str) and UUID.fullmatch(x) for x in value)
    if key in TEXT_FIELDS:
        return isinstance(value, str) and value in TEXT_FIELDS[key]
    return value is None or type(value) in (int, bool)


def sanitize_trace(row):
    if not isinstance(row, dict) or not isinstance(row.get("kind"), str):
        return None
    kind = row["kind"]
    fields = TRACE_FIELDS.get(kind)
    if fields is None or not fields <= row.keys():
        return None
    filtered = {"kind": kind}
    for key in fields:
        value = row[key]
        if key == "rows":
            if not isinstance(value, list) or not 1 <= len(value) <= 5:
                return None
            items = []
            for item in value:
                if not isinstance(item, dict) or not {"id", "sequence", "type", "classification"} <= item.keys():
                    return None
                event = {field: item[field] for field in EVENT_FIELDS & item.keys()}
                if not all(audit_value(field, val) for field, val in event.items()):
                    return None
                items.append(event)
            filtered[key] = items
        elif audit_value(key, value):
            filtered[key] = value
        else:
            return None
    return filtered


def traces(path):
    if not path.exists():
        return []
    result = []
    with path.open() as rows:
        for line in rows:
            try:
                row = sanitize_trace(json.loads(line))
            except ValueError:
                continue
            if row:
                result.append(row)
    return result

def reconcile(rows, clients, persisted, end):
    generated, accepted, rejected = {}, set(), set()
    acks, submitted, retries, duplicate_ack = {}, 0, 0, 0
    for row in rows:
        if row["kind"] == "event_send":
            c = clients[row["index"]]
            for event in row["rows"]:
                event_id = identifier(event["id"])
                generated.setdefault(event_id, event | {
                    "index": row["index"], "sent": row["sent"], "session": c["session"],
                    "connection": c["connection"], "participation": c["participation"]})
                submitted += 1
                retries += row["attempt"] > 1
        elif row["kind"] == "event_ack":
            for key in row["ids"]:
                if row["accepted"]:
                    duplicate_ack += key in accepted
                    accepted.add(key)
                    acks.setdefault(key, row)
                elif row["status"] >= 400:
                    rejected.add(key)
    matched, wrong = set(), set()
    for key, value in persisted.items():
        expected = generated.get(key)
        if expected and all(value.get(field) == expected[field] for field in ("session", "sequence", "type")) and (
            value.get("connection_id"), value.get("participation_id"), value.get("origin")
        ) == (expected["connection"], expected["participation"], "client"):
            matched.add(key)
        elif value.get("origin") == "client" or expected:
            wrong.add(key)

    planned = 0
    for i in range(len(clients)):
        if end["mode"] == "LOAD-003":
            planned += 1
        else:
            period = end["batch_seconds"] * 1000
            duration = end["seconds"] * 1000
            offset = i * min(period, duration) // len(clients)
            planned += math.ceil((duration - offset) / period) * end["events_per_batch"]
    totals = {"planned": planned, "generated": len(generated), "submissions": submitted,
              "accepted": len(accepted), "rejected": len(rejected), "retries": retries,
              "duplicate_ack": duplicate_ack, "persisted": len(matched),
              "not_reconciled": sorted(set(generated) - matched),
              "accepted_missing": sorted(accepted - matched), "persisted_without_ack": sorted(matched - accepted),
              "unexpected_or_misassociated": sorted(wrong)}
    return totals, generated, acks


def visual(generated, acks, samples, persisted=None):
    durations, missing, clocks = [], [], []
    fallback = 0
    persisted = persisted or {}
    for key, event in generated.items():
        view = samples.get(key)
        if view is None:
            missing.append(key)
            continue
        start = epoch(persisted.get(key, {}).get("received_at")) or acks.get(key, {}).get("received")
        if start is None:
            start = event["sent"]
            fallback += 1
        if view < start:
            clocks.append(key)
            continue
        durations.append(view - start)
    return percentiles(durations) | {"unseen": sorted(missing), "invalid_clock": sorted(clocks), "from_send": fallback,
        "method": "API received_at ou início do envio até segunda requestAnimationFrame após alteração do DOM"}


def concurrency(rows):
    if not rows:
        return {"count": 0}
    now = maximum = 0
    for _, change in sorted((at, delta) for row in rows for at, delta in
                            ((row["sent"], 1), (max(row["sent"] + 1, row["acknowledged"]), -1))):
        now += change
        maximum = max(maximum, now)
    return {"count": len(rows), "dispatch_spread_ms": max(r["sent"] for r in rows) - min(r["sent"] for r in rows),
            "max_in_flight": maximum}


def queue_sample(cfg, http, rabbit, queue_names):
    fields = {}
    for queue in queue_names:
        raw = http.expect("RabbitMQ (" + queue + ")", cfg["rabbit"] + "/api/queues/%2F/" + queue,
                          headers=basic(rabbit), timeout=2)
        require(all(isinstance(raw.get(k), int) for k in ("messages_ready", "messages_unacknowledged")),
                "RabbitMQ não retornou contadores da fila.")
        fields[queue] = {"ready": raw["messages_ready"], "unacked": raw["messages_unacknowledged"],
                         "consumers": raw.get("consumers")}
    return {"at": millis(), "queues": fields}


def queue_totals(samples, load_end):
    if not samples:
        return {}
    samples = sorted(samples, key=lambda row: row["at"])
    first, last = samples[0], samples[-1]
    out = {}
    for kind, baseline in first["queues"].items():
        points = [(row["at"], row["queues"][kind]) for row in samples]
        after = [(at, item) for at, item in points if at >= load_end]
        nonempty = [at for at, item in after if item["ready"] + item["unacked"]]
        drained = next((at for at, item in after if at > max(nonempty, default=load_end - 1)
                        and item["ready"] + item["unacked"] == 0), None)
        out[kind] = {"peak": max(item["ready"] + item["unacked"] for _, item in points),
                     "peak_ready": max(item["ready"] for _, item in points),
                     "peak_unacked": max(item["unacked"] for _, item in points),
                     "baseline": baseline, "final": last["queues"][kind],
                     "drain_upper_ms": drained - load_end if drained is not None else None}
    return out


METRIC = re.compile(r"^([a-zA-Z_:][a-zA-Z0-9_:]*)(?:\{[^\n]*\})?\s+([-+\d.eE]+)(?:\s+\d+)?$")
METRIC_PREFIXES = ("process_cpu", "process_resident", "jvm_memory_used_bytes", "system_cpu_usage",
                   "http_server_requests_seconds", "argos_events_", "argos_event_", "argos_report_",
                   "argos_reports_", "argos_evidence_")


def metrics_text(text):
    values = collections.defaultdict(list)
    for line in text.splitlines():
        if not line.startswith(METRIC_PREFIXES):
            continue
        match = METRIC.fullmatch(line)
        if match:
            value = float(match[2])
            if math.isfinite(value):
                values[match[1]].append(value)
    return {key: max(items) if key.endswith("_max") else sum(items) for key, items in values.items()}


def dependency_state(cfg, http, settings, services):
    snapshots = {}
    for service in services:
        path = "/metrics" if service == "evidence" else "/actuator/prometheus"
        headers = {"X-API-Key": settings["metrics_key"]} if service == "api" and settings.get("metrics_key") else {}
        status, _, raw = http.call(cfg[service] + path, headers=headers, timeout=2)
        snapshots[service] = {"status": status, "metrics": metrics_text(raw.decode()) if status == 200 else {}}
    for service, path in (("prometheus", "/api/v1/targets?state=active"), ("grafana", "/api/health")):
        status, _, raw = http.call(cfg[service] + path, timeout=2)
        snapshots[service] = {"status": status}
        if service == "prometheus" and status == 200:
            jobs = {"api", "evidence", "reports", "rabbitmq"}
            snapshots[service]["targets"] = [
                {"job": target["labels"]["job"], "up": target["health"] == "up"}
                for target in json.loads(raw)["data"]["activeTargets"] if target["labels"]["job"] in jobs
            ]
    return {"at": millis(), "services": snapshots}


def persist_events(sessions, service, until):
    out = {}
    for session in sessions:
        for page in range(1600):
            require(time.monotonic() < until, "Prazo de reconciliação pela API esgotado.")
            query = f'/events?page={page}&size=200'
            result = service.teacher(session, query)
            for row in result["items"]:
                row_id = identifier(row["id"])
                require(row_id not in out, "Evento repetido entre páginas ou sessões na consulta.")
                out[row_id] = {k: row[k] for k in
                               ("origin", "connection_id", "participation_id", "sequence", "type",
                                "classification", "blacklist_item", "classification_divergence",
                                "occurred_at", "received_at", "evidence") if k in row}
                out[row_id]["session"] = session["id"]
            if page + 1 >= result["total_pages"]:
                break
        else:
            raise Blocked("Limite de páginas da reconciliação atingido.")
    return out
