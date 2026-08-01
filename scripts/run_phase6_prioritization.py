"""Run Phase 6 customer prioritisation and retention recommendations.

Usage:
    python -m scripts.run_phase6_prioritization
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.config import MODELS_DIR, PHASE_3_REPORTS_DIR, PHASE_5_REPORTS_DIR, PHASE_6_REPORTS_DIR
from src.prioritization import (
    PriorityConfig,
    build_priority_scores,
    load_phase_outputs,
    priority_summary,
    save_config,
    segment_action_summary,
    validate_scores,
)


def _records(frame: pd.DataFrame) -> list[dict[str, object]]:
    return frame.where(pd.notna(frame), None).to_dict(orient="records")


def _create_figures(scores: pd.DataFrame, figures_dir: Path) -> list[Path]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    def save(name: str) -> None:
        path = figures_dir / name
        plt.tight_layout()
        plt.savefig(path, dpi=160, bbox_inches="tight")
        plt.close()
        paths.append(path)

    order = ["Critical", "High", "Medium", "Low"]
    counts = scores["priority_tier"].value_counts().reindex(order, fill_value=0)
    plt.bar(counts.index, counts.values)
    plt.ylabel("Customers")
    plt.title("Customer priority distribution")
    save("01_priority_distribution.png")

    plt.scatter(
        scores["customer_value_score"],
        scores["churn_risk_score"],
        s=10,
        alpha=0.35,
    )
    plt.axvline(60, linestyle="--", linewidth=1)
    plt.axhline(60, linestyle="--", linewidth=1)
    plt.xlabel("Customer value score")
    plt.ylabel("Churn risk percentile")
    plt.title("Customer value-risk matrix")
    save("02_value_risk_matrix.png")

    pivot = pd.crosstab(scores["segment"], scores["priority_tier"]).reindex(columns=order, fill_value=0)
    pivot.plot(kind="bar", stacked=True)
    plt.ylabel("Customers")
    plt.title("Priority tiers by customer segment")
    plt.legend(title="Priority")
    save("03_priority_by_segment.png")

    actions = scores["recommended_action"].value_counts().sort_values()
    plt.barh(actions.index, actions.values)
    plt.xlabel("Customers")
    plt.title("Recommended retention actions")
    save("04_recommended_actions.png")

    return paths


def main() -> None:
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    PHASE_6_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    figures_dir = PHASE_6_REPORTS_DIR / "figures"

    config = PriorityConfig()
    frame = load_phase_outputs(
        PHASE_3_REPORTS_DIR / "customer_features.csv",
        PHASE_5_REPORTS_DIR / "customer_churn_scores.csv",
    )
    scores = build_priority_scores(frame, config)
    summary = priority_summary(scores)
    actions = segment_action_summary(scores)
    issues = validate_scores(scores)
    status = "PASS" if not issues else "FAIL"

    scores.to_csv(PHASE_6_REPORTS_DIR / "customer_priority_scores.csv", index=False)
    summary.to_csv(PHASE_6_REPORTS_DIR / "priority_summary.csv", index=False)
    actions.to_csv(PHASE_6_REPORTS_DIR / "segment_action_summary.csv", index=False)
    config_path = MODELS_DIR / "priority_scoring_config.json"
    save_config(config, config_path)
    figure_paths = _create_figures(scores, figures_dir)

    top_customers = scores.head(20)[
        [
            "customerkey",
            "country",
            "segment",
            "churn_probability",
            "customer_value_score",
            "profit_score",
            "priority_score",
            "priority_tier",
            "recommended_action",
        ]
    ]

    report_lines = [
        "# Phase 6 — Customer Prioritisation and Retention Recommendations",
        "",
        f"**Status:** {status}",
        f"**Generated:** {generated_at}",
        "",
        "## Objective",
        "",
        "Combine customer value, historical profit, customer segment, and churn probability into an explainable intervention priority.",
        "",
        "## Scoring method",
        "",
        f"- Churn-risk weight: **{config.churn_weight:.0%}**",
        f"- Customer-value weight: **{config.value_weight:.0%}**",
        f"- Profit weight: **{config.profit_weight:.0%}**",
        "- Every component is converted to a 0-100 percentile score before weighting.",
        "- Customer value combines revenue, frequency, average order value, and category diversity.",
        "- The churn model is treated as one signal rather than the sole decision criterion because Phase 5 remained an experimental baseline.",
        "",
        "## Priority thresholds",
        "",
        f"- Critical: score >= {config.critical_threshold * 100:.0f}",
        f"- High: score >= {config.high_threshold * 100:.0f}",
        f"- Medium: score >= {config.medium_threshold * 100:.0f}",
        f"- Low: score < {config.medium_threshold * 100:.0f}",
        "",
        "## Priority summary",
        "",
        summary.to_markdown(index=False),
        "",
        "## Recommended action summary",
        "",
        actions.head(30).to_markdown(index=False),
        "",
        "## Highest-priority customers",
        "",
        top_customers.round(4).to_markdown(index=False),
        "",
        "## Validation findings",
        "",
    ]
    report_lines.extend([f"- {issue}" for issue in issues] or ["- No customer-grain, score-range, tier, or recommendation-integrity issues were detected."])
    report_lines.extend(
        [
            "",
            "## Interpretation caution",
            "",
            "Priority scores rank customers for decision support. They do not estimate causal campaign uplift, and the Phase 5 churn probability should not be interpreted as a production-grade probability calibration.",
            "",
            "## Generated artifacts",
            "",
            "- `reports/phase_6/customer_priority_scores.csv`",
            "- `reports/phase_6/priority_summary.csv`",
            "- `reports/phase_6/segment_action_summary.csv`",
            "- `models/priority_scoring_config.json`",
        ]
    )
    report_lines.extend([f"- `reports/phase_6/figures/{path.name}`" for path in figure_paths])

    markdown_path = PHASE_6_REPORTS_DIR / "prioritization_report.md"
    markdown_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    payload = {
        "status": status,
        "generated_at": generated_at,
        "issues": issues,
        "customers": int(len(scores)),
        "configuration": {
            "churn_weight": config.churn_weight,
            "value_weight": config.value_weight,
            "profit_weight": config.profit_weight,
            "critical_threshold": config.critical_threshold,
            "high_threshold": config.high_threshold,
            "medium_threshold": config.medium_threshold,
        },
        "priority_summary": _records(summary),
        "action_summary": _records(actions),
        "top_customers": _records(top_customers),
    }
    (PHASE_6_REPORTS_DIR / "prioritization_report.json").write_text(
        json.dumps(payload, indent=2, default=str), encoding="utf-8"
    )

    print(f"Phase 6 status: {status}")
    print(f"Customers prioritised: {len(scores):,}")
    print(f"Markdown report: {markdown_path}")
    print(f"Reports directory: {PHASE_6_REPORTS_DIR}")
    print(f"Scoring config: {config_path}")


if __name__ == "__main__":
    main()
