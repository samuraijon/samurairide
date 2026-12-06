# Design system

The look is deliberately Apple-adjacent: one idea per screen, huge type, full-bleed photography,
receding chrome, one accent colour. It is implemented entirely in `src/styles/global.css`, using
class names that survived the rewrite so older pages inherit it without being touched.

## Palette

| Token | Hex | Use |
|---|---|---|
| `--ink` | `#0A1726` | Dark sections, body text, footer |
| `--ink-2` | `#102132` | Raised dark surfaces |
| `--paper` | `#F4F8FC` | Page background |
| `--white` | `#FFFFFF` | Cards, panels, alternating sections |
| `--muted` | `#5C7186` | Secondary text |
| `--line` | `#D9E4EF` | Hairlines, borders |
| `--line-soft` | `#E8F0F8` | Dividers inside cards |
| `--accent` | `#4A7EBB` | PMS 279. Brand accent, graphics, large type |
| `--accent-strong` | `#2E5F94` | Links, primary buttons, text on white |
| `--accent-light` | `#9CC8EE` | Accent on ink (hero emphasis, eyebrows) |
| `--accent-soft` | `#DCEAF8` | Tints, selected states |
| `--sand` | `#E8B26A` | Warm complement: map starts, draft badges |
| `--terrain` | `#5B87B5` | SVG contour strokes |

**Contrast rule:** `#4A7EBB` on white is about 4.2:1 — fine for large display type and graphics,
not for small body text. Use `--accent-strong` for anything that must be read at 16px or below.
Primary buttons are `--accent-strong` with white text.

The baby blue is the only brand colour. Sand appears in small doses; if a screen needs a second
accent to make sense, the hierarchy is wrong.

## Type

One family: **DINish** (SIL OFL, `public/fonts`), five weights, real `@font-face` declarations.

| Role | Size | Notes |
|---|---|---|
| Display / poster | `clamp(2.9rem, 8.4vw, 7.4rem)` | line-height 0.9, tracking −0.045em |
| H1 | `clamp(2.4rem, 5.4vw, 4.4rem)` | tracking −0.035em |
| H2 | `clamp(1.7rem, 3vw, 2.7rem)` | tracking −0.03em |
| H3 | `1.18rem` | |
| Body | `1.0625rem` / 1.62 | `.prose` uses 1.72 and max 68ch |
| Lede | `clamp(1.1rem, 1.6vw, 1.3rem)` | muted, max 56ch |
| Kicker / eyebrow | `0.68rem` | uppercase, 0.18em tracking |
| Meta / caption | `0.72–0.78rem` | muted |

Headings are 600 weight, never 700, except the wordmark. No italic headings.

## Layout

- Container: `min(100% - 2.6rem, 1200px)`; mobile gutter `1.6rem`.
- Section rhythm: `.band` padding `clamp(4rem, 8vw, 7.5rem)`; `.section` for in-page blocks.
- Grids: `.grid` (auto-fit 290px), `.three`, `.four`, `.two`, `.grid--fill` (keeps a single card
  at one column instead of stretching it).
- Everything aligns to the container edge. The stats strip once did not — its first cell carried
  its own left padding. If a block has an internal gutter, the outer edge must be flush.

## Components

| Class | What it is |
|---|---|
| `.hero` / `.hero-photo` | Type-led page header / full-bleed photographic header |
| `.poster` | Display headline; `<em>` is rendered in `--accent-light` |
| `.band` | Full-width section; `.soft` = white, `.ink` = dark, `.topo` = terrain |
| `.card` | Image-first card: 16:10 image, hover lift, optional `.card-img--empty` placeholder |
| `.card--plain` | Text card with a hairline border |
| `.btn` / `.solid` / `.ghost` / `.on-dark` | 48px pill buttons |
| `.pill`, `.badge`, `.filter` | Small controls; filters use `aria-pressed` |
| `.stats` / `.strip` | Number bands; first cell flush left |
| `.months` / `.month` | 12-cell season strip, scored 0–5 in blues |
| `.map-*` | Leaflet figure, legend and attribution block |
| `.explore*` | Full-viewport map + panel layout |
| `.infobox` | Two-column definition grid on destination pages |
| `.legal*` | Sticky legal index + prose column |

## Chrome

- Header is sticky, `rgba(10, 23, 38, 0.76)` with backdrop blur, 66px tall. Five text groups plus
  one CTA. Mega panels are **solid** `--ink` with a featured card; no translucency (it leaks the
  hero through and looks cheap).
- Footer is ink with a five-column sitemap and the terrain watermark inverted to 9%.
- Mobile: nav collapses to a full-height sheet led by "Find a trip" and "Open the map".

## Terrain

- 20 SVGs in `public/patterns/`, 40 m contours from SRTM, roads from OSM, strokes `#5B87B5` and
  `#2E5F94`.
- `.terrain` is a fixed, full-viewport watermark at 4.5% opacity, one pattern per page, seeded
  from the pathname.
- Destination pages pin their own geography: Taiwan → `wuling`, Mallorca → `sacalobra`,
  Girona → `rocacorba`, Queensland → `coottha`.
- On ink sections the pattern is inverted and raised to 9% so the dark strokes stay visible.

## Motion

- 200–400ms, `cubic-bezier(0.2, 0.7, 0.2, 1)`.
- Reveal-on-scroll only when `html.js` is present, so no-JS readers get everything immediately.
- `prefers-reduced-motion` disables animation and transitions.
- Hover states are a 1–4px lift, never a colour flash.

## Rules

1. One accent. If everything is blue, nothing is.
2. Photographs go full-bleed at the top of a page, never inside a decorative frame.
3. No gradients except photographic scrims and the terrain watermark.
4. No shadows at rest on cards; elevation is a hover affordance.
5. A card without a photo gets the placeholder pattern, not a blank hole.
6. Body copy never sits on a busy photo without a scrim.
