# Method — icuflow

## Problem

Package the three parts of a clinical prediction pipeline that are easiest to
get wrong — subject-grouped splits, calibration, and alarm comparison at matched
sensitivity — and measure what each one costs when it is wrong.

## Why the approach is non-obvious

Each of these three is well understood in isolation and still gets missed in
practice, because nothing fails loudly when it does. A row-level split on
repeated-measures data produces a better number, not an error. The only way to
make the problem visible is to run both versions on the same cohort and publish
the gap.

## Method

`icuflow` 0.1.1 exports 14 functions and a CLI with the subcommands
`check-split`, `score`. Three guards run on every call and each fired on this run:

| Guard | Fired |
|---|---|
| `leak_detected` | true |
| `active_event_row_dropped` | true |
| `insufficient_followup_dropped` | true |

The leakage experiment holds the cohort, the features and the model fixed and
varies only the split: random by row, then grouped by subject.

## What the run found

| Split | Mean AUROC, 20 splits | Range | Seed 0 |
|---|---|---|---|
| Row-level (wrong) | **0.911** | 0.866 to 0.950 | 0.8659 |
| Subject-grouped (right) | **0.521** | 0.427 to 0.587 | 0.5292 |

The row split scored higher in 20 of 20. The splits reuse the same patients, so the
range is not a confidence interval.

A model that looks strong at 0.911 is at 0.521 once the same patient can no
longer appear on both sides of the split, which is close to chance. Most of what the
model had learned was to recognise patients, not risk.

Cohort: 97 subjects, 134 stays, 22,510 rows, positive rate 0.02839.

## Limitations

- **97 patients. The direction of the leakage effect is meaningful; its magnitude, from a cohort this small, is not a population estimate.**
- **Adoption.** The package is on PyPI; no download or user count is claimed.
- **One task, one cohort.** The direction of the effect is the result; the
  magnitude is specific to this cohort.

## Reproduction

```bash
pip install -r requirements.txt
python -m pytest tests/ -q     # 30 tests
python -m data.fetch           # needs the sources in docs/DATA.md
python -m src.seed_sweep       # 20 splits -> results/seed-sweep.json
python -m src.demo --real      # the measured run -> results/latest-real.json
```
