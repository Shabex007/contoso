from pathlib import Path

import pandas as pd

from src.data import load_csv, validate_unique_customer_grain

ROOT = Path(__file__).resolve().parents[1]


def test_customer_scores_have_unique_customer_grain() -> None:
    frame = load_csv(
        ROOT / "outputs" / "customer_scores.csv",
        required_columns=["customerkey", "priority_score", "priority_tier"],
    )
    validate_unique_customer_grain(frame)
    assert len(frame) == 14_557


def test_priority_scores_are_valid() -> None:
    frame = pd.read_csv(ROOT / "outputs" / "customer_scores.csv")
    assert frame["priority_score"].between(0, 100).all()
    assert frame["churn_probability"].between(0, 1).all()
    assert set(frame["priority_tier"]) == {"Critical", "High", "Medium", "Low"}


def test_phase_outputs_reconcile() -> None:
    scores = pd.read_csv(ROOT / "outputs" / "customer_scores.csv")
    profiles = pd.read_csv(ROOT / "outputs" / "segment_profiles.csv")
    assert int(profiles["customers"].sum()) == len(scores)
