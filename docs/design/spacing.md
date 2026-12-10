# Space, edges and pictures: the rule

Audit of 2026-12-10. The rule below is the one to follow. `src/styles/global.css` holds the tokens.

## 1. The scale

Every margin, padding and gap is one of nine steps, in `:root`:

| Token | px | Use |
|---|---|---|
| `--s1` | 4 | hairline gaps, text nudges |
| `--s2` | 8 | inside a label, icon gap |
| `--s3` | 12 | chart body inset, small block gap |
| `--s4` | 16 | chart body, card internals, caption top |
| `--s5` | 20 | card grid gap, panel padding |
| `--s6` | 24 | card padding, chart heading, section head gap |
| `--s7` | 32 | page head bottom, chart top padding |
| `--s8` | 48 | large block gap |
| `--s9` | 64 | bottom of a page-run |

Do not write a raw pixel value in a layout rule. If a value is needed that the scale lacks, add a
token to the table first.

## 2. The column and the gutter

- Text column: `--max` = 1120 px.
- Gutter: `--gutter` = 32 px on desktop, 20 px at 620 px and below.
- `.wrap` is the only container: `min(1120px, 100% - 2 * gutter)`, centred.

At 1512 px this puts the left edge of every text block at **188 px**, and the right edge at 1308 px.
Measured on the site: page title 188, chart kicker 188, chart heading 188, chart caption text 188,
key numbers 188.

**Charts break the column on purpose.** From 900 px the figure runs to the screen edge, but
`--frame-pad: max(var(--gutter), (100% - 1120px) / 2)` keeps the heading, caption and key numbers on
the 188 px line. The drawing itself may run wider. At 1520 px and above the figure stops at 1500 px
and gets its own border back.

## 3. Vertical rhythm

- Section padding: `--section-y` (48 to 80 px by viewport).
- `.page-head` uses `--section-y` top and `--s7` bottom.
- Every section closes with a 1 px `--line-soft` rule, then the next `--section-y`.
- A chart figure: `--s7` above the kicker, `--s3` around the drawing, `--s4` above the caption,
  `--s7` above the key numbers.
- Cards: `--s6` padding on all four sides, `--grid-gap` between them. A card photo bleeds to the
  card edge and keeps the 20 px radius at the top corners.

## 4. Photographs

- Home hero: full-bleed photograph behind the title, `min-height: clamp(560px, 78vh, 820px)`,
  image at 120% height so the 10% parallax drift never shows an edge, two shade layers for
  contrast. White type only over this hero.
- Other pages: a 220–400 px `hero-band` at the top, branch photograph where the page belongs to a
  branch, the shared `hero.jpg` where it does not. One credit line, bottom left.
- Branch tiles: 118 px crop, top corners rounded, no caption inside the card. All photographs are
  free-licensed and listed at `/credits/`.
- Every photograph states its licence and source next to it, or on the Credits page it links to.

## 5. Text

- Lede: 64ch maximum. Prose: 74ch. Section sub-head: 42ch. Caveat: 78ch. Values: two columns.
- One type size per role. Sizes are clamp() so no page needs a hand-set size.
- All headings are left-aligned with the column. No centred text except a chart axis title.

## 6. What the audit found, and what was done

| Finding | Action |
|---|---|
| Gutters of 48/32 px, section pads of 40–96 px, margins of 26/30/34/40 px, card pads 20/22, gaps 16/18 | One scale, tokens in `:root`, applied to wrap, sections, page heads, charts, cards, study, why panel and next strip |
| Chart heading lined up at 196 px, page title at 188 px on some widths | `--frame-pad` now uses the same gutter and column, so both sit at 188 px |
| Key numbers block had no side padding below 900 px (`--frame-pad` was undefined there) | `--frame-pad` is now set on `.chart-frame` at every width |
| `.q-grid` styles left behind after the question bank was removed | Deleted |
| Home had a photo in a rounded box below the title | Replaced with a full-bleed hero photograph, title and lede over it |
| `/charts/` still said "Release 1 is deliberately small" with 41 charts built | Copy now says "All eight branches · 41 charts" |
| `rider.jpg` is a byte-identical copy of `hero.jpg` | **Open.** The Rider branch shows the peloton hero photo, not a rider. Needs one free-licensed replacement image; the file must not be invented. |

## 7. Checking a change

1. `npm run build`.
2. Open the page at 1512 px and 390 px.
3. Check: no sideways scroll, left edges on one line, one step between sections, caption under its
   chart, credit under its photo.
