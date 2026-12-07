# REG-14 — Context, scope, interested parties and roles

| Document | REG-14 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 4.1, 4.2, 4.3, 4.4, 5.3 |

## 1. Scope of the quality management system (4.3)

> The design, production, verification, publication and correction of independent cycling trip
> briefs, route cards and field notes at samuraibike.com, including the sources, licences and
> records on which they depend.

**Excluded:** commercial travel services, tours, booking, consulting (parked, plan §23); the
engineering consultancy at samuraijon.com; anything requiring a legal opinion.

The scope is deliberately one sentence. If a proposed activity does not fit it, it is a new
project, not scope creep.

## 2. Interested parties (4.2)

| Party | What they need | How it is met | If unmet |
|---|---|---|---|
| **Readers** | A truthful answer to “should I go, when, from where, on what, at what cost” | The brief contract; sources; stated absence | Trust lost, and it is not recoverable with design |
| **Publishers and data authorities** | Attribution, licence compliance, no misrepresentation | REG-01; link-don't-host; “the publisher's figures” wording | Licence complaint, takedown, reputation |
| **Photographers and licensors** | Credit and licence terms honoured | Photo gate; per-file credit | Legal exposure |
| **Advertisers (future)** | Brand-safe, consented inventory | NC licences refused now; consent before ads | Contract breach |
| **Search engines** | Crawlable, canonical, honest metadata | Sitemap, canonicals, noindex on drafts | Traffic collapse |
| **Host and CDN** | Compliant, cache-friendly static output | Static build, no server state | Outage |
| **Self (operator)** | A system that survives a bad week | Written procedures, gate, records | Single point of failure (R-06) |
| **Regulators** | Privacy, consumer, accessibility obligations | REG-17 legal register | Fines, complaints |

## 3. Internal and external issues (4.1)

| Issue | Type | Effect | Response |
|---|---|---|---|
| One person does everything | internal | Bus factor 1; decisions undocumented | Decision log REG-11; procedures written for a stranger |
| No revenue yet | internal | No budget for paid data or legal | AdSense later; sources chosen for free access |
| Sources change without notice | external | Stale figures, dead links | 365-day rule; link audit; archives |
| Competitors publish faster and wrong | external | Pressure to skip verification | The gate; the “no untraceable number” rule |
| Licensing shifts (NC → commercial) | external | A file we link may become unusable | Licence register; refusal of NC for our own assets |
| AI-generated content flooding the niche | external | Reader scepticism | Provenance visible; corrections public |
| Platform dependence (search) | external | Traffic risk | Email list; direct return visits |

## 4. Process interactions (4.4)

| From | To | Interface | Record |
|---|---|---|---|
| P1 Source acquisition | P2 Production | Registered source with an S-ID | REG-01 |
| P2 Production | P3 Verification | Draft + claim list | FRM-01 |
| P3 Verification | P4 Build | Verified content, gate-clean | Gate output |
| P4 Build | P5 Release | Built site | Build log |
| P5 Release | P6 Monitoring | Published site + release record | REG-07 |
| P6 Monitoring | P1/P2 | Corrections, new sources, revised pages | REG-06 |

Nothing moves backwards silently: a correction re-enters as a source or an NC, never as an
undocumented edit.

## 5. Roles and authorities (5.3)

| Role | Who | Authority |
|---|---|---|
| Owner / editor | Jon | Final say on content, scope, release |
| Verifier | Jon | Can block a page; cannot overrule the gate |
| Release approver | Jon | Signs REG-07 |
| Auditor | Jon (self-audit) | Cannot audit the page they wrote this week — sample must include older work |
| Data protection contact | Jon | Handles deletion requests |

**Honest note:** one person holding every role is a control weakness, recorded as risk R-06. The
mitigation is not a fake separation of duties; it is writing everything down so a second person
could take any role tomorrow.
