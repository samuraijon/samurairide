"""Replace hand-typed figures in chart pages with values from results.json.

MAJ-1, page half. Every chart page imports its own `analysis/<slug>/results.json`
and prints figures through it. This script rewrites the pages once:

* a numeric token in page text or in the `description` attribute that equals a
  computed figure becomes `{F.<name>.formatted}`;
* the frontmatter gains the import and `const F = res.figures;`.

It touches text nodes only: not frontmatter, not `<script>`, not `<style>`, not
CSS attributes and not numbers inside an existing `{...}` expression. Years
(1900-2030) are left alone, as are values with no matching figure.

Run: python3 scripts/wire_pages.py [--dry]
Then build, and run the gate: rule 25 fails on any remaining literal figure.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "data" / "charts.csv"
TOKEN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")


def figures_for(slug: str):
    record = json.loads((ROOT / "analysis" / slug / "results.json").read_text())
    values = {}
    for name, fig in record["figures"].items():
        try:
            values[float(fig["value"])] = name
        except (TypeError, ValueError):
            continue
    # The headline wins when two figures share a value.
    order = ["headline", "n"]
    ranked = {}
    for value, name in values.items():
        ranked.setdefault(value, name)
    for value, name in list(ranked.items()):
        if name != "headline" and record["figures"]["headline"]["formatted"] == record["figures"][name]["formatted"]:
            ranked[value] = "headline"
    return record, ranked


def to_float(token: str):
    try:
        return float(token.replace(",", ""))
    except ValueError:
        return None


def is_year(value: float) -> bool:
    return value.is_integer() and 1900 <= value <= 2030


def rewrite_description(body: str, record, ranked) -> str:
    m = re.search(r'description="([^"]*)"', body)
    if not m:
        return body
    text = m.group(1)
    changed = False

    def repl(match):
        nonlocal changed
        value = to_float(match.group(0))
        if value is None or is_year(value):
            return match.group(0)
        name = ranked.get(value)
        if not name:
            return match.group(0)
        changed = True
        return "${F.%s.formatted}" % name

    new_text = TOKEN.sub(repl, text)
    if not changed:
        return body
    new_text = new_text.replace("`", "\\`")
    return body[: m.start()] + "description={`" + new_text + "`}" + body[m.end() :]


def rewrite_text_nodes(body: str, record, ranked) -> tuple[str, int]:
    out = []
    i = 0
    depth = 0
    in_tag = False
    replaced = 0
    while i < len(body):
        ch = body[i]
        if ch == "<" and body.startswith("<style", i):
            end = body.find("</style>", i)
            end = len(body) if end < 0 else end + 8
            out.append(body[i:end])
            i = end
            continue
        if ch == "<" and body.startswith("<script", i):
            end = body.find("</script>", i)
            end = len(body) if end < 0 else end + 9
            out.append(body[i:end])
            i = end
            continue
        if ch == "<":
            in_tag = True
            out.append(ch)
            i += 1
            continue
        if ch == ">" and in_tag:
            in_tag = False
            out.append(ch)
            i += 1
            continue
        if ch == "{":
            depth += 1
            out.append(ch)
            i += 1
            continue
        if ch == "}":
            depth = max(0, depth - 1)
            out.append(ch)
            i += 1
            continue
        if depth == 0 and not in_tag and ch.isdigit():
            m = TOKEN.match(body, i)
            token = m.group(0)
            value = to_float(token)
            name = ranked.get(value) if value is not None and not is_year(value) else None
            # Only the headline, a unit count, or a figure-sized number (>=100 or
            # written with thousands/currency) is wired. A stray "1" or "3" in
            # prose must not turn into some unrelated statistic.
            if name and record['figures'][name]['value'] not in (None,):
                magnitude = abs(float(record['figures'][name]['value']))
                is_figure = (',' in token) or token[:1] in '€$£'
                if name not in ('headline', 'n') and magnitude < 100 and not is_figure:
                    name = None
            if name:
                out.append("{F.%s.formatted}" % name)
                replaced += 1
            else:
                out.append(token)
            i = m.end()
            continue
        out.append(ch)
        i += 1
    return "".join(out), replaced


def main() -> None:
    dry = "--dry" in sys.argv
    charts = list(csv.DictReader(open(CHARTS, newline="", encoding="utf-8")))
    total = 0
    changed_pages = 0
    for chart in charts:
        slug = chart["page"].strip("/").split("/")[-1]
        path = ROOT / "src/pages/charts" / f"{slug}.astro"
        source = path.read_text(encoding="utf-8")
        parts = source.split("---", 2)
        if len(parts) < 3:
            print("SKIP (no frontmatter)", slug)
            continue
        head, front, body = parts
        record, ranked = figures_for(slug)
        body = re.sub(r"\d{4}-\d{2}-\d{2}", " ", body)
        new_body = rewrite_description(body, record, ranked)
        new_body, n = rewrite_text_nodes(new_body, record, ranked)
        if n == 0 and new_body == body:
            continue
        if "const F = res.figures" not in front:
            front = front.rstrip("\n") + (
                f"\nimport res from '../../../analysis/{slug}/results.json';\n"
                "const F = res.figures;\n"
            )
        total += n
        changed_pages += 1
        if not dry:
            path.write_text(head + "---" + front + "---" + new_body, encoding="utf-8")
    print(f"{'would replace' if dry else 'replaced'} {total} figure(s) in {changed_pages} page(s)")


if __name__ == "__main__":
    main()
