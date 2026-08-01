"""Run Phase 5 churn prediction and model comparison.

Usage:
    python -m scripts.run_phase5_churn
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.churn import (
    CATEGORICAL_FEATURES,
    LEAKAGE_COLUMNS,
    MODEL_FEATURES,
    NUMERIC_FEATURES,
    curve_data,
    feature_importance,
    load_customer_features,
    save_model,
    score_all_customers,
    train_and_compare,
)
from src.config import (
    MODELS_DIR,
    PHASE_3_REPORTS_DIR,
    PHASE_4_REPORTS_DIR,
    PHASE_5_REPORTS_DIR,
)


def _records(frame: pd.DataFrame) -> list[dict[str, object]]:
    return frame.where(pd.notna(frame), None).to_dict(orient="records")


def _create_figures(evaluations, best, importance: pd.DataFrame, figures_dir: Path) -> list[Path]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    def save(name: str) -> None:
        path = figures_dir / name
        plt.tight_layout()
        plt.savefig(path, dpi=160, bbox_inches="tight")
        plt.close()
        paths.append(path)

    names = [item.name.replace("_", " ").title() for item in evaluations.values()]
    pr_values = [item.metrics["pr_auc"] for item in evaluations.values()]
    roc_values = [item.metrics["roc_auc"] for item in evaluations.values()]
    x = range(len(names))
    plt.bar([i - 0.18 for i in x], pr_values, width=0.36, label="PR-AUC")
    plt.bar([i + 0.18 for i in x], roc_values, width=0.36, label="ROC-AUC")
    plt.xticks(list(x), names)
    plt.ylim(0, 1)
    plt.ylabel("Score")
    plt.title("Churn model comparison")
    plt.legend()
    save("01_model_comparison.png")

    for result in evaluations.values():
        roc, _ = curve_data(result)
        plt.plot(
            roc["false_positive_rate"],
            roc["true_positive_rate"],
            label=f"{result.name} ({result.metrics['roc_auc']:.3f})",
        )
    plt.plot([0, 1], [0, 1], linestyle="--")
    plt.xlabel("False-positive rate")
    plt.ylabel("True-positive rate")
    plt.title("ROC curves")
    plt.legend()
    save("02_roc_curves.png")

    for result in evaluations.values():
        _, pr = curve_data(result)
        plt.plot(
            pr["recall"],
            pr["precision"],
            label=f"{result.name} ({result.metrics['pr_auc']:.3f})",
        )
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision-recall curves")
    plt.legend()
    save("03_precision_recall_curves.png")

    matrix = best.confusion
    plt.imshow(matrix)
    plt.xticks([0, 1], ["Returned", "Churned"])
    plt.yticks([0, 1], ["Returned", "Churned"])
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title(f"Confusion matrix — {best.name.replace('_', ' ').title()}")
    for i in range(2):
        for j in range(2):
            plt.text(j, i, int(matrix[i, j]), ha="center", va="center")
    save("04_confusion_matrix.png")

    top = importance.head(15).sort_values("absolute_value")
    plt.barh(top["feature"], top["absolute_value"])
    plt.xlabel("Absolute importance")
    plt.title("Top churn model drivers")
    save("05_feature_importance.png")

    return paths


def main() -> None:
    try:
        generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
        PHASE_5_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        figures_dir = PHASE_5_REPORTS_DIR / "figures"

        features_path = PHASE_3_REPORTS_DIR / "customer_features.csv"
        segments_path = PHASE_4_REPORTS_DIR / "customer_segments.csv"
        frame = load_customer_features(features_path)

        evaluations, best, metrics, split_summary = train_and_compare(frame)
        importance = feature_importance(best)
        scores = score_all_customers(frame, best, segments_path)
        model_path = MODELS_DIR / "churn_model.joblib"
        save_model(best, model_path)

        metrics.to_csv(PHASE_5_REPORTS_DIR / "model_comparison.csv", index=False)
        split_summary.to_csv(PHASE_5_REPORTS_DIR / "data_split_summary.csv", index=False)
        importance.to_csv(PHASE_5_REPORTS_DIR / "feature_importance.csv", index=False)
        scores.to_csv(PHASE_5_REPORTS_DIR / "customer_churn_scores.csv", index=False)

        confusion_rows = []
        classification_payload = {}
        for result in evaluations.values():
            confusion_rows.append(
                {
                    "model": result.name,
                    "true_returned": int(result.confusion[0, 0]),
                    "false_churn": int(result.confusion[0, 1]),
                    "missed_churn": int(result.confusion[1, 0]),
                    "true_churn": int(result.confusion[1, 1]),
                }
            )
            classification_payload[result.name] = result.classification
        confusion_frame = pd.DataFrame(confusion_rows)
        confusion_frame.to_csv(PHASE_5_REPORTS_DIR / "confusion_matrices.csv", index=False)

        figure_paths = _create_figures(evaluations, best, importance, figures_dir)

        issues: list[str] = []
        status = "PASS"
        if best.metrics["balanced_accuracy"] < 0.55:
            status = "REVIEW"
            issues.append("Best model balanced accuracy is below 0.55.")
        if best.metrics["roc_auc"] < 0.60:
            status = "REVIEW"
            issues.append("Best model ROC-AUC is below 0.60.")
        if scores["churn_probability"].isna().any():
            status = "FAIL"
            issues.append("Customer scores contain missing churn probabilities.")
        if len(scores) != len(frame) or scores["customerkey"].duplicated().any():
            status = "FAIL"
            issues.append("Customer scoring output does not preserve one row per customer.")

        report_lines = [
            "# Phase 5 — Customer Churn Prediction",
            "",
            f"**Status:** {status}",
            f"**Generated:** {generated_at}",
            "",
            "## Objective",
            "",
            "Predict whether an eligible customer will place no order during the six-month outcome window.",
            "",
            "## Leakage controls",
            "",
            "- `outcome_orders` and `outcome_revenue_usd` are excluded from all model features.",
            "- Customer identifiers and raw order dates are excluded.",
            "- `physical_order_ratio` is excluded because it is perfectly determined by `online_order_ratio`.",
            "- The churn target is used only as the supervised label.",
            "",
            "## Features",
            "",
            f"- Numeric: `{', '.join(NUMERIC_FEATURES)}`",
            f"- Categorical: `{', '.join(CATEGORICAL_FEATURES)}`",
            "- `occupation` is excluded from the baseline because of its high cardinality.",
            "",
            "## Stratified split",
            "",
            split_summary.to_markdown(index=False),
            "",
            "## Model comparison",
            "",
            metrics.round(4).to_markdown(index=False),
            "",
            f"## Selected model: {best.name.replace('_', ' ').title()}",
            "",
            f"- Selection metric: **ROC-AUC**",
            f"- Decision threshold: **{best.threshold:.4f}**",
            f"- Precision: **{best.metrics['precision']:.4f}**",
            f"- Recall: **{best.metrics['recall']:.4f}**",
            f"- F1-score: **{best.metrics['f1_score']:.4f}**",
            f"- Balanced accuracy: **{best.metrics['balanced_accuracy']:.4f}**",
            f"- ROC-AUC: **{best.metrics['roc_auc']:.4f}**",
            f"- PR-AUC: **{best.metrics['pr_auc']:.4f}**",
            "",
            "Accuracy is reported but is not the primary metric because the target is highly imbalanced. The decision threshold maximises Youden's J statistic to balance churn sensitivity and returned-customer specificity.",
            "",
            "## Confusion matrices",
            "",
            confusion_frame.to_markdown(index=False),
            "",
            "## Top model drivers",
            "",
            importance.head(15).round(5).to_markdown(index=False),
            "",
            "## Risk-tier distribution",
            "",
            scores["risk_tier"].value_counts().rename_axis("risk_tier").reset_index(name="customers").to_markdown(index=False),
            "",
            "## Validation findings",
            "",
        ]
        report_lines.extend([f"- {item}" for item in issues] or ["- No critical model, scoring, or output-integrity issues were detected."])
        report_lines.extend(
            [
                "",
                "## Generated artifacts",
                "",
                "- `reports/phase_5/model_comparison.csv`",
                "- `reports/phase_5/data_split_summary.csv`",
                "- `reports/phase_5/confusion_matrices.csv`",
                "- `reports/phase_5/feature_importance.csv`",
                "- `reports/phase_5/customer_churn_scores.csv`",
                "- `models/churn_model.joblib`",
            ]
        )
        report_lines.extend([f"- `reports/phase_5/figures/{path.name}`" for path in figure_paths])
        markdown_path = PHASE_5_REPORTS_DIR / "churn_model_report.md"
        markdown_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

        payload = {
            "status": status,
            "generated_at": generated_at,
            "issues": issues,
            "dataset": {
                "customers": int(len(frame)),
                "target_rate": float(frame["churned"].mean()),
                "model_features": MODEL_FEATURES,
                "excluded_leakage_columns": LEAKAGE_COLUMNS,
            },
            "selected_model": {
                "name": best.name,
                "threshold": best.threshold,
                **best.metrics,
            },
            "model_comparison": _records(metrics),
            "data_split": _records(split_summary),
            "confusion_matrices": _records(confusion_frame),
            "classification_reports": classification_payload,
            "top_features": _records(importance.head(20)),
            "risk_tiers": _records(
                scores["risk_tier"].value_counts().rename_axis("risk_tier").reset_index(name="customers")
            ),
            "artifacts": {
                "model": "models/churn_model.joblib",
                "scores": "reports/phase_5/customer_churn_scores.csv",
                "figures": [f"reports/phase_5/figures/{path.name}" for path in figure_paths],
            },
        }
        (PHASE_5_REPORTS_DIR / "churn_model_report.json").write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )

        print(f"Phase 5 status: {status}")
        print(f"Selected model: {best.name}")
        print(f"Markdown report: {markdown_path}")
        print(f"Reports directory: {PHASE_5_REPORTS_DIR}")
        print(f"Model: {model_path}")
    except Exception as exc:
        raise SystemExit(f"Phase 5 churn modelling failed. Original error: {exc}") from exc


if __name__ == "__main__":
    main()
