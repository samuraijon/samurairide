# De-identification policy

> QMS-IMS-001 · rev 1 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: none

## 1. Purpose

This policy says how the project handles personal data and how it removes or reduces identifying
information before publication. It applies to every dataset, derived table, chart, page and record.

The policy sits inside the ISO 9001:2015 quality system. It uses the vocabulary of ISO/IEC
20889:2018 and the privacy principles of ISO/IEC 29100:2011. It is supported by the selected
ISO/IEC 27001:2022 controls in
[`statement-of-applicability.md`](statement-of-applicability.md). It is aligned, not certified.

## 2. Scope

In scope:

- race results and rider records, including amateur and club riders;
- derived tables and analysis outputs built from those records;
- free text that could name a private person;
- photographs and image metadata;
- reader correspondence sent to the project email address;
- any future dataset that contains personal data.

Out of scope:

- professional riders acting as public sporting figures, who appear by name for public results;
- company officers named in public filings, where the name is the public fact;
- the host's request logs, which the host controls;
- anonymous aggregate statistics that cannot be linked to a person.

## 3. Definitions

- **Personal data** — any information relating to an identified or identifiable natural person.
- **Direct identifier** — a name, street address, email address, telephone number, licence number,
  photograph or account ID.
- **Quasi-identifier** — birth date, age, town, region, club, team, sex or race category. One alone
  may not identify a person; a combination can.
- **De-identification** — a process that reduces the link between data and a person.
- **Pseudonymisation** — replacing a direct identifier with a keyed value that can be re-linked only
  with the key.
- **Re-identification** — recovering a person's identity from de-identified data, by linkage,
  inference or singling out.

## 4. Principles

The project applies these ISO/IEC 29100 principles:

1. **Consent and legitimacy** — publish only data that is public, licensed or owner-authored, and
   only for the stated purpose.
2. **Purpose limitation** — use personal data for analysis and publication, not for marketing or
   profiling.
3. **Data minimisation** — collect and publish the least data that answers the question.
4. **Accuracy** — correct a wrong identifier or result through the correction process.
5. **Openness** — state the technique and the limit on the privacy page and the method page.
6. **Individual participation** — answer an access, correction or deletion request within one month.
7. **Accountability** — the Privacy Owner signs the inventory and the audit record.

## 5. Data categories and rules

| Category | Examples | Publication rule |
|---|---|---|
| Public figure | Professional rider in a UCI race | Name may appear with the public result |
| Semi-public | Amateur or club rider in an open race | No name; keyed hash or aggregate only |
| Private person | Reader, correspondent, bystander | No publication; access-controlled record only |
| Public official | Company officer in a public filing | Name may appear with the filing fact |
| Artist or photographer | Image credit | Name may appear as the licence requires |

A rider who joins a UCI-registered team becomes a public sporting figure from that point. Earlier
amateur rows stay de-identified.

## 6. Techniques

The technique classes follow ISO/IEC 20889. The project uses a combination, not one method.

| Technique | How it is applied | Where |
|---|---|---|
| Keyed pseudonymisation | HMAC-SHA256 with a secret key held outside the repository; the same input gives the same ID, so a distribution can be joined without a name | Amateur and club rider IDs |
| Suppression | Remove names, street addresses, email addresses, telephone numbers, licence numbers and photographs | Published rows and pages |
| Generalisation | Replace birth date with an age band; replace town with a region; keep club only where it is not identifying | Published rider tables |
| Aggregation | Publish counts and distributions, not rows, where a row would identify a person | Charts and analysis outputs |
| Small-cell suppression | Suppress a group below the disclosure threshold; the threshold is 10 | Every published table and chart |
| Free-text scrub | Check captions, notes and descriptions for names and direct identifiers before release | Editorial review |
| No image publication | Do not publish a photograph of a private individual; publish measurements only | Image archive and pages |

The key is not in the repository, not in a build log and not in a page. A key rotation is a change
request and requires re-issuing the affected IDs.

## 7. Risk assessment

Before a dataset with personal data is published, the Data Steward records:

- the subjects and the identifiers;
- the technique and the residual risk;
- the re-identification routes considered: singling out, linkability, inference and linkage to
  another public dataset;
- the reviewer and the date.

The assessment is a row in [`risk-assessment.csv`](risk-assessment.csv). A high residual risk stops
publication until the Privacy Owner accepts a stronger technique or removes the field.

## 8. Release rule

A page or table may ship only when all of these are true:

1. No direct identifier of a non-public person appears.
2. Every published group is at or above the disclosure threshold.
3. No combination of quasi-identifiers singles out a person.
4. The technique and the limit are stated on the privacy page.
5. The inventory row exists and names the technique.
6. The risk assessment is current.
7. The raw file stays in gitignored `data/raw/` and is never served.

`qms-check` rule 28 checks the documents, the inventory and the site statement. It cannot prove that
a page is anonymous; the audit samples pages and records what it read.

## 9. Incident handling

A suspected re-identification is a **major** nonconformity:

1. Contain: remove the page or table from the build.
2. Record: open an `NC` with the dataset, the route and the people affected.
3. Assess: decide whether the key, the quasi-identifiers or the aggregation failed.
4. Correct: change the technique, re-issue the IDs if needed, and republish only after review.
5. Notify: tell the Privacy Owner and, where the law requires it, the affected person.
6. Learn: add a control or a gate rule and check it at the next audit.

## 10. Retention and review

- Raw personal data is kept only while the source is current and the analysis is reproducible.
- Reader correspondence is deleted after the request is resolved, and within 12 months.
- The inventory and risk assessment are reviewed every 12 months, and on any new dataset, new
  identifier or new publication route.
- The policy is reviewed at every management review.

## 11. Limits

De-identification reduces risk; it does not create a guarantee of anonymity. A public race result
can still be linked to a person by someone who already knows the race, the club and the date. The
project states that residual risk, suppresses small groups and publishes no direct identifiers of
private people. It does not claim that no re-identification is possible.
