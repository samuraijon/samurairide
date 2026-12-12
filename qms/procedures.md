# Procedures

> QMS-PR-001…008 · rev 3 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: rev 2
>
> Rev 3 corrects the header to include PR-008. Rev 2 added PR-007 under CR-003 and NC-004.

---

## PR-001 — Source qualification and usage basis (8.4)

**Purpose.** Admit a source only when we know **both** how good it is and what we are allowed to do with it. Those are two questions, and answering them with one letter is why the project spent its first weeks able to use open licences only — which quietly excluded the academic literature and official statistics that a paper cites every day.

**Trigger.** A question needs data that is not yet in the register.

1. **Find the origin** — the statistical agency, governing body, organiser, depositor or manufacturer — before any aggregator.
2. **Class is provenance**, not permission: **A** primary record · **B** compiled reference · **C** official but proprietary · **D** competitor/proprietary with its own terms · **E** unverifiable.
3. **Basis is permission.** Every row carries one:

| `usage_basis` | What it allows | What it does not |
|---|---|---|
| `open-licence` | hold, rederive, republish, with attribution | exceed the licence terms |
| `owner-authored` | everything | — |
| `official-facts` | quote facts and short passages, cite the source | bulk redistribution unless the licence allows it |
| `academic-citation` | analyse a lawfully accessed research dataset and publish **derived measurements**, cited | redistribute the dataset, mirror it, or serve the raw file |
| `permission-required` | nothing until written permission is recorded | any use |
| `prohibited` | nothing | any use |

4. **Citation is a basis, not a licence.** It rests on four narrow things: facts are not copyrightable; short quotation with attribution is permitted; deposited data may be analysed under the depositor's research terms; and database right limits *bulk extraction* rather than citation. So what gets published under this basis is the figure — the coefficient, the share, the count — and never the dataset.
5. **Cite as a paper would.** Author, year, title, publisher, DOI or version, access date, and one line on what was taken. The string lives in the register row and in the chart caption. `qms-check` rule 2 refuses an `academic-citation` row without a `Cite:` string and a stable URL or DOI.
6. **Derived, not redistributed.** Under `official-facts` and `academic-citation` the raw file stays in gitignored `data/raw/`, is never committed, and is never served by the site. Only derived tables and charts are published.
7. **Unknown terms means `permission-required`.** It is recorded and unused. It is not "pending forever" and it is not silently dropped.
8. **Bulk extraction from a competitor database stays `prohibited`** — database right plus their terms. Citing a single fact from such a source, as a paper would, is not the same act as harvesting it, and the difference is written down rather than assumed.
9. Re-verify Class A/B sources within 12 months (QO-9), or on notification of a change.

**Records.** `data/register.csv` (`class`, `usage_basis`, `licence`, `notes` with `Cite:`). **Owner.** Data Steward.

---

## PR-002 — Retrieval and traceability (8.5.2)

**Purpose.** Make every published number reconstructible.

1. Retrieve with a stable User-Agent; respect robots.txt and rate limits.
2. Store the raw response in `data/raw/` (gitignored) and record `DS`: URL, retrieval timestamp, HTTP status, byte size, **SHA-256**.
3. Never edit raw data by hand. Corrections happen in derivation, under a `CR`.
4. Derived table records `DT`: recipe script, input `DS` hashes, output hash, row count.
5. Charts and studies cite the `DT`; pages cite the release manifest.

**Records.** `DS`, `DT`, manifest. **Owner.** Data Steward.

---

## PR-003 — Derivation and verification (8.3, 8.5.1)

**Purpose.** Ensure a computed value is computed, checked and reproducible.

1. Predefine the rule that can change the answer (e.g. *distance is as-ran*, not planned).
2. Write the derivation as a script; no manual arithmetic in prose.
3. Verify: recompute the published value from its inputs inside the build; fail on mismatch.
4. Where a source conflates two quantities, add a field that expresses the difference and annotate it.
5. Record the rule in the method note and in the chart caption.

**Records.** Script, `DT`, verification output. **Owner.** Data Steward; L2 sign-off for method choice.

---

## PR-004 — Chart and study production and review (8.3, 8.2)

**Purpose.** Produce content that meets a stated requirement before it is drawn.

1. **Requirements review:** record the question, audience, source class, n, acceptance criteria and the falsifier. No falsifier, no study.
2. **Design output:** chart spec (question, encoding, axes, uncertainty measure) or study page (twelve sections).
3. **Verification:** does the output meet the inputs? Feasibility gate plus `qms-check`.
4. **Review:** L1 data review, plus L2 methods for any statistical claim, plus L3 editorial for any claim of cause, harm, or humour.
5. **Validation:** the comprehension test (QO-8) — can a first-time reader state the finding and one limitation?

