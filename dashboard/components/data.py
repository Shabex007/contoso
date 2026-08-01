from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
OUTPUTS = ROOT / "outputs"


@st.cache_data(show_spinner=False)
def read_csv(relative_path: str, **kwargs: Any) -> pd.DataFrame:
    path = ROOT / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Required project artifact not found: {path}")
    return pd.read_csv(path, **kwargs)


@st.cache_data(show_spinner=False)
def read_json(relative_path: str) -> dict[str, Any]:
    path = ROOT / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Required project artifact not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def image_path(relative_path: str) -> Path:
    return ROOT / relative_path


def currency(value: float) -> str:
    value = float(value)
    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:,.2f}B"
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.2f}"
