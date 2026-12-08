"""Resume os eventos do k6 de uma tentativa da T39, inclusive as incompletas."""

import argparse
from collections import Counter
import json
from math import ceil
from pathlib import Path
from statistics import mean


def latency(samples):
    values = sorted(samples)
    return {
        "samples": len(values),
        "mean_ms": mean(values) if values else None,
        "p95_ms": values[ceil(0.95 * len(values)) - 1] if values else None,
        "max_ms": values[-1] if values else None,
    }


def summarize(events, k6):
    if any(event["run_id"] != k6["run_id"] for event in events):
        raise ValueError("Eventos de outra tentativa no mesmo arquivo")

    operations = {}
    for name in ("create", "poll"):
        calls = [e for e in events if e["event"] == "http" and e["operation"] == name]
        error_count = sum(e["error"] is not None for e in calls)
        operations[name] = {
            **latency(e["elapsed_ms"] for e in calls),
            "errors": error_count,
            "error_rate": error_count / len(calls) if calls else None,
            "status": dict(Counter(e["status"] for e in calls)),
        }

    creates = [e for e in events if e["event"] == "http" and e["operation"] == "create"]
    accepted_ids = Counter(e["report_id"] for e in creates if e["error"] is None)
    outcomes = [e for e in events if e["event"] == "outcome"]
    results = Counter(e["result"] for e in outcomes)
    create_iterations = Counter(e["iteration"] for e in creates)
    outcome_iterations = Counter(e["iteration"] for e in outcomes)
    complete = (
        k6["dropped_iterations"] == 0
        and len(creates) == len(outcomes) == k6["completed_iterations"] == k6["planned"]
        and create_iterations == outcome_iterations
        and len(create_iterations) == len(creates)
    )
    ready = latency(e["elapsed_ms"] for e in outcomes if e["result"] == "ready")
    duplicates = sorted(report for report, count in accepted_ids.items() if count > 1)
    observed_failure = (
        bool(duplicates) or any(result != "ready" for result in results)
        or any(operation["errors"] > 0 for operation in operations.values())
        or (ready["max_ms"] is not None and ready["max_ms"] > 300_000)
    )
    if observed_failure:
        ca01 = "FAIL"
    elif complete:
        ca01 = "PASS" if len(accepted_ids) == results["ready"] == k6["planned"] else "FAIL"
    else:
        ca01 = "A REVISAR"
    return {
        **k6,
        "t0_utc_ms": min((e["started_ms"] for e in creates), default=None),
        "telemetry_complete": complete,
        "unique_accepted": len(accepted_ids),
        "duplicate_ids": duplicates,
        "http": operations,
        "outcomes": dict(results),
        "time_to_first_ready": ready,
        "ca01": ca01,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path, help="arquivo de console do k6 em formato raw")
    parser.add_argument("k6_summary", type=Path, help="JSON escrito pelo handleSummary do k6")
    args = parser.parse_args()
    events = [json.loads(line) for line in args.events.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    k6 = json.loads(args.k6_summary.read_text(encoding="utf-8-sig"))
    print(json.dumps(summarize(events, k6), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
