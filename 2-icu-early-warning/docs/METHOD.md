# Method — ICU Early-Warning Models

## Problem

Predict hypoxemia and hypotension four hours ahead, and compare the result
against the alarm a ward already runs — on the terms that matter at the
bedside.

## Why the approach is non-obvious

AUROC is the wrong headline for an alarm. A ward does not choose an operating
point by area under a curve; it chooses a sensitivity it can live with and
then absorbs whatever false-alert rate follows. Two models with the same AUROC
can differ by a factor of two in alerts at the sensitivity actually used, and
a model whose probabilities are miscalibrated cannot be given a sensible
threshold at all. So the comparison here is made **at matched sensitivity**,
and calibration error is reported beside discrimination rather than below it.

## Method

Irregular charting is resampled onto a regular **0.5-hour grid** . Each
grid point holds the last value charted at or before it; hours before a vital's
first reading take a fixed population default. No later reading is ever used. In a
long gap the held value can be old, which is a limit of the data.
31 features are derived per grid point.

Event definitions, taken from the chart rather than from a label column:

| Event | Definition |
|---|---|
| Hypoxemia | SpO2 < 90% |
| Hypotension | mean arterial pressure < 65 mmHg |

Four models are scored: the single-threshold alarm as a baseline, logistic
regression, gradient boosting, and gradient boosting with isotonic
recalibration. Splits are by patient
(`subject_id`), never by row or by ICU stay, because 134 stays come from 97 patients.

## Evaluation protocol

Every model is placed at the operating point that reaches a sensitivity of
**80%**, and the false-alert rate is read off there. The comparison is repeated
over 20 patient-level splits (seeds 0 to 19), and the average and range are reported. Expected
calibration error is computed on the same test rows. The reliability curve is
kept in the results file so the calibration claim can be checked rather than
believed.

## What 20 splits found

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

**What holds up.** On hypotension, over 20 patient-level splits, gradient boosting
with isotonic calibration raised **17.7% fewer false alerts** than the single-threshold
alarm on average (range −0.6% to 29.5%; fewer in 19 of 20), with a mean AUROC of
**0.761** and a mean calibration error of **0.047** against **0.459** for the alarm.
Plain logistic regression did better: **23.5%** fewer, in 20 of 20.

**What does not.** On hypoxemia, gradient boosting showed no average reduction
(−1.3%), and the alarm's coarse steps put it at a higher sensitivity than
the models (0.88 against 0.80 to 0.83), so that comparison is not a matched one.

**The alarm is the worst-calibrated system in the comparison.** Its score is a
scaled vital sign, not a probability, and cannot be read as one.

## One split in detail (seed 3)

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

## Limitations

- **97 patients. Enough to show the pipeline parses real charting, resamples irregular observations onto a regular grid without looking forward, and produces calibrated risk. Not enough to estimate discrimination for clinical use.**
- **Demonstration, not a study.** `cohort_is_a_demonstration_not_a_study` is
  `true` in the results file.
- **Two events only**, chosen for contrasting physiological signatures.
- **Open-access demo**, not the full credentialed MIMIC-IV.

## Reproduction

```bash
pip install -r requirements.txt
python -m pytest tests/ -q     # 36 tests
python -m data.fetch           # needs the sources in docs/DATA.md
python -m src.seed_sweep       # 20 splits -> results/seed-sweep.json
python -m src.demo --real      # the measured run -> results/latest-real.json
```
