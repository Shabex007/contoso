"""Run Phase 2 business analysis and export recruiter-readable reports.

Usage:
    python -m scripts.run_phase2_analysis

The script executes a curated set of PostgreSQL queries, saves every result as
CSV, and creates a combined Markdown and JSON report under reports/phase_2/.
All monetary KPIs are converted to USD using amount_local / exchangerate.
"""

from __future__ import annotations

import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.config import PHASE_2_REPORTS_DIR
from src.database import connect, test_connection


QUERIES: dict[str, str] = {
    "executive_summary": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT MIN(orderdate) AS first_order_date,
               MAX(orderdate) AS last_order_date,
               COUNT(DISTINCT orderkey) AS total_orders,
               COUNT(*) AS total_order_lines,
               COUNT(DISTINCT customerkey) AS purchasing_customers,
               SUM(quantity) AS units_sold,
               ROUND(SUM(revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(cost_usd)::numeric, 2) AS cost_usd,
               ROUND(SUM(revenue_usd - cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(revenue_usd - cost_usd) /
                      NULLIF(SUM(revenue_usd), 0))::numeric, 2) AS profit_margin_pct,
               ROUND((SUM(revenue_usd) /
                      NULLIF(COUNT(DISTINCT orderkey), 0))::numeric, 2)
                      AS average_order_value_usd
        FROM sales_usd;
    """,
    "yearly_performance": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        ), yearly AS (
            SELECT EXTRACT(YEAR FROM orderdate)::integer AS year,
                   COUNT(DISTINCT orderkey) AS orders,
                   COUNT(DISTINCT customerkey) AS customers,
                   SUM(quantity) AS units,
                   SUM(revenue_usd) AS revenue_usd,
                   SUM(revenue_usd - cost_usd) AS profit_usd
            FROM sales_usd
            GROUP BY 1
        )
        SELECT year, orders, customers, units,
               ROUND(revenue_usd::numeric, 2) AS revenue_usd,
               ROUND(profit_usd::numeric, 2) AS profit_usd,
               ROUND((100 * profit_usd / NULLIF(revenue_usd, 0))::numeric, 2)
                   AS profit_margin_pct,
               ROUND((100 * (revenue_usd - LAG(revenue_usd) OVER (ORDER BY year)) /
                      NULLIF(LAG(revenue_usd) OVER (ORDER BY year), 0))::numeric, 2)
                   AS revenue_growth_pct,
               CASE WHEN year = 2024 THEN 'YTD through 2024-04-20'
                    ELSE 'Complete year' END AS coverage
        FROM yearly
        ORDER BY year;
    """,
    "monthly_trend": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT DATE_TRUNC('month', orderdate)::date AS month,
               COUNT(DISTINCT orderkey) AS orders,
               COUNT(DISTINCT customerkey) AS customers,
               SUM(quantity) AS units,
               ROUND(SUM(revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(revenue_usd - cost_usd)::numeric, 2) AS profit_usd,
               ROUND((SUM(revenue_usd) /
                      NULLIF(COUNT(DISTINCT orderkey), 0))::numeric, 2)
                   AS average_order_value_usd
        FROM sales_usd
        GROUP BY 1
        ORDER BY 1;
    """,
    "channel_performance": """
        WITH sales_usd AS (
            SELECT s.*,
                   CASE WHEN s.storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT channel,
               COUNT(DISTINCT orderkey) AS orders,
               COUNT(DISTINCT customerkey) AS customers,
               SUM(quantity) AS units,
               ROUND(SUM(revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(revenue_usd - cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(revenue_usd - cost_usd) /
                      NULLIF(SUM(revenue_usd), 0))::numeric, 2) AS profit_margin_pct,
               ROUND((SUM(revenue_usd) /
                      NULLIF(COUNT(DISTINCT orderkey), 0))::numeric, 2)
                   AS average_order_value_usd,
               ROUND((100 * SUM(revenue_usd) /
                      SUM(SUM(revenue_usd)) OVER ())::numeric, 2) AS revenue_share_pct
        FROM sales_usd
        GROUP BY channel
        ORDER BY revenue_usd DESC;
    """,
    "country_performance": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT COALESCE(c.countryfull, c.country, 'Unknown') AS country,
               COUNT(DISTINCT su.orderkey) AS orders,
               COUNT(DISTINCT su.customerkey) AS customers,
               SUM(su.quantity) AS units,
               ROUND(SUM(su.revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(su.revenue_usd - su.cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(su.revenue_usd - su.cost_usd) /
                      NULLIF(SUM(su.revenue_usd), 0))::numeric, 2) AS profit_margin_pct,
               ROUND((SUM(su.revenue_usd) /
                      NULLIF(COUNT(DISTINCT su.orderkey), 0))::numeric, 2)
                   AS average_order_value_usd
        FROM sales_usd AS su
        JOIN public.customer AS c USING (customerkey)
        GROUP BY 1
        ORDER BY revenue_usd DESC;
    """,
    "category_performance": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT COALESCE(p.categoryname, 'Unknown') AS category,
               COUNT(DISTINCT su.orderkey) AS orders,
               COUNT(DISTINCT su.customerkey) AS customers,
               COUNT(DISTINCT su.productkey) AS products,
               SUM(su.quantity) AS units,
               ROUND(SUM(su.revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(su.revenue_usd - su.cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(su.revenue_usd - su.cost_usd) /
                      NULLIF(SUM(su.revenue_usd), 0))::numeric, 2) AS profit_margin_pct,
               ROUND((100 * SUM(su.revenue_usd) /
                      SUM(SUM(su.revenue_usd)) OVER ())::numeric, 2) AS revenue_share_pct
        FROM sales_usd AS su
        JOIN public.product AS p USING (productkey)
        GROUP BY 1
        ORDER BY revenue_usd DESC;
    """,
    "top_products": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        )
        SELECT p.productkey, p.productname, p.brand,
               p.categoryname AS category,
               COUNT(DISTINCT su.orderkey) AS orders,
               SUM(su.quantity) AS units,
               ROUND(SUM(su.revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(su.revenue_usd - su.cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(su.revenue_usd - su.cost_usd) /
                      NULLIF(SUM(su.revenue_usd), 0))::numeric, 2) AS profit_margin_pct
        FROM sales_usd AS su
        JOIN public.product AS p USING (productkey)
        GROUP BY p.productkey, p.productname, p.brand, p.categoryname
        ORDER BY revenue_usd DESC
        LIMIT 20;
    """,
    "physical_store_performance": """
        WITH sales_usd AS (
            SELECT s.*,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales s
            WHERE s.storekey <> 999999
        )
        SELECT st.storekey,
               st.description AS store_name,
               st.countryname AS country,
               st.state,
               st.squaremeters,
               COUNT(DISTINCT su.orderkey) AS orders,
               COUNT(DISTINCT su.customerkey) AS customers,
               ROUND(CAST(SUM(su.revenue_usd) AS numeric), 2) AS revenue_usd,
               ROUND(CAST(SUM(su.revenue_usd - su.cost_usd) AS numeric), 2) AS profit_usd,
               ROUND(CAST(SUM(su.revenue_usd) / NULLIF(st.squaremeters, 0) AS numeric), 2)
                   AS revenue_per_square_meter_usd
        FROM sales_usd su
        JOIN public.store st USING (storekey)
        GROUP BY st.storekey, st.description, st.countryname, st.state, st.squaremeters
        ORDER BY revenue_usd DESC;
    """,
    "customer_concentration": """
        WITH sales_usd AS (
            SELECT customerkey,
                   quantity * netprice / NULLIF(exchangerate, 0) AS revenue_usd
            FROM public.sales
        ), customer_revenue AS (
            SELECT customerkey, SUM(revenue_usd) AS revenue_usd
            FROM sales_usd
            GROUP BY customerkey
        ), ranked AS (
            SELECT customerkey, revenue_usd,
                   ROW_NUMBER() OVER (ORDER BY revenue_usd DESC) AS customer_rank,
                   COUNT(*) OVER () AS customer_count,
                   SUM(revenue_usd) OVER () AS total_revenue
            FROM customer_revenue
        )
        SELECT CASE
                   WHEN customer_rank <= CEIL(customer_count * 0.10) THEN 'Top 10%'
                   WHEN customer_rank <= CEIL(customer_count * 0.20) THEN 'Next 10%'
                   WHEN customer_rank <= CEIL(customer_count * 0.50) THEN 'Middle 30%'
                   ELSE 'Bottom 50%'
               END AS customer_group,
               COUNT(*) AS customers,
               ROUND(SUM(revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND((100 * SUM(revenue_usd) / MAX(total_revenue))::numeric, 2)
                   AS revenue_share_pct
        FROM ranked
        GROUP BY 1
        ORDER BY MIN(customer_rank);
    """,
    "delivery_performance": """
        SELECT CASE WHEN storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
               COUNT(DISTINCT orderkey) AS orders,
               ROUND(AVG(deliverydate - orderdate)::numeric, 2) AS average_delivery_days,
               PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY deliverydate - orderdate)
                   AS median_delivery_days,
               MAX(deliverydate - orderdate) AS maximum_delivery_days,
               ROUND((100.0 * COUNT(*) FILTER (WHERE deliverydate = orderdate) /
                      COUNT(*))::numeric, 2) AS same_day_line_pct
        FROM public.sales
        GROUP BY 1
        ORDER BY 1;
    """,
    "discount_analysis": """
        WITH sales_usd AS (
            SELECT s.*,
                   CASE WHEN s.unitprice > 0
                        THEN 100.0 * (s.unitprice - s.netprice) / s.unitprice
                        ELSE 0 END AS discount_pct,
                   s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
                   s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
            FROM public.sales AS s
        ), bucketed AS (
            SELECT *, CASE
                WHEN discount_pct = 0 THEN 'No discount'
                WHEN discount_pct <= 5 THEN '0-5%'
                WHEN discount_pct <= 10 THEN '5-10%'
                WHEN discount_pct <= 15 THEN '10-15%'
                ELSE 'Above 15%'
            END AS discount_band
            FROM sales_usd
        )
        SELECT discount_band,
               COUNT(*) AS order_lines,
               COUNT(DISTINCT orderkey) AS orders,
               ROUND(AVG(discount_pct)::numeric, 2) AS average_discount_pct,
               ROUND(SUM(revenue_usd)::numeric, 2) AS revenue_usd,
               ROUND(SUM(revenue_usd - cost_usd)::numeric, 2) AS profit_usd,
               ROUND((100 * SUM(revenue_usd - cost_usd) /
                      NULLIF(SUM(revenue_usd), 0))::numeric, 2) AS profit_margin_pct
        FROM bucketed
        GROUP BY discount_band
        ORDER BY MIN(discount_pct);
    """,
    "repeat_customer_summary": """
        WITH customer_orders AS (
            SELECT customerkey,
                   COUNT(DISTINCT orderkey) AS lifetime_orders,
                   MIN(orderdate) AS first_order_date,
                   MAX(orderdate) AS last_order_date
            FROM public.sales
            GROUP BY customerkey
        )
        SELECT CASE
                   WHEN lifetime_orders = 1 THEN 'One-time'
                   WHEN lifetime_orders BETWEEN 2 AND 3 THEN '2-3 orders'
                   WHEN lifetime_orders BETWEEN 4 AND 6 THEN '4-6 orders'
                   ELSE '7+ orders'
               END AS customer_type,
               COUNT(*) AS customers,
               ROUND(AVG(lifetime_orders)::numeric, 2) AS average_lifetime_orders,
               ROUND(AVG(last_order_date - first_order_date)::numeric, 2)
                   AS average_relationship_days
        FROM customer_orders
        GROUP BY 1
        ORDER BY MIN(lifetime_orders);
    """,
}


def _json_value(value: object) -> object:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if hasattr(value, "item"):
        return value.item()
    return value


def _records(frame: pd.DataFrame) -> list[dict[str, object]]:
    return [
        {column: _json_value(value) for column, value in row.items()}
        for row in frame.to_dict(orient="records")
    ]


def run_analysis() -> dict[str, pd.DataFrame]:
    results: dict[str, pd.DataFrame] = {}
    with connect() as connection:
        for name, query in QUERIES.items():
            print(f"Running {name}...")
            results[name] = pd.read_sql_query(text(query), connection)
    return results


def save_reports(version: str, results: dict[str, pd.DataFrame]) -> tuple[Path, Path]:
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    PHASE_2_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    for name, frame in results.items():
        frame.to_csv(PHASE_2_REPORTS_DIR / f"{name}.csv", index=False)

    markdown_path = PHASE_2_REPORTS_DIR / "business_analysis.md"
    json_path = PHASE_2_REPORTS_DIR / "business_analysis.json"

    sections = [
        "# Phase 2 — Business Analysis",
        "",
        f"**Generated:** {generated_at}",
        f"**Database:** `{version}`",
        "",
        "**Currency convention:** All monetary values are converted to USD using "
        "`local amount / exchangerate`.",
        "",
        "**Coverage note:** 2024 data is year-to-date through April 20, 2024 and "
        "must not be compared with complete years without that qualification.",
    ]

    for name, frame in results.items():
        sections.extend([
            "",
            f"## {name.replace('_', ' ').title()}",
            "",
            frame.to_markdown(index=False),
        ])

    markdown_path.write_text("\n".join(sections) + "\n", encoding="utf-8")

    payload = {
        "generated_at": generated_at,
        "database_version": version,
        "currency_convention": "USD = local amount / exchangerate",
        "coverage_note": "2024 is YTD through 2024-04-20",
        "results": {name: _records(frame) for name, frame in results.items()},
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return markdown_path, json_path


def main() -> None:
    try:
        version = test_connection()
        print("PostgreSQL connection successful.")
        print(version)

        results = run_analysis()
        markdown_path, json_path = save_reports(version, results)

        print("\nPhase 2 analysis completed successfully.")
        print(f"Markdown report: {markdown_path}")
        print(f"JSON report: {json_path}")
        print(f"CSV tables: {PHASE_2_REPORTS_DIR}")
    except Exception as exc:
        raise SystemExit(
            "Phase 2 analysis failed. Check PostgreSQL, database restoration, "
            f"and .env credentials. Original error: {exc}"
        ) from exc


if __name__ == "__main__":
    main()
