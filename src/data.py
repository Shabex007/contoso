from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


def load_csv(path: str | Path, required_columns: Iterable[str] | None = None) -> pd.DataFrame:
    """Load a CSV artifact and optionally validate its required columns."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV artifact not found: {csv_path}")
    frame = pd.read_csv(csv_path)
    if required_columns:
        missing = sorted(set(required_columns) - set(frame.columns))
        if missing:
            raise ValueError(f"Missing required columns in {csv_path.name}: {missing}")
    return frame


def validate_unique_customer_grain(frame: pd.DataFrame, key: str = "customerkey") -> None:
    """Raise when a customer-level artifact does not contain one row per customer."""
    if key not in frame.columns:
        raise ValueError(f"Customer key column is missing: {key}")
    duplicate_count = int(frame[key].duplicated().sum())
    if duplicate_count:
        raise ValueError(f"Expected one row per customer; found {duplicate_count} duplicates")
