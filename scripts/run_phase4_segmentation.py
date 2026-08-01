"""Run Phase 4 exploratory analysis and K-Means customer segmentation.

Usage:
    python -m scripts.run_phase4_segmentation

Inputs:
    reports/phase_3/customer_features.csv

Outputs:
    reports/phase_4/
    models/customer_segmentation.joblib
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.config import MODELS_DIR, PHASE_3_REPORTS_DIR, PHASE_4_REPORTS_DIR
from src.segmentation import (
    SEGMENTATION_FEATURES,
    create_eda_summary,
    create_figures,
    fit_segmentation,
    load_customer_features,
    save_pipeline,
)


def _records(frame: pd.DataFrame) -> list[dict[str, object]]:
    clean = frame.where(pd.notna(frame), None)
    return clean.to_dict(orient="records")


def save_reports(frame: pd.DataFrame) -> tuple[str, Path, Path]:
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    PHASE_4_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    figures_dir = PHASE_4_REPORTS_DIR / "figures"

    result = fit_segmentation(frame, selected_k=4, random_state=42)
    eda_summary = create_eda_summary(frame)

    labelled_path = PHASE_4_REPORTS_DIR / "customer_segments.csv"
    profiles_path = PHASE_4_REPORTS_DIR / "segment_profiles.csv"
    evaluation_path = PHASE_4_REPORTS_DIR / "k_evaluation.csv"
    eda_path = PHASE_4_REPORTS_DIR / "eda_summary.csv"
    markdown_path = PHASE_4_REPORTS_DIR / "segmentation_report.md"
    json_path = PHASE_4_REPORTS_DIR / "segmentation_report.json"
    model_path = MODELS_DIR / "customer_segmentation.joblib"

    result.labelled_customers.to_csv(labelled_path, index=False)
    result.cluster_profiles.to_csv(profiles_path, index=False)
    result.k_evaluation.to_csv(evaluation_path, index=False)
    eda_summary.to_csv(eda_path, index=False)
    save_pipeline(result.pipeline, model_path)
    figure_paths = create_figures(frame, result, figures_dir)

    best_row = result.k_evaluation.loc[
        result.k_evaluation["silhouette_score"].idxmax()
    ]
    pca_variance = result.pca_coordinates.attrs.get("explained_variance_ratio", [])

    status = "PASS"
    issues: list[str] = []
    if result.cluster_profiles["customers"].min() < 100:
        status = "REVIEW"
        issues.append("At least one segment contains fewer than 100 customers.")
    if result.silhouette < 0.20:
        status = "REVIEW"
        issues.append("The selected four-cluster solution has a weak silhouette score.")

    sections = [
        "# Phase 4 — Exploratory Analysis and Customer Segmentation",
        "",
        f"**Status:** {status}",
        f"**Generated:** {generated_at}",
        "",
        "## Dataset",
        "",
        f"- Customers: **{len(frame):,}**",
        f"- Segmentation features: `{', '.join(SEGMENTATION_FEATURES)}`",
        "- The churn target and outcome-window fields were not used to fit K-Means.",
        "",
        "## Cluster selection",
        "",
        f"- Final business solution: **k = {result.selected_k}**",
        f"- Four-cluster silhouette score: **{result.silhouette:.4f}**",
        f"- Four-cluster Davies–Bouldin score: **{result.davies_bouldin:.4f}**",
        f"- Four-cluster Calinski–Harabasz score: **{result.calinski_harabasz:.2f}**",
        f"- Highest silhouette among tested values: **k = {int(best_row['k'])}** "
        f"with **{best_row['silhouette_score']:.4f}**",
        "",
        "The final model intentionally uses four clusters for business actionability. "
        "The two-cluster solution is mathematically cleaner but too coarse for meaningful "
        "retention and customer-development strategies.",
        "",
        "## K evaluation",
        "",
        result.k_evaluation.round(4).to_markdown(index=False),
        "",
        "## Segment profiles",
        "",
        result.cluster_profiles.round(2).to_markdown(index=False),
        "",
        "## Interpretation",
        "",
        "- **Champions:** highest combined value, profitability, frequency, and recent activity.",
        "- **Promising:** comparatively recent customers with room to grow in frequency and value.",
        "- **At Risk:** established customers whose recency indicates declining engagement.",
        "- **Low Engagement:** lowest combined purchasing activity and customer value.",
        "",
        "## Validation findings",
        "",
    ]
    sections.extend([f"- {issue}" for issue in issues] or ["- No critical cluster-size or quality issues were detected."])
    sections.extend(
        [
            "",
            "## PCA visualisation",
            "",
            f"- First two components explain **{100 * sum(pca_variance):.2f}%** of transformed feature variance."
            if pca_variance
            else "- PCA variance information unavailable.",
            "- PCA is used only for visualisation; K-Means is fitted on the full transformed feature space.",
            "",
            "## Generated artifacts",
            "",
            "- `reports/phase_4/customer_segments.csv`",
            "- `reports/phase_4/segment_profiles.csv`",
            "- `reports/phase_4/k_evaluation.csv`",
            "- `reports/phase_4/eda_summary.csv`",
            "- `models/customer_segmentation.joblib`",
        ]
    )
    sections.extend([f"- `reports/phase_4/figures/{path.name}`" for path in figure_paths])
    markdown_path.write_text("\n".join(sections) + "\n", encoding="utf-8")

    payload = {
        "status": status,
        "generated_at": generated_at,
        "issues": issues,
        "dataset": {
            "customers": int(len(frame)),
            "features": SEGMENTATION_FEATURES,
        },
        "selected_model": {
            "k": result.selected_k,
            "silhouette_score": round(result.silhouette, 6),
            "davies_bouldin_score": round(result.davies_bouldin, 6),
            "calinski_harabasz_score": round(result.calinski_harabasz, 6),
        },
        "best_silhouette_candidate": {
            "k": int(best_row["k"]),
            "silhouette_score": round(float(best_row["silhouette_score"]), 6),
        },
        "pca_explained_variance_ratio": pca_variance,
        "k_evaluation": _records(result.k_evaluation),
        "segment_profiles": _records(result.cluster_profiles),
        "artifacts": {
            "customer_segments": "reports/phase_4/customer_segments.csv",
            "segment_profiles": "reports/phase_4/segment_profiles.csv",
            "k_evaluation": "reports/phase_4/k_evaluation.csv",
            "eda_summary": "reports/phase_4/eda_summary.csv",
            "model": "models/customer_segmentation.joblib",
            "figures": [f"reports/phase_4/figures/{path.name}" for path in figure_paths],
        },
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return status, markdown_path, json_path


def main() -> None:
    try:
        input_path = PHASE_3_REPORTS_DIR / "customer_features.csv"
        frame = load_customer_features(input_path)
        status, markdown_path, json_path = save_reports(frame)
        print(f"Phase 4 status: {status}")
        print(f"Markdown report: {markdown_path}")
        print(f"JSON report: {json_path}")
        print(f"Reports directory: {PHASE_4_REPORTS_DIR}")
        print(f"Model directory: {MODELS_DIR}")
    except Exception as exc:
        raise SystemExit(
            "Phase 4 segmentation failed. Run Phase 3 first and verify the generated "
            f"customer_features.csv. Original error: {exc}"
        ) from exc


if __name__ == "__main__":
    main()
