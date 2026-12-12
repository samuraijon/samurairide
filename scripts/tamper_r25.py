"""Inject every chart's headline as a plain literal and check that rule 25 catches it.

For each chart page this adds `<span data-tamper="r25">X</span>` inside
the page's `<h1>`, where X is the headline value from that chart's own
`analysis/<slug>/results.json`. Then it runs the gate once and counts the R25
errors and the charts they name, so the claim "rule 25 covers every published chart" is a
measurement, not an assertion.

The tamper is reverted with `git checkout -- src/pages/charts` and the gate is run
again. The tree must be clean before the test starts.

Run: python3 scripts/tamper_r25.py
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "src/pages/charts"


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, shell=True, capture_output=True, text=True)


def main() -> None:
    dirty = run("git status --porcelain").stdout.strip()
    if dirty:
        print("working tree is not clean; refusing to tamper")
        sys.exit(2)

    charts = list(csv.DictReader(open(ROOT / "data/charts.csv", newline="", encoding="utf-8")))
    injected = []
    for chart in charts:
        slug = chart["page"].strip("/").split("/")[-1]
        path = PAGES / f"{slug}.astro"
        record = json.loads((ROOT / "analysis" / slug / "results.json").read_text())
        literal = record["headline"]["formatted"]
        source = path.read_text(encoding="utf-8")
        if "<h1>" not in source:
            print("no h1:", slug)
            continue
        source = source.replace(
            "<h1>",
            f'<h1><span data-tamper="r25">{literal}</span> ',
            1,
        )
        path.write_text(source, encoding="utf-8")
        injected.append(chart["id"])

    gate = run("node scripts/qms-check.mjs")
    errors = [line for line in gate.stdout.splitlines() if "FAIL R25" in line]
    named = sorted({m.group(0) for line in errors for m in [re.search(r"CH-\d+", line)] if m})
    print(f"tampered {len(injected)} pages")
    print(f"gate exit {gate.returncode}; R25 errors {len(errors)}; charts named {len(named)}")
    missing = sorted(set(injected) - set(named))
    if missing:
        print("NOT CAUGHT:", ", ".join(missing))

    run("git checkout -- src/pages/charts")
    again = run("node scripts/qms-check.mjs")
    print(f"after revert: gate exit {again.returncode}")
    ok = gate.returncode != 0 and len(errors) == len(charts) and len(named) == len(charts) and again.returncode == 0
    print("RESULT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
