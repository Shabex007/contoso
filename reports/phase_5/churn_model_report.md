# Phase 5 — Customer Churn Prediction

**Status:** REVIEW
**Generated:** 2026-08-01T17:53:24+05:30

## Objective

Predict whether an eligible customer will place no order during the six-month outcome window.

## Leakage controls

- `outcome_orders` and `outcome_revenue_usd` are excluded from all model features.
- Customer identifiers and raw order dates are excluded.
- `physical_order_ratio` is excluded because it is perfectly determined by `online_order_ratio`.
- The churn target is used only as the supervised label.

## Features

- Numeric: `age, recency_days, frequency, monetary_value_usd, total_profit_usd, profit_margin_pct, average_order_value_usd, total_units, average_units_per_order, unique_products, unique_categories, unique_brands, customer_tenure_days, average_days_between_orders, average_delivery_days, average_discount_pct, online_order_ratio`
- Categorical: `country, gender`
- `occupation` is excluded from the baseline because of its high cardinality.

## Stratified split

| split   |   customers |   churned |   returned |   churn_rate_pct |
|:--------|------------:|----------:|-----------:|-----------------:|
| train   |       10917 |      9739 |       1178 |            89.21 |
| test    |        3640 |      3247 |        393 |            89.2  |

## Model comparison

| model               |   threshold |   accuracy |   balanced_accuracy |   precision |   recall |   f1_score |   roc_auc |   pr_auc |
|:--------------------|------------:|-----------:|--------------------:|------------:|---------:|-----------:|----------:|---------:|
| logistic_regression |      0.513  |     0.4923 |              0.5756 |      0.9242 |   0.4694 |     0.6225 |    0.5795 |   0.9145 |
| random_forest       |      0.6017 |     0.5558 |              0.5464 |      0.9083 |   0.5584 |     0.6916 |    0.5431 |   0.9054 |

## Selected model: Logistic Regression

- Selection metric: **ROC-AUC**
- Decision threshold: **0.5130**
- Precision: **0.9242**
- Recall: **0.4694**
- F1-score: **0.6225**
- Balanced accuracy: **0.5756**
- ROC-AUC: **0.5795**
- PR-AUC: **0.9145**

Accuracy is reported but is not the primary metric because the target is highly imbalanced. The decision threshold maximises Youden's J statistic to balance churn sensitivity and returned-customer specificity.

## Confusion matrices

| model               |   true_returned |   false_churn |   missed_churn |   true_churn |
|:--------------------|----------------:|--------------:|---------------:|-------------:|
| logistic_regression |             268 |           125 |           1723 |         1524 |
| random_forest       |             210 |           183 |           1434 |         1813 |

## Top model drivers

| feature                     |    value |   absolute_value | measure     |
|:----------------------------|---------:|-----------------:|:------------|
| country_United Kingdom      |  0.66546 |          0.66546 | coefficient |
| country_Germany             | -0.54742 |          0.54742 | coefficient |
| country_Netherlands         | -0.41355 |          0.41355 | coefficient |
| country_Italy               |  0.34779 |          0.34779 | coefficient |
| country_France              |  0.29427 |          0.29427 | coefficient |
| country_Canada              | -0.28511 |          0.28511 | coefficient |
| total_profit_usd            | -0.24124 |          0.24124 | coefficient |
| total_units                 |  0.23881 |          0.23881 | coefficient |
| monetary_value_usd          |  0.20728 |          0.20728 | coefficient |
| unique_products             | -0.18106 |          0.18106 | coefficient |
| average_units_per_order     | -0.09394 |          0.09394 | coefficient |
| country_Australia           |  0.0897  |          0.0897  | coefficient |
| customer_tenure_days        | -0.08749 |          0.08749 | coefficient |
| average_days_between_orders |  0.07118 |          0.07118 | coefficient |
| profit_margin_pct           |  0.068   |          0.068   | coefficient |

## Risk-tier distribution

| risk_tier   |   customers |
|:------------|------------:|
| Medium      |        7557 |
| Low         |        6598 |
| High        |         402 |

## Validation findings

- Best model ROC-AUC is below 0.60.

## Generated artifacts

- `reports/phase_5/model_comparison.csv`
- `reports/phase_5/data_split_summary.csv`
- `reports/phase_5/confusion_matrices.csv`
- `reports/phase_5/feature_importance.csv`
- `reports/phase_5/customer_churn_scores.csv`
- `models/churn_model.joblib`
- `reports/phase_5/figures/01_model_comparison.png`
- `reports/phase_5/figures/02_roc_curves.png`
- `reports/phase_5/figures/03_precision_recall_curves.png`
- `reports/phase_5/figures/04_confusion_matrix.png`
- `reports/phase_5/figures/05_feature_importance.png`
