"""Calcula a vazão de uma janela oficial a partir das evidências da T39."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path


EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
QUEUE = "api.relatorios.gerar"


def utc_us(value):
    when = datetime.fromisoformat(value)
    if when.utcoffset() is None:
        raise ValueError("generated_at precisa de fuso horário")
    age = when - EPOCH
    return (age.days * 86_400 + age.seconds) * 1_000_000 + age.microseconds


def queue_window(samples, start_ms, end_ms):
    start_ns, end_ns = start_ms * 1_000_000, end_ms * 1_000_000
    before = [i for i, sample in enumerate(samples) if sample["received_utc_ns"] <= start_ns]
    after = [i for i, sample in enumerate(samples) if sample["sent_utc_ns"] >= end_ns]
    if not before or not after:
        return {"eligible": False, "reason": "coleta sem cobertura dos limites da janela"}
    window = samples[before[-1]:after[0] + 1]
    if len(window) < 2 or any("error" in sample for sample in window):
        return {"eligible": False, "reason": "coleta incompleta na janela"}
    if any(not 0 < b["received_utc_ns"] - a["sent_utc_ns"] <= 2_000_000_000
           for a, b in zip(window, window[1:])):
        return {"eligible": False, "reason": "lacuna superior a 2 s"}
    ready = [sample["queues"][QUEUE]["messages_ready"] for sample in window
             if sample["received_utc_ns"] >= start_ns and sample["sent_utc_ns"] < end_ns]
    if not ready:
        return {"eligible": False, "reason": "sem amostras na janela"}
    return {"eligible": min(ready) >= 3, "min_ready": min(ready), "max_ready": max(ready)}


def completions(rows, ids, start_ms, end_ms, offset_min_ms, offset_max_ms):
    start, end = start_ms * 1_000, end_ms * 1_000
    low, high = offset_min_ms * 1_000, offset_max_ms * 1_000
    midpoint = (low + high) // 2
    indexed = {row["id"]: row for row in rows}
    if len(indexed) != len(rows) or set(indexed) != ids:
        raise ValueError("A exportação deve conter exatamente uma linha por ID aceito")
    times = [utc_us(row["generated_at"]) for row in indexed.values() if row["status"] == "ready"]
    return {
        "nominal": sum(start + midpoint <= value < end + midpoint for value in times),
        "minimum": sum(start + high <= value < end + low for value in times),
        "maximum": sum(start + low <= value < end + high for value in times),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path, help="JSONL do console do k6")
    parser.add_argument("queue", type=Path, help="JSONL do coletor de fila")
    parser.add_argument("reports", type=Path, help="CSV pós-drenagem com id,status,generated_at")
    parser.add_argument("--offset-min-ms", type=int, required=True)
    parser.add_argument("--offset-max-ms", type=int, required=True)
    args = parser.parse_args()
    if args.offset_min_ms > args.offset_max_ms:
        parser.error("O limite inferior do offset deve ser menor ou igual ao superior")

    def jsonl(path):
        return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]

    creates = [row for row in jsonl(args.events) if row["event"] == "http" and row["operation"] == "create"]
    if not creates:
        parser.error("Nenhum POST registrado")
    t0 = min(row["started_ms"] for row in creates)
    start, end = t0 + 15_000, t0 + 45_000
    ids = {row["report_id"] for row in creates if row["status"] == 202 and row["report_id"]}
    with args.reports.open(encoding="utf-8-sig", newline="") as lines:
        counts = completions(list(csv.DictReader(lines)), ids, start, end, args.offset_min_ms, args.offset_max_ms)
    evidence = {
        "window_host_ms": [start, end],
        "queue": queue_window(jsonl(args.queue), start, end),
        "completions": counts,
        "reports_per_second": {key: value / 30 for key, value in counts.items()},
    }
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
