"""Reusable Phase 4 exploratory analysis and customer segmentation logic."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

SEGMENTATION_FEATURES = [
    "recency_days",
    "frequency",
    "monetary_value_usd",
    "average_order_value_usd",
    "total_profit_usd",
    "unique_categories",
]

LOG_FEATURES = [
    "frequency",
    "monetary_value_usd",
    "average_order_value_usd",
    "total_profit_usd",
    "unique_categories",
]

PASSTHROUGH_FEATURES = ["recency_days"]


@dataclass(frozen=True)
class SegmentationResult:
    """Container for fitted segmentation outputs."""

    pipeline: Pipeline
    labelled_customers: pd.DataFrame
    cluster_profiles: pd.DataFrame
    k_evaluation: pd.DataFrame
    pca_coordinates: pd.DataFrame
    selected_k: int
    silhouette: float
    davies_bouldin: float
    calinski_harabasz: float


def load_customer_features(path: Path) -> pd.DataFrame:
    """Load and minimally validate the Phase 3 customer feature dataset."""
    if not path.exists():
        raise FileNotFoundError(
            f"Phase 3 dataset not found at {path}. Run python -m scripts.run_phase3_features first."
        )
    frame = pd.read_csv(path)
    required = {"customerkey", "churned", *SEGMENTATION_FEATURES}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"Customer feature dataset is missing: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Customer feature dataset is empty.")
    if frame["customerkey"].duplicated().any():
        raise ValueError("Customer feature dataset contains duplicate customer keys.")
    return frame


def _log1p(values: np.ndarray) -> np.ndarray:
    return np.log1p(np.clip(values, a_min=0, a_max=None))


def build_preprocessor() -> ColumnTransformer:
    """Create a reproducible preprocessing transformer for K-Means."""
    log_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("log1p", FunctionTransformer(_log1p, feature_names_out="one-to-one")),
            ("scaler", StandardScaler()),
        ]
    )
    standard_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("log", log_pipeline, LOG_FEATURES),
            ("standard", standard_pipeline, PASSTHROUGH_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def _sampled_silhouette(
    matrix: np.ndarray, labels: np.ndarray, random_state: int, sample_size: int = 2000
) -> float:
    """Calculate silhouette efficiently and reproducibly for larger datasets."""
    size = min(sample_size, len(matrix))
    if size < len(matrix):
        rng = np.random.default_rng(random_state)
        indices = rng.choice(len(matrix), size=size, replace=False)
        return float(silhouette_score(matrix[indices], labels[indices]))
    return float(silhouette_score(matrix, labels))


def evaluate_cluster_counts(
    matrix: np.ndarray,
    k_values: range = range(2, 9),
    random_state: int = 42,
) -> pd.DataFrame:
    """Compare candidate K-Means solutions using complementary metrics."""
    rows: list[dict[str, Any]] = []
    for k in k_values:
        model = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        labels = model.fit_predict(matrix)
        counts = np.bincount(labels, minlength=k)
        rows.append(
            {
                "k": k,
                "inertia": float(model.inertia_),
                "silhouette_score": _sampled_silhouette(matrix, labels, random_state),
                "davies_bouldin_score": float(davies_bouldin_score(matrix, labels)),
                "calinski_harabasz_score": float(calinski_harabasz_score(matrix, labels)),
                "smallest_cluster": int(counts.min()),
                "largest_cluster": int(counts.max()),
                "smallest_cluster_pct": round(100.0 * counts.min() / len(labels), 2),
            }
        )
    return pd.DataFrame(rows)


def _assign_segment_names(profile: pd.DataFrame) -> dict[int, str]:
    """Assign deterministic business names from cluster-level RFM profiles."""
    scored = profile.copy()
    for column in ["recency_days", "frequency", "monetary_value_usd", "total_profit_usd"]:
        std = scored[column].std(ddof=0)
        scored[f"z_{column}"] = (
            0.0 if std == 0 else (scored[column] - scored[column].mean()) / std
        )
    scored["value_score"] = (
        -scored["z_recency_days"]
        + scored["z_frequency"]
        + scored["z_monetary_value_usd"]
        + scored["z_total_profit_usd"]
    )

    ordered = scored.sort_values("value_score", ascending=False)["cluster"].tolist()
    mapping: dict[int, str] = {}
    mapping[int(ordered[0])] = "Champions"
    mapping[int(ordered[-1])] = "Low Engagement"

    middle = scored[scored["cluster"].isin(ordered[1:-1])].copy()
    if len(middle) == 2:
        at_risk_cluster = int(middle.sort_values("recency_days", ascending=False).iloc[0]["cluster"])
        promising_cluster = int(middle.loc[middle["cluster"] != at_risk_cluster, "cluster"].iloc[0])
        mapping[at_risk_cluster] = "At Risk"
        mapping[promising_cluster] = "Promising"
    else:
        for index, cluster in enumerate(ordered[1:-1], start=1):
            mapping[int(cluster)] = f"Middle Segment {index}"
    return mapping


def fit_segmentation(
    frame: pd.DataFrame,
    selected_k: int = 4,
    random_state: int = 42,
) -> SegmentationResult:
    """Fit preprocessing, compare candidate k values, and train final K-Means model."""
    if selected_k != 4:
        raise ValueError("This project currently supports four named business segments.")

    preprocessor = build_preprocessor()
    matrix = preprocessor.fit_transform(frame[SEGMENTATION_FEATURES])
    k_evaluation = evaluate_cluster_counts(matrix, random_state=random_state)

    model = KMeans(n_clusters=selected_k, random_state=random_state, n_init=10)
    labels = model.fit_predict(matrix)
    pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("kmeans", model)])

    labelled = frame.copy()
    labelled["cluster"] = labels

    profile_columns = [
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
        "average_order_value_usd",
        "unique_categories",
        "online_order_ratio",
        "churned",
    ]
    profile = labelled.groupby("cluster", as_index=False)[profile_columns].mean()
    sizes = labelled.groupby("cluster").size().rename("customers").reset_index()
    profile = profile.merge(sizes, on="cluster", how="left")
    profile["customer_share_pct"] = (100.0 * profile["customers"] / len(labelled)).round(2)

    name_map = _assign_segment_names(profile)
    labelled["segment"] = labelled["cluster"].map(name_map)
    profile["segment"] = profile["cluster"].map(name_map)
    profile["churn_rate_pct"] = (100.0 * profile["churned"]).round(2)

    profile = profile[
        [
            "cluster",
            "segment",
            "customers",
            "customer_share_pct",
            "recency_days",
            "frequency",
            "monetary_value_usd",
            "total_profit_usd",
            "average_order_value_usd",
            "unique_categories",
            "online_order_ratio",
            "churn_rate_pct",
        ]
    ].sort_values("monetary_value_usd", ascending=False)

    pca = PCA(n_components=2, random_state=random_state)
    coordinates = pca.fit_transform(matrix)
    pca_frame = pd.DataFrame(
        {
            "customerkey": labelled["customerkey"].to_numpy(),
            "pca_1": coordinates[:, 0],
            "pca_2": coordinates[:, 1],
            "cluster": labels,
            "segment": labelled["segment"].to_numpy(),
        }
    )
    pca_frame.attrs["explained_variance_ratio"] = pca.explained_variance_ratio_.tolist()

    return SegmentationResult(
        pipeline=pipeline,
        labelled_customers=labelled,
        cluster_profiles=profile,
        k_evaluation=k_evaluation,
        pca_coordinates=pca_frame,
        selected_k=selected_k,
        silhouette=_sampled_silhouette(matrix, labels, random_state),
        davies_bouldin=float(davies_bouldin_score(matrix, labels)),
        calinski_harabasz=float(calinski_harabasz_score(matrix, labels)),
    )


def create_eda_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarise the principal customer variables used in Phase 4."""
    columns = [
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
        "average_order_value_usd",
        "unique_categories",
        "average_discount_pct",
        "online_order_ratio",
        "churned",
    ]
    summary = frame[columns].describe(percentiles=[0.25, 0.5, 0.75, 0.95]).transpose()
    summary.index.name = "feature"
    return summary.reset_index()


