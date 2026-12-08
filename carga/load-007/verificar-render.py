"""Concilia os IDs do lote com os eventos de renderização do Report da T39."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
from uuid import UUID


EVENT = re.compile(
    r"t39_render_(started|finished) report_id=([0-9a-f-]+) attempt_id=([0-9a-f-]+)"
    r"(?: success=(true|false))?"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", type=Path, help="um report_id esperado por linha")
    parser.add_argument("--replicas", type=int, choices=(1, 3), required=True)
    parser.add_argument("logs", type=Path, nargs="+", help="um arquivo por contêiner esperado")
    args = parser.parse_args()
    ids = [str(UUID(line.strip())) for line in args.ids.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not ids or len(set(ids)) != len(ids):
        parser.error("A lista de IDs deve ser não vazia e não conter repetições")
    if len(args.logs) != args.replicas or len({path.stem for path in args.logs}) != args.replicas:
        parser.error("Informe um arquivo com nome distinto por contêiner esperado")

    expected = set(ids)
    started, finished = defaultdict(list), defaultdict(list)
    for log in args.logs:
        for line in log.read_text(encoding="utf-8-sig").splitlines():
            match = EVENT.search(line)
            if not match or match[2] not in expected:
                continue
            key = (log.stem, match[3])
            if match[1] == "started":
                started[match[2]].append(key)
            elif match[4] == "true":
                finished[match[2]].append(key)

    duplicates = sorted(report for report in expected if len(started[report]) > 1 or len(finished[report]) > 1)
    missing = sorted(report for report in expected if not started[report] or started[report] != finished[report])
    counts = Counter(attempts[0][0] for report, attempts in started.items() if len(attempts) == 1
                     and attempts == finished[report])
    print(f"IDs esperados: {len(expected)} | renderizações conciliadas por contêiner: {dict(counts)}")
    if duplicates:
        print("FAIL — renderização duplicada:", ", ".join(duplicates))
        return 1
    if missing:
        print("NÃO COMPROVADO — faltam eventos conciliáveis:", ", ".join(missing))
        return 2
    if len(counts) != args.replicas:
        print("FAIL — o lote conciliado não foi repartido entre todas as réplicas")
        return 1
    print("Renderizações únicas e participação das réplicas comprovadas para os logs fornecidos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
