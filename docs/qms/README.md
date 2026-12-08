# QM-01 — Quality manual

| Document | QM-01 |
|---|---|
| Version | 1.3 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-12-07 |
| Based on | ISO 9001:2015, used as a design pattern, not a certificate |

This is the manual: the map of the system, not the system itself. Each clause points at the
procedure, work instruction or register that carries it.

---

## 1. Scope

> The design, production, verification, publication and correction of independent cycling trip
> briefs, route cards and field notes at samuraibike.com, including the sources, licences and
> records on which they depend.

Context, interested parties, issues and roles: **REG-14** (`context.md`).

**Excluded:** tours, consulting, booking (parked, plan §23); the engineering consultancy at
samuraijon.com; anything requiring a legal opinion.

## 2. Quality policy

> Every number on this site is traceable to a named source, every absence is stated in words
> rather than filled with invention, and every correction is published rather than quietly made.
> If a figure cannot be traced, it does not ship.

Published in plain language on `/about/`. It is a promise to the reader, not a slogan.

## 3. The process

| # | Process | Procedure | Record |
|---|---|---|---|
| P1 | Source acquisition, control and refresh | PR-01 | REG-01, REG-20 |
| P2 | Production | WI-01 | draft + claims |
| P3 | Verification | PR-02 | FRM-01 |
| P4 | Design and build | PR-09, PR-07 | build log |
| P5 | Release | PR-03 | REG-07 |
| P6 | Monitoring, correction, improvement | PR-04, PR-05, PR-06, PR-10 | REG-06, REG-17, REG-18 |

Interfaces between processes: REG-14 §4.

## 4. Clause coverage

| Clause | Requirement | Carried by |
|---|---|---|
| 4.1 | Internal and external issues | REG-14 §3 |
| 4.2 | Interested parties | REG-14 §2 |
| 4.3 | Scope of the QMS | §1, REG-14 §1 |
| 4.4 | QMS processes and interactions | §3, REG-14 §4 |
| 5.1 | Leadership and commitment | This manual; one owner |
| 5.2 | Quality policy | §2, `/about/` |
| 5.3 | Roles, responsibilities, authorities | REG-14 §5 |
| 6.1 | Risks and opportunities | REG-05 |
| 6.2 | Quality objectives and planning | REG-09 |
| 6.3 | Planning of changes | PR-07 |
| 7.1.1–7.1.4 | Resources, people, infrastructure, environment | §2, REG-15 |
| 7.1.5 | Monitoring and measuring resources | REG-15 (tool and data versions) |
| 7.1.6 | Organisational knowledge | PR-11 §5 |
| 7.2 | Competence | REG-10 |
| 7.3 | Awareness | `/about/`, §2 |
| 7.4 | Communication | §7 |
| 7.5.1–7.5.2 | Documented information, creation and control | PR-12, REG-04 |
| 7.5.3 | Control of documented information | PR-11, PR-12 |
| 8.1 | Operational planning and control | WI-01 |
| 8.2 | Requirements for products and services | PR-10 |
| 8.3 | Design and development | PR-09 |
| 8.4 | External providers | PR-08 |
| 8.5.1 | Control of production | WI-01 |
| 8.5.2 | Identification and traceability | PR-02, REG-01 |
| 8.5.3 | Property belonging to customers | PR-11 §2 |
| 8.5.4 | Preservation | PR-11 §3 |
| 8.5.5 | Post-delivery activities | PR-04 (corrections) |
| 8.6 | Release of products | PR-03, REG-07 |
| 8.7 | Nonconforming outputs | PR-04, REG-06 |
| 9.1.1 | Monitoring, measurement, analysis | REG-09, REG-20, the gates |
| 9.1.2 | Customer satisfaction | PR-10 §5, REG-17 |
| 9.1.3 | Analysis and evaluation | REG-09 review log |
| 9.2 | Internal audit | PR-05, REG-19 |
| 9.3 | Management review | PR-06, FRM-05 |
| 10.1 | Improvement — general | REG-18 |
| 10.2 | Nonconformity and corrective action | PR-04, REG-06 |
| 10.3 | Continual improvement | REG-18 |

## 5. The gates

```bash
bun run qms:check     # sources, licences, citations both ways, claim lint, refresh due dates
bun run qms:refresh   # fetch sources, write state, print worklist (REG-20)
bun run build         # schema, rendering
bun run check:links --internal-only
bun run qms:a11y      # structural accessibility
bun run qms:status    # document reviews, open NCs, stale risks, audit date
# all of it, in order:
bun run qms:release
```

No deploy with a red gate. The gate exists because discipline fails at 23:00 and a script does
not.

## 6. Documented information

The authoritative list — IDs, versions, owners, review dates — is **REG-04**
(`document-register.md`). It is not duplicated here, because a register that exists twice is a
register that will disagree with itself.

Numbering, versioning and withdrawal: PR-12.

## 7. Communication

| What | To whom | When | Channel |
|---|---|---|---|
| Quality policy | Readers | Always | `/about/` |
| Sources, licences, read dates | Readers | Every source change | `/sources/` |
| Corrections | Readers | When a visible fact changes | The page + `/contact/` |
| Release record | Self, future collaborator | Every release | REG-07 |
| NC and CAPA | Self | Within the SLA | REG-06 |
| Audit findings | Self | Quarterly | Audit report + PR-06 |
| Personal data handling | Readers | Always | `/privacy/` |

## 8. Deliberately not applicable

| Clause | Why |
|---|---|
| 7.1.5.2 measurement traceability | No instruments; tool versions are recorded instead (REG-15) |
| 8.2.3 review of orders | No orders taken |
| 8.5.1 f) validation of processes | Content is verified by inspection, not by a process validation regime |
| 8.5.3 customer property (physical) | Digital submissions only, handled under PR-11 |

## 9. Cadence

| What | When | Record |
|---|---|---|
| Gate | every release | REG-07 |
| KPI row | monthly | REG-09 |
| Source refresh | monthly / quarterly / annual by grade | REG-20 |
| Discovery sweep | monthly | REG-20 §4 |
| Document reviews | per REG-04 | PR-12 |
| Internal audit | quarterly | REG-19 |
| Management review | twice a year | FRM-05 |
| Risk review | twice a year | REG-05 |

**The deletion rule:** a document not used in a quarter is deleted or merged. This manual is
subject to it too.
