from pathlib import Path
import sys

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from revenue_leak import analyze_revenue_leak, load_revenue_data


def cohort():
    return pd.DataFrame({
        "lead_id": range(1, 5), "source": ["test"] * 4,
        "created_at": ["2025-01-01"] * 4, "sales_rep": ["example"] * 4,
        "demo_booked": [1, 1, 1, 0], "demo_attended": [1, 1, 0, 0],
        "converted": [1, 0, 0, 0], "revenue": [100, 0, 0, 0],
    })


def test_independent_stage_scenarios():
    m = analyze_revenue_leak(cohort(), (1, 1, .5))
    assert m["total_revenue"] == 100
    assert m["scenarios"][0]["target_uplift"] == pytest.approx(100 / 3)
    assert m["scenarios"][1]["target_uplift"] == pytest.approx(50)
    assert m["scenarios"][2]["target_uplift"] == 0
    assert m["priority"] == "attendance"


def test_no_conversions_are_unidentified():
    df = cohort()
    df["converted"] = 0
    df["revenue"] = 0
    assert analyze_revenue_leak(df)["scenarios"][0]["target_uplift"] is None


def test_no_positive_gap():
    assert analyze_revenue_leak(cohort(), (.1, .1, .1))["priority"] is None


def test_reject_inconsistent_stage():
    df = cohort()
    df.loc[3, "converted"] = 1
    with pytest.raises(ValueError, match="nested"):
        analyze_revenue_leak(df)


def test_checked_in_cohort():
    m = analyze_revenue_leak(load_revenue_data(ROOT / "data/raw_data.csv"))
    assert (m["total_leads"], m["demo_booked"], m["demo_attended"], m["converted"]) == (1000, 587, 295, 55)
    assert m["total_revenue"] == 274000
    assert m["priority"] == "conversion"
