# Phase 6 — Customer Prioritisation and Retention Recommendations

**Status:** PASS
**Generated:** 2026-08-01T18:08:50+05:30

## Objective

Combine customer value, historical profit, customer segment, and churn probability into an explainable intervention priority.

## Scoring method

- Churn-risk weight: **40%**
- Customer-value weight: **40%**
- Profit weight: **20%**
- Every component is converted to a 0-100 percentile score before weighting.
- Customer value combines revenue, frequency, average order value, and category diversity.
- The churn model is treated as one signal rather than the sole decision criterion because Phase 5 remained an experimental baseline.

## Priority thresholds

- Critical: score >= 75
- High: score >= 60
- Medium: score >= 40
- Low: score < 40

## Priority summary

| priority_tier   |   customers |   average_priority_score |   average_churn_probability |   average_customer_value_score |   historical_revenue_usd |   historical_profit_usd |   customer_share_pct |
|:----------------|------------:|-------------------------:|----------------------------:|-------------------------------:|-------------------------:|------------------------:|---------------------:|
| Critical        |        1289 |                    82.23 |                        0.61 |                          79.52 |              1.54984e+07 |             8.86457e+06 |                 8.85 |
| High            |        3048 |                    66.66 |                        0.54 |                          69.24 |              2.42983e+07 |             1.38339e+07 |                20.94 |
| Medium          |        5877 |                    49.8  |                        0.51 |                          50.33 |              2.27393e+07 |             1.25079e+07 |                40.37 |
| Low             |        4343 |                    29.03 |                        0.47 |                          27.3  |              4.73289e+06 |             2.4549e+06  |                29.83 |

## Recommended action summary

| segment        | priority_tier   | recommended_action                  |   customers |   average_priority_score |   average_churn_probability |   historical_revenue_usd |
|:---------------|:----------------|:------------------------------------|------------:|-------------------------:|----------------------------:|-------------------------:|
| Champions      | High            | Premium loyalty incentive           |        1784 |                    67.02 |                        0.5  |              1.89132e+07 |
| At Risk        | Medium          | Standard lifecycle marketing        |        1745 |                    49.19 |                        0.55 |              3.59002e+06 |
| Champions      | Medium          | Targeted retention message          |        1736 |                    52.39 |                        0.43 |              1.32249e+07 |
| Promising      | Medium          | Cross-sell and loyalty nurture      |        1597 |                    49.38 |                        0.53 |              4.07391e+06 |
| Promising      | Low             | Monitor — no immediate intervention |        1381 |                    30.6  |                        0.45 |              2.08941e+06 |
| At Risk        | Low             | Monitor — no immediate intervention |        1170 |                    30.64 |                        0.45 |              1.81759e+06 |
| Champions      | Critical        | Personal retention outreach         |        1079 |                    82.86 |                        0.6  |              1.38495e+07 |
| Low Engagement | Low             | Monitor — no immediate intervention |         974 |                    19.61 |                        0.47 |         217177           |
| At Risk        | High            | Targeted win-back campaign          |         736 |                    66.02 |                        0.59 |              3.19116e+06 |
| Low Engagement | Low             | Low-cost re-engagement campaign     |         644 |                    34.97 |                        0.55 |         118912           |
| Promising      | High            | Cross-sell and loyalty nurture      |         528 |                    66.34 |                        0.6  |              2.19394e+06 |
| Low Engagement | Medium          | Low-cost re-engagement campaign     |         413 |                    43.44 |                        0.64 |         126532           |
| At Risk        | Medium          | Targeted retention message          |         194 |                    50.74 |                        0.45 |              1.2018e+06  |
| Champions      | Medium          | Standard lifecycle marketing        |         192 |                    48.12 |                        0.49 |         522116           |
| Champions      | Low             | Monitor — no immediate intervention |         174 |                    36.36 |                        0.39 |         489804           |
| At Risk        | Critical        | Priority win-back offer             |         119 |                    79.07 |                        0.65 |         957696           |
| Promising      | Critical        | Priority win-back offer             |          91 |                    78.87 |                        0.66 |         691206           |

