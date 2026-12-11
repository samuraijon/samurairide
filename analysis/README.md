# analysis/

One directory per chart page. `results.json` is generated from `data/charts.csv` by
`scripts/emit_results.py`; never edit it by hand. `qms-check` rule 24 fails when a chart
page disagrees with its record, or when a chart has no record.

`figures` is the slot for the numbers a page prints. It is empty for now: the prose and
plot values are still written inside the `.astro` files, and closing that part of MAJ-1
means moving each printed number into `figures` and reading it from there.
