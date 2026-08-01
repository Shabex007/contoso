"""Build and validate the Phase 3 leakage-safe customer feature dataset.

Usage:
    python -m scripts.run_phase3_features

Outputs are written to reports/phase_3/.
"""

from __future__ import annotations

import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd

from src.config import PHASE_3_REPORTS_DIR
from src.customer_features import (
    build_customer_features,
    feature_summary,
    resolve_feature_window,
    validate_customer_features,
)
from src.database import connect, test_connection


def _json_value(value: object) -> object:
    if value is None or (not isinstance(value, (list, dict)) and pd.isna(value)):
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if hasattr(value, "item"):
        return value.item()
    return value


def _records(frame: pd.DataFrame) -> list[dict[str, object]]:
    return [
        {column: _json_value(value) for column, value in row.items()}
        for row in frame.to_dict(orient="records")
    ]


def save_outputs(
    version: str,
    frame: pd.DataFrame,
    summary: pd.DataFrame,
    window: object,
) -> tuple[Path, Path, Path, Path]:
    status, issues, metrics = validate_customer_features(frame)
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    PHASE_3_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    dataset_path = PHASE_3_REPORTS_DIR / "customer_features.csv"
    summary_path = PHASE_3_REPORTS_DIR / "feature_summary.csv"
    markdown_path = PHASE_3_REPORTS_DIR / "feature_validation.md"
    json_path = PHASE_3_REPORTS_DIR / "feature_validation.json"

    frame.to_csv(dataset_path, index=False)
    summary.to_csv(summary_path, index=False)

    target_distribution = (
        frame["churned"]
        .value_counts()
        .rename_axis("churned")
        .reset_index(name="customers")
        .sort_values("churned")
    )
    target_distribution["label"] = target_distribution["churned"].map(
        {0: "Returned", 1: "Churned"}
    )
    target_distribution["share_pct"] = (
        100.0 * target_distribution["customers"] / len(frame)
    ).round(2)

    missing_frame = pd.DataFrame(
        [
            {"column": column, "missing_values": count}
            for column, count in metrics["missing_values"].items()
        ]
    )
    if missing_frame.empty:
        missing_frame = pd.DataFrame([{"column": "None", "missing_values": 0}])

    sections = [
        "# Phase 3 — Customer Feature Engineering",
        "",
        f"**Status:** {status}",
        f"**Generated:** {generated_at}",
        f"**Database:** `{version}`",
        "",
        "## Leakage-safe prediction window",
        "",
        f"- Eligibility window starts: **{window.eligibility_start_date}**",
        f"- Historical features end: **{window.feature_end_date}**",
        f"- Outcome window starts: **{window.outcome_start_date}**",
        f"- Outcome window ends: **{window.outcome_end_date}**",
        f"- Dataset maximum order date: **{window.data_end_date}**",
        "- `churned = 1` means the customer placed no order during the outcome window.",
        "",
        "## Validation findings",
        "",
    ]
    if issues:
        sections.extend([f"- {issue}" for issue in issues])
    else:
        sections.append("- No critical feature-grain, range, or target-integrity issues were detected.")

    sections.extend(
        [
            "",
            "## Dataset summary",
            "",
            f"- Rows: **{metrics['rows']:,}**",
            f"- Columns: **{metrics['columns']:,}**",
            f"- Unique customers: **{metrics['unique_customers']:,}**",
            f"- Duplicate customer rows: **{metrics['duplicate_customers']:,}**",
            f"- Churn rate: **{metrics['churn_rate']:.2%}**" if metrics["churn_rate"] is not None else "- Churn rate: unavailable",
            "",
            "## Target distribution",
            "",
            target_distribution[["churned", "label", "customers", "share_pct"]].to_markdown(index=False),
            "",
            "## Missing values",
            "",
            missing_frame.to_markdown(index=False),
            "",
            "## Feature summary",
            "",
            summary.to_markdown(index=False),
        ]
    )
    markdown_path.write_text("\n".join(sections) + "\n", encoding="utf-8")

    payload = {
        "status": status,
        "generated_at": generated_at,
        "database_version": version,
        "window": {
            "data_end_date": window.data_end_date.isoformat(),
            "eligibility_start_date": window.eligibility_start_date.isoformat(),
            "feature_end_date": window.feature_end_date.isoformat(),
            "outcome_start_date": window.outcome_start_date.isoformat(),
            "outcome_end_date": window.outcome_end_date.isoformat(),
        },
        "issues": issues,
        "metrics": metrics,
        "target_distribution": _records(target_distribution),
        "feature_summary": _records(summary),
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return dataset_path, summary_path, markdown_path, json_path


def main() -> None:
    try:
        version = test_connection()
        print("PostgreSQL connection successful.")
        print(version)

        with connect() as connection:
            window = resolve_feature_window(connection, outcome_months=6, eligibility_months=12)
            print(
                "Eligible cohort: "
                f"{window.eligibility_start_date} to {window.feature_end_date}; outcome "
                f"{window.outcome_start_date} to {window.outcome_end_date}."
            )
            frame = build_customer_features(connection, window)

        summary = feature_summary(frame)
        dataset_path, summary_path, markdown_path, json_path = save_outputs(
            version, frame, summary, window
        )
        status, issues, _ = validate_customer_features(frame)

        print(f"\nPhase 3 status: {status}")
        for issue in issues:
            print(f"- {issue}")
        print(f"Customer feature dataset: {dataset_path}")
        print(f"Feature summary: {summary_path}")
        print(f"Markdown report: {markdown_path}")
        print(f"JSON report: {json_path}")
    except Exception as exc:
        raise SystemExit(
            "Phase 3 feature engineering failed. Check PostgreSQL, database "
            f"restoration, and .env credentials. Original error: {exc}"
        ) from exc


if __name__ == "__main__":
    main()
