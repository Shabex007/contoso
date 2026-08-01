"""Run the Phase 1 audit and save a compact Markdown report.

Usage:
    python -m scripts.run_phase1_audit

The script intentionally runs a curated set of small queries rather than
attempting to parse every statement in the companion SQL audit file.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.config import PHASE_1_REPORTS_DIR
from src.database import connect, test_connection


QUERIES: dict[str, str] = {
    "table_row_counts": """
        SELECT 'currencyexchange' AS table_name, COUNT(*) AS row_count FROM public.currencyexchange
        UNION ALL SELECT 'customer', COUNT(*) FROM public.customer
        UNION ALL SELECT 'date', COUNT(*) FROM public.date
        UNION ALL SELECT 'product', COUNT(*) FROM public.product
        UNION ALL SELECT 'sales', COUNT(*) FROM public.sales
        UNION ALL SELECT 'store', COUNT(*) FROM public.store
        ORDER BY table_name;
    """,
    "sales_date_coverage": """
        SELECT MIN(orderdate) AS first_order_date,
               MAX(orderdate) AS last_order_date,
               COUNT(DISTINCT orderkey) AS total_orders,
               COUNT(*) AS total_order_lines,
               COUNT(DISTINCT customerkey) AS purchasing_customers
        FROM public.sales;
    """,
    "primary_key_duplicates": """
        SELECT 'currencyexchange' AS table_name, COUNT(*) AS duplicate_groups
        FROM (
            SELECT date, fromcurrency, tocurrency
            FROM public.currencyexchange
            GROUP BY date, fromcurrency, tocurrency
            HAVING COUNT(*) > 1
        ) duplicates
        UNION ALL
        SELECT 'customer', COUNT(*) FROM (
            SELECT customerkey FROM public.customer
            GROUP BY customerkey HAVING COUNT(*) > 1
        ) duplicates
        UNION ALL
        SELECT 'date', COUNT(*) FROM (
            SELECT date FROM public.date GROUP BY date HAVING COUNT(*) > 1
        ) duplicates
        UNION ALL
        SELECT 'product', COUNT(*) FROM (
            SELECT productkey FROM public.product
            GROUP BY productkey HAVING COUNT(*) > 1
        ) duplicates
        UNION ALL
        SELECT 'sales', COUNT(*) FROM (
            SELECT orderkey, linenumber FROM public.sales
            GROUP BY orderkey, linenumber HAVING COUNT(*) > 1
        ) duplicates
        UNION ALL
        SELECT 'store', COUNT(*) FROM (
            SELECT storekey FROM public.store
            GROUP BY storekey HAVING COUNT(*) > 1
        ) duplicates
        ORDER BY table_name;
    """,
    "foreign_key_orphans": """
        SELECT 'customer' AS dimension, COUNT(*) AS orphan_rows
        FROM public.sales s LEFT JOIN public.customer c ON c.customerkey = s.customerkey
        WHERE c.customerkey IS NULL
        UNION ALL
        SELECT 'product', COUNT(*)
        FROM public.sales s LEFT JOIN public.product p ON p.productkey = s.productkey
        WHERE p.productkey IS NULL
        UNION ALL
        SELECT 'store', COUNT(*)
        FROM public.sales s LEFT JOIN public.store st ON st.storekey = s.storekey
        WHERE st.storekey IS NULL
        UNION ALL
        SELECT 'order_date', COUNT(*)
        FROM public.sales s LEFT JOIN public.date d ON d.date = s.orderdate
        WHERE d.date IS NULL
        UNION ALL
        SELECT 'delivery_date', COUNT(*)
        FROM public.sales s LEFT JOIN public.date d ON d.date = s.deliverydate
        WHERE d.date IS NULL;
    """,
    "sales_quality": """
        SELECT
            COUNT(*) FILTER (WHERE quantity <= 0) AS non_positive_quantity,
            COUNT(*) FILTER (WHERE unitprice < 0) AS negative_unitprice,
            COUNT(*) FILTER (WHERE netprice < 0) AS negative_netprice,
            COUNT(*) FILTER (WHERE unitcost < 0) AS negative_unitcost,
            COUNT(*) FILTER (WHERE exchangerate <= 0) AS non_positive_exchangerate,
            COUNT(*) FILTER (WHERE deliverydate < orderdate) AS delivery_before_order,
            COUNT(*) FILTER (WHERE netprice > unitprice) AS netprice_above_unitprice,
            COUNT(*) FILTER (WHERE unitcost > netprice) AS loss_making_lines
        FROM public.sales;
    """,
    "channel_summary": """
        SELECT CASE WHEN storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
               COUNT(DISTINCT orderkey) AS orders,
               COUNT(DISTINCT customerkey) AS customers,
               COUNT(*) AS order_lines,
               ROUND(SUM(quantity * netprice)::numeric, 2) AS revenue
        FROM public.sales
        GROUP BY 1
        ORDER BY 1;
    """,
    "currency_summary": """
        SELECT currencycode,
               COUNT(*) AS sales_rows,
               MIN(exchangerate) AS min_exchange_rate,
               MAX(exchangerate) AS max_exchange_rate
        FROM public.sales
        GROUP BY currencycode
        ORDER BY sales_rows DESC;
    """,
    "yearly_summary": """
        SELECT EXTRACT(YEAR FROM orderdate)::integer AS year,
               COUNT(DISTINCT orderkey) AS orders,
               COUNT(DISTINCT customerkey) AS customers,
               SUM(quantity) AS units,
               ROUND(SUM(quantity * netprice)::numeric, 2) AS revenue,
               ROUND(SUM(quantity * (netprice - unitcost))::numeric, 2) AS profit
        FROM public.sales
        GROUP BY 1
        ORDER BY 1;
    """,
}


def _to_serializable(records: list[dict]) -> list[dict]:
    """Convert pandas/Timestamp/Decimal-like objects into JSON-safe values."""
    return json.loads(json.dumps(records, default=str))


def run_audit() -> dict[str, pd.DataFrame]:
    results: dict[str, pd.DataFrame] = {}
    with connect() as connection:
        for name, query in QUERIES.items():
            results[name] = pd.read_sql_query(text(query), connection)
    return results


def determine_status(results: dict[str, pd.DataFrame]) -> tuple[str, list[str]]:
    issues: list[str] = []

    duplicate_total = int(results["primary_key_duplicates"]["duplicate_groups"].sum())
    if duplicate_total:
        issues.append(f"{duplicate_total:,} duplicate primary-key groups found")

    orphan_total = int(results["foreign_key_orphans"]["orphan_rows"].sum())
    if orphan_total:
        issues.append(f"{orphan_total:,} orphaned sales relationships found")

    quality = results["sales_quality"].iloc[0]
    severe_columns = [
        "non_positive_quantity",
        "negative_unitprice",
        "negative_netprice",
        "negative_unitcost",
        "non_positive_exchangerate",
        "delivery_before_order",
    ]
    for column in severe_columns:
        count = int(quality[column])
        if count:
            issues.append(f"{count:,} rows failed {column}")

    # Loss-making lines and net price above list price are warnings rather than
    # automatic failures because they may represent valid business scenarios.
    warning_columns = ["netprice_above_unitprice", "loss_making_lines"]
    for column in warning_columns:
        count = int(quality[column])
        if count:
            issues.append(f"Review {count:,} rows flagged as {column}")

    status = "PASS" if not issues else "REVIEW"
    return status, issues


def save_reports(version: str, results: dict[str, pd.DataFrame]) -> tuple[Path, Path]:
    status, issues = determine_status(results)
    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")

    markdown_path = PHASE_1_REPORTS_DIR / "database_audit.md"
    json_path = PHASE_1_REPORTS_DIR / "database_audit.json"

    sections = [
        "# Phase 1 — Database Audit",
        "",
        f"**Status:** {status}",
        f"**Generated:** {generated_at}",
        f"**Database:** `{version}`",
        "",
        "## Findings requiring review",
        "",
    ]

    if issues:
        sections.extend([f"- {issue}" for issue in issues])
    else:
        sections.append("- No critical structural or numeric integrity issues were detected.")

    for name, frame in results.items():
        title = name.replace("_", " ").title()
        sections.extend(["", f"## {title}", "", frame.to_markdown(index=False)])

    markdown_path.write_text("\n".join(sections) + "\n", encoding="utf-8")

    payload = {
        "status": status,
        "generated_at": generated_at,
        "database_version": version,
        "issues": issues,
        "results": {
            name: _to_serializable(frame.to_dict(orient="records"))
            for name, frame in results.items()
        },
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return markdown_path, json_path


def main() -> None:
    try:
        version = test_connection()
        print("PostgreSQL connection successful.")
        print(version)

        results = run_audit()
        markdown_path, json_path = save_reports(version, results)

        status, issues = determine_status(results)
        print(f"\nAudit status: {status}")
        for issue in issues:
            print(f"- {issue}")
        print(f"\nMarkdown report: {markdown_path}")
        print(f"JSON report: {json_path}")

    except Exception as exc:
        raise SystemExit(
            "Phase 1 audit failed. Check PostgreSQL, database restoration, "
            f"and .env credentials. Original error: {exc}"
        ) from exc


if __name__ == "__main__":
    main()