def save_pipeline(pipeline: Pipeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, path)


def create_figures(
    frame: pd.DataFrame,
    result: SegmentationResult,
    figures_dir: Path,
) -> list[Path]:
    """Generate a compact set of high-value EDA and segmentation figures."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    def save(name: str) -> Path:
        path = figures_dir / name
        plt.tight_layout()
        plt.savefig(path, dpi=160, bbox_inches="tight")
        plt.close()
        paths.append(path)
        return path

    frame["churned"].map({0: "Returned", 1: "Churned"}).value_counts().plot(kind="bar")
    plt.title("Customer outcome distribution")
    plt.xlabel("Outcome")
    plt.ylabel("Customers")
    save("01_churn_distribution.png")

    plt.hist(np.log1p(frame["monetary_value_usd"]), bins=40)
    plt.title("Distribution of customer monetary value")
    plt.xlabel("log(1 + monetary value USD)")
    plt.ylabel("Customers")
    save("02_monetary_distribution.png")

    sample = frame.sample(n=min(5000, len(frame)), random_state=42)
    plt.scatter(sample["recency_days"], sample["frequency"], alpha=0.35)
    plt.title("Recency versus purchase frequency")
    plt.xlabel("Recency days")
    plt.ylabel("Order frequency")
    save("03_recency_frequency.png")

    evaluation = result.k_evaluation
    plt.plot(evaluation["k"], evaluation["silhouette_score"], marker="o")
    plt.title("K-Means silhouette comparison")
    plt.xlabel("Number of clusters (k)")
    plt.ylabel("Silhouette score")
    save("04_k_selection.png")

    result.cluster_profiles.set_index("segment")["customers"].sort_values().plot(kind="barh")
    plt.title("Customers by segment")
    plt.xlabel("Customers")
    plt.ylabel("Segment")
    save("05_segment_sizes.png")

    pca_frame = result.pca_coordinates
    for segment, group in pca_frame.groupby("segment"):
        group_sample = group.sample(n=min(2000, len(group)), random_state=42)
        plt.scatter(group_sample["pca_1"], group_sample["pca_2"], alpha=0.35, label=segment)
    plt.title("Customer segments in PCA space")
    plt.xlabel("Principal component 1")
    plt.ylabel("Principal component 2")
    plt.legend()
    save("06_segment_pca.png")

    profile_plot = result.cluster_profiles.set_index("segment")[[
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
    ]]
    standardized = (profile_plot - profile_plot.mean()) / profile_plot.std(ddof=0)
    standardized.transpose().plot(marker="o")
    plt.title("Standardised segment profiles")
    plt.xlabel("Feature")
    plt.ylabel("Standard deviations from segment mean")
    plt.xticks(rotation=25, ha="right")
    save("07_segment_profiles.png")

    return paths
