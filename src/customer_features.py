"""Reusable Phase 3 customer feature-engineering logic."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from dateutil.relativedelta import relativedelta
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection


@dataclass(frozen=True)
class FeatureWindow:
    """Leakage-safe dates used to construct customer features and churn target."""

    data_end_date: date
    eligibility_start_date: date
    feature_end_date: date
    outcome_start_date: date
    outcome_end_date: date

    @classmethod
    def from_data_end(
        cls, data_end_date: date, outcome_months: int = 6, eligibility_months: int = 12
    ) -> "FeatureWindow":
        if outcome_months <= 0 or eligibility_months <= 0:
            raise ValueError("outcome_months and eligibility_months must be positive")
        feature_end = data_end_date - relativedelta(months=outcome_months)
        eligibility_start = feature_end - relativedelta(months=eligibility_months) + timedelta(days=1)
        return cls(
            data_end_date=data_end_date,
            eligibility_start_date=eligibility_start,
            feature_end_date=feature_end,
            outcome_start_date=feature_end + timedelta(days=1),
            outcome_end_date=data_end_date,
        )

    def as_params(self) -> dict[str, date]:
        return {
            "eligibility_start_date": self.eligibility_start_date,
            "feature_end_date": self.feature_end_date,
            "outcome_start_date": self.outcome_start_date,
            "outcome_end_date": self.outcome_end_date,
        }


DATA_END_QUERY = "SELECT MAX(orderdate) AS data_end_date FROM public.sales;"


CUSTOMER_FEATURE_QUERY = """
WITH
eligible_customers AS (
    SELECT DISTINCT s.customerkey
    FROM public.sales s
    WHERE s.orderdate BETWEEN :eligibility_start_date AND :feature_end_date
),
historical_sales AS (
    SELECT
        s.orderkey,
        s.linenumber,
        s.orderdate,
        s.deliverydate,
        s.customerkey,
        s.storekey,
        s.productkey,
        s.quantity,
        s.unitprice,
        s.netprice,
        s.unitcost,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd,
        CASE
            WHEN s.unitprice > 0
            THEN 100.0 * (s.unitprice - s.netprice) / s.unitprice
            ELSE 0
        END AS discount_pct
    FROM public.sales s
    JOIN eligible_customers ec ON ec.customerkey = s.customerkey
    WHERE s.orderdate <= :feature_end_date
),
order_level AS (
    SELECT
        customerkey,
        orderkey,
        MIN(orderdate) AS orderdate,
        MAX(deliverydate) AS deliverydate,
        SUM(quantity) AS order_units,
        SUM(revenue_usd) AS order_revenue_usd,
        SUM(cost_usd) AS order_cost_usd,
        MAX(CASE WHEN storekey = 999999 THEN 1 ELSE 0 END) AS is_online_order,
        AVG(discount_pct) AS order_discount_pct
    FROM historical_sales
    GROUP BY customerkey, orderkey
),
order_gaps AS (
    SELECT
        customerkey,
        orderkey,
        orderdate,
        orderdate - LAG(orderdate) OVER (
            PARTITION BY customerkey ORDER BY orderdate, orderkey
        ) AS days_since_previous_order
    FROM order_level
),
customer_orders AS (
    SELECT
        ol.customerkey,
        MIN(ol.orderdate) AS first_order_date,
        MAX(ol.orderdate) AS last_order_date,
        COUNT(*) AS frequency,
        SUM(ol.order_units) AS total_units,
        SUM(ol.order_revenue_usd) AS monetary_value_usd,
        SUM(ol.order_revenue_usd - ol.order_cost_usd) AS total_profit_usd,
        AVG(ol.order_revenue_usd) AS average_order_value_usd,
        AVG(ol.order_units) AS average_units_per_order,
        AVG(ol.deliverydate - ol.orderdate) AS average_delivery_days,
        AVG(ol.order_discount_pct) AS average_discount_pct,
        AVG(CAST(ol.is_online_order AS numeric)) AS online_order_ratio,
        AVG(og.days_since_previous_order) AS average_days_between_orders
    FROM order_level ol
    LEFT JOIN order_gaps og
        ON og.customerkey = ol.customerkey
       AND og.orderkey = ol.orderkey
    GROUP BY ol.customerkey
),
customer_products AS (
    SELECT
        hs.customerkey,
        COUNT(DISTINCT hs.productkey) AS unique_products,
        COUNT(DISTINCT p.categoryname) AS unique_categories,
        COUNT(DISTINCT p.brand) AS unique_brands
    FROM historical_sales hs
    JOIN public.product p ON p.productkey = hs.productkey
    GROUP BY hs.customerkey
),
outcome_activity AS (
    SELECT
        s.customerkey,
        COUNT(DISTINCT s.orderkey) AS outcome_orders,
        SUM(s.quantity * s.netprice / NULLIF(s.exchangerate, 0)) AS outcome_revenue_usd
    FROM public.sales s
    WHERE s.orderdate BETWEEN :outcome_start_date AND :outcome_end_date
    GROUP BY s.customerkey
)
SELECT
    co.customerkey,
    c.countryfull AS country,
    c.gender,
    c.age,
    c.occupation,
    co.first_order_date,
    co.last_order_date,
    CAST(:feature_end_date AS date) - co.last_order_date AS recency_days,
    co.frequency,
    ROUND(CAST(co.monetary_value_usd AS numeric), 2) AS monetary_value_usd,
    ROUND(CAST(co.total_profit_usd AS numeric), 2) AS total_profit_usd,
    ROUND(CAST(
        100.0 * co.total_profit_usd / NULLIF(co.monetary_value_usd, 0)
        AS numeric
    ), 2) AS profit_margin_pct,
    ROUND(CAST(co.average_order_value_usd AS numeric), 2) AS average_order_value_usd,
    co.total_units,
    ROUND(CAST(co.average_units_per_order AS numeric), 2) AS average_units_per_order,
    cp.unique_products,
    cp.unique_categories,
    cp.unique_brands,
    CAST(:feature_end_date AS date) - co.first_order_date AS customer_tenure_days,
    ROUND(CAST(co.average_days_between_orders AS numeric), 2) AS average_days_between_orders,
    ROUND(CAST(co.average_delivery_days AS numeric), 2) AS average_delivery_days,
    ROUND(CAST(co.average_discount_pct AS numeric), 2) AS average_discount_pct,
    ROUND(CAST(co.online_order_ratio AS numeric), 4) AS online_order_ratio,
    1.0 - ROUND(CAST(co.online_order_ratio AS numeric), 4) AS physical_order_ratio,
    COALESCE(oa.outcome_orders, 0) AS outcome_orders,
    ROUND(CAST(COALESCE(oa.outcome_revenue_usd, 0) AS numeric), 2) AS outcome_revenue_usd,
    CASE WHEN COALESCE(oa.outcome_orders, 0) = 0 THEN 1 ELSE 0 END AS churned
