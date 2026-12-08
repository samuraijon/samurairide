# REG-05 — Risk and opportunity register

| | |
|---|---|
| Document | REG-05 |
| Version | 1.2 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-06-07 |

Review twice a year (PR-06), or immediately after an NC-A. Likelihood and impact: L / M / H.
Owner is Jon for all rows; a one-person business has one owner and pretending otherwise is
paperwork theatre.

| # | Risk | L | I | Mitigation | Last reviewed |
|---|---|---|---|---|---|
| R-01 | A fabricated or unchecked fact publishes | M | H | Verification (PR-02), S-IDs, gate, quarterly audit | 2026-12-07 |
| R-02 | Licence breach — photo or route file | M | H | Allowlist in the gate; NC/ND refused; link-only for all-rights-reserved | 2026-12-07 |
| R-03 | Stale data — fares, closures, seasons, events | H | M | Grade-based review dates and a monthly probe that writes status, URL and fingerprint (REG-20); changed sources are reviewed, not auto-edited | 2026-12-08 |
| R-04 | Link rot | H | L | Link audit each release; quarterly sample in the internal audit | 2026-12-07 |
| R-05 | Tool dependency — BRouter, OSM, NASA POWER, Open-Meteo | M | M | Cache geometry in the repo; document fallbacks (MET Norway); no runtime dependency on a single API | 2026-12-07 |
| R-06 | Single point of failure — one person, no handover | M | H | Everything in git; procedures written for a stranger; no unrecorded local state | 2026-12-07 |
| R-07 | Search or platform dependency | H | M | Email list; direct traffic; no single-channel model; content that earns links | 2026-12-07 |
| R-08 | Legal exposure from selling travel | L | H | Commercial layer parked; advice-only if it ever returns; package-travel advice before any booking | 2026-12-07 |
| R-09 | Data loss | L | H | Git remote; reproducible scripts; periodic archive | 2026-12-07 |
| R-10 | Accessibility failure | M | M | Hidden tables for charts; keyboard cursor; axe pass from P5; manual checklist item 12 | 2026-12-07 |
| R-11 | Unlicensed image from a “free” stock site | M | M | Allowlist is licence-based, not site-based; source URL recorded per photo | 2026-12-07 |
| R-12 | Scope creep — building the tour business instead of the site | H | M | Commercial layer parked in the plan; P9 closed until the name and legal position are settled | 2026-12-07 |

| R-13 | Claim lint is advisory, not blocking | M | M | Escalate to an error once the baseline is clean for two releases; trigger recorded in REG-09 | 2026-12-07 |
| R-14 | Manual accessibility pass not done | M | M | Static gate covers structure; manual pass deferred to P5, trigger in REG-13 | 2026-12-07 |
| R-15 | Plan carries historical sections with superseded wording | L | L | Status labels + decision log REG-11; no reader sees the plan | 2026-12-07 |
| R-16 | DINish is embedded on every page and its web/commercial licence is unconfirmed | M | H | Confirm the licence with the foundry; replace the font before advertising if it does not permit commercial web use (REG-16) | 2026-12-07 |
| R-17 | A new official catalogue or open dataset is missed, so the site falls behind the sources | M | M | Monthly discovery sweep with a dated candidate log (REG-20 §4); the scheduled probe catches dead and moved URLs; quarterly cohort check | 2026-12-08 |

## Opportunities

- **Traceability as a differentiator.** No competitor shows a source register. `/sources/` is
  cheap and unreplicable without the discipline behind it.
- **Corrections as content.** A public log of what changed builds more trust than a claim of
  accuracy.
- **The register as a dataset.** Once S-IDs are universal, a per-place source view is a small
  component, not a project.
