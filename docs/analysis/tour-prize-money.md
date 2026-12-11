# Where the 2025 Tour de France prize money goes

Chart CH-062, table DT-070, source SRC-036, retrieval DS-011.

## The document

ASO publishes the race regulation as a PDF before the start. The 2025 edition is
30 pages, French and English side by side. Page 15 carries the general summary:

| Category | Euro | Share |
|---|---|---|
| Final general classification | 1,138,800 | 49.4% |
| Stage classifications | 601,650 | 26.1% |
| Team classification | 178,800 | 7.8% |
| Points classification | 128,000 | 5.5% |
| Best climber | 109,500 | 4.8% |
| Young rider | 66,500 | 2.9% |
| Combativity | 58,000 | 2.5% |
| Special bonus prizes | 24,000 | 1.0% |
| **Prize money** | **2,305,250** | 100% |

ASO then adds a conversion and union tax of 11.82%, €272,481, and prints a total
cost of €2,577,731. The chart uses the prize money, not the tax.

## Checks in the recipe

`scripts/tour_prizes.py` reads the eight lines from the PDF text and sums them. It
writes the table only when the sum equals the printed total of €2,305,250. A typo
in a line, a wrong label or a missing line stops the build instead of publishing a
wrong table.

## What the split says

- **The general classification is the prize.** Half the money is paid on the final
  ranking, and the winner alone takes €500,000, 21.7% of the pot.
- **A stage is worth more than a low GC place.** A stage win pays €11,000; seventh
  on GC pays €11,500, and twelfth pays €2,700.
- **The teams are paid.** The team classification gets €178,800, more than the
  points, climber, young rider and combativity prizes individually.

## Limits

1. One race, one edition. The Giro and Vuelta regulations of 2025 are held in
   `data/raw/regulations/`, but their pots are built differently: the Giro lists
   regular prizes (€867,510) and special prizes in a separate article, and the
   Vuelta has no special pot. Joining them needs care, so this chart does not.
2. Prize money is not take-home pay. Teams share it with riders and staff under
   their own rules, and tax applies.
3. The women's Tour sets its own fund, roughly a tenth of the men's. It is not in
   this table.
4. The tax line is a cost to the organiser. It is reported, never drawn as a prize.

## Reproduce

```
python3 scripts/tour_prizes.py
```

The PDFs stay in `data/raw/regulations/`, which is gitignored. The recipe records
the sha256 of all three PDFs in the meta file.
