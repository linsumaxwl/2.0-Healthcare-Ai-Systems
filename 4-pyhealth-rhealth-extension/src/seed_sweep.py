"""Repeat the row-split versus subject-split comparison over 20 random splits.

`results/latest-real.json` reports one split. This runs the same cohort,
features and model over seeds 0-19 and writes the mean and range to
`results/seed-sweep.json`.

    python -m data.fetch
    python -m src.seed_sweep
"""

from __future__ import annotations

import json
import pathlib
import sys
from datetime import datetime, timezone

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from icuflow import assert_no_subject_leak, split_by_subject

from .demo import auroc

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEEDS = tuple(range(20))


def compare(X, y, subj, seed) -> dict:
    def score(train, test):
        model = HistGradientBoostingClassifier(max_iter=120, random_state=0)
        return auroc(y[test], model.fit(X[train], y[train]).predict_proba(X[test])[:, 1])

    m = np.random.default_rng(seed).permutation(len(X)) < int(0.7 * len(X))
    sp = split_by_subject(subj, test_frac=0.3, seed=seed)
    assert_no_subject_leak(subj, sp.train, sp.test)
    return {"seed": seed, "row_split_auroc": round(score(m, ~m), 4),
            "subject_split_auroc": round(score(sp.train, sp.test), 4)}


def summarise(rows) -> dict:
    out = {}
    for k in ("row_split_auroc", "subject_split_auroc"):
        v = np.array([r[k] for r in rows])
        out[k] = {"mean": round(float(v.mean()), 4), "min": round(float(v.min()), 4),
                  "max": round(float(v.max()), 4)}
    out["splits_where_row_split_scored_higher"] = int(
        sum(r["row_split_auroc"] > r["subject_split_auroc"] for r in rows))
    return out


def run() -> dict:
    sys.path.insert(0, str(ROOT))
    from data.load import load_xy

    X, y, subj, _, _, prov = load_xy(root=ROOT / "data")
    rows = [compare(X, y, subj, s) for s in SEEDS]
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "is_synthetic": False,
        "data_source": "PhysioNet MIMIC-IV clinical database demo (open access)",
        "event": "SpO2 < 90% within 4 h",
        "n_subjects": prov["n_subjects"], "n_rows": prov["n_rows"],
        "seeds": list(SEEDS),
        "note": "The splits reuse the same patients, so the range shows how much "
                "the split matters. It is not a confidence interval.",
        "summary": summarise(rows), "splits": rows,
    }
    (ROOT / "results" / "seed-sweep.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8")
    return result


if __name__ == "__main__":
    print(json.dumps(run()["summary"], indent=2))
