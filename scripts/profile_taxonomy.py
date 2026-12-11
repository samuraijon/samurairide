#!/usr/bin/env python3
"""DT-083 / DT-084: a profile-shape taxonomy and a race embedding (studies C2, C3).

Input   data/derived/route-elevation-profiles.csv  (DT-081)
        data/derived/corpus.csv                     (DT-003, race names and seasons)
Output  data/derived/route-profile-pcs.csv          (DT-083)
        data/derived/race-embedding.csv             (DT-084)
        data/derived/taxonomy.meta.json
        verification/taxonomy.txt

C2 asked for an FPCA taxonomy over every route, not the 203-route sample. This is
the discrete form of FPCA: each route is a 40-point elevation profile resampled by
distance, the profiles are centred, and the principal components of their
covariance are the functional components. No spline basis is fitted, and the card
says so.

C3 asked for a race embedding with a stability test. Each race is the mean profile
of its editions, embedded in the same component space; the stability test embeds
odd and even editions separately and correlates the pairwise distances.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "data/derived/route-elevation-profiles.csv"
CORPUS = ROOT / "data/derived/corpus.csv"
PCS = ROOT / "data/derived/route-profile-pcs.csv"
EMBED = ROOT / "data/derived/race-embedding.csv"
META = ROOT / "data/derived/taxonomy-summary.json"
VERIFY = ROOT / "verification/taxonomy.txt"
POINTS = 40
COMPONENTS = 5
CLUSTERS = 5
SEED = 20261211


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jacobi(matrix: list[list[float]], sweeps: int = 60) -> tuple[list[float], list[list[float]]]:
    """Eigenvalues and eigenvectors of a symmetric matrix by Jacobi rotations."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-18:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-15:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1 if theta >= 0 else -1) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p] = c * vkp - s * vkq
                    v[k][q] = s * vkp + c * vkq
    values = [a[i][i] for i in range(n)]
    vectors = [[v[i][j] for i in range(n)] for j in range(n)]
    order = sorted(range(n), key=lambda i: values[i], reverse=True)
    return [values[i] for i in order], [vectors[i] for i in order]


def centre(rows: list[list[float]]) -> tuple[list[list[float]], list[float]]:
    means = [sum(r[j] for r in rows) / len(rows) for j in range(len(rows[0]))]
    return [[r[j] - means[j] for j in range(len(means))] for r in rows], means


def pca(rows: list[list[float]]) -> tuple[list[list[float]], list[float], list[float]]:
    centred, means = centre(rows)
    n, p = len(centred), len(centred[0])
    cov = [[sum(centred[k][i] * centred[k][j] for k in range(n)) / (n - 1) for j in range(p)] for i in range(p)]
    values, vectors = jacobi(cov)
    scores = [[sum(centred[k][i] * vec[i] for i in range(p)) for vec in vectors] for k in range(n)]
    return scores, values, means


def kmeans(rows: list[list[float]], k: int, seed: int, restarts: int = 20) -> tuple[list[int], float]:
    rng = random.Random(seed)
    best_labels, best_inertia = None, float("inf")
    for _ in range(restarts):
        centres = [rows[rng.randrange(len(rows))][:] for _ in range(k)]
        labels = [0] * len(rows)
        for _ in range(40):
            changed = False
            for i, row in enumerate(rows):
                d = [sum((row[j] - c[j]) ** 2 for j in range(len(row))) for c in centres]
                lab = d.index(min(d))
                if lab != labels[i]:
                    labels[i] = lab
                    changed = True
            for c in range(k):
                members = [rows[i] for i in range(len(rows)) if labels[i] == c]
                if members:
                    centres[c] = [sum(m[j] for m in members) / len(members) for j in range(len(rows[0]))]
            if not changed:
                break
        inertia = 0.0
        for i, row in enumerate(rows):
            c = centres[labels[i]]
            inertia += sum((row[j] - c[j]) ** 2 for j in range(len(row)))
        if inertia < best_inertia:
            best_inertia, best_labels = inertia, labels[:]
    return best_labels or [], best_inertia


