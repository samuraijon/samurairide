# Automated accessibility scan AUD-011

**Date:** 2026-12-11 · **Scope:** 106 template witnesses covering all 9,940 built pages · **Method:** `node scripts/axe_scan.mjs`

## What ran

axe-core 4.10 over 106 template witnesses in jsdom (9940 HTML pages are built from them), with the WCAG 2.1 A and AA tags.
jsdom has no layout engine, so `color-contrast` and target-size are switched off, not passed.
That limit is recorded, not hidden: a human must still check contrast and touch targets in a browser.

## Measurements

| Measure | Value |
|---|---|
| Pages scanned | 106 |
| Chart pages scanned | 74 |
| Pages with no violation | 106 |
| Pages with a violation | 0 |
| Distinct rules failed | 0 |
| Violation nodes | 0 |

## Findings

No violation. Every page passes the DOM checks axe can run without a layout engine.

## What a human still has to do (R4/R5)

1. Keyboard-only pass: every chart page and control reachable and operable, focus visible.
2. Screen-reader pass: chart title, answer, method, n and limits read in a sensible order.
3. Contrast and 390 px touch targets: measured in a browser, because jsdom cannot lay out.
4. Comprehension test: a first-time reader explains one finding and one limitation.

These are human judgements. The scan above is evidence of what a machine can check, not a signature.

## Page detail

