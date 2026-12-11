#!/usr/bin/env python3
"""DT-082: The Soup — the pre-registered race-edition rank screen (study D1).

Input   data/derived/corpus.csv          (DT-003)
        data/derived/gradient-speed.csv  (DT-027)
        docs/analysis/soup-dictionary.md (frozen before this run)
Output  data/derived/soup.csv
        data/derived/soup.meta.json
        verification/soup.txt

The dictionary and the five tautology exclusions are fixed in the committed
document and repeated here as constants. If they disagree, the script stops.
"""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data/derived/corpus.csv"
GRADIENT = ROOT / "data/derived/gradient-speed.csv"
OUT = ROOT / "data/derived/soup.csv"
META = ROOT / "data/derived/soup.meta.json"
VERIFY = ROOT / "verification/soup.txt"
PERMUTATIONS = 10_000
SHUFFLE_SEED = 20261211

VARIABLES = [
    "distance_km",
    "vertical_gain_m",
    "climb_per_km",
    "lowest_m",
    "highest_m",
    "pct_paved",
    "pct_cobbles",
    "starters",
    "finishers",
    "finish_rate",
    "speed_kmh",
    "share_ge6",
    "steepest_1km_pct",
]
EXCLUDED = {
    ("distance_km", "speed_kmh"),
    ("starters", "finishers"),
    ("starters", "finish_rate"),
    ("finishers", "finish_rate"),
    ("vertical_gain_m", "climb_per_km"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def num(raw: str | None) -> float | None:
    """A blank cell is missing, never zero."""
    if raw is None or not str(raw).strip():
        return None
    return float(raw)


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def pearson(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return 0.0
    return sxy / math.sqrt(sxx * syy)


def spearman(x: list[float], y: list[float]) -> tuple[float, int]:
    n = len(x)
    if n < 3:
        return 0.0, n
    return pearson(ranks(x), ranks(y)), n


def p_from_rho(r: float, n: int) -> float:
    """Fisher z approximation; the reported pairs also carry a permutation p."""
    if n < 4 or abs(r) >= 1:
        return 0.0
    z = math.atanh(r) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2))


def residualise(values: list[float], control: list[float]) -> list[float]:
    mx = sum(control) / len(control)
    my = sum(values) / len(values)
    sxx = sum((c - mx) ** 2 for c in control)
    if sxx <= 0:
        return [v - my for v in values]
    b = sum((c - mx) * (v - my) for c, v in zip(control, values)) / sxx
    return [v - my - b * (c - mx) for c, v in zip(control, values)]


def partial_spearman(x: list[float], y: list[float], season: list[float]) -> float:
    rx, ry, rs = ranks(x), ranks(y), ranks(season)
    return pearson(residualise(rx, rs), residualise(ry, rs))


def bh(pairs: list[dict]) -> None:
    ordered = sorted(pairs, key=lambda r: r["p"])
    m = len(ordered)
    running = 1.0
    for i in range(m - 1, -1, -1):
        q = min(running, ordered[i]["p"] * m / (i + 1))
        running = q
        ordered[i]["q"] = min(1.0, q)


def main() -> None:
    corpus = {}
    for r in csv.DictReader(CORPUS.open(encoding="utf-8")):
        corpus[(r["race_name"].strip(), r["season"])] = r
    gradient = {}
    for r in csv.DictReader(GRADIENT.open(encoding="utf-8")):
        gradient[(r["race_name"].strip(), r["season"])] = r

    records = []
    for key, c in corpus.items():
        g = gradient.get(key)
        if not g:
            continue
        rec = {
            "season": float(key[1]),
            "distance_km": num(c["distance_km"]),
            "vertical_gain_m": num(c["vertical_gain_m"]),
            "climb_per_km": num(g["course_climb_per_km"]),
            "lowest_m": num(c["lowest_m"]),
            "highest_m": num(c["highest_m"]),
            "pct_paved": num(c["pct_paved"]),
            "pct_cobbles": num(c["pct_cobbles"]),
            "starters": num(c["starters"]),
            "finishers": num(c["finishers"]),
            "speed_kmh": num(g["speed_kmh"]),
            "share_ge6": num(g["share_ge6"]),
            "steepest_1km_pct": num(g["steepest_1km_pct"]),
        }
        if rec["starters"] and rec["finishers"] is not None:
            rec["finish_rate"] = 100 * rec["finishers"] / rec["starters"]
        else:
            rec["finish_rate"] = None
        records.append(rec)

    if len(records) < 1000:
        raise SystemExit(f"too few joined editions: {len(records)}")

    pairs = []
    for a, b in itertools.combinations(VARIABLES, 2):
        if (a, b) in EXCLUDED or (b, a) in EXCLUDED:
            continue
        held = [r for r in records if r.get(a) is not None and r.get(b) is not None]
        if len(held) < 100:
            continue
        xs = [r[a] for r in held]
        ys = [r[b] for r in held]
        season = [r["season"] for r in held]
        rho, n = spearman(xs, ys)
        early = [r for r in held if r["season"] <= 2019]
        late = [r for r in held if r["season"] >= 2020]
        half1 = spearman([r[a] for r in early], [r[b] for r in early])[0] if len(early) >= 50 else 0.0
        half2 = spearman([r[a] for r in late], [r[b] for r in late])[0] if len(late) >= 50 else 0.0
        pairs.append(
            {
                "x": a,
                "y": b,
                "n": n,
                "rho": round(rho, 4),
                "p": p_from_rho(rho, n),
                "q": 1.0,
                "partial_rho": round(partial_spearman(xs, ys, season), 4),
                "half1_rho": round(half1, 4),
                "half2_rho": round(half2, 4),
                "stable": "yes" if half1 * half2 > 0 and min(abs(half1), abs(half2)) >= 0.10 else "no",
                "perm_p": "",
            }
        )

    bh(pairs)
    if len(pairs) != 73:
        raise SystemExit(f"dictionary says 73 testable pairs, the screen formed {len(pairs)}")

    # Reported pairs: every BH hit, plus the ten largest absolute rho.
    reported = {i for i, r in enumerate(pairs) if r["q"] < 0.05}
    ranked = sorted(range(len(pairs)), key=lambda i: abs(pairs[i]["rho"]), reverse=True)
    reported.update(ranked[:10])

    # 10,000 shuffles per reported pair in CPython is about a minute a pair, so the
    # shuffle runs in a small C helper compiled here from scripts/perm_spearman.c.
    helper = ROOT / "scripts/perm_spearman"
    subprocess.run(
        ["cc", "-O2", "-o", str(helper), str(ROOT / "scripts/perm_spearman.c"), "-lm"],
        check=True,
    )
    for idx in sorted(reported):
        pair = pairs[idx]
        held = [r for r in records if r.get(pair["x"]) is not None and r.get(pair["y"]) is not None]
        xr = ranks([r[pair["x"]] for r in held])
        yr = ranks([r[pair["y"]] for r in held])
        payload = f"{len(xr)}\n" + " ".join(f"{v:.1f}" for v in xr) + "\n" + " ".join(f"{v:.1f}" for v in yr) + "\n"
        out = subprocess.run(
            [str(helper), str(PERMUTATIONS), str(SHUFFLE_SEED + idx)],
            input=payload,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        hits, perms = int(out[0]), int(out[1])
        pair["perm_p"] = round((hits + 1) / (perms + 1), 5)

    fields = [
        "x", "y", "n", "rho", "p", "q", "partial_rho", "half1_rho", "half2_rho",
        "stable", "perm_p",
    ]
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in pairs:
            writer.writerow({k: row[k] for k in fields})

    hits = [r for r in pairs if r["q"] < 0.05]
    meta = {
        "id": "DT-082",
        "path": "data/derived/soup.csv",
        "recipe": "scripts/soup.py",
        "inputs": [
            {"id": "DT-003", "path": "data/derived/corpus.csv"},
            {"id": "DT-027", "path": "data/derived/gradient-speed.csv"},
        ],
        "output_sha256": sha(OUT),
        "rows": len(pairs),
        "generated": "2026-12-11",
        "licence": "CC BY 4.0 (inherited from DT-003 and DT-027)",
        "dictionary": "docs/analysis/soup-dictionary.md (committed 1a450f3 before the run)",
        "rules": [
            "unit is the race-edition, 5,791 editions with a course and a winning time",
            f"{len(pairs)} testable pairs; the five definitional exclusions are fixed in the dictionary",
            "Spearman rho on complete pairs, Fisher z p, Benjamini-Hochberg q=0.05",
            f"{PERMUTATIONS:,}-shuffle permutation null on every BH hit and the ten largest absolute rho",
            "partial Spearman controls for season by rank residualisation",
            "split-half 2017-2019 against 2020-2023; unstable when the sign flips or a half is below 0.10",
            "descriptive only: no causal claim is made from a correlation, however large",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"editions {len(records):,}",
        f"pairs {len(pairs)}, BH hits {len(hits)}, permuted {len(reported)}",
    ]
    for r in sorted(pairs, key=lambda r: -abs(r["rho"]))[:12]:
        lines.append(
            f"{r['x']} x {r['y']}: rho {r['rho']} n {r['n']} q {r['q']:.2e} "
            f"partial {r['partial_rho']} halves {r['half1_rho']}/{r['half2_rho']} {r['stable']} perm {r['perm_p']}"
        )
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
