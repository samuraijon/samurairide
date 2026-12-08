#!/usr/bin/env python3
"""Derive DT-010 and fit the home-win model (GR-008).

Question: if a race is held in country X, how often does a rider from X win it —
and can the UCI class predict that better than the base rate?

Input  data/derived/uci-road-race-years.csv (DT-007, from DS-006, CC BY 4.0)
Output data/derived/home-wins-by-class.csv   (DT-010) one row per UCI class
       data/derived/home-wins.json           chart rows + fitted model
       data/derived/home-wins-by-class.meta.json

National championships are excluded from both the table and the model. A national
championship is by construction contested only by that country's riders, so its
"home win" is not a home advantage; including it would teach the model a tautology.

Model: logistic regression on log-odds of a home win.
  features  intercept, year (centred, per 5 years), women's race, Junior, Under 23,
            UCI-class dummies (classes with >=150 race-years; the rest are "Other")
  fit       iteratively reweighted least squares, ridge 1e-6, 60 iterations max
  split     2010-2017 train, 2018-2020 test — a time split, not a random one
  error     Brier score and log loss on the test years
  baseline  the training base rate applied to every test row (the null model)

The reported error is out of sample. In-sample fit is printed for diagnosis only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/derived/uci-road-race-years.csv"
OUT = ROOT / "data/derived/home-wins-by-class.csv"
OUT_JSON = ROOT / "data/derived/home-wins.json"
META = ROOT / "data/derived/home-wins-by-class.meta.json"

EXCLUDED = {"CN - National Championships"}
MIN_CLASS_ROWS = 150
TRAIN_LAST = 2017
RIDGE = 1e-6


def short_label(classification: str) -> str:
    if classification.startswith("CN"):
        return "National championships"
    if classification.startswith("CC"):
        return "Continental championships"
    if classification == "CM - UCI World Championships":
        return "World championships"
    if classification.startswith("CDM"):
        return "World Cup"
    code = classification.split(" - ")[0]
    if "1 day" in classification:
        return f"{code} one-day"
    if "Stages" in classification:
        return f"{code} stage race"
    return code


def wilson(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = wins / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-12:
            continue
        m[col], m[pivot] = m[pivot], m[col]
        inv = 1.0 / m[col][col]
        m[col] = [v * inv for v in m[col]]
        for r in range(n):
            if r == col:
                continue
            factor = m[r][col]
            if factor:
                m[r] = [rv - factor * cv for rv, cv in zip(m[r], m[col])]
    return [m[i][n] for i in range(n)]


def sigmoid(z: float) -> float:
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def fit_logistic(x: list[list[float]], y: list[int]) -> list[float]:
    p = len(x[0])
    beta = [0.0] * p
    for _ in range(60):
        xtwx = [[0.0] * p for _ in range(p)]
        xtwz = [0.0] * p
        for xi, yi in zip(x, y):
            eta = sum(b * v for b, v in zip(beta, xi))
            pi = sigmoid(eta)
            wi = max(pi * (1 - pi), 1e-6)
            zi = eta + (yi - pi) / wi
            for a in range(p):
                xtwz[a] += wi * xi[a] * zi
                for b in range(p):
                    xtwx[a][b] += wi * xi[a] * xi[b]
        for i in range(1, p):
            xtwx[i][i] += RIDGE
        new = solve(xtwx, xtwz)
        delta = max(abs(a - b) for a, b in zip(new, beta))
        beta = new
        if delta < 1e-9:
            break
    return beta


def brier(ps: list[float], ys: list[int]) -> float:
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)


def logloss(ps: list[float], ys: list[int]) -> float:
    total = 0.0
    for p, y in zip(ps, ys):
        p = min(max(p, 1e-12), 1 - 1e-12)
        total += -(y * math.log(p) + (1 - y) * math.log(1 - p))
    return total / len(ys)


def auc(ps: list[float], ys: list[int]) -> float:
    pairs = sorted(zip(ps, ys))
    rank_sum = 0.0
    rank = 0
    i = 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2
        for k in range(i, j):
            if pairs[k][1] == 1:
                rank_sum += avg_rank
        i = j
    pos = sum(ys)
    neg = len(ys) - pos
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg)


def main() -> int:
    with open(SRC, encoding="utf-8") as fh:
        raw = list(csv.DictReader(fh))

    rows = [
        r
        for r in raw
        if r["classification"] not in EXCLUDED
        and r["winner_country"]
        and r["winner_country"] != "NA"
        and r["location"]
        and r["location"] != "NA"
    ]

    # ---- DT-010: one row per UCI class -------------------------------------
    grouped: dict[str, list[dict]] = {}
    for r in rows:
        grouped.setdefault(r["classification"], []).append(r)

    table = []
    for classification, group in grouped.items():
        n = len(group)
        wins = sum(1 for r in group if r["winner_country"] == r["location"])
        lo, hi = wilson(wins, n)
        table.append(
            {
                "classification": classification,
                "label": short_label(classification),
                "race_years": n,
                "home_wins": wins,
                "home_share": round(wins / n, 4),
                "ci_low": round(lo, 4),
                "ci_high": round(hi, 4),
            }
        )
    table.sort(key=lambda r: (-r["race_years"], r["classification"]))

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()))
        writer.writeheader()
        writer.writerows(table)

    # ---- model design ------------------------------------------------------
    counts = Counter(r["classification"] for r in rows)
    levels = [c for c, n in counts.most_common() if n >= MIN_CLASS_ROWS]
    reference = levels[0]
    dummies = levels[1:]

    def features(r: dict) -> list[float]:
        vec = [
            1.0,
            (int(r["year"]) - 2015) / 5,
            1.0 if r["gender"] == "F" else 0.0,
            1.0 if r["category"] == "Junior" else 0.0,
            1.0 if r["category"] == "Under 23" else 0.0,
        ]
        vec.extend(1.0 if r["classification"] == level else 0.0 for level in dummies)
        return vec

    names = ["intercept", "year (per 5y)", "women's race", "Junior", "Under 23"] + [
        f"class: {d}" for d in dummies
    ]

    train = [r for r in rows if int(r["year"]) <= TRAIN_LAST]
    test = [r for r in rows if int(r["year"]) > TRAIN_LAST]
    x_train = [features(r) for r in train]
    y_train = [1 if r["winner_country"] == r["location"] else 0 for r in train]
    x_test = [features(r) for r in test]
    y_test = [1 if r["winner_country"] == r["location"] else 0 for r in test]

    beta = fit_logistic(x_train, y_train)
    p_train = [sigmoid(sum(b * v for b, v in zip(beta, x))) for x in x_train]
    p_test = [sigmoid(sum(b * v for b, v in zip(beta, x))) for x in x_test]

    base = sum(y_train) / len(y_train)
    null_test = [base] * len(y_test)

    model = {
        "target": "home win = winner_country == race location country",
        "excluded": sorted(EXCLUDED),
        "n_rows": len(rows),
        "n_train": len(train),
        "n_test": len(test),
        "train_years": f"2010-{TRAIN_LAST}",
        "test_years": f"{TRAIN_LAST + 1}-2020",
        "base_rate_train": round(base, 4),
        "base_rate_test": round(sum(y_test) / len(y_test), 4),
        "brier_model_test": round(brier(p_test, y_test), 5),
        "brier_null_test": round(brier(null_test, y_test), 5),
        "logloss_model_test": round(logloss(p_test, y_test), 5),
        "logloss_null_test": round(logloss(null_test, y_test), 5),
        "auc_test": round(auc(p_test, y_test), 4),
        "brier_model_train": round(brier(p_train, y_train), 5),
        "brier_null_train": round(brier([base] * len(y_train), y_train), 5),
        "reference_class": reference,
        "coefficients": {name: round(b, 4) for name, b in zip(names, beta)},
        "ridge": RIDGE,
    }
    model["brier_improvement_pct"] = round(
        100 * (1 - model["brier_model_test"] / model["brier_null_test"]), 1
    )

    chart_rows = [
        r for r in table if r["race_years"] >= 100
    ]
    chart_rows.sort(key=lambda r: r["home_share"])

    payload = {
        "rows": chart_rows,
        "all_rows": table,
        "overall": {
            "race_years": len(rows),
            "home_wins": sum(y_train) + sum(y_test),
            "home_share": round((sum(y_train) + sum(y_test)) / len(rows), 4),
        },
        "model": model,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-010",
        "path": "data/derived/home-wins-by-class.csv",
        "recipe": "scripts/home_wins.py",
        "inputs": [
            {"id": "DT-007", "path": "data/derived/uci-road-race-years.csv"},
            {"id": "DS-006", "doi": "10.17632/mkzht8948x.2"},
        ],
        "output_sha256": digest,
        "rows": len(table),
        "generated": "2026-12-08",
        "licence": "CC BY 4.0 (inherited from DS-006)",
        "rules": [
            "one row per UCI class; national championships excluded",
            "home win = winner_country equals the race's location country",
            "95% interval is Wilson, not normal-approximation",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"DT-010 {len(table)} classes, {len(rows)} race-years, sha256 {digest[:16]}…")
    print(
        f"model: test Brier {model['brier_model_test']} vs null {model['brier_null_test']} "
        f"({model['brier_improvement_pct']}% better), AUC {model['auc_test']}, "
        f"n_train {len(train)} / n_test {len(test)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
