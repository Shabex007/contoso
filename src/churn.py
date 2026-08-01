"""Reusable Phase 5 churn modelling logic."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "churned"
ID_COLUMN = "customerkey"

NUMERIC_FEATURES = [
    "age",
    "recency_days",
    "frequency",
    "monetary_value_usd",
    "total_profit_usd",
    "profit_margin_pct",
    "average_order_value_usd",
    "total_units",
    "average_units_per_order",
    "unique_products",
    "unique_categories",
    "unique_brands",
    "customer_tenure_days",
    "average_days_between_orders",
    "average_delivery_days",
    "average_discount_pct",
    "online_order_ratio",
]

CATEGORICAL_FEATURES = ["country", "gender"]
MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
LEAKAGE_COLUMNS = [
    "first_order_date",
    "last_order_date",
    "outcome_orders",
    "outcome_revenue_usd",
    "physical_order_ratio",
]


@dataclass(frozen=True)
class ModelEvaluation:
    name: str
    pipeline: Pipeline
    metrics: dict[str, float]
    confusion: np.ndarray
    classification: dict[str, Any]
    threshold: float
    y_test: pd.Series
    probabilities: np.ndarray
    predictions: np.ndarray


def load_customer_features(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Phase 3 feature dataset not found at {path}. Run Phase 3 first."
        )
    frame = pd.read_csv(path)
    required = {ID_COLUMN, TARGET, *MODEL_FEATURES}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Feature dataset is missing columns: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Feature dataset is empty.")
    if frame[ID_COLUMN].duplicated().any():
        raise ValueError("Feature dataset contains duplicate customer keys.")
    if not set(frame[TARGET].dropna().unique()).issubset({0, 1}):
        raise ValueError("Churn target contains values outside 0 and 1.")
    return frame


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", drop="if_binary")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric, NUMERIC_FEATURES),
            ("categorical", categorical, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def build_models(random_state: int = 42) -> dict[str, Pipeline]:
    return {
        "logistic_regression": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    LogisticRegression(
                        class_weight="balanced",
                        max_iter=2000,
                        solver="liblinear",
                        random_state=random_state,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=350,
                        max_depth=12,
                        min_samples_leaf=5,
                        class_weight="balanced_subsample",
                        n_jobs=-1,
                        random_state=random_state,
                    ),
                ),
            ]
        ),
    }


def choose_threshold(y_true: pd.Series, probabilities: np.ndarray) -> float:
    """Choose the threshold that maximises Youden's J statistic.

    This balances sensitivity and specificity and prevents an imbalanced target
    from selecting an all-churn prediction rule merely because it maximises F1.
    """
    false_positive_rate, true_positive_rate, thresholds = roc_curve(
        y_true, probabilities
    )
    finite = np.isfinite(thresholds)
    if not finite.any():
        return 0.5
    scores = true_positive_rate[finite] - false_positive_rate[finite]
    return float(thresholds[finite][int(np.argmax(scores))])


def evaluate_model(
    name: str,
    pipeline: Pipeline,
    x_train: pd.DataFrame,
    x_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> ModelEvaluation:
    pipeline.fit(x_train, y_train)
    probabilities = pipeline.predict_proba(x_test)[:, 1]
    threshold = choose_threshold(y_test, probabilities)
    predictions = (probabilities >= threshold).astype(int)

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, zero_division=0)),
        "recall": float(recall_score(y_test, predictions, zero_division=0)),
        "f1_score": float(f1_score(y_test, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "pr_auc": float(average_precision_score(y_test, probabilities)),
    }
    return ModelEvaluation(
        name=name,
        pipeline=pipeline,
        metrics=metrics,
        confusion=confusion_matrix(y_test, predictions),
        classification=classification_report(
            y_test, predictions, output_dict=True, zero_division=0
        ),
        threshold=threshold,
        y_test=y_test,
        probabilities=probabilities,
        predictions=predictions,
    )


def train_and_compare(
    frame: pd.DataFrame,
    test_size: float = 0.25,
    random_state: int = 42,
) -> tuple[dict[str, ModelEvaluation], ModelEvaluation, pd.DataFrame, pd.DataFrame]:
    x = frame[MODEL_FEATURES].copy()
    y = frame[TARGET].astype(int)
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    evaluations: dict[str, ModelEvaluation] = {}
    for name, model in build_models(random_state).items():
        evaluations[name] = evaluate_model(
            name, model, x_train, x_test, y_train, y_test
        )

    # ROC-AUC is threshold-independent and remains interpretable despite class imbalance.
    best = max(evaluations.values(), key=lambda item: item.metrics["roc_auc"])
    split_summary = pd.DataFrame(
        [
            {
                "split": "train",
                "customers": len(y_train),
                "churned": int(y_train.sum()),
                "returned": int((y_train == 0).sum()),
                "churn_rate_pct": round(100 * y_train.mean(), 2),
            },
            {
                "split": "test",
                "customers": len(y_test),
                "churned": int(y_test.sum()),
                "returned": int((y_test == 0).sum()),
                "churn_rate_pct": round(100 * y_test.mean(), 2),
            },
        ]
    )
    metrics = pd.DataFrame(
        [
            {"model": result.name, "threshold": result.threshold, **result.metrics}
            for result in evaluations.values()
        ]
    ).sort_values("pr_auc", ascending=False)
    return evaluations, best, metrics, split_summary


def feature_importance(result: ModelEvaluation) -> pd.DataFrame:
    preprocessor = result.pipeline.named_steps["preprocessor"]
    classifier = result.pipeline.named_steps["classifier"]
    names = preprocessor.get_feature_names_out()
    if hasattr(classifier, "feature_importances_"):
        values = classifier.feature_importances_
        label = "importance"
    elif hasattr(classifier, "coef_"):
        values = classifier.coef_[0]
        label = "coefficient"
    else:
        return pd.DataFrame(columns=["feature", "value", "absolute_value"])
    output = pd.DataFrame(
        {"feature": names, "value": values, "absolute_value": np.abs(values)}
    )
    output["measure"] = label
    return output.sort_values("absolute_value", ascending=False).reset_index(drop=True)


def score_all_customers(
    frame: pd.DataFrame,
    result: ModelEvaluation,
    segments_path: Path | None = None,
) -> pd.DataFrame:
    probabilities = result.pipeline.predict_proba(frame[MODEL_FEATURES])[:, 1]
    output = frame[[ID_COLUMN, TARGET]].copy()
    output["churn_probability"] = probabilities
    output["predicted_churn"] = (probabilities >= result.threshold).astype(int)
    output["risk_tier"] = pd.cut(
        probabilities,
        bins=[-np.inf, 0.50, 0.70, 0.85, np.inf],
        labels=["Low", "Medium", "High", "Critical"],
    ).astype(str)
    if segments_path and segments_path.exists():
        segments = pd.read_csv(segments_path)
        available = [column for column in [ID_COLUMN, "cluster", "segment"] if column in segments]
        if ID_COLUMN in available:
            output = output.merge(
                segments[available].drop_duplicates(ID_COLUMN),
                on=ID_COLUMN,
                how="left",
                validate="one_to_one",
            )
    return output.sort_values("churn_probability", ascending=False).reset_index(drop=True)


def save_model(result: ModelEvaluation, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model_name": result.name,
        "pipeline": result.pipeline,
        "threshold": result.threshold,
        "features": MODEL_FEATURES,
        "target": TARGET,
    }
    joblib.dump(artifact, path)


def curve_data(result: ModelEvaluation) -> tuple[pd.DataFrame, pd.DataFrame]:
    fpr, tpr, roc_thresholds = roc_curve(result.y_test, result.probabilities)
    precision, recall, pr_thresholds = precision_recall_curve(
        result.y_test, result.probabilities
    )
    roc = pd.DataFrame(
        {"false_positive_rate": fpr, "true_positive_rate": tpr, "threshold": roc_thresholds}
    )
    pr = pd.DataFrame({"precision": precision, "recall": recall})
    pr["threshold"] = np.append(pr_thresholds, np.nan)
    return roc, pr
