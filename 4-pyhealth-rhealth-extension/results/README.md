# Results — icuflow

This file is the only source for the numbers quoted elsewhere in this
repository; if a figure is not here with a run date, it is not cited.

| File | Data | Reportable |
|---|---|---|
| [`seed-sweep.json`](seed-sweep.json) | MIMIC-IV open-access demo, 20 splits | **yes — quote this** |
| [`latest-real.json`](latest-real.json) | the same data, one split (seed 0) | yes, but not alone |
| [`latest.json`](latest.json) | synthetic subjects | no |

## Measured result — subject leakage

Run `2026-12-27T16:43:54+00:00` · sources in [`../docs/DATA.md`](../docs/DATA.md)

| Split | Mean AUROC, 20 splits | Range | Seed 0 |
|---|---|---|---|
| Row-level (wrong) | **0.911** | 0.866 to 0.950 | 0.8659 |
| Subject-grouped (right) | **0.521** | 0.427 to 0.587 | 0.5292 |

The row split scored higher in 20 of 20. The splits reuse the same patients, so the
range is not a confidence interval.

Cohort: 97 subjects · 134 stays · 22,510 rows · positive rate 0.02839

## Correction, 27 December 2026 (icuflow 0.1.1)

The data loader used in the experiment filled some gaps with later readings. It now
holds the last value already charted. The earlier single-split figures (0.9058 and
0.4989, 81.57% inflation) are withdrawn; the conclusion is unchanged. The `icuflow`
package code itself was not affected: 0.1.1 changes only this description.

## Package

| | |
|---|---|
| Name / version | `icuflow` 0.1.1 |
| Exports | 14 |
| CLI subcommands | `check-split`, `score` |
| CLI exit code | 0 |
| Published to PyPI | yes |

## Guards, all of which fired on this run

| Guard | Fired |
|---|---|
| `leak_detected` | true |
| `active_event_row_dropped` | true |
| `insufficient_followup_dropped` | true |

## Run log

| Run | Date | Scale | Command |
|---|---|---|---|
| 20 splits | 2026-12-27 | 97 subjects, 22,510 rows | `python -m src.seed_sweep` |
| real | 2026-12-27 | 97 subjects, 22,510 rows | `python -m src.demo --real` |
| real (withdrawn, see the correction) | 2026-09-06 | 97 subjects, 22,512 rows | `python -m src.demo --real` |

## What this does *not* establish

- **A population estimate.** 97 patients. The direction of the leakage effect is meaningful; its magnitude, from a cohort this small, is not a population estimate.
- **Adoption.** The package is on PyPI; no download or user count is claimed.
- **Generalisation.** One task, one cohort, one institution.
