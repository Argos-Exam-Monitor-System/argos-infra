"""Compara as seis janelas oficiais da T39 na ordem da SPEC-019."""

import argparse
import json
from pathlib import Path
from statistics import median


ORDER = (1, 3, 3, 1, 1, 3)


def compare(rounds):
    if len(rounds) != len(ORDER):
        raise ValueError("Informe as seis janelas da mesma série oficial")
    rates = {1: [], 3: []}
    for replicas, result in zip(ORDER, rounds):
        if not result["queue"]["eligible"]:
            return {"status": "INCONCLUSIVO", "reason": "janela inelegível para disponibilidade de fila"}
        rates[replicas].append(result["reports_per_second"])

    medians = {replicas: {bound: median(row[bound] for row in group)
                         for bound in ("nominal", "minimum", "maximum")}
               for replicas, group in rates.items()}
    if min(medians[1].values()) <= 0:
        return {"status": "INCONCLUSIVO", "reason": "linha de base nula ou indeterminada",
                "medians": medians}
    def gain(fast, baseline):
        return 100 * (medians[3][fast] / medians[1][baseline] - 1)

    lower, upper = gain("minimum", "maximum"), gain("maximum", "minimum")
    # Evite classificar 20% exatos como falha devido ao ponto flutuante.
    status = "PASS" if round(lower, 9) >= 20 else "FAIL" if round(upper, 9) < 20 else "INCONCLUSIVO"
    return {"status": status, "median_rates": medians,
            "gain_pct": {"nominal": gain("nominal", "nominal"), "minimum": lower, "maximum": upper}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rounds", type=Path, nargs=6, help="saídas do cálculo de vazão em ordem oficial")
    args = parser.parse_args()
    rows = []
    for path in args.rounds:
        raw = path.read_bytes()
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        rows.append(json.loads(raw.decode(encoding)))
    print(json.dumps(compare(rows), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
