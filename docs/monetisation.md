# Monetisation, affiliates and social — the plan

Written 6 December 2026. Nothing here is connected yet; this is the order of operations and the
rules that do not move.

## 1. The rule that outranks the rest

No paid ranking, no paid verdict, no paid month score. Sponsorship and affiliate relationships are
labelled at the top of the page, in plain language, before the content. The public policy is at
`/disclosure/` and `/partner-policy/`; this document is the internal version.

## 2. Affiliate programmes, in the order to apply

| Programme | What it pays | Attribution | Verdict |
|---|---|---|---|
| **Stay22** | Commission split from 30% | Not published; typically session to 30 days | **Apply first.** Free, no traffic minimum, converts existing hotel links across Booking/Expedia/etc. with one script. |
| **Booking.com (via CJ)** | 25–40% of Booking's own commission, tiered by monthly stayed reservations | Same session | Apply once the stays directory is real. The programme has moved twice in 13 months (own → Awin → CJ), so expect admin. |
| **Expedia Group** | Up to 4% of booking value | 7 days | Secondary hotel/package option. |
| **GetYourGuide / Viator** | 8% per booking | 30/31 days | Bike tours, transfers, day trips — fits destination pages, not the core. |
| **Amazon Associates** | Category rates, low single digits | 1 day | Kit and packing-list links only. Short cookie makes it a garnish, not a business. |
| **SafetyWing** | ~10% of premium | Not published | Travel/cycling insurance block, once there is enough traffic to test it. |

**Sequence:** Stay22 → Booking via CJ → Amazon → tours/insurance. Do not run two hotel networks on
the same page; pick one and keep the disclosure simple.

### Implementation status

- Destination pages now show a "Where to sleep" block with **plain Booking.com search links**
  (no affiliate ID, no `rel="sponsored"`), labelled as earning nothing today.
- The `stays` collection exists with bike storage, workshop and price band fields, ready for
  verified entries. It renders as a table when populated.
- When Stay22 is approved: add the script once in `Base.astro`, keep the visible label, and update
  `/cookies/` (it sets attribution) and `/disclosure/` in the same commit.

## 3. Display advertising

Google AdSense is the realistic first network. Rules:

- Apply only after there is meaningful traffic; thin sites get rejected and re-review is slow.
- Never inside the reading column, never above the first paragraph of a brief, never styled to
  look like editorial.
- Ads are a floor, not a strategy: at realistic traffic they earn less than one good partner.
- Consent: a CMP is required in the UK/EU before personalised ads. That means the cookie policy
  becomes real, not theoretical.

## 4. Sponsorship and partners

The model is Cycling Destination's, minus the ambiguity: destination partnerships, field
sponsorship of a trip, and labelled display. Rates per project, scoped after research. A partner
can correct a fact; a partner cannot approve a sentence.

What to sell: a region gets a brief that keeps working after the campaign — structured facts, a
map with services, month scores, openly licensed photography — plus a labelled field note when the
riding actually happens.

## 5. Social

Accounts do not exist yet. When they do:

- **Instagram** — the primary channel: one place per carousel, map frame, three route stats, one
  honest downside. Link to the brief, never to a booking page.
- **YouTube** — later, and only with real ride footage. A route flyover with the elevation profile
  is cheap to produce and useful.
- **Reddit / forums** — participate as a person, link only when the answer is genuinely the page.
- **Newsletter** — the asset that survives algorithm changes. One email a month, currently a
  `mailto:` join on `/community/`; move to a real provider (Buttondown or Substack) before launch.

Cadence: one destination and one field note a month is sustainable. Daily posting is not, and an
abandoned feed is worse than none.

## 6. What not to do

- No sponsored "best of" lists, ever.
- No affiliate links inside contributed field notes.
- No pop-up newsletter modal on first visit.
- No AI-written hotel descriptions to fill a table.
- No scraping Booking.com or Tripadvisor for content.
