"""The published averages must follow from the splits listed beside them."""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.seed_sweep import summarise


def test_summary_matches_the_recorded_splits():
    d = json.loads((ROOT / "results" / "seed-sweep.json").read_text(encoding="utf8"))
    for event in d["events"].values():
        assert [r["seed"] for r in event["splits"]] == d["seeds"]
        assert summarise(event["splits"]) == event["summary"]


def test_page_built_from_real_data_never_says_synthetic():
    if json.loads((ROOT / "website" / "results.json").read_text(encoding="utf8"))["is_synthetic"]:
        pytest.skip("the page currently shows the synthetic run")
    page = (ROOT / "website" / "index.html").read_text(encoding="utf8")
    assert "synthetic" not in page.lower()
