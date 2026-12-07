# REG-13 — Accessibility scope and limits

| | |
|---|---|
| Document | REG-13 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |

What the gate checks, what it does not, and who is accountable for the gap.

## Automated, every release

`bun run qms:a11y` scans the built HTML for structural faults:

| Check | Why |
|---|---|
| Every `<img>` has an `alt` attribute | Screen readers announce nothing otherwise; empty alt is valid for decorative |
| Form controls have an id, label or aria-label | An unlabelled input is unusable without sight |
| Exactly one `<h1>` per page | Heading navigation depends on it |
| No empty links or buttons without an accessible name | “Link” with no text is a dead end |
| Redirect stubs skipped, and counted | `/wiki/` is a 301, not a page; pretending it needs an h1 is noise |

## Not automated — accepted gap

- Colour contrast (tokens are fixed and reviewed by eye; the blue-on-paper pairs are the risk).
- Focus order and visible focus in the map and chart components.
- Screen-reader flow through the interactive profile and the month grid.
- Keyboard operation of the Leaflet map beyond the existing focus outlines.

## Disposition

**Accepted, with a trigger.** Owner: Jon. The static gate closes the structural class of fault.
The manual pass — one screen reader (NVDA or VoiceOver), the twelve core pages, contrast
checked with a tool — is deferred until the P5 visual programme lands, because the charts are
the thing most likely to change under it. Trigger to reopen: the first chart component ships,
or any reader reports an accessibility failure, whichever comes first.

A known limitation that is written down is a control; one that is assumed away is not.
