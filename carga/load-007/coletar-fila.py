"""Coleta amostras brutas das filas de relatórios do exporter RabbitMQ isolado."""

import argparse
import json
from pathlib import Path
import re
import time
from urllib.request import urlopen


ENDPOINT = "http://127.0.0.1:25692/metrics/detailed?family=queue_coarse_metrics&vhost=%2F"
QUEUE_PREFIX = "api.relatorios."
SAMPLE = re.compile(r"(rabbitmq_detailed_queue_messages(?:_ready|_unacked)?)\{([^}]*)\}\s+(\S+)")


def parse(metrics):
    queues = {}
    for line in metrics.splitlines():
        match = SAMPLE.fullmatch(line)
        if not match:
            continue
        label = re.search(r'\bqueue="([^"]+)"', match[2])
        if label and label[1].startswith(QUEUE_PREFIX):
            name = match[1].removeprefix("rabbitmq_detailed_queue_")
            queues.setdefault(label[1], {})[name] = int(float(match[3]))
    expected = {QUEUE_PREFIX + queue for queue in ("gerar", "concluidos", "gerar.dlq", "concluidos.dlq")}
    metrics = {"messages", "messages_ready", "messages_unacked"}
    if not all(metrics <= queues.get(queue, {}).keys() for queue in expected):
        raise ValueError("missing_queue_series")
    return queues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seconds", type=int, required=True)
    args = parser.parse_args()
    if args.seconds <= 0:
        parser.error("--seconds deve ser positivo")

    start = time.monotonic()
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        for second in range(args.seconds):
            time.sleep(max(0, start + second - time.monotonic()))
            sent = time.time_ns()
            try:
                with urlopen(ENDPOINT, timeout=0.9) as response:
                    queues = parse(response.read().decode())
                data = {"queues": queues}
            except (OSError, ValueError) as error:
                data = {"error": type(error).__name__}
            result = {"sent_utc_ns": sent, "received_utc_ns": time.time_ns(), **data}
            print(json.dumps(result), file=output, flush=True)


if __name__ == "__main__":
    main()