## Highest-priority customers

|   customerkey | country        | segment   |   churn_probability |   customer_value_score |   profit_score |   priority_score | priority_tier   | recommended_action          |
|--------------:|:---------------|:----------|--------------------:|-----------------------:|---------------:|-----------------:|:----------------|:----------------------------|
|        969134 | United Kingdom | Champions |              0.7258 |                  95.2  |          96.9  |            97.2  | Critical        | Personal retention outreach |
|       1064574 | United Kingdom | Champions |              0.7364 |                  93.25 |          98.58 |            96.91 | Critical        | Personal retention outreach |
|       1123496 | United Kingdom | Champions |              0.6728 |                  97.56 |          99.76 |            96.43 | Critical        | Personal retention outreach |
|        724557 | Italy          | Champions |              0.6699 |                  97.17 |          98.61 |            95.94 | Critical        | Personal retention outreach |
|        986446 | United Kingdom | Champions |              0.6704 |                  96.42 |          99.75 |            95.89 | Critical        | Personal retention outreach |
|       1195878 | United Kingdom | Champions |              0.6844 |                  95.36 |          98.18 |            95.82 | Critical        | Personal retention outreach |
|       1090266 | United Kingdom | Champions |              0.6804 |                  95.62 |          98.69 |            95.81 | Critical        | Personal retention outreach |
|       1112778 | United Kingdom | Champions |              0.6827 |                  95.94 |          96.7  |            95.67 | Critical        | Personal retention outreach |
|        999924 | United Kingdom | Champions |              0.7084 |                  92.15 |          96.61 |            95.42 | Critical        | Personal retention outreach |
|        913130 | United Kingdom | Champions |              0.6617 |                  96.09 |          98.49 |            95.18 | Critical        | Personal retention outreach |
|       1082772 | United Kingdom | Champions |              0.7169 |                  92.36 |          93.34 |            95.12 | Critical        | Personal retention outreach |
|       1007645 | United Kingdom | Champions |              0.6708 |                  95.77 |          96.88 |            95.07 | Critical        | Personal retention outreach |
|        913526 | United Kingdom | Champions |              0.6656 |                  94.77 |          99.67 |            95.05 | Critical        | Personal retention outreach |
|       1197351 | United Kingdom | Champions |              0.6852 |                  93.2  |          98.2  |            95    | Critical        | Personal retention outreach |
|        677949 | France         | Champions |              0.6302 |                  97.38 |          99.55 |            94.95 | Critical        | Personal retention outreach |
|       1105107 | United Kingdom | Champions |              0.6426 |                  96.9  |          98.71 |            94.95 | Critical        | Personal retention outreach |
|        912671 | United Kingdom | Champions |              0.6238 |                  97.76 |          99.57 |            94.83 | Critical        | Personal retention outreach |
|        952399 | United Kingdom | Champions |              0.7011 |                  92.33 |          94.68 |            94.8  | Critical        | Personal retention outreach |
|        991097 | United Kingdom | Champions |              0.6402 |                  96.2  |          99.55 |            94.78 | Critical        | Personal retention outreach |
|        922567 | United Kingdom | Champions |              0.6216 |                  97.91 |          99    |            94.68 | Critical        | Personal retention outreach |

## Validation findings

- No customer-grain, score-range, tier, or recommendation-integrity issues were detected.

## Interpretation caution

Priority scores rank customers for decision support. They do not estimate causal campaign uplift, and the Phase 5 churn probability should not be interpreted as a production-grade probability calibration.

## Generated artifacts

- `reports/phase_6/customer_priority_scores.csv`
- `reports/phase_6/priority_summary.csv`
- `reports/phase_6/segment_action_summary.csv`
- `models/priority_scoring_config.json`
- `reports/phase_6/figures/01_priority_distribution.png`
- `reports/phase_6/figures/02_value_risk_matrix.png`
- `reports/phase_6/figures/03_priority_by_segment.png`
- `reports/phase_6/figures/04_recommended_actions.png`