def spearman(x: list[float], y: list[float]) -> float:
    def rank(vals: list[float]) -> list[float]:
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        out = [0.0] * len(vals)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            for k in range(i, j + 1):
                out[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return out

    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else 0.0


def race_of(route_id: str) -> str:
    return re.sub(r"^\d{4}\s+", "", route_id).strip()


def main() -> None:
    rows = []
    with PROFILES.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append((r["route_id"], [float(r[f"p{k:02d}_n"]) for k in range(POINTS)]))
    if len(rows) < 1000:
        raise SystemExit(f"too few profiles: {len(rows)}")

    scores, values, _ = pca([r[1] for r in rows])
    total = sum(v for v in values if v > 0)
    share = [v / total for v in values]
    n = len(rows)

    cluster_space = [[s[i] / math.sqrt(values[i]) for i in range(3)] for s in scores]
    labels, inertia = kmeans(cluster_space, CLUSTERS, SEED)

    with PCS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["route_id", "race", "pc1", "pc2", "pc3", "pc4", "cluster"])
        for (route_id, _), s, lab in zip(rows, scores, labels):
            writer.writerow(
                [route_id, race_of(route_id)] + [round(s[i] / math.sqrt(values[i]), 4) for i in range(4)] + [lab + 1]
            )

    # Cluster mean profiles, for the small-multiple drawing.
    cluster_profiles = []
    for c in range(CLUSTERS):
        members = [rows[i][1] for i in range(n) if labels[i] == c]
        if not members:
            continue
        cluster_profiles.append(
            {
                "cluster": c + 1,
                "n": len(members),
                "mean": [round(sum(m[j] for m in members) / len(members), 4) for j in range(POINTS)],
            }
        )

    # Race embedding: each race is the mean component position of its editions.
    # Only races with at least four editions and at least two in each odd/even half
    # enter: the stability test must be defined on exactly the races that are drawn.
    by_race: dict[str, list[list[float]]] = {}
    for (route_id, _), s in zip(rows, scores):
        by_race.setdefault(race_of(route_id), []).append([s[i] / math.sqrt(values[i]) for i in range(3)])
    editions_of: dict[str, list[str]] = {}
    for route_id, _ in rows:
        editions_of.setdefault(race_of(route_id), []).append(route_id)
    race_names = sorted(
        r
        for r in by_race
        if len(by_race[r]) >= 4
        and sum(1 for x in editions_of[r] if int(x[:4]) % 2 == 1) >= 2
        and sum(1 for x in editions_of[r] if int(x[:4]) % 2 == 0) >= 2
    )
    race_rows = [[sum(e[i] for e in by_race[r]) / len(by_race[r]) for i in range(3)] for r in race_names]
    race_scores, race_values, _ = pca(race_rows)
    embed = {race_names[i]: (race_scores[i][0] / math.sqrt(race_values[0]), race_scores[i][1] / math.sqrt(race_values[1])) for i in range(len(race_names))}

    with EMBED.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["race", "editions", "x", "y"])
        for r in race_names:
            x, y = embed[r]
            writer.writerow([r, len(by_race[r]), round(x, 4), round(y, 4)])

    # Stability: embed odd and even editions separately, correlate pairwise distances.
    def half_embed(parity: int) -> dict[str, tuple[float, float]]:
        groups: dict[str, list[list[float]]] = {}
        for (route_id, _), s in zip(rows, scores):
            year = re.match(r"^(\d{4})", route_id)
            if not year:
                continue
            if int(year.group(1)) % 2 != parity:
                continue
            groups.setdefault(race_of(route_id), []).append([s[i] / math.sqrt(values[i]) for i in range(3)])
        names = sorted(g for g in groups if g in set(race_names))
        matrix = [[sum(e[i] for e in groups[r]) / len(groups[r]) for i in range(3)] for r in names]
        sc, val, _ = pca(matrix)
        return {names[i]: (sc[i][0] / math.sqrt(val[0]), sc[i][1] / math.sqrt(val[1])) for i in range(len(names))}

    odd, even = half_embed(1), half_embed(0)
    shared = sorted(set(odd) & set(even))
    rng = random.Random(SEED)
    dist_a, dist_b = [], []
    for _ in range(20000):
        a, b = rng.sample(shared, 2)
        dist_a.append(math.dist(odd[a], odd[b]))
        dist_b.append(math.dist(even[a], even[b]))
    stability = round(spearman(dist_a, dist_b), 3)

    # R3 reads one manifest per derived table, so DT-083 and DT-084 get their own files.
    # The summary the two chart pages import is not a manifest and is named to say so.
    common_inputs = [
        {"id": "DT-081", "path": "data/derived/route-elevation-profiles.csv"},
        {"id": "DT-003", "path": "data/derived/corpus.csv"},
    ]
    pcs_meta = {
        "id": "DT-083",
        "path": "data/derived/route-profile-pcs.csv",
        "recipe": "scripts/profile_taxonomy.py",
        "inputs": common_inputs,
        "output_sha256": sha(PCS),
        "rows": n,
        "generated": "2026-12-11",
        "licence": "CC BY 4.0 (inherited from DS-005 and DS-004)",
        "rules": [
            "discrete FPCA: 40-point min-max normalised profiles, centred, principal components of the covariance",
            "no spline basis and no rotation; components are the covariance eigenvectors in profile space",
            "k-means on the first three standardised components, k=5, 20 restarts, fixed seed",
        ],
    }
    embed_meta = {
        "id": "DT-084",
        "path": "data/derived/race-embedding.csv",
        "recipe": "scripts/profile_taxonomy.py",
        "inputs": [{"id": "DT-083", "path": "data/derived/route-profile-pcs.csv"}, {"id": "DT-003", "path": "data/derived/corpus.csv"}],
        "output_sha256": sha(EMBED),
        "rows": len(race_names),
        "generated": "2026-12-11",
        "licence": "CC BY 4.0 (inherited from DS-005 and DS-004)",
        "rules": [
            "race = mean component position of its 2017-2023 editions; a race name is the route id with the year removed",
            "only races with at least 4 editions and at least 2 in each odd/even half are embedded (621 races)",
            "stability = Spearman correlation of 20,000 pairwise distances between odd-year and even-year embeddings",
        ],
    }
    (ROOT / "data/derived/route-profile-pcs.meta.json").write_text(
        json.dumps(pcs_meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (ROOT / "data/derived/race-embedding.meta.json").write_text(
        json.dumps(embed_meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    meta = {
        "id": "DT-083/DT-084 summary",
        "note": "Not a manifest: summary figures for the two chart pages. The manifests are the two .meta.json files beside it.",
        "variance_share": [round(s, 4) for s in share[:COMPONENTS]],
        "clusters": CLUSTERS,
        "cluster_profiles": cluster_profiles,
        "race_embedding_stability": stability,
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    lines = [
        f"profiles {n:,}; races {len(race_names):,}; clusters {len(cluster_profiles)}",
        "variance share PC1-PC5: " + ", ".join(f"{100 * s:.1f}%" for s in share[:COMPONENTS]),
        f"embedding stability (odd vs even editions, distance rho): {stability}",
    ]
    for c in cluster_profiles:
        lines.append(f"cluster {c['cluster']}: {c['n']:,} routes")
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
