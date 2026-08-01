/*
Phase 2 — Business SQL Analysis
Contoso Customer Intelligence & Retention System

Purpose
-------
Turn the validated transactional database into clear business insights using
PostgreSQL joins, CTEs, conditional aggregation, date functions, and window
functions.

Currency rule
-------------
The sales table contains multiple local currencies. The exchange rate behaves
as local-currency units per USD, so comparable USD values are calculated as:

    amount_usd = amount_local / exchangerate

All revenue, cost, and profit values below are therefore expressed in USD.
Run each numbered section independently in pgAdmin for easier interpretation.
*/

-- ================================================================
-- 1. Executive business summary
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    MIN(orderdate) AS first_order_date,
    MAX(orderdate) AS last_order_date,
    COUNT(DISTINCT orderkey) AS total_orders,
    COUNT(*) AS total_order_lines,
    COUNT(DISTINCT customerkey) AS purchasing_customers,
    SUM(quantity) AS units_sold,
    ROUND(CAST(SUM(revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(cost_usd) AS numeric), 2) AS cost_usd,
    ROUND(CAST(SUM(revenue_usd - cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(revenue_usd - cost_usd) / NULLIF(SUM(revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct,
    ROUND(CAST((SUM(revenue_usd) / NULLIF(COUNT(DISTINCT orderkey), 0)) AS numeric), 2)
        AS average_order_value_usd
FROM sales_usd;

-- ================================================================
-- 2. Yearly performance; 2024 is partial through 20 April
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
), yearly AS (
    SELECT
        CAST(EXTRACT(YEAR FROM orderdate) AS integer) AS year,
        COUNT(DISTINCT orderkey) AS orders,
        COUNT(DISTINCT customerkey) AS customers,
        SUM(quantity) AS units,
        SUM(revenue_usd) AS revenue_usd,
        SUM(revenue_usd - cost_usd) AS profit_usd
    FROM sales_usd
    GROUP BY 1
)
SELECT
    year,
    orders,
    customers,
    units,
    ROUND(CAST(revenue_usd AS numeric), 2) AS revenue_usd,
    ROUND(CAST(profit_usd AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * profit_usd / NULLIF(revenue_usd, 0)) AS numeric), 2) AS profit_margin_pct,
    ROUND(CAST((100 * (revenue_usd - LAG(revenue_usd) OVER (ORDER BY year))
        / NULLIF(LAG(revenue_usd) OVER (ORDER BY year), 0)) AS numeric), 2) AS revenue_growth_pct,
    CASE WHEN year = 2024 THEN 'YTD through 2024-04-20' ELSE 'Complete year' END AS coverage
FROM yearly
ORDER BY year;

-- ================================================================
-- 3. Monthly trend
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    DATE_TRUNC('month', orderdate)::date AS month,
    COUNT(DISTINCT orderkey) AS orders,
    COUNT(DISTINCT customerkey) AS customers,
    SUM(quantity) AS units,
    ROUND(CAST(SUM(revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(revenue_usd - cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((SUM(revenue_usd) / NULLIF(COUNT(DISTINCT orderkey), 0)) AS numeric), 2)
        AS average_order_value_usd
FROM sales_usd
GROUP BY 1
ORDER BY 1;

-- ================================================================
-- 4. Online versus physical channels
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        CASE WHEN s.storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    channel,
    COUNT(DISTINCT orderkey) AS orders,
    COUNT(DISTINCT customerkey) AS customers,
    SUM(quantity) AS units,
    ROUND(CAST(SUM(revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(revenue_usd - cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(revenue_usd - cost_usd) / NULLIF(SUM(revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct,
    ROUND(CAST((SUM(revenue_usd) / NULLIF(COUNT(DISTINCT orderkey), 0)) AS numeric), 2)
        AS average_order_value_usd,
    ROUND(CAST((100 * SUM(revenue_usd) / SUM(SUM(revenue_usd)) OVER ()) AS numeric), 2)
        AS revenue_share_pct
FROM sales_usd
GROUP BY channel
ORDER BY revenue_usd DESC;

-- ================================================================
-- 5. Country performance based on customer residence
--    Customer country is used so online orders remain geographically useful.
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    COALESCE(c.countryfull, c.country, 'Unknown') AS country,
    COUNT(DISTINCT su.orderkey) AS orders,
    COUNT(DISTINCT su.customerkey) AS customers,
    SUM(su.quantity) AS units,
    ROUND(CAST(SUM(su.revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(su.revenue_usd - su.cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(su.revenue_usd - su.cost_usd) / NULLIF(SUM(su.revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct,
    ROUND(CAST((SUM(su.revenue_usd) / NULLIF(COUNT(DISTINCT su.orderkey), 0)) AS numeric), 2)
        AS average_order_value_usd
FROM sales_usd su
JOIN public.customer c USING (customerkey)
GROUP BY 1
ORDER BY revenue_usd DESC;

-- ================================================================
-- 6. Product category performance
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    COALESCE(p.categoryname, 'Unknown') AS category,
    COUNT(DISTINCT su.orderkey) AS orders,
    COUNT(DISTINCT su.customerkey) AS customers,
    COUNT(DISTINCT su.productkey) AS products,
    SUM(su.quantity) AS units,
    ROUND(CAST(SUM(su.revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(su.revenue_usd - su.cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(su.revenue_usd - su.cost_usd) / NULLIF(SUM(su.revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct,
    ROUND(CAST((100 * SUM(su.revenue_usd) / SUM(SUM(su.revenue_usd)) OVER ()) AS numeric), 2)
        AS revenue_share_pct
FROM sales_usd su
JOIN public.product p USING (productkey)
GROUP BY 1
ORDER BY revenue_usd DESC;

-- ================================================================
-- 7. Top 20 products by revenue
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
)
SELECT
    p.productkey,
    p.productname,
    p.brand,
    p.categoryname AS category,
    COUNT(DISTINCT su.orderkey) AS orders,
    SUM(su.quantity) AS units,
    ROUND(CAST(SUM(su.revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(su.revenue_usd - su.cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(su.revenue_usd - su.cost_usd) / NULLIF(SUM(su.revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct
FROM sales_usd su
JOIN public.product p USING (productkey)
GROUP BY p.productkey, p.productname, p.brand, p.categoryname
ORDER BY revenue_usd DESC
LIMIT 20;

-- ================================================================
-- 8. Physical-store performance
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
    WHERE s.storekey <> 999999
)
SELECT
    st.storekey,
    st.description AS store_name,
    st.countryname AS country,
    st.state,
    st.squaremeters,
    COUNT(DISTINCT su.orderkey) AS orders,
    COUNT(DISTINCT su.customerkey) AS customers,
    ROUND(CAST(SUM(su.revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(su.revenue_usd - su.cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((SUM(su.revenue_usd) / NULLIF(st.squaremeters, 0)) AS numeric), 2)
        AS revenue_per_square_meter_usd
FROM sales_usd su
JOIN public.store st USING (storekey)
GROUP BY st.storekey, st.description, st.countryname, st.state, st.squaremeters
ORDER BY revenue_usd DESC;

-- ================================================================
-- 9. Customer revenue concentration (Pareto analysis)
-- ================================================================
WITH sales_usd AS (
    SELECT
        customerkey,
        quantity * netprice / NULLIF(exchangerate, 0) AS revenue_usd
    FROM public.sales
), customer_revenue AS (
    SELECT customerkey, SUM(revenue_usd) AS revenue_usd
    FROM sales_usd
    GROUP BY customerkey
), ranked AS (
    SELECT
        customerkey,
        revenue_usd,
        ROW_NUMBER() OVER (ORDER BY revenue_usd DESC) AS customer_rank,
        COUNT(*) OVER () AS customer_count,
        SUM(revenue_usd) OVER () AS total_revenue,
        SUM(revenue_usd) OVER (
            ORDER BY revenue_usd DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_revenue
    FROM customer_revenue
)
SELECT
    CASE
        WHEN customer_rank <= CEIL(customer_count * 0.10) THEN 'Top 10%'
        WHEN customer_rank <= CEIL(customer_count * 0.20) THEN 'Next 10%'
        WHEN customer_rank <= CEIL(customer_count * 0.50) THEN 'Middle 30%'
        ELSE 'Bottom 50%'
    END AS customer_group,
    COUNT(*) AS customers,
    ROUND(CAST(SUM(revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST((100 * SUM(revenue_usd) / MAX(total_revenue)) AS numeric), 2) AS revenue_share_pct
FROM ranked
GROUP BY 1
ORDER BY MIN(customer_rank);

-- ================================================================
-- 10. Delivery performance by channel
-- ================================================================
SELECT
    CASE WHEN storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
    COUNT(DISTINCT orderkey) AS orders,
    ROUND(CAST(AVG(deliverydate - orderdate) AS numeric), 2) AS average_delivery_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY deliverydate - orderdate)
        AS median_delivery_days,
    MAX(deliverydate - orderdate) AS maximum_delivery_days,
    ROUND(CAST((100.0 * COUNT(*) FILTER (WHERE deliverydate = orderdate) / COUNT(*)) AS numeric), 2)
        AS same_day_line_pct
FROM public.sales
GROUP BY 1
ORDER BY 1;

-- ================================================================
-- 11. Discount behaviour
-- ================================================================
WITH sales_usd AS (
    SELECT
        s.*,
        CASE
            WHEN s.unitprice > 0 THEN 100.0 * (s.unitprice - s.netprice) / s.unitprice
            ELSE 0
        END AS discount_pct,
        s.quantity * s.netprice / NULLIF(s.exchangerate, 0) AS revenue_usd,
        s.quantity * s.unitcost / NULLIF(s.exchangerate, 0) AS cost_usd
    FROM public.sales s
), bucketed AS (
    SELECT
        *,
        CASE
            WHEN discount_pct = 0 THEN 'No discount'
            WHEN discount_pct <= 5 THEN '0–5%'
            WHEN discount_pct <= 10 THEN '5–10%'
            WHEN discount_pct <= 15 THEN '10–15%'
            ELSE 'Above 15%'
        END AS discount_band
    FROM sales_usd
)
SELECT
    discount_band,
    COUNT(*) AS order_lines,
    COUNT(DISTINCT orderkey) AS orders,
    ROUND(CAST(AVG(discount_pct) AS numeric), 2) AS average_discount_pct,
    ROUND(CAST(SUM(revenue_usd) AS numeric), 2) AS revenue_usd,
    ROUND(CAST(SUM(revenue_usd - cost_usd) AS numeric), 2) AS profit_usd,
    ROUND(CAST((100 * SUM(revenue_usd - cost_usd) / NULLIF(SUM(revenue_usd), 0)) AS numeric), 2)
        AS profit_margin_pct
FROM bucketed
GROUP BY discount_band
ORDER BY MIN(discount_pct);

-- ================================================================
-- 12. Repeat-customer behaviour
-- ================================================================
WITH customer_orders AS (
    SELECT
        customerkey,
        COUNT(DISTINCT orderkey) AS lifetime_orders,
        MIN(orderdate) AS first_order_date,
        MAX(orderdate) AS last_order_date
    FROM public.sales
    GROUP BY customerkey
)
SELECT
    CASE
        WHEN lifetime_orders = 1 THEN 'One-time'
        WHEN lifetime_orders BETWEEN 2 AND 3 THEN '2–3 orders'
        WHEN lifetime_orders BETWEEN 4 AND 6 THEN '4–6 orders'
        ELSE '7+ orders'
    END AS customer_type,
    COUNT(*) AS customers,
    ROUND(CAST(AVG(lifetime_orders) AS numeric), 2) AS average_lifetime_orders,
    ROUND(CAST(AVG(last_order_date - first_order_date) AS numeric), 2) AS average_relationship_days
FROM customer_orders
GROUP BY 1
ORDER BY MIN(lifetime_orders);
