# Phase 3 — Customer Feature Engineering

**Status:** PASS
**Generated:** 2026-08-01T12:17:27+05:30
**Database:** `PostgreSQL 18.3 on x86_64-windows, compiled by msvc-19.44.35225, 64-bit`

## Leakage-safe prediction window

- Eligibility window starts: **2022-10-21**
- Historical features end: **2023-10-20**
- Outcome window starts: **2023-10-21**
- Outcome window ends: **2024-04-20**
- Dataset maximum order date: **2024-04-20**
- `churned = 1` means the customer placed no order during the outcome window.

## Validation findings

- No critical feature-grain, range, or target-integrity issues were detected.

## Dataset summary

- Rows: **14,557**
- Columns: **27**
- Unique customers: **14,557**
- Duplicate customer rows: **0**
- Churn rate: **89.21%**

## Target distribution

|   churned | label    |   customers |   share_pct |
|----------:|:---------|------------:|------------:|
|         0 | Returned |        1571 |       10.79 |
|         1 | Churned  |       12986 |       89.21 |

## Missing values

| column                      |   missing_values |
|:----------------------------|-----------------:|
| average_days_between_orders |             5824 |

## Feature summary

| feature                     |   count |           mean |           std |    min |       25% |            50% |            75% |             95% |             max |
|:----------------------------|--------:|---------------:|--------------:|-------:|----------:|---------------:|---------------:|----------------:|----------------:|
| customerkey                 |   14557 |    1.09832e+06 | 623239        | 180    | 509727    |    1.18621e+06 |    1.65465e+06 |     2.00731e+06 |     2.09974e+06 |
| age                         |   14557 |   51.9079      |     19.3479   |  19    |     35    |   52           |   69           |    82           |    85           |
| recency_days                |   14557 |  190.059       |    108.49     |   0    |     97    |  209           |  287           |   348           |   364           |
| frequency                   |   14557 |    1.98908     |      1.07513  |   1    |      1    |    2           |    3           |     4           |    10           |
| monetary_value_usd          |   14557 | 4621.07        |   5404.94     |   2.24 |   1070.81 | 2833.35        | 6168.67        | 15191.5         | 65432           |
| total_profit_usd            |   14557 | 2587.16        |   3199.32     |   1.1  |    559.18 | 1513.3         | 3390.07        |  8750.22        | 40472.3         |
| profit_margin_pct           |   14557 |   53.8472      |      5.85374  |  40.67 |     49.22 |   53.14        |   58.19        |    64.32        |    66.89        |
| average_order_value_usd     |   14557 | 2238.83        |   2370.78     |   2.24 |    711.19 | 1572.33        | 2945.69        |  6605.58        | 29113.7         |
| total_units                 |   14557 |   15.1278      |     11.6902   |   1    |      6    |   12           |   21           |    38           |   106           |
| average_units_per_order     |   14557 |    7.61894     |      4.74411  |   1    |      4    |    7           |   10           |    16.5         |    43           |
| unique_products             |   14557 |    4.79488     |      3.33478  |   1    |      2    |    4           |    7           |    11           |    30           |
| unique_categories           |   14557 |    3.19338     |      1.61592  |   1    |      2    |    3           |    4           |     6           |     8           |
| unique_brands               |   14557 |    3.43773     |      1.86783  |   1    |      2    |    3           |    5           |     7           |    12           |
| customer_tenure_days        |   14557 |  960.638       |    898.125    |   0    |    245    |  496           | 1723           |  2738           |  3214           |
| average_days_between_orders |    8733 |  881.069       |    670.843    |   0    |    357    |  706.5         | 1293           |  2266           |  3174           |
| average_delivery_days       |   14557 |    1.5721      |      1.47435  |   0    |      0    |    1.33        |    2.5         |     4           |    10           |
| average_discount_pct        |   14557 |    5.89639     |      3.29847  |   0    |      3.67 |    6           |    8           |    11.5         |    14           |
| online_order_ratio          |   14557 |    0.518773    |      0.398174 |   0    |      0    |    0.5         |    1           |     1           |     1           |
| physical_order_ratio        |   14557 |    0.481227    |      0.398174 |   0    |      0    |    0.5         |    1           |     1           |     1           |
| outcome_orders              |   14557 |    0.114928    |      0.341014 |   0    |      0    |    0           |    0           |     1           |     4           |
| outcome_revenue_usd         |   14557 |  215.186       |   1065.57     |   0    |      0    |    0           |    0           |  1227.64        | 25283.5         |
| churned                     |   14557 |    0.892079    |      0.310291 |   0    |      1    |    1           |    1           |     1           |     1           |
