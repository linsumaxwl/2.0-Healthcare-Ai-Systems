# ICU Early-Warning Models

> Hypoxemia and hypotension prediction with calibration, uncertainty, and a false-alert comparison made at matched sensitivity against the alarm a ward actually uses.

**Repository:** `2.0-Healthcare-Ai-Systems` &middot; **Pillar:** Healthcare Safety

## Status

Working code, **36 passing tests**, and measured runs on real ICU charting from
the **PhysioNet MIMIC-IV open-access demo**: 134 stays from 97 patients, 24,304
observations, 12,152 patient-hours, 31 features. Two events at a 4-hour horizon,
compared at a target sensitivity of 80% against a single-threshold alarm.

**What holds up.** On hypotension, over 20 patient-level splits, gradient boosting
with isotonic calibration raised **17.7% fewer false alerts** than the single-threshold
alarm on average (range −0.6% to 29.5%; fewer in 19 of 20), with a mean AUROC of
**0.761** and a mean calibration error of **0.047** against **0.459** for the alarm.
Plain logistic regression did better: **23.5%** fewer, in 20 of 20.

**What does not.** On hypoxemia, gradient boosting showed no average reduction
(−1.3%), and the alarm's coarse steps put it at a higher sensitivity than
the models (0.88 against 0.80 to 0.83), so that comparison is not a matched one.

**Limits.** 97 patients from one institution. Enough to show the pipeline parses
real charting without looking ahead and produces calibrated risk. Not enough to
estimate performance for clinical use.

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

Last reportable run: `2026-12-27T16:45:19+00:00`

## Quick start

```bash
pip install -r requirements.txt
python -m pytest tests/ -q     # 36 tests
python -m data.fetch           # needs the sources in docs/DATA.md
python -m src.seed_sweep       # 20 splits -> results/seed-sweep.json
python -m src.demo --real      # the measured run -> results/latest-real.json
```

## Layout

```
README.md
data/
  |-- README.md
  |-- manifests/
  |-- sample/
docs/
  |-- DATA.md
  |-- METHOD.md
requirements.txt
results/
  |-- README.md
  |-- latest-real.json
  |-- seed-sweep.json
  |-- latest.json
src/
  |-- .gitkeep
  |-- __init__.py
  |-- cohort.py
  |-- dataset.py
  |-- demo.py
  |-- metrics.py
  |-- models.py
  |-- seed_sweep.py
  |-- site.py
  |-- sitekit.py
tests/
  |-- .gitkeep
  |-- test_icu.py
website/
  |-- README.md
  |-- index.html
  |-- results.json
  |-- vercel.json
```

- `src/` &mdash; the implementation.
- `tests/` &mdash; pytest suite. These guard behaviour, not just imports.
- `results/seed-sweep.json` &mdash; the 20-split averages and ranges. Quote these.
- `results/latest-real.json` &mdash; one split in full detail, on the same data.
- `results/latest.json` &mdash; a run on the labelled synthetic sample cohort, kept for tests;
  never cited.
- `website/` &mdash; a self-contained static site, deployable to Vercel by copying the
  folder into its own repository. See `website/README.md`.

## The website

`website/` has no build step. To deploy it independently:

```bash
cp -r website/ ../my-2-icu-early-warning-site && cd ../my-2-icu-early-warning-site
git init && git add -A && git commit -m "site"
vercel deploy --prod
```

The page is regenerated on every `python -m src.demo --real`, so the
figures on the site and the figures the code produces cannot drift apart. Do not edit
numbers on the page by hand.

## Honesty note

The reportable run uses real ICU charting from the PhysioNet MIMIC-IV open-access
demo (`is_synthetic: false` in `results/latest-real.json`). The synthetic sample
cohort in `data/sample/` exists only for tests and is never the source of a cited
figure. A lower false-alert rate at matched sensitivity is a property of the model
on this small demo cohort, not evidence of a clinical outcome.
