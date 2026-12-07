# Procedures

> QMS-PR-001…007 · rev 2 · owner: Quality Owner · effective 2026-12-07 · approver: Quality Owner
>
> Rev 2 adds PR-007 under CR-003 and NC-004.

---

## PR-001 — Source qualification and supplier control (8.4)

**Purpose.** Admit a dataset only when its licence and terms are known and recorded.
**Trigger.** A question needs data that is not yet in the register.

1. Search for the **origin** — the statistical agency, governing body, organiser or manufacturer — before any aggregator.
2. Classify: **A** open licence · **B** official/statutory · **C** press/editorial · **D** restricted/derive-only · **E** blocked.
3. Record `SRC`: name, URL, licence, class, coverage, unit of observation, refresh cadence, redistribution rights, verification date.
4. If the licence cannot be established, the source is **E** and no chart may use it. It is not "pending" forever.
5. Re-verify every Class A/B source within 12 months (QO-9), or on notification of a change.

**Records.** `data/register.csv`. **Owner.** Data Steward.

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
