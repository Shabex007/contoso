# Phase 4 — Exploratory Analysis and Customer Segmentation

**Status:** PASS
**Generated:** 2026-08-01T17:40:10+05:30

## Dataset

- Customers: **14,557**
- Segmentation features: `recency_days, frequency, monetary_value_usd, average_order_value_usd, total_profit_usd, unique_categories`
- The churn target and outcome-window fields were not used to fit K-Means.

## Cluster selection

- Final business solution: **k = 4**
- Four-cluster silhouette score: **0.2515**
- Four-cluster Davies–Bouldin score: **1.2667**
- Four-cluster Calinski–Harabasz score: **7182.35**
- Highest silhouette among tested values: **k = 2** with **0.3578**

The final model intentionally uses four clusters for business actionability. The two-cluster solution is mathematically cleaner but too coarse for meaningful retention and customer-development strategies.

## K evaluation

|   k |   inertia |   silhouette_score |   davies_bouldin_score |   calinski_harabasz_score |   smallest_cluster |   largest_cluster |   smallest_cluster_pct |
|----:|----------:|-------------------:|-----------------------:|--------------------------:|-------------------:|------------------:|-----------------------:|
|   2 |   52348   |             0.3578 |                 1.1087 |                   9729.88 |               5068 |              9489 |                  34.81 |
|   3 |   41092.2 |             0.2632 |                 1.2744 |                   8190.38 |               2166 |              6264 |                  14.88 |
|   4 |   35210.3 |             0.2515 |                 1.2667 |                   7182.35 |               2031 |              4965 |                  13.95 |
|   5 |   30636.3 |             0.2398 |                 1.2271 |                   6733.71 |               1010 |              3678 |                   6.94 |
|   6 |   27460.8 |             0.2264 |                 1.2688 |                   6346.06 |                831 |              3028 |                   5.71 |
|   7 |   24858.3 |             0.2471 |                 1.1895 |                   6095.53 |                945 |              3080 |                   6.49 |
|   8 |   22805.8 |             0.2384 |                 1.1856 |                   5881.61 |                842 |              2337 |                   5.78 |

## Segment profiles

|   cluster | segment        |   customers |   customer_share_pct |   recency_days |   frequency |   monetary_value_usd |   total_profit_usd |   average_order_value_usd |   unique_categories |   online_order_ratio |   churn_rate_pct |
|----------:|:---------------|------------:|---------------------:|---------------:|------------:|---------------------:|-------------------:|--------------------------:|--------------------:|---------------------:|-----------------:|
|         0 | Champions      |        4965 |                34.11 |         184.01 |        3.01 |              9466.17 |            5346.74 |                   3471.14 |                4.79 |                 0.45 |            88.26 |
|         1 | At Risk        |        3964 |                27.23 |         287.92 |        1.49 |              2713.99 |            1492.65 |                   2093.89 |                2.59 |                 0.54 |            89.86 |
|         3 | Promising      |        3597 |                24.71 |          84.86 |        1.6  |              2515.56 |            1379.01 |                   1844.17 |                2.66 |                 0.55 |            88.74 |
|         2 | Low Engagement |        2031 |                13.95 |         200.17 |        1.14 |               227.78 |             116.96 |                    208.16 |                1.4  |                 0.6  |            91.09 |

## Interpretation

- **Champions:** highest combined value, profitability, frequency, and recent activity.
- **Promising:** comparatively recent customers with room to grow in frequency and value.
- **At Risk:** established customers whose recency indicates declining engagement.
- **Low Engagement:** lowest combined purchasing activity and customer value.

## Validation findings

- No critical cluster-size or quality issues were detected.

## PCA visualisation

- First two components explain **79.94%** of transformed feature variance.
- PCA is used only for visualisation; K-Means is fitted on the full transformed feature space.

## Generated artifacts

- `reports/phase_4/customer_segments.csv`
- `reports/phase_4/segment_profiles.csv`
- `reports/phase_4/k_evaluation.csv`
- `reports/phase_4/eda_summary.csv`
- `models/customer_segmentation.joblib`
- `reports/phase_4/figures/01_churn_distribution.png`
- `reports/phase_4/figures/02_monetary_distribution.png`
- `reports/phase_4/figures/03_recency_frequency.png`
- `reports/phase_4/figures/04_k_selection.png`
- `reports/phase_4/figures/05_segment_sizes.png`
- `reports/phase_4/figures/06_segment_pca.png`
- `reports/phase_4/figures/07_segment_profiles.png`