**Records.** `CH`, `ST`, review notes. **Owner.** Editorial Reviewer; Publisher executes.

---

## PR-005 — Release gate (8.6, 9.2)

**Purpose.** Nothing reaches the public without passing the gate and leaving a record.

1. Build must pass; `qms-check` must pass.
2. Audit sample: all release-1 charts, 20% of the rest.
3. Any **major** finding blocks release until closed.
4. Record `PG` and the release manifest: site version, data version, script versions.
5. Sign: role, name, date. The Publisher may not sign content it authored.

**Records.** `PG`, manifest, `AUD`. **Owner.** Publisher.

---

## PR-006 — Nonconformity, correction and CAPA (8.7, 10.2, 6.3)

**Purpose.** Make failure visible, contained and non-recurring.

1. **Identify** — a reader report, an audit finding, a failed check, or a self-caught error.
2. **Log** `NC` with clause, condition, severity (minor/major) and owner.
3. **Contain** — unpublish or quarantine immediately. Never delete evidence.
4. **Root cause** — 5 whys, recorded.
5. **Corrective action** `CA` — change the process, not just the output.
6. **Effectiveness check** — prove the action prevents recurrence, then close.
7. Any change to published data or method needs a `CR` with downstream impact analysis before it is applied.

**Records.** `NC`, `CA`, `CR`. **Owner.** Quality Owner closes; auditor may raise.

---

## PR-007 — Commit and push every build (7.5.3, 8.5.2)

**Purpose.** A build that exists only in a worktree does not exist. This procedure exists because it was missing: an 840-page build was produced and lost (`NC-004`).

1. **Every build pass ends with a commit.** `git add -A`, commit, push. No exceptions for unfinished work — incomplete work is committed with a message that says so.
2. **Commit before verification if verification spans more than one pass.** Never leave a verified tree uncommitted while running something else.
3. **The push is part of done.** A pass that ends with the tree dirty, or with no remote, is a nonconformity against this procedure, not a note at the end of a report.
4. **Create the remote first.** If no `origin` exists, creating it is the first step of the pass, not a later task.
5. **Raw data stays out, derived data goes in.** `data/raw/` remains gitignored, but every retrieval is registered with a hash so it can be re-fetched; code and derived artefacts are always committed.

**Records.** `git log`, `origin`. **Owner.** Whoever runs the build.

---

## PR-008 — Monitoring, source refresh and discovery (9.1, 8.4)

**Purpose.** A reference site fails by going stale, not by being wrong once. Every published number is a snapshot of a source on a date; this procedure decides how long a snapshot may be trusted, and how the next one is found.

1. **Grade every row at registration.** Each `data/register.csv` row carries a refresh grade (`R1` live, 31 days; `R2` quarterly, 92 days; `R3` annual, 366 days; `R4` event-driven). The assignment rule is PLAN §29.1 and is mechanical: first match wins, so two people grading the same row reach the same answer. `R4` is for versioned deposits and owner-authored data, which are watched for a new version rather than a clock.
2. **The gate enforces the grade.** `qms-check` rule 13 runs `scripts/refresh_due.py --check` and fails the release when any row is more than 14 days past `next_due`. The grace exists so one missed day does not block an unrelated fix; it is not a licence to drift.
3. **Run the queue as a worklist.** `python3 scripts/refresh_due.py --write` prints the rows due and writes `data/derived/refresh-queue.csv`. Order by grade, then by how many charts depend on the row.
4. **A refresh is a re-retrieval, not a glance.** Fetch the source again, hash it, compare with the stored hash. Three outcomes, all recorded: unchanged (move `last_verified`, record "checked, unchanged" — this is a result, not a non-event); changed (new `DS` retrieval, new hash, recompute derived tables, update the chart's `n` and data date, raise a `CR`); gone (quarantine the row, apply RISK-D03, and either find a successor source or withdraw the chart under §11).
5. **Sweep monthly for what is not yet held.** On the first build of each month, run the discovery pass in PLAN §29.3: a fixed set of registries and seed queries, one `qms/records/discovery-log.csv` row per query, one `data/candidates.csv` row per candidate with licence, class, coverage and a decision. The licence gate (PR-001) runs **before** any download.
6. **New data must answer a new question.** A candidate is only accepted with a named question it can answer that the current catalogue cannot. Accepted candidates enter the §23 study catalogue; rejected ones keep their reason, so the same dead end is not re-walked next month.
7. **Escalate rather than accumulate.** A row that has been overdue for two intervals, or a sweep that has been skipped twice, is a nonconformity against this procedure (`NC`), not a backlog item.

**Records.** `data/register.csv`, `data/derived/refresh-queue.csv`, `qms/records/discovery-log.csv`, `data/candidates.csv`, `CR`/`NC` logs. **Owner.** Data Steward; Quality Owner for escalation.
