#!/usr/bin/env python3
"""Two charts from the Kit Index tables: deal survival and colour share."""
import csv, math
from collections import Counter, defaultdict

men = list(csv.DictReader(open("data/derived/kit-deals.csv")))
women = list(csv.DictReader(open("data/derived/kit-women-deals.csv")))
NOW = 2026.0

# ---- CH-004: Kaplan-Meier over kit deals -------------------------------------
obs = []
for r in men:
    obs.append((float(r["end_year"]) - float(r["start_year"]), float(r["end_year"]) < NOW, "men"))
for r in women:
    obs.append((float(r["end_year"]) - float(r["start_year"]), float(r["end_year"]) < NOW, "women"))

durs = []  # (duration, event)
for end, started, _ in [(float(r["end_year"]), float(r["start_year"]), 0) for r in men + women]:
    dur = end - started
    if dur <= 0:
        dur = 0.5
    durs.append((dur, end < NOW))

N = len(durs)
times = sorted({d for d, e in durs if e})
S, gw = 1.0, 0.0
rows = [("0", N, 0, 0, 1.0, 1.0, 1.0)]
for t in times:
    at_risk = sum(1 for d, _ in durs if d >= t - 1e-9)
    events = sum(1 for d, e in durs if e and abs(d - t) < 1e-9)
    cens = sum(1 for d, e in durs if (not e) and abs(d - t) < 1e-9)
    if at_risk == 0 or events == 0:
        continue
    S *= 1 - events / at_risk
    if at_risk - events > 0:
        gw += events / (at_risk * (at_risk - events))
    se = S * math.sqrt(gw)
    lo = max(0.0, S - 1.96 * se)
    hi = min(1.0, S + 1.96 * se)
    rows.append((f"{t:g}", at_risk, events, cens, round(S, 4), round(lo, 4), round(hi, 4)))

with open("data/derived/deal-survival.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["years_running", "at_risk", "events", "censored", "survival", "ci_low", "ci_high"])
    w.writerows(rows)

events_total = sum(1 for d, e in durs if e)
cens_total = N - events_total
med = next((t for t, *_ in [(float(r[0]),) for r in rows[1:]] if False), None)
S5 = next((r[4] for r in rows if float(r[0]) >= 5), 1.0)
S10 = next((r[4] for r in rows if float(r[0]) >= 10), 1.0)
print(f"KM: n={N} deals, {events_total} ended, {cens_total} censored | S(5y)={S5:.2f} S(10y)={S10:.2f}")

# ---- CH-005: dominant jersey colour share by season --------------------------
def build(path, sex):
    out = []
    table = list(csv.DictReader(open(path)))
    by_season = defaultdict(list)
    for r in table:
        a, b = int(float(r["start_year"])), int(float(r["end_year"]))
        for y in range(a, b + 1):
            by_season[y].append((r["team"], r["colour"], r["source_key"]))
    for y, items in sorted(by_season.items()):
        total = len(items)
        for colour, n in Counter(c for _, c, _ in items).items():
            sourced = sum(1 for _, c, k in items if c == colour and k)
            out.append([sex, y, colour, n, total, round(n / total, 4), sourced])
    return out

share = build("data/derived/kit-team-colours.csv", "men") + build("data/derived/kit-women-colours.csv", "women")
with open("data/derived/colour-share.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sex", "season", "colour", "teams", "teams_total", "share", "sourced_teams"])
    w.writerows(share)

for sex in ("men", "women"):
    y = max(r[1] for r in share if r[0] == sex)
    top = sorted([r for r in share if r[0] == sex and r[1] == y], key=lambda r: -r[3])[:4]
    print(sex, y, [(r[2], r[3], r[4]) for r in top])
