# The 2025 Tour de France Femmes prize money

Chart CH-065, table DT-073, source SRC-037, retrieval DS-013.

## The document

ASO publishes the regulation before the race. Section 8, "Prize money", prints
seven lines, a general summary and the 1.82% union tax.

| Category | Euro | Share |
|---|---|---|
| Individual general classification | 118,300 | 45.6% |
| Stage classifications | 90,000 | 34.7% |
| Team classification | 16,300 | 6.3% |
| Best climber | 10,350 | 4.0% |
| Points classification | 9,780 | 3.8% |
| Young rider | 8,200 | 3.2% |
| Most aggressive rider | 6,500 | 2.5% |
| **Summary** | **259,430** | 100% |
| Union tax (1.82%) | 4,722 | – |
| **Total** | **264,152** | – |

## Comparison with the men's Tour, 2025

| | Women | Men | Women as share |
|---|---|---|---|
| Fund | 259,430 | 2,305,250 | 11.3% |
| Winner | 50,000 | 500,000 | 10% |
| Stage win | 4,000 | 11,000 | 36% |
| Days | 9 | 21 | 43% |
| Fund per day | 28,826 | 109,774 | 26% |

The internal shape is close: the final ranking and stage placings take about 80%
of the pot in both races.

## Checks in the recipe

`scripts/femmes_prizes.py` sums the seven lines and compares them with the printed
general summary (€259,430), then adds the printed tax and compares with the printed
total (€264,152). A mismatch stops the recipe.

## Limits

1. One edition. A trend needs earlier women's regulations.
2. Before tax and team shares. The union tax is a cost, not a prize.
3. Nine days against 21, so the raw ratio overstates the gap per day.
4. The Giro Women and the Vuelta Femenina are held and charted in CH-066; they are not in this table.
5. The PDF is not published; only derived figures are, cited to ASO.

## Reproduce

```
python3 scripts/femmes_prizes.py
```
