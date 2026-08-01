from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "phase_7"

REQUIRED_FILES = [
    "dashboard/app.py",
    "dashboard/pages/1_Database_and_Pipeline.py",
    "dashboard/pages/2_Customer_Segments.py",
    "dashboard/pages/3_Churn_Intelligence.py",
    "dashboard/pages/4_Customer_Prioritization.py",
    "outputs/customer_scores.csv",
    "outputs/segment_profiles.csv",
    "outputs/model_metrics.json",
    "notebooks/01_data_understanding.ipynb",
    "notebooks/02_customer_segmentation.ipynb",
    "notebooks/03_churn_prediction.ipynb",
    "tests/test_data.py",
    "tests/test_recommendations.py",
]


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    missing_files = [item for item in REQUIRED_FILES if not (ROOT / item).exists()]
    issues: list[str] = []
    if missing_files:
        issues.append(f"Missing required files: {missing_files}")

    scores = pd.read_csv(ROOT / "outputs" / "customer_scores.csv")
    profiles = pd.read_csv(ROOT / "outputs" / "segment_profiles.csv")
    if scores["customerkey"].duplicated().any():
        issues.append("Curated customer scores contain duplicate customers.")
    if not scores["priority_score"].between(0, 100).all():
        issues.append("Priority scores fall outside 0-100.")
    if int(profiles["customers"].sum()) != len(scores):
        issues.append("Segment profiles do not reconcile with customer scores.")

    status = "PASS" if not issues else "REVIEW"
    payload = {
        "status": status,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "issues": issues,
        "dashboard_pages": 5,
        "curated_customers": int(len(scores)),
        "unique_customers": int(scores["customerkey"].nunique()),
        "segments": int(scores["segment"].nunique()),
        "priority_tiers": sorted(scores["priority_tier"].unique().tolist()),
        "required_files_checked": len(REQUIRED_FILES),
    }
    (REPORT_DIR / "dashboard_validation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        "# Phase 7 — Dashboard and Final Integration",
        "",
        f"**Status:** {status}",
        f"**Generated:** {payload['generated_at']}",
        "",
        "## Validation",
        "",
        f"- Dashboard pages: **{payload['dashboard_pages']}**",
        f"- Curated customers: **{payload['curated_customers']:,}**",
        f"- Unique customers: **{payload['unique_customers']:,}**",
        f"- Customer segments: **{payload['segments']}**",
        f"- Required files checked: **{payload['required_files_checked']}**",
        "",
        "## Findings",
        "",
        "- No final-integration issues were detected." if not issues else "\n".join(f"- {issue}" for issue in issues),
    ]
    (REPORT_DIR / "dashboard_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Phase 7 status: {status}")
    print(f"Dashboard pages: {payload['dashboard_pages']}")
    print(f"Customers available: {payload['curated_customers']:,}")
    print(f"Report: {REPORT_DIR / 'dashboard_validation.md'}")


if __name__ == "__main__":
    main()
