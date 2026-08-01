# Phase 1 — Database Audit

**Status:** PASS
**Generated:** 2026-08-01T11:59:57+05:30
**Database:** `PostgreSQL 18.3 on x86_64-windows, compiled by msvc-19.44.35225, 64-bit`

## Findings requiring review

- No critical structural or numeric integrity issues were detected.

## Table Row Counts

| table_name       |   row_count |
|:-----------------|------------:|
| currencyexchange |       91325 |
| customer         |      104990 |
| date             |        3653 |
| product          |        2517 |
| sales            |      199873 |
| store            |          74 |

## Sales Date Coverage

| first_order_date   | last_order_date   |   total_orders |   total_order_lines |   purchasing_customers |
|:-------------------|:------------------|---------------:|--------------------:|-----------------------:|
| 2015-01-01         | 2024-04-20        |          83130 |              199873 |                  49487 |

## Primary Key Duplicates

| table_name       |   duplicate_groups |
|:-----------------|-------------------:|
| currencyexchange |                  0 |
| customer         |                  0 |
| date             |                  0 |
| product          |                  0 |
| sales            |                  0 |
| store            |                  0 |

## Foreign Key Orphans

| dimension     |   orphan_rows |
|:--------------|--------------:|
| store         |             0 |
| product       |             0 |
| delivery_date |             0 |
| order_date    |             0 |
| customer      |             0 |

## Sales Quality

|   non_positive_quantity |   negative_unitprice |   negative_netprice |   negative_unitcost |   non_positive_exchangerate |   delivery_before_order |   netprice_above_unitprice |   loss_making_lines |
|------------------------:|---------------------:|--------------------:|--------------------:|----------------------------:|------------------------:|---------------------------:|--------------------:|
|                       0 |                    0 |                   0 |                   0 |                           0 |                       0 |                          0 |                   0 |

## Channel Summary

| channel   |   orders |   customers |   order_lines |     revenue |
|:----------|---------:|------------:|--------------:|------------:|
| Online    |    32482 |       25914 |         78305 | 7.51256e+07 |
| Physical  |    50648 |       36358 |        121568 | 1.28598e+08 |

## Currency Summary

| currencycode   |   sales_rows |   min_exchange_rate |   max_exchange_rate |
|:---------------|-------------:|--------------------:|--------------------:|
| USD            |       104698 |             1       |             1       |
| EUR            |        41766 |             0.80045 |             1.04548 |
| CAD            |        20892 |             1.15831 |             1.45217 |
| GBP            |        20598 |             0.62846 |             0.94373 |
| AUD            |        11919 |             1.22568 |             1.70225 |

## Yearly Summary

|   year |   orders |   customers |   units |     revenue |      profit |
|-------:|---------:|------------:|--------:|------------:|------------:|
|   2015 |     2874 |        2825 |   21591 | 7.5635e+06  | 4.25669e+06 |
|   2016 |     3604 |        3523 |   26869 | 1.04928e+07 | 5.86501e+06 |
|   2017 |     4539 |        4391 |   33903 | 1.33561e+07 | 7.47872e+06 |
|   2018 |     9263 |        8641 |   69587 | 2.4936e+07  | 1.3911e+07  |
|   2019 |    11162 |       10251 |   85066 | 3.15094e+07 | 1.76075e+07 |
|   2020 |     4806 |        4656 |   35234 | 1.10662e+07 | 6.19064e+06 |
|   2021 |     8252 |        7754 |   62108 | 2.14107e+07 | 1.20005e+07 |
|   2022 |    18895 |       16388 |  143836 | 4.34261e+07 | 2.42488e+07 |
|   2023 |    15503 |       13746 |  118173 | 3.18712e+07 | 1.78719e+07 |
|   2024 |     4232 |        4097 |   32003 | 8.09173e+06 | 4.52674e+06 |
