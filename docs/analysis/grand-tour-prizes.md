# The 2025 grand tour prize funds, side by side

Chart CH-063, table DT-071, source SRC-036, retrieval DS-011.

## The problem the split solves

The three organisers print money in three ways.

- **Tour (ASO):** one total, with a small special bonus line inside it.
- **Giro (RCS):** a regular prize table, then a separate special pot, then a
  summary that adds both.
- **Vuelta (ASO):** one fund and no special layer.

A raw total would compare three different things. So every race is split into a
**core prize fund** and a **special pot published separately**.

| Race | Core | Special pot | Total | Special share | Winner | Stage win |
|---|---|---|---|---|---|---|
| Tour de France | 2,281,250 | 24,000 | 2,305,250 | 1.0% | 500,000 | 11,000 |
| Giro d'Italia | 867,510 | 768,950 | 1,636,460 | 47.0% | 265,668 | 11,010 |
| Vuelta a España | 1,115,775 | 0 | 1,115,775 | 0% | 150,000 | 11,000 |

The Giro is 71.0% of the Tour and the Vuelta 48.4%. Per stage the three pay
€109,774, €77,927 and €53,132.

## Checks in the recipe

`scripts/grand_tour_prizes.py` reads each document's own summary and stops if a
split fails:

- Tour: seven core lines plus the 24,000 bonus must equal €2,305,250.
- Giro: 867,510 + 768,950 must equal the printed €1,636,460.
- Vuelta: thirteen summary lines must equal €1,115,775.

It also refuses to write if the winner or stage prize it expects is absent from the
PDF. The three files stay in `data/raw/regulations/`, out of git, because ASO and
RCS hold the copyright.

## What the numbers say

- **The Giro's special pot is nearly half its money.** On the regular table alone
  the Giro would read as €867,510, or 38% of the Tour. With the pot it is 71%.
- **The winner's prize follows the same split.** The Giro winner takes 115,668 in
  the regular table and 150,000 from the special pot.
- **A stage win is the equal line.** Within €10 across three races and two
  organisers, while the winner's prize differs by more than three times.

## Limits

1. One year. A series needs the regulation of each earlier edition.
2. Before tax and team shares: this is the schedule, not take-home pay.
3. The women's tours set their own funds and are not in this table.
4. The special pots are not identical in design: the Tour's is 24,000 and not
   winner-specific, the Giro's pays the podium, the Vuelta has none.
5. The PDFs are not published. Only the derived figures are, cited to the organiser.

## Reproduce

```
python3 scripts/grand_tour_prizes.py
```
