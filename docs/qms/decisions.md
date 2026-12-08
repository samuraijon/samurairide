# REG-11 — Decision log

| | |
|---|---|
| Document | REG-11 |
| Version | 1.4 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-03-07 |

Every decision a reader of this project would otherwise have to reconstruct from 27 sections of
plan. Status: `active`, `superseded`, `parked`. A decision is never deleted; it is superseded.

| ID | Date | Decision | Rationale | Status | Where |
|---|---|---|---|---|---|
| D-001 | 2026-12-06 | Palette stays PMS 279 blue; creative work happens in layout and data colour, not a new identity | The blue is the brand; changing it resets recognition for no gain | active | §15 |
| D-002 | 2026-12-07 | Draw our own route geometry from OSM; import publisher files only where the licence allows | A line we cannot licence is a line we cannot fix | active | §15, P2 |
| D-003 | 2026-12-07 | Link, never host, files that are all-rights-reserved or NC | Advertising makes the site commercial; NC is out | active | PR-01 |
| D-004 | 2026-12-07 | Base pages get the full eleven-block scope | The question “what can I ride from this bed” is the point | active | §15, P3 |
| D-005 | 2026-12-07 | Host on Cloudflare Pages, source on GitHub | Free redirects and headers; GitHub Pages has neither | active | §15 |
| D-006 | 2026-12-07 | Place order: Calpe, Mallorca, Taiwan first | Already briefed or nearly so; winter-sun demand | active | §13 |
| D-007 | 2026-12-07 | One domain, one brand; Échappée parked | With no tours to sell, a second brand carries nothing | active | §21.7, §23 |
| D-008 | 2026-12-07 | No tours, no booking, no consulting — commercial layer is future work | Package-travel exposure and supplier risk for a one-person site | active | §23.1, P9 |
| D-009 | 2026-12-07 | Échappée is a content quarry: places, climbs, calendar as leads only | Its copy is marketing; every fact gets re-sourced | active | §23, REG-08 |
| D-010 | 2026-12-07 | Twelve-section page spine, with the nine-block contract as payload | A page needs a head, an argument and a tail; blocks alone do not | active | §17 |
| D-011 | 2026-12-07 | Planned pages never use the past tense about riding | Cheapest honesty control; a reader can hear it | active | PR-02 §5 |
| D-012 | 2026-12-07 | ISO 9001 used as a design pattern, not a certificate | Certification is theatre for a one-person publisher; the controls are not | active | QM-01 |
| D-013 | 2026-12-07 | REG-01 lives in TypeScript, not Markdown | The gate must read it; a register nobody executes drifts | active | QM-01 §6 |
| D-014 | 2026-12-07 | Release gate: `qms:check` → build → links → a11y, no bypass | Discipline fails at 23:00; scripts do not | active | PR-03 |
| D-015 | 2026-12-07 | AdSense deferred until traffic and consent; NC licences refused now, ahead of it | Cheap to decide once, expensive to retrofit | active | P8 |
| D-016 | 2026-12-07 | Six Mallorca cards verified on distance and grade against the publisher's route pages; ascent remains the Consell plan's figure | What the public pages publish is what we could re-read today; the residual is stated rather than hidden | active | REG-12 |
| D-017 | 2026-12-07 | A publisher's signed distance and an OSM road measurement may disagree; where they do, no line is drawn | A router follows the shortest legal path between the same places, a signed route follows specific roads. Trimming the line or widening the tolerance would make a true page false | active | REG-12, PR-09 |
| D-018 | 2026-12-07 | Route waypoints come from the route page's own description before any external data is acquired | The page already names the villages, passes and split distances; a generic shortest road is not the route, and the first attempt proved it | active | `scripts/build-geometry.mjs` |
| D-019 | 2026-12-07 | Every change is committed as it is made, not batched at the end | A gate that passes on an uncommitted tree proves nothing about what was shipped; the commit is the record the release points at | active | PR-03, REG-07 |
| D-020 | 2026-12-08 | Every iteration ends in one commit; push immediately when a remote exists, and record the commit. Where no remote exists, record that push is unavailable rather than claiming it | The commit is local truth; a push is a separate, verifiable act. Written when this checkout had no remote | superseded by D-021 | PR-11, `docs/plan.md` |
| D-021 | 2026-12-08 | GitHub is the remote: `origin` is `https://github.com/samuraijon/samuraibike.git`, the published branch is `main`, and every commit is published with `bun run qms:push`, which reads the branch back and records the push in REG-21. A push that cannot be verified is not recorded, and credentials live only in the environment | D-020 assumed no remote, but the repository exists and this branch descends from its `main`, so publication is a fast-forward. Making the ledger the product of a read-back turns a push into an auditable fact instead of a claim | active | PR-11, REG-21, `docs/plan.md` |
