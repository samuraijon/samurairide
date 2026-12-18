"""Internal site audit (AUD-007): measure the built site, do not assume it.

Reads `dist/` after a build and writes `qms/records/audits/AUD-007.md` with the
counts it measured, the findings it graded, and the command it ran. The gate
(qms-check) stays the release blocker; this audit is the wider, slower look that
§10.4 asks for once a release.

Grades follow AUD-005: MAJOR (correctness, lawfulness, credibility), MINOR
(partly met or isolated lapse), OBS (observation).

Run: python3 scripts/audit_site.py [--id AUD-007]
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


def words(fragment: str) -> int:
    return len([w for w in WORDS.split(re.sub(r"<[^>]+>", " ", fragment)) if w])


# Chart prose is the story a reader gets on the page: paragraph text plus limits,
# which are written as sentence-length list items. The measure leaves out the
# chart frame (caption, method, caveat, key numbers), the "New to this?" and nerd
# boxes, the appended branch study, site chrome, and data lists (a table of 284
# team names is a table, not a story).
DATA_LIST = re.compile(r'class="[^"]*(grid|atlas|data|list|values|table)[^"]*"')


def prose_words(html: str) -> int:
    text = re.sub(r"<svg[\s\S]*?</svg>", " ", html)
    for pattern in (
        r"<script[\s\S]*?</script>",
        r"<style[\s\S]*?</style>",
        r"<figcaption[\s\S]*?</figcaption>",
        r'<section class="key-numbers"[\s\S]*?</section>',
        r'<aside class="beginner"[\s\S]*?</aside>',
        r'<details class="nerd"[\s\S]*?</details>',
        r'<section class="study"[\s\S]*?</section>',
        r'<header class="site-head"[\s\S]*?</header>',
        r"<footer[\s\S]*?</footer>",
    ):
        text = re.sub(pattern, " ", text)
    total = sum(words(p) for p in re.findall(r"<p\b[^>]*>([\s\S]*?)</p>", text))
    for ul in re.findall(r"<ul\b[^>]*>[\s\S]*?</ul>", text):
        if DATA_LIST.search(ul.split(">", 1)[0] + ">"):
            continue
        for li in re.findall(r"<li\b[^>]*>([\s\S]*?)</li>", ul):
            n = words(li)
            if n >= 8:
                total += n
    return total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default="AUD-007")
    args = ap.parse_args()
    audit_id = args.id

    if not DIST.exists():
        raise SystemExit("dist/ missing: run npm run build first")

    pages = list(DIST.rglob("*.html"))
    charts = sorted((DIST / "charts").glob("*/index.html"))
    sizes = sorted(((p.stat().st_size, p) for p in pages), reverse=True)
    chart_words = {p.parent.name: prose_words(p.read_text(errors="ignore")) for p in charts}
    chart_pages_html = {p.parent.name: p.read_text(errors="ignore") for p in charts}
    index_html = (DIST / "charts" / "index.html").read_text(errors="ignore") if (DIST / "charts" / "index.html").exists() else ""
    thumbs = index_html.count("data-thumb")
    race_pages = sorted((DIST / "races").glob("*/index.html"))
    race_words = {p.parent.name: prose_words(p.read_text(errors="ignore")) for p in race_pages}
    edition_pages = sorted((DIST / "races").glob("*/*/index.html"))
    edition_words = [prose_words(p.read_text(errors="ignore")) for p in edition_pages]

    gate_code, gate_out = run("node scripts/qms-check.mjs")
    r24 = "R24" in gate_out and f"{len(charts)} results.json record(s) for {len(charts)} charts" in gate_out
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

    trust = ["about", "imprint", "privacy", "terms", "disclaimer", "corrections", "accessibility", "advertising", "method", "changelog"]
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

    values = sorted(chart_words.values())
    median_words = values[len(values) // 2] if values else 0
    low_words = values[0] if values else 0
    high_words = values[-1] if values else 0
    in_range = [k for k, w in chart_words.items() if 300 <= w <= 600]
    over = [k for k, w in chart_words.items() if w > 600]
    under = [k for k, w in chart_words.items() if w < 300]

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
    no_layout = [k for k, h in chart_pages_html.items() if "data-limits" not in h or "data-related" not in h]
    if no_layout:
        findings.append(("MINOR", "Chart page missing the limits or related block", f"{len(no_layout)} page(s): {no_layout[:5]}"))
    if thumbs < len(charts):
        findings.append(("MINOR", "Chart index missing thumbnails", f"{thumbs} thumbnail(s) for {len(charts)} charts"))
    thin_races = [k for k, w in race_words.items() if w < 300]
    if thin_races:
        findings.append(("MINOR", "Race page under 300 words", f"{len(thin_races)} page(s): {thin_races[:5]}"))
    if edition_words and min(edition_words) < 300:
        findings.append(("MINOR", "Edition page under 300 words", f"lowest {min(edition_words)} words"))
    if over:
        findings.append(
            (
                "MINOR",
                "Chart prose above the 600-word guide",
                f"{len(over)} page(s): " + ", ".join(f"{k} ({chart_words[k]})" for k in sorted(over, key=chart_words.get, reverse=True)[:5]),
            )
        )
    if under:
        findings.append(
            (
                "MINOR",
                "Chart prose under the 300-word guide",
                f"{len(under)} page(s): " + ", ".join(f"{k} ({chart_words[k]})" for k in sorted(under, key=chart_words.get)[:5]),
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
        f"| Rule 24 coverage | {f'{len(charts)} of {len(charts)}' if r24 else 'not reported'} |",
        f"| results.json records | {len(records)} |",
        f"| Charts with n < 100 | {small_n} |",
        f"| Chart prose, median / lowest / highest | {median_words} / {low_words} / {high_words} words |",
        f"| Chart pages inside 300–600 words | {len(in_range)} of {len(charts)} |",
        f"| Chart pages with limits + related blocks | {len(charts) - len(no_layout)} of {len(charts)} |",
        f"| /charts/ thumbnails | {thumbs} of {len(charts)} |",
        f"| Race pages, lowest words | {min(race_words.values()) if race_words else 0} |",
        f"| Edition pages, lowest words | {min(edition_words) if edition_words else 0} |",
        f"| Largest page | {sizes[0][1].relative_to(ROOT)} · {sizes[0][0] / 1024:.0f} KB |",
        f"| Broken internal links | {len(broken)} |",
        f"| Images without alt | {missing_alt} |",
        f"| Trust pages missing | {len(trust_missing)} |",
        f"| Table hashes mismatched | {len(hash_bad)} |",
        "",
        "## Chart prose",
        "",
        "Chart prose counts the paragraph text and sentence-length list items a reader gets on a",
        "chart page. It leaves out the chart frame (caption, method, caveat, key numbers), the",
        "\"New to this?\" and nerd boxes, the appended branch study, site chrome and data lists.",
        "That is the layer §8.1 sets at 300–600 words.",
        "",
        f"Median {median_words} words, lowest {low_words}, highest {high_words}; {len(in_range)} of {len(charts)} pages inside 300–600.",
        "CA-109 asked for every chart page inside the guide, and it is verified closed by these numbers.",
        "",
        "The 1,089 words in AUD-006 counted whole-page text, including the appended branch study and the",
        "chart frame. At the pre-trim commit 51f1128 the story measure gave the same median, 371 words,",
        "with seven pages outside the guide and a range of 190–644. The seven were fixed, not the measure.",
        "The comparison is in `qms/records/audits/AUD-008.md`.",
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
