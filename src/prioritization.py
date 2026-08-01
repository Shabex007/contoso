"""Customer prioritisation and retention recommendation utilities."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class PriorityConfig:
    """Transparent weights and thresholds for customer prioritisation."""

    churn_weight: float = 0.40
    value_weight: float = 0.40
    profit_weight: float = 0.20
    critical_threshold: float = 0.75
    high_threshold: float = 0.60
    medium_threshold: float = 0.40


REQUIRED_FEATURE_COLUMNS = {
    "customerkey",
    "country",
    "recency_days",
    "frequency",
    "monetary_value_usd",
    "total_profit_usd",
    "average_order_value_usd",
    "unique_categories",
}

REQUIRED_SCORE_COLUMNS = {
    "customerkey",
    "churn_probability",
    "risk_tier",
    "cluster",
    "segment",
}


def load_phase_outputs(features_path: Path, churn_scores_path: Path) -> pd.DataFrame:
    """Load and merge Phase 3 features with Phase 5 scores."""
    if not features_path.exists():
        raise FileNotFoundError(f"Phase 3 features not found: {features_path}")
    if not churn_scores_path.exists():
        raise FileNotFoundError(f"Phase 5 churn scores not found: {churn_scores_path}")

    features = pd.read_csv(features_path)
    churn = pd.read_csv(churn_scores_path)

    missing_features = REQUIRED_FEATURE_COLUMNS.difference(features.columns)
    missing_scores = REQUIRED_SCORE_COLUMNS.difference(churn.columns)
    if missing_features:
        raise ValueError(f"Phase 3 dataset is missing columns: {sorted(missing_features)}")
    if missing_scores:
        raise ValueError(f"Phase 5 dataset is missing columns: {sorted(missing_scores)}")

    if features["customerkey"].duplicated().any():
        raise ValueError("Phase 3 features contain duplicate customer keys.")
    if churn["customerkey"].duplicated().any():
        raise ValueError("Phase 5 churn scores contain duplicate customer keys.")

    merged = features.merge(
        churn[["customerkey", "churn_probability", "risk_tier", "cluster", "segment"]],
        on="customerkey",
        how="inner",
        validate="one_to_one",
    )
    if len(merged) != len(features) or len(merged) != len(churn):
        raise ValueError("Phase outputs do not contain the same customer population.")
    return merged


def _percentile_score(series: pd.Series) -> pd.Series:
    """Return a stable 0-100 percentile score, preserving ties."""
    numeric = pd.to_numeric(series, errors="coerce")
    filled = numeric.fillna(numeric.median())
    return (filled.rank(method="average", pct=True) * 100).round(2)


def build_priority_scores(frame: pd.DataFrame, config: PriorityConfig) -> pd.DataFrame:
    """Create explainable value, profit, risk, and final priority scores."""
    output = frame.copy()

    output["churn_risk_score"] = _percentile_score(output["churn_probability"])
    output["revenue_score"] = _percentile_score(output["monetary_value_usd"])
    output["frequency_score"] = _percentile_score(output["frequency"])
    output["order_value_score"] = _percentile_score(output["average_order_value_usd"])
    output["category_diversity_score"] = _percentile_score(output["unique_categories"])
    output["profit_score"] = _percentile_score(output["total_profit_usd"])

    output["customer_value_score"] = (
        0.50 * output["revenue_score"]
        + 0.25 * output["frequency_score"]
        + 0.15 * output["order_value_score"]
        + 0.10 * output["category_diversity_score"]
    ).round(2)

    output["priority_score"] = (
        config.churn_weight * output["churn_risk_score"]
        + config.value_weight * output["customer_value_score"]
        + config.profit_weight * output["profit_score"]
    ).round(2)

    conditions = [
        output["priority_score"] >= config.critical_threshold * 100,
        output["priority_score"] >= config.high_threshold * 100,
        output["priority_score"] >= config.medium_threshold * 100,
    ]
    output["priority_tier"] = np.select(
        conditions,
        ["Critical", "High", "Medium"],
        default="Low",
    )

    recommendations = output.apply(_recommend_action, axis=1, result_type="expand")
    recommendations.columns = ["recommended_action", "action_reason"]
    output = pd.concat([output, recommendations], axis=1)

    preferred = [
        "customerkey",
        "country",
        "segment",
        "cluster",
        "churn_probability",
        "risk_tier",
        "churn_risk_score",
        "customer_value_score",
        "profit_score",
        "priority_score",
        "priority_tier",
        "recommended_action",
        "action_reason",
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
        "average_order_value_usd",
        "unique_categories",
    ]
    return output[preferred].sort_values(
        ["priority_score", "customer_value_score"], ascending=False
    ).reset_index(drop=True)


def _recommend_action(row: pd.Series) -> tuple[str, str]:
    tier = row["priority_tier"]
    segment = row["segment"]
    value = float(row["customer_value_score"])
    risk = float(row["churn_risk_score"])

    if tier == "Critical" and segment == "Champions":
        return (
            "Personal retention outreach",
            "High-value champion with elevated churn risk; prioritise a personalised retention conversation.",
        )
    if tier == "Critical":
        return (
            "Priority win-back offer",
            "Customer combines high business value with elevated churn risk and merits immediate intervention.",
        )
    if tier == "High" and segment == "At Risk":
        return (
            "Targeted win-back campaign",
            "Historically valuable but less recently active customer with meaningful churn risk.",
        )
    if tier == "High" and segment == "Champions":
        return (
            "Premium loyalty incentive",
            "Strong customer value should be protected with loyalty benefits before risk increases.",
        )
    if segment == "Promising" and tier in {"High", "Medium"}:
        return (
            "Cross-sell and loyalty nurture",
            "Recently active customer with growth potential; encourage repeat purchasing and category expansion.",
        )
    if segment == "Low Engagement" and risk >= 60:
        return (
            "Low-cost re-engagement campaign",
            "Low engagement limits expected return, so use an automated and cost-controlled intervention.",
        )
    if value >= 60 and tier == "Medium":
        return (
            "Targeted retention message",
            "Customer retains above-average value but does not yet require high-cost intervention.",
        )
    if tier == "Medium":
        return (
            "Standard lifecycle marketing",
            "Moderate priority customer suitable for regular personalised lifecycle communication.",
        )
    return (
        "Monitor — no immediate intervention",
        "Current combined value and risk do not justify incremental retention spend.",
    )


def priority_summary(scores: pd.DataFrame) -> pd.DataFrame:
    """Summarise customer count and commercial exposure by priority tier."""
    order = pd.CategoricalDtype(["Critical", "High", "Medium", "Low"], ordered=True)
    data = scores.copy()
    data["priority_tier"] = data["priority_tier"].astype(order)
    summary = (
        data.groupby("priority_tier", observed=False)
        .agg(
            customers=("customerkey", "nunique"),
            average_priority_score=("priority_score", "mean"),
            average_churn_probability=("churn_probability", "mean"),
            average_customer_value_score=("customer_value_score", "mean"),
            historical_revenue_usd=("monetary_value_usd", "sum"),
            historical_profit_usd=("total_profit_usd", "sum"),
        )
        .reset_index()
    )
    summary["customer_share_pct"] = summary["customers"] / len(data) * 100
    return summary.round(2)


def segment_action_summary(scores: pd.DataFrame) -> pd.DataFrame:
    """Summarise recommended actions by segment and priority."""
    return (
        scores.groupby(["segment", "priority_tier", "recommended_action"], dropna=False)
        .agg(
            customers=("customerkey", "nunique"),
            average_priority_score=("priority_score", "mean"),
            average_churn_probability=("churn_probability", "mean"),
            historical_revenue_usd=("monetary_value_usd", "sum"),
        )
        .reset_index()
        .sort_values(["customers", "average_priority_score"], ascending=[False, False])
        .round(2)
    )


def validate_scores(scores: pd.DataFrame) -> list[str]:
    """Return validation issues; an empty list indicates a clean result."""
    issues: list[str] = []
    if scores.empty:
        issues.append("Priority dataset is empty.")
        return issues
    if scores["customerkey"].duplicated().any():
        issues.append("Priority dataset contains duplicate customers.")
    required = [
        "churn_probability",
        "churn_risk_score",
        "customer_value_score",
        "profit_score",
        "priority_score",
        "priority_tier",
        "recommended_action",
    ]
    if scores[required].isna().any().any():
        issues.append("Priority dataset contains missing required values.")
    for column in ["churn_risk_score", "customer_value_score", "profit_score", "priority_score"]:
        if not scores[column].between(0, 100).all():
            issues.append(f"{column} contains values outside 0-100.")
    allowed = {"Critical", "High", "Medium", "Low"}
    if not set(scores["priority_tier"]).issubset(allowed):
        issues.append("Priority dataset contains invalid priority tiers.")
    if not scores["churn_probability"].between(0, 1).all():
        issues.append("Churn probabilities contain values outside 0-1.")
    return issues


def save_config(config: PriorityConfig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
