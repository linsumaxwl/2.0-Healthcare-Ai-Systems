# icuflow

> An installable package for the three parts of a clinical prediction pipeline that are easiest to get wrong: subject-grouped splits, calibration, and alarm comparison at matched sensitivity.

**Repository:** `2.0-Healthcare-Ai-Systems` &middot; **Pillar:** Healthcare Safety

## Status

Working code, **30 passing tests**, and measured runs on real ICU charting.

`icuflow` 0.1.1 is an installable package with 14 exports and a working CLI
(`check-split`, `score`). It is on PyPI. No download or user count is claimed.

**What it measures.** On the **PhysioNet MIMIC-IV open-access demo**, the same cohort,
features and model (predicting SpO2 below 90% within 4 hours) are split two ways.
Over 20 random splits, a **row-level** split averages **AUROC 0.911**
(0.866 to 0.950) and a **subject-grouped** split averages **0.521** (0.427 to
0.587), close to chance. The row split scored higher in 20 of 20.

Cohort: 97 subjects, 134 stays, 22,510 rows, positive rate 0.02839. The direction
of the leakage effect is meaningful; its magnitude, from a cohort this small, is not a
population estimate.

## Correction, 27 December 2026 (icuflow 0.1.1)

The data loader used in the experiment filled some gaps with later readings. It now
holds the last value already charted. The earlier single-split figures (0.9058 and
0.4989, 81.57% inflation) are withdrawn; the conclusion is unchanged. The `icuflow`
package code itself was not affected: 0.1.1 changes only this description.

Last reportable run: `2026-12-27T16:43:54+00:00`

## Quick start

```bash
pip install -r requirements.txt
python -m pytest tests/ -q     # 30 tests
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
icuflow/
  |-- __init__.py
  |-- alarms.py
  |-- calibration.py
  |-- cli.py
  |-- splits.py
  |-- tasks.py
icuflow.egg-info/
  |-- PKG-INFO
  |-- SOURCES.txt
  |-- dependency_links.txt
  |-- entry_points.txt
  |-- requires.txt
  |-- top_level.txt
pyproject.toml
requirements.txt
results/
  |-- README.md
  |-- latest-real.json
  |-- latest.json
  |-- seed-sweep.json
src/
  |-- .gitkeep
  |-- __init__.py
  |-- demo.py
  |-- seed_sweep.py
  |-- site.py
  |-- sitekit.py
tests/
  |-- .gitkeep
  |-- test_icuflow.py
website/
  |-- README.md
  |-- index.html
```

- `src/` &mdash; the implementation.
- `tests/` &mdash; pytest suite. These guard behaviour, not just imports.
- `results/seed-sweep.json` &mdash; the 20-split averages and ranges. Quote these.
- `results/latest-real.json` &mdash; one split in full detail, on the same data.
- `results/latest.json` &mdash; a run on synthetic subjects, never cited.
- `website/` &mdash; a self-contained static site, deployable to Vercel by copying the
  folder into its own repository. See `website/README.md`.

## The website

`website/` has no build step. To deploy it independently:

```bash
cp -r website/ ../my-4-pyhealth-rhealth-extension-site && cd ../my-4-pyhealth-rhealth-extension-site
git init && git add -A && git commit -m "site"
vercel deploy --prod
```

The page is regenerated on every `python -m src.demo --real`, so the
figures on the site and the figures the code produces cannot drift apart. Do not edit
numbers on the page by hand.

## Honesty note

The reportable runs use real ICU charting from the PhysioNet MIMIC-IV open-access
demo. The synthetic subjects in `src/demo.py` exist to test the package and are never
the source of a cited figure.
