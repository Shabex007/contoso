/*
Phase 3 — Leakage-safe customer feature engineering

Dataset maximum date: resolved dynamically by the Python runner.
Default outcome horizon: 182 days (approximately six months).
For the current Contoso data this produces:
  eligibility_start_date = 2022-10-21
  feature_end_date  = 2023-10-20
  outcome_start_date = 2023-10-21
  outcome_end_date   = 2024-04-20

One output row represents one customer who purchased on or before the feature
end date. The churn target uses only later purchases, preventing target leakage.
*/

-- Prediction dates are kept in one CTE so the query runs directly in
-- PostgreSQL clients such as pgAdmin without client-specific variables.
WITH
params AS (
    SELECT
        DATE '2022-10-21' AS eligibility_start_date,
        DATE '2023-10-20' AS feature_end_date,
        DATE '2023-10-21' AS outcome_start_date,
        DATE '2024-04-20' AS outcome_end_date
),
eligible_customers AS (
    SELECT DISTINCT s.customerkey
    FROM public.sales s
    CROSS JOIN params prm
    WHERE s.orderdate BETWEEN prm.eligibility_start_date AND prm.feature_end_date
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
    CROSS JOIN params prm
    WHERE s.orderdate <= prm.feature_end_date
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
    CROSS JOIN params prm
    WHERE s.orderdate BETWEEN prm.outcome_start_date AND prm.outcome_end_date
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
    prm.feature_end_date - co.last_order_date AS recency_days,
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
    prm.feature_end_date - co.first_order_date AS customer_tenure_days,
    ROUND(CAST(co.average_days_between_orders AS numeric), 2) AS average_days_between_orders,
    ROUND(CAST(co.average_delivery_days AS numeric), 2) AS average_delivery_days,
    ROUND(CAST(co.average_discount_pct AS numeric), 2) AS average_discount_pct,
    ROUND(CAST(co.online_order_ratio AS numeric), 4) AS online_order_ratio,
    1.0 - ROUND(CAST(co.online_order_ratio AS numeric), 4) AS physical_order_ratio,
    COALESCE(oa.outcome_orders, 0) AS outcome_orders,
    ROUND(CAST(COALESCE(oa.outcome_revenue_usd, 0) AS numeric), 2) AS outcome_revenue_usd,
    CASE WHEN COALESCE(oa.outcome_orders, 0) = 0 THEN 1 ELSE 0 END AS churned
FROM customer_orders co
CROSS JOIN params prm
JOIN public.customer c ON c.customerkey = co.customerkey
JOIN customer_products cp ON cp.customerkey = co.customerkey
LEFT JOIN outcome_activity oa ON oa.customerkey = co.customerkey
ORDER BY co.customerkey;
