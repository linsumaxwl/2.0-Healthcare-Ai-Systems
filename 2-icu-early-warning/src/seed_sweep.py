"""Repeat the real-data comparison over 20 patient-level splits.

`results/latest-real.json` reports one split. With 29 test patients, which
patients land in the test set moves the figures a great deal, so a single split
can flatter or understate the model. This runs the same cohort, features and
models over seeds 0-19 and writes the mean and the full range to
`results/seed-sweep.json`. Quote those, not the one split.

    python -m data.fetch
    python -m src.seed_sweep
"""

from __future__ import annotations

import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone

import numpy as np

from .dataset import FEATURE_NAMES, build, split_by_patient
from .metrics import alarm_stats, auroc, ece, threshold_at_sensitivity
from .models import SingleThresholdAlarm, boosted, calibrated, logistic

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEEDS = tuple(range(20))
TARGET_SENS = 0.80
ALARM_VITAL = {"hypotension": "map_mmhg", "hypoxemia": "spo2_pct"}
ALARM, LOGIT, GB = ("single-threshold alarm", "logistic",
                    "gradient boosting + isotonic")


def one_split(X, y, groups, event, seed) -> dict:
    tr, te = split_by_patient(groups, 0.3, seed)
    alarm = SingleThresholdAlarm(FEATURE_NAMES.index(ALARM_VITAL[event]), invert=True)
    row = {"seed": seed, "n_test_rows": int(te.sum()),
           "n_test_patients": int(len(np.unique(groups[te]))), "models": {}}
    for name, model in ((ALARM, alarm), (LOGIT, logistic()), (GB, calibrated(boosted()))):
        p = model.fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        a = alarm_stats(y[te], p, threshold_at_sensitivity(y[te], p, TARGET_SENS))
        row["models"][name] = {
            "auroc": round(auroc(y[te], p), 4), "ece": round(ece(y[te], p), 5),
            "sensitivity": a["sensitivity"], "false_alerts": a["false_alerts"]}
    base = row["models"][ALARM]["false_alerts"]
    for name in (LOGIT, GB):
        m = row["models"][name]
        m["false_alert_reduction_pct"] = round(100.0 * (base - m["false_alerts"]) / base, 2)
    return row


def _spread(values) -> dict:
    v = np.asarray(values, float)
    return {"mean": round(float(v.mean()), 4), "min": round(float(v.min()), 4),
            "max": round(float(v.max()), 4)}


def summarise(rows) -> dict:
    out = {}
    for name in (ALARM, LOGIT, GB):
        ms = [r["models"][name] for r in rows]
        out[name] = {k: _spread([m[k] for m in ms]) for k in ("auroc", "ece", "sensitivity")}
        if name != ALARM:
            red = [m["false_alert_reduction_pct"] for m in ms]
            out[name]["false_alert_reduction_pct"] = _spread(red)
            out[name]["splits_with_fewer_false_alerts"] = int(sum(x > 0 for x in red))
    return out


def _job(args):
    return args[3], one_split(*args)


def run() -> dict:
    sys.path.insert(0, str(ROOT))
    from data.load import load_cohort

    patients, _ = load_cohort(root=ROOT / "data")
    jobs = []
    for event in ALARM_VITAL:
        X, y, groups, _ = build(patients, event=event)
        jobs += [(X, y, groups, event, s) for s in SEEDS]
    rows = {e: [] for e in ALARM_VITAL}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for event, row in pool.map(_job, jobs):
            rows[event].append(row)
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "is_synthetic": False,
        "data_source": "PhysioNet MIMIC-IV clinical database demo (open access)",
        "n_patients": len({p.group for p in patients}),
        "n_stays": len(patients),
        "seeds": list(SEEDS),
        "target_sensitivity": TARGET_SENS,
        "note": "The splits reuse the same patients, so the range shows how much "
                "the split matters. It is not a confidence interval.",
        "events": {e: {"summary": summarise(r), "splits": r} for e, r in rows.items()},
    }
    (ROOT / "results" / "seed-sweep.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8")
    return result


if __name__ == "__main__":
    for ev, d in run()["events"].items():
        print(ev)
        for model, s in d["summary"].items():
            print(f"  {model}: {json.dumps(s)}")
