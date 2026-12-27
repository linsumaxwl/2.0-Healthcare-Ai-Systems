# Results — ICU Early-Warning Models

This file is the only source for the numbers quoted elsewhere in this
repository; if a figure is not here with a run date, it is not cited.

| File | Data | Reportable |
|---|---|---|
| [`seed-sweep.json`](seed-sweep.json) | MIMIC-IV open-access demo, 97 patients, 20 splits | **yes — quote this** |
| [`latest-real.json`](latest-real.json) | the same data, one split (seed 3) | yes, but not alone |
| [`latest.json`](latest.json) | synthetic cohort from `src/cohort.py` | no |

## Measured result — 20 patient-level splits

Run `2026-12-27T16:44:22+00:00` · 97 patients · 134 stays · target sensitivity **80%** · horizon 4 h

| Event | Model | AUROC | ECE | Mean sensitivity | False-alert reduction | Splits with fewer |
|---|---|---|---|---|---|---|
| hypotension | single-threshold alarm | 0.724 (0.688 to 0.750) | 0.459 (0.421 to 0.521) | 0.810 | baseline |  |
| hypotension | logistic | 0.775 (0.728 to 0.802) | 0.033 (0.016 to 0.067) | 0.800 | 23.5 (14.7 to 34.2) % | 20 of 20 |
| hypotension | gradient boosting + isotonic | 0.761 (0.716 to 0.790) | 0.047 (0.022 to 0.072) | 0.801 | 17.7 (−0.6 to 29.5) % | 19 of 20 |
| hypoxemia | single-threshold alarm | 0.628 (0.556 to 0.716) | 0.312 (0.268 to 0.364) | 0.884 | baseline |  |
| hypoxemia | logistic | 0.649 (0.556 to 0.740) | 0.010 (0.003 to 0.025) | 0.798 | 18.3 (−33.6 to 44.1) % | 18 of 20 |
| hypoxemia | gradient boosting + isotonic | 0.567 (0.437 to 0.679) | 0.007 (0.001 to 0.018) | 0.826 | −1.3 (−55.4 to 35.4) % | 11 of 20 |

Mean, with the lowest and highest split in brackets. The splits reuse the same
patients, so the range is not a confidence interval.

## One split in detail (seed 3)

Run `2026-12-27T16:45:19+00:00` · 24,304 observations · 31 features

### Hypoxemia — 7,152 test rows, event rate 0.024

| Model | AUROC | AUPRC | ECE | Sensitivity | PPV | False alerts | Per 100 obs |
|---|---|---|---|---|---|---|---|
| single-threshold alarm | 0.5776 | 0.0912 | 0.3430 | 1.000 | 0.0238 | 6,982 | 97.6 |
| logistic | 0.6455 | 0.0992 | 0.0056 | 0.800 | 0.0252 | 5,264 | 73.6 |
| gradient boosting | 0.5426 | 0.0393 | 0.0056 | 0.800 | 0.0225 | 5,899 | 82.5 |
| gradient boosting + isotonic | 0.5498 | 0.0439 | 0.0043 | 0.812 | 0.0239 | 5,645 | 78.9 |

### Hypotension — 6,069 test rows, event rate 0.255

| Model | AUROC | AUPRC | ECE | Sensitivity | PPV | False alerts | Per 100 obs |
|---|---|---|---|---|---|---|---|
| single-threshold alarm | 0.7229 | 0.4523 | 0.4506 | 0.806 | 0.3515 | 2,303 | 37.9 |
| logistic | 0.7727 | 0.5121 | 0.0339 | 0.800 | 0.4281 | 1,654 | 27.3 |
| gradient boosting | 0.7630 | 0.5091 | 0.0314 | 0.800 | 0.4075 | 1,800 | 29.7 |
| gradient boosting + isotonic | 0.7660 | 0.5127 | 0.0331 | 0.800 | 0.4191 | 1,717 | 28.3 |

On this split the hypotension reduction is 25.45% (2,303 → 1,717), well above
the 20-split average of 17.7%. Do not quote it alone.

## Correction, 27 December 2026 (version 1.1.0)

Two errors affected every model figure this project published in version 1.0.0.

1. **Readmitted patients could be on both sides of the split.** The split was
   grouped by ICU stay (`stay_id`). The 134 stays come from 97 patients, so it is
   now grouped by patient (`subject_id`).
2. **Gaps were filled with later readings.** Hours before a vital's first reading
   took that first reading, and gaps over two hours were interpolated towards the
   next one. A gap now holds the last value already charted, and hours before the
   first reading take a fixed default.

The old headline figures (1,684 → 1,358 false alerts, 19.36% fewer, AUROC 0.783)
are withdrawn. The direction of the hypotension result holds; its size varies a
great deal from split to split, so the average over 20 splits is now reported.

## Run log

| Run | Date | Scale | Command |
|---|---|---|---|
| 20 splits | 2026-12-27 | 97 patients, 134 stays | `python -m src.seed_sweep` |
| real | 2026-12-27 | 97 patients, 134 stays, 24,304 obs | `python -m src.demo --real` |
| real (withdrawn, see the correction) | 2026-09-06 | 134 stays, 24,304 obs | `python -m src.demo --real` |

## What this does *not* establish

- **Performance.** 97 patients. Enough to show the pipeline parses real charting, resamples irregular observations onto a regular grid without looking forward, and produces calibrated risk. Not enough to estimate discrimination for clinical use.
- **Generalisation.** One open-access demo cohort, one institution.
- **Clinical benefit.** A lower false-alert rate at matched sensitivity is a
  property of the model, not evidence of an outcome.
