# Rewrite brief v23 — operative extract

The owner supplied the full brief (197,046 characters) as an attachment on 11 December 2026. This
file records the parts that govern the current work, so a new session can resume from the repository.
Where this extract is shorter than the brief, the brief controls.

## What the site is for

The data encyclopedia of cycling: everything that can be counted, plotted, modelled or cross-correlated.
"Data is beautiful", not a news site. Every page asks a question, answers it with real data and a good
chart, and states its limits. Visual first, light on text. Cover every race and every branch, stay
current, make money without letting money touch the content.

## Ground rules (short form)

1. No simulated, seeded or demo data. Labelled model outputs from real inputs are allowed.
2. Every number on a page comes from code (`analysis/<qid>/results.json`), and a check fails on a mismatch.
3. Do not load full datasets into the agent's context; print shapes, schemas and counts.
4. Crawl with adaptive speed, backoff, caching, checkpoints and a source register.
5. Open data first: dumps and APIs before page scraping.
6. Privacy: pros by name; amateurs and private people by keyed-hash ID, with names, street addresses,
   licence numbers and photos removed. Birth date, town, age group, sex and club may stay. Turning pro
   makes a rider a public figure from then on. Where de-identification applies, align with ISO 9001,
   ISO/IEC 20889 and ISO/IEC 29100, supported by a proportionate subset of ISO/IEC 27001 controls.
   Aligned, not certified. Record the technique, the residual risk and the review in `qms/ims/`.
7. No circular predictors; each analysis lists banned predictors in `variables.csv`.
8. Every model states within-unit or between-unit.
9. Push after every phase and after any step over 30 minutes of compute.
10. Never change repository visibility, settings, default branch, deploy keys or DNS, and never push to
    `main`, without the owner's explicit yes **in a later message**. Ask, stop, wait.

## QMS gate (§10.2), the twelve items

1. A page number differs from `results.json`
2. A chart lacks source, licence, n, period or last-updated
3. A question page breaks the template
4. An indexed entity page is thin
5. An amateur's name or direct identifier appears (FATAL)
6. A banned circular variable is used as a predictor
7. Broken internal links, missing image credits, missing alt text
8. A source is overdue for refresh
9. A modelled output is unlabelled or shows no uncertainty
9b. Non-commercial or no-derivatives data is used wrongly
10. Layout checks fail
11. A cited DOI does not resolve
12. US spellings in page text

Severities (§10.5): **FATAL** stops the build and keeps the last good version live; **WARNING** publishes
and logs; **INFO** goes in the weekly digest. A fatal opens or updates a GitHub issue.

## Phases (§13)

- **Phase 0**: log AUD-005 and its CAPAs, update the QMS and gate first, clean up, `STATUS.md`, push.
- **Phase 1**: ingest the Tier 0 data already held, in full; Wikidata cycling; LeTourDataSet; OSM;
  counters; GBFS; GoldenCheetah metrics; team universe; route archive.
- **Phase 2**: variable audit (`variables.csv`).
- **Phase 3**: descriptives and an "About the data" page.
- **Phase 4**: analysis with `PREREG.md`, matched models and uncertainty.
- **Phase 5**: templates, ≥60 question pages, thumbnails, staging site, interactives, performance budgets.
- **Phase 6**: About the data, Methods, Limitations, Credits; verified literature; British English.
- **Phase 7**: monetisation and deploy, each step with the owner's yes.

## Trust pages (§19)

About, imprint (Dutch art. 3:15d BW), disclaimer, privacy, cookie settings, terms, credits, corrections,
methods, advertising, accessibility, changelog.

## Working protocol (§14)

`STATUS.md` is the single checklist. Numbers, not adjectives. One commit per step. Save state before the
context fills. If a source is blocked, log it and move on. The agent drafts legal pages; the owner has
them checked before AdSense goes live.
