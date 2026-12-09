# The kit atlas — 307 team-seasons from free-licensed pages

> Read 2026-12-09. Table: `data/derived/kit-atlas.csv` (307 rows, 17 columns).
> Chart: `CH-025` at `/charts/kit-atlas/`. Source: `SRC-021`.

## The question

The Kit Index holds 284 team-seasons from one owner-built source and 44 team-supplier pairs. Can a
wider kit record — colours, manufacturers and the naming partners of the team — be built from free
sources alone, with a citation on every row?

## What was done

Two Wikimedia sources, both read through the MediaWiki API:

1. **Commons, `Category:Cycling kit templates`** — 399 flat-colour jersey graphics. Each file name
   usually carries a team and a season (`Kit body Alpecin Deceuninck 2023.png`). The file's pixels
   are measured: the largest area after background and antialiasing are removed is the kit colour,
   and a second colour is kept where it covers at least a tenth of the jersey.
2. **The UCI team infoboxes of en, nl, de, fr, it and es Wikipedia** — 900 team pages, read in
   batches of 50. The infobox supplies the bicycle manufacturer (`bicycles`, `fiets`,
   `radhersteller`, `vélo`, …), the country, the UCI status and, where the wiki states it, the kit
   as template hex values (`body1`, `leftarm1`, `shorts1`).

The two are joined by normalised team name (accents folded, common words such as "team" and
"cycling" dropped, a folded name inside the other counted as a match). A team page that states its
kit contributes a row of its own: 102 of the 307 rows come from template hex rather than a drawing.

## What the record shows

| | Count |
|---|---|
| Jersey graphics listed | 399 |
| Rows from an image | 205 |
| Rows from a template hex | 102 |
| Rows after non-free files, unreadable images and duplicate kits are removed | 307 |
| Teams | 251 |
| Seasons dated | 39 (165 rows) |
| Rows with a bicycle manufacturer | 66 (34 distinct makers) |
| Rows joined to a team page | 158 |
| Women's rows | 13 |
| Colour families used | 12 |

The largest family is white (82 rows), then red (40) and black (38). The biggest maker counts are
Specialized and Canyon, six rows each. The most recorded team is Bardiani, with five kits.

## Limits, stated

- **A file name is the only evidence for the team and the season.** A misnamed file is a wrong row.
  Seventy rows carry no year and are undated, not guessed.
- **The category is incomplete and heavily male.** One row is a women's team. Many teams have no
  jersey drawing at all, so this is a floor on a team's kits, not a wardrobe.
- **A manufacturer is not a sponsor.** The infobox field names the machine. 168 rows carry no
  manufacturer because no team page matched, and it is left blank rather than inferred.
- **Naming partners are name parts.** The atlas shows the words of the team name, which are usually
  the naming sponsors; it does not claim they are a complete or dated sponsor list.
- **The colour is the drawing's largest area**, not an official colour code, and it is measured from
  a thumbnail, so antialiasing is removed but a small trim colour is not.

## Files

| Path | What |
|---|---|
| `scripts/kit_census.py` | Crawl, palette measurement, join and table build |
| `data/derived/kit-atlas.csv` | The published table, one row per team and season |
| `data/derived/kit-atlas.meta.json` | Hash, row count, inputs and rules |
| `data/derived/kit-census-raw.csv` | Pre-dedupe rows, kept as the working file |
| `src/pages/charts/kit-atlas.astro` | CH-025, the family chart and the swatch atlas |
