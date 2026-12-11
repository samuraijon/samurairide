"""Internal site audit (AUD-006): measure the built site, do not assume it.

Reads `dist/` after a build and writes `qms/records/audits/AUD-006.md` with the
counts it measured, the findings it graded, and the command it ran. The gate
(qms-check) stays the release blocker; this audit is the wider, slower look that
§10.4 asks for once a release.

Grades follow AUD-005: MAJOR (correctness, lawfulness, credibility), MINOR
(partly met or isolated lapse), OBS (observation).

Run: python3 scripts/audit_site.py [--id AUD-006]
"""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
RECORDS = ROOT / "qms" / "records" / "audits"

WORDS = re.compile(r"\s+")


def run(cmd: str) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=ROOT, shell=True, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def prose_words(html: str) -> int:
    text = re.sub(r"<svg[\s\S]*?</svg>", " ", html)
    text = re.sub(r"<script[\s\S]*?</script>", " ", text)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return len([w for w in WORDS.split(text) if w])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default="AUD-006")
    args = ap.parse_args()
    audit_id = args.id

    if not DIST.exists():
        raise SystemExit("dist/ missing: run npm run build first")

    pages = list(DIST.rglob("*.html"))
    charts = sorted((DIST / "charts").glob("*/index.html"))
    sizes = sorted(((p.stat().st_size, p) for p in pages), reverse=True)
    chart_words = {p.parent.name: prose_words(p.read_text(errors="ignore")) for p in charts}

    gate_code, gate_out = run("node scripts/qms-check.mjs")
    r24 = "R24" in gate_out and "74 results.json record(s) for 74 charts" in gate_out
    warnings = re.search(r"(\d+) warning", gate_out)

    broken = []
    for page in pages:
        html = page.read_text(errors="ignore")
        for m in re.finditer(r'href="(/[^"#?]*)"', html):
            target = m.group(1)
            if target.startswith(("/api/", "//")):
                continue
            path = target.strip("/")
            candidates = [
                DIST / path / "index.html",
                DIST / f"{path}.html",
                DIST / path,
            ]
            if not any(c.exists() for c in candidates):
                broken.append((str(page.relative_to(DIST)), target))
    missing_alt = sum(1 for p in pages if re.search(r"<img (?![^>]*\balt=)", p.read_text(errors="ignore")))

    trust = ["about", "imprint", "privacy", "terms", "disclaimer", "corrections", "accessibility", "advertising", "method"]
    trust_missing = [t for t in trust if not (DIST / t / "index.html").exists()]

    records = list((ROOT / "analysis").glob("*/results.json"))
    small_n = 0
    hash_bad = []
    for rec_path in records:
        rec = json.loads(rec_path.read_text())
        if rec.get("n", 0) < 100:
            small_n += 1
        table = ROOT / rec["table"]["path"]
        actual = hashlib.sha256(table.read_bytes()).hexdigest() if table.exists() else ""
        if actual != rec["table"]["sha256"]:
            hash_bad.append(rec["chart"])

    median_words = sorted(chart_words.values())[len(chart_words) // 2] if chart_words else 0

    findings = []
    if gate_code != 0:
        findings.append(("MAJOR", "Gate fails", "`node scripts/qms-check.mjs` exits non-zero"))
    if broken:
        findings.append(("MAJOR", "Broken internal links in the built site", f"{len(broken)} link(s), e.g. {broken[:3]}"))
    if hash_bad:
        findings.append(("MAJOR", "results.json hash drift", f"{len(hash_bad)} chart(s): {hash_bad[:5]}"))
    if missing_alt:
        findings.append(("MINOR", "Image without alt text", f"{missing_alt} page(s)"))
    if trust_missing:
        findings.append(("MINOR", "Trust page missing", ", ".join(trust_missing)))
    if sizes and sizes[0][0] > 500 * 1024:
        findings.append(("MINOR", "Large page", f"{sizes[0][1].relative_to(ROOT)} is {sizes[0][0] / 1024:.0f} KB"))
    thin = [k for k, w in chart_words.items() if w < 300]
    if thin:
        findings.append(("MINOR", "Chart page under 300 words", f"{len(thin)} page(s): {thin[:5]}"))
    if median_words > 600:
        findings.append(
            (
                "MINOR",
                "Chart prose above the 600-word guide",
                f"median {median_words} words; §8.1 asks for a 300–600-word story",
            )
        )
    if any(w > 2500 for w in chart_words.values()):
        findings.append(("OBS", "Chart page over 2,500 words", str([k for k, w in chart_words.items() if w > 2500][:3])))

    lines = [
        f"# Internal audit {audit_id}",
        "",
        f"**Date:** {date.today().isoformat()} · **Scope:** built site in `dist/` · **Method:** `python3 scripts/audit_site.py`",
        "",
        "## Measurements",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| HTML pages | {len(pages)} |",
        f"| Chart pages | {len(charts)} |",
        f"| Gate | exit {gate_code}; {warnings.group(1) + ' warning(s)' if warnings else 'no warning line'} |",
        f"| Rule 24 coverage | {'74 of 74' if r24 else 'not reported'} |",
        f"| results.json records | {len(records)} |",
        f"| Charts with n < 100 | {small_n} |",
        f"| Median chart prose | {median_words} words |",
        f"| Largest page | {sizes[0][1].relative_to(ROOT)} · {sizes[0][0] / 1024:.0f} KB |",
        f"| Broken internal links | {len(broken)} |",
        f"| Images without alt | {missing_alt} |",
        f"| Trust pages missing | {len(trust_missing)} |",
        f"| Table hashes mismatched | {len(hash_bad)} |",
        "",
        "## Findings",
        "",
    ]
    if findings:
        lines += ["| Grade | Finding | Evidence |", "|---|---|---|"]
        for grade, title, evidence in findings:
            lines.append(f"| {grade} | {title} | {evidence} |")
    else:
        lines.append("No findings. The gate passes, every internal link resolves, every image has alt text, all trust pages exist and every recorded table hash matches.")
    lines += [
        "",
        "## Gate output (tail)",
        "",
        "```",
        "\n".join(gate_out.strip().splitlines()[-4:]),
        "```",
        "",
    ]
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / f"{audit_id}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{audit_id}: {len(findings)} finding(s); gate exit {gate_code}; pages {len(pages)}; charts {len(charts)}")
    for grade, title, evidence in findings:
        print(f"  {grade}: {title} — {evidence}")


if __name__ == "__main__":
    main()
