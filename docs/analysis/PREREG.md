# PREREG — pre-analysis registration

> Owner: Methods Reviewer · effective 2026-12-11 · status: prospective
> Applies to every analysis that tests a relationship. Read with `data/variables.csv`.

## Why this file exists

The plan's Phase 4 asks for analysis with a pre-registration, matched models and a stated
uncertainty. The order matters: a hypothesis written after the result is a description, not a test.
This file freezes the fields before the data is read for that test.

It does not retroactively bless work done before it. The published charts and the charted studies are
**retrospective**: they carry a method, an n, a source, a licence and limits, and the modelled ones
carry an uncertainty measure, but they were not pre-registered. They are not relabelled here.

## The rule

1. A new analysis that tests a relationship gets a section in this file, committed **before** the
   test is run. The commit hash is the proof of order.
2. A purely descriptive chart whose unit is a complete population — every edition of one race, every
   route in a deposit — does not need a hypothesis, but it must say in its record that it is
   descriptive and name the population.
3. No predictor marked banned in `data/variables.csv` may appear in a registered model.
4. A failed falsifier still publishes. The failure goes in the title, not in a footnote.
5. An `exploratory` label is allowed. An unlabelled exploratory test is not.

## The entry template

```markdown
### PR-00N — <short name>

- **Question:** one sentence, in the reader's words.
- **Unit:** what one row is.
- **Data:** source and derived-table IDs, with the retrieval hash.
- **n rule:** the inclusion rule and the expected n, written before the count.
- **Outcome:** the variable, its unit and its source column.
- **Predictors:** each with a mechanism note.
- **Banned:** the predictors excluded by `variables.csv`, and why.
- **Model:** the test or model, including the within-unit or between-unit statement.
- **Uncertainty:** the interval and its name (Wilson, Greenwood, posterior, IQR, R²).
- **Falsifier:** the result that would make the claim fail, with a direction.
- **Decision rule:** what ships on a pass, a fail and an inconclusive result.
- **Registered:** date, commit, author role.
```

## The precedent already in the repository

The Soup (`CH-071`) is the one run that followed this order. Its 73-pair dictionary was committed
at `1a450f3` before the screen ran, the test is Spearman with Benjamini–Hochberg at q = 0.05 and a
10,000-shuffle permutation null, and the nulls are published beside the hits (`DT-082`). That is the
standard a new registration is held to.

## What is registered now

Nothing new. This file records the protocol and the one precedent. The next analysis — including any
use of the newly ingested LeTourDataSet — fills an entry here first, then writes its recipe.