FROM customer_orders co
JOIN public.customer c ON c.customerkey = co.customerkey
JOIN customer_products cp ON cp.customerkey = co.customerkey
LEFT JOIN outcome_activity oa ON oa.customerkey = co.customerkey
ORDER BY co.customerkey;
"""


def resolve_feature_window(
    connection: Connection, outcome_months: int = 6, eligibility_months: int = 12
) -> FeatureWindow:
    """Read the maximum sales date and derive the leakage-safe feature window."""
    result = connection.execute(text(DATA_END_QUERY)).scalar_one()
    if result is None:
        raise ValueError("The sales table is empty; a feature window cannot be created.")
    return FeatureWindow.from_data_end(
        result, outcome_months=outcome_months, eligibility_months=eligibility_months
    )


def build_customer_features(connection: Connection, window: FeatureWindow) -> pd.DataFrame:
    """Create one customer-level modelling row per historical purchasing customer."""
    return pd.read_sql_query(
        text(CUSTOMER_FEATURE_QUERY),
        connection,
        params=window.as_params(),
    )


def validate_customer_features(frame: pd.DataFrame) -> tuple[str, list[str], dict[str, Any]]:
    """Validate modelling grain, target, ranges, and missing values."""
    issues: list[str] = []
    required_columns = {
        "customerkey",
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
        "average_order_value_usd",
        "total_units",
        "unique_products",
        "unique_categories",
        "customer_tenure_days",
        "online_order_ratio",
        "churned",
    }
    missing_columns = sorted(required_columns.difference(frame.columns))
    if missing_columns:
        issues.append(f"Missing required columns: {', '.join(missing_columns)}")

    duplicate_customers = int(frame["customerkey"].duplicated().sum()) if "customerkey" in frame else 0
    if duplicate_customers:
        issues.append(f"{duplicate_customers:,} duplicate customer rows found")

    invalid_target = 0
    if "churned" in frame:
        invalid_target = int((~frame["churned"].isin([0, 1])).sum())
        if invalid_target:
            issues.append(f"{invalid_target:,} invalid churn target values found")

    numeric_nonnegative = [
        "recency_days",
        "frequency",
        "monetary_value_usd",
        "total_profit_usd",
        "average_order_value_usd",
        "total_units",
        "unique_products",
        "unique_categories",
        "unique_brands",
        "customer_tenure_days",
        "average_delivery_days",
        "average_discount_pct",
        "online_order_ratio",
        "physical_order_ratio",
        "outcome_orders",
        "outcome_revenue_usd",
    ]
    negative_counts: dict[str, int] = {}
    for column in numeric_nonnegative:
        if column in frame:
            count = int((pd.to_numeric(frame[column], errors="coerce") < 0).sum())
            negative_counts[column] = count
            if count:
                issues.append(f"{count:,} negative values found in {column}")

    ratio_violations: dict[str, int] = {}
    for column in ("online_order_ratio", "physical_order_ratio"):
        if column in frame:
            values = pd.to_numeric(frame[column], errors="coerce")
            count = int(((values < 0) | (values > 1)).sum())
            ratio_violations[column] = count
            if count:
                issues.append(f"{count:,} values outside [0, 1] in {column}")

    missing_values = frame.isna().sum().sort_values(ascending=False)
    missing_summary = {
        column: int(count)
        for column, count in missing_values.items()
        if int(count) > 0
    }

    target_distribution: dict[str, int] = {}
    if "churned" in frame:
        target_distribution = {
            str(int(key)): int(value)
            for key, value in frame["churned"].value_counts(dropna=False).sort_index().items()
        }

    churn_rate = float(frame["churned"].mean()) if len(frame) and "churned" in frame else np.nan
    metrics = {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "unique_customers": int(frame["customerkey"].nunique()) if "customerkey" in frame else 0,
        "duplicate_customers": duplicate_customers,
        "invalid_target_values": invalid_target,
        "churn_rate": None if np.isnan(churn_rate) else round(churn_rate, 6),
        "target_distribution": target_distribution,
        "missing_values": missing_summary,
        "negative_value_counts": negative_counts,
        "ratio_violations": ratio_violations,
    }
    return ("PASS" if not issues else "REVIEW"), issues, metrics


def feature_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Create a compact numeric summary suitable for a validation report."""
    numeric = frame.select_dtypes(include="number")
    summary = numeric.describe(percentiles=[0.25, 0.5, 0.75, 0.95]).transpose()
    summary.index.name = "feature"
    return summary.reset_index()
