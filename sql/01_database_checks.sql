/*
Phase 1: Contoso database audit

Purpose:
  Establish whether the source database is structurally sound and suitable
  for customer analytics and machine learning.

Run in pgAdmin, DBeaver, DataGrip, or psql. Every section returns a small,
interpretable result set. No statement changes source data.
*/

-- ================================================================
-- 1. DATABASE AND SCHEMA INVENTORY
-- ================================================================

SELECT
    current_database() AS database_name,
    current_schema() AS current_schema,
    version() AS postgres_version;

SELECT
    table_schema,
    table_name,
    table_type
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;

SELECT
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('currencyexchange', 'customer', 'date', 'product', 'sales', 'store')
ORDER BY table_name, ordinal_position;

-- ================================================================
-- 2. TABLE VOLUMES
-- ================================================================

SELECT 'currencyexchange' AS table_name, COUNT(*) AS row_count FROM public.currencyexchange
UNION ALL
SELECT 'customer', COUNT(*) FROM public.customer
UNION ALL
SELECT 'date', COUNT(*) FROM public.date
UNION ALL
SELECT 'product', COUNT(*) FROM public.product
UNION ALL
SELECT 'sales', COUNT(*) FROM public.sales
UNION ALL
SELECT 'store', COUNT(*) FROM public.store
ORDER BY table_name;

-- ================================================================
-- 3. PRIMARY-KEY UNIQUENESS
-- A zero duplicate count is required for every result.
-- ================================================================

SELECT 'customer.customerkey' AS check_name, COUNT(*) AS duplicate_groups
FROM (
    SELECT customerkey FROM public.customer
    GROUP BY customerkey HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'product.productkey', COUNT(*)
FROM (
    SELECT productkey FROM public.product
    GROUP BY productkey HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'store.storekey', COUNT(*)
FROM (
    SELECT storekey FROM public.store
    GROUP BY storekey HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'date.date', COUNT(*)
FROM (
    SELECT date FROM public.date
    GROUP BY date HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'sales.(orderkey, linenumber)', COUNT(*)
FROM (
    SELECT orderkey, linenumber FROM public.sales
    GROUP BY orderkey, linenumber HAVING COUNT(*) > 1
) d
UNION ALL
SELECT 'currencyexchange.(date, fromcurrency, tocurrency)', COUNT(*)
FROM (
    SELECT date, fromcurrency, tocurrency FROM public.currencyexchange
    GROUP BY date, fromcurrency, tocurrency HAVING COUNT(*) > 1
) d;

-- ================================================================
-- 4. FOREIGN-KEY INTEGRITY
-- A zero orphan count is required for every result.
-- ================================================================

SELECT 'sales -> customer' AS relationship, COUNT(*) AS orphan_rows
FROM public.sales s
LEFT JOIN public.customer c ON c.customerkey = s.customerkey
WHERE c.customerkey IS NULL
UNION ALL
SELECT 'sales -> product', COUNT(*)
FROM public.sales s
LEFT JOIN public.product p ON p.productkey = s.productkey
WHERE p.productkey IS NULL
UNION ALL
SELECT 'sales -> store', COUNT(*)
FROM public.sales s
LEFT JOIN public.store st ON st.storekey = s.storekey
WHERE st.storekey IS NULL
UNION ALL
SELECT 'sales.orderdate -> date', COUNT(*)
FROM public.sales s
LEFT JOIN public.date d ON d.date = s.orderdate
WHERE d.date IS NULL
UNION ALL
SELECT 'sales.deliverydate -> date', COUNT(*)
FROM public.sales s
LEFT JOIN public.date d ON d.date = s.deliverydate
WHERE d.date IS NULL;

-- ================================================================
-- 5. DATE COVERAGE AND DELIVERY QUALITY
-- ================================================================

SELECT
    MIN(orderdate) AS first_order_date,
    MAX(orderdate) AS last_order_date,
    MIN(deliverydate) AS first_delivery_date,
    MAX(deliverydate) AS last_delivery_date,
    COUNT(DISTINCT orderdate) AS active_order_dates,
    COUNT(DISTINCT orderkey) AS total_orders,
    COUNT(*) AS total_order_lines
FROM public.sales;

SELECT
    MIN(date) AS calendar_start,
    MAX(date) AS calendar_end,
    COUNT(*) AS calendar_days,
    (MAX(date) - MIN(date) + 1) AS expected_calendar_days,
    COUNT(*) = (MAX(date) - MIN(date) + 1) AS is_calendar_continuous
FROM public.date;

SELECT
    COUNT(*) FILTER (WHERE orderdate IS NULL) AS missing_orderdate,
    COUNT(*) FILTER (WHERE deliverydate IS NULL) AS missing_deliverydate,
    COUNT(*) FILTER (WHERE deliverydate < orderdate) AS delivered_before_order,
    COUNT(*) FILTER (WHERE deliverydate = orderdate) AS same_day_delivery,
    ROUND(CAST(AVG(deliverydate - orderdate) AS numeric), 2) AS average_delivery_days,
    MAX(deliverydate - orderdate) AS maximum_delivery_days
FROM public.sales;

-- ================================================================
-- 6. NULL PROFILE
-- Review in context: some nulls are legitimate, e.g. store.closedate for
-- active stores and store.squaremeters for the online store.
-- ================================================================

SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE geoareakey IS NULL) AS null_geoareakey,
    COUNT(*) FILTER (WHERE country IS NULL) AS null_country,
    COUNT(*) FILTER (WHERE birthday IS NULL) AS null_birthday,
    COUNT(*) FILTER (WHERE age IS NULL) AS null_age,
    COUNT(*) FILTER (WHERE occupation IS NULL) AS null_occupation,
    COUNT(*) FILTER (WHERE latitude IS NULL OR longitude IS NULL) AS null_coordinates
FROM public.customer;

SELECT
    COUNT(*) AS total_products,
    COUNT(*) FILTER (WHERE productname IS NULL) AS null_productname,
    COUNT(*) FILTER (WHERE brand IS NULL) AS null_brand,
    COUNT(*) FILTER (WHERE categoryname IS NULL) AS null_category,
    COUNT(*) FILTER (WHERE subcategoryname IS NULL) AS null_subcategory,
    COUNT(*) FILTER (WHERE cost IS NULL) AS null_cost,
    COUNT(*) FILTER (WHERE price IS NULL) AS null_price
FROM public.product;

SELECT
    COUNT(*) AS total_sales_rows,
    COUNT(*) FILTER (WHERE customerkey IS NULL) AS null_customerkey,
    COUNT(*) FILTER (WHERE storekey IS NULL) AS null_storekey,
    COUNT(*) FILTER (WHERE productkey IS NULL) AS null_productkey,
    COUNT(*) FILTER (WHERE quantity IS NULL) AS null_quantity,
    COUNT(*) FILTER (WHERE unitprice IS NULL) AS null_unitprice,
    COUNT(*) FILTER (WHERE netprice IS NULL) AS null_netprice,
    COUNT(*) FILTER (WHERE unitcost IS NULL) AS null_unitcost,
    COUNT(*) FILTER (WHERE currencycode IS NULL) AS null_currencycode,
    COUNT(*) FILTER (WHERE exchangerate IS NULL) AS null_exchangerate
FROM public.sales;

-- ================================================================
-- 7. NUMERIC AND FINANCIAL VALIDITY
-- ================================================================

SELECT
    COUNT(*) FILTER (WHERE quantity <= 0) AS non_positive_quantity,
    COUNT(*) FILTER (WHERE unitprice < 0) AS negative_unitprice,
    COUNT(*) FILTER (WHERE netprice < 0) AS negative_netprice,
    COUNT(*) FILTER (WHERE unitcost < 0) AS negative_unitcost,
    COUNT(*) FILTER (WHERE exchangerate <= 0) AS non_positive_exchangerate,
    COUNT(*) FILTER (WHERE netprice > unitprice) AS netprice_above_list_price,
    COUNT(*) FILTER (WHERE unitcost > netprice) AS loss_making_lines
FROM public.sales;

SELECT
    MIN(quantity) AS min_quantity,
    MAX(quantity) AS max_quantity,
    ROUND(CAST(AVG(quantity) AS numeric), 2) AS avg_quantity,
    MIN(unitprice) AS min_unitprice,
    MAX(unitprice) AS max_unitprice,
    MIN(netprice) AS min_netprice,
    MAX(netprice) AS max_netprice,
    MIN(unitcost) AS min_unitcost,
    MAX(unitcost) AS max_unitcost
FROM public.sales;

-- Revenue and profit are calculated at line level.
SELECT
    ROUND(CAST(SUM(quantity * netprice) AS numeric), 2) AS native_currency_revenue,
    ROUND(CAST(SUM(quantity * unitcost) AS numeric), 2) AS native_currency_cost,
    ROUND(CAST(SUM(quantity * (netprice - unitcost)) AS numeric), 2) AS native_currency_profit
FROM public.sales;

-- ================================================================
-- 8. CURRENCY AND EXCHANGE-RATE CONSISTENCY
-- ================================================================

SELECT
    currencycode,
    COUNT(*) AS sales_rows,
    MIN(exchangerate) AS minimum_rate,
    MAX(exchangerate) AS maximum_rate
FROM public.sales
GROUP BY currencycode
ORDER BY sales_rows DESC;

SELECT
    s.currencycode,
    COUNT(*) AS unmatched_exchange_rows
FROM public.sales s
LEFT JOIN public.currencyexchange ce
    ON ce.date = s.orderdate
   AND ce.fromcurrency = 'USD'
   AND ce.tocurrency = s.currencycode
WHERE ce.date IS NULL
GROUP BY s.currencycode
ORDER BY s.currencycode;

-- Compare the rate stored in sales against the USD-to-local currency table.
SELECT
    s.currencycode,
    COUNT(*) AS compared_rows,
    COUNT(*) FILTER (WHERE ABS(s.exchangerate - ce.exchange) > 0.0001) AS mismatched_rows,
    MAX(ABS(s.exchangerate - ce.exchange)) AS maximum_absolute_difference
FROM public.sales s
JOIN public.currencyexchange ce
    ON ce.date = s.orderdate
   AND ce.fromcurrency = 'USD'
   AND ce.tocurrency = s.currencycode
GROUP BY s.currencycode
ORDER BY s.currencycode;

-- ================================================================
-- 9. CUSTOMER VALIDITY
-- ================================================================

SELECT
    MIN(age) AS minimum_age,
    MAX(age) AS maximum_age,
    ROUND(CAST(AVG(age) AS numeric), 2) AS average_age,
    COUNT(*) FILTER (WHERE age < 0 OR age > 110) AS implausible_age,
    COUNT(*) FILTER (WHERE birthday > CURRENT_DATE) AS future_birthdays,
    COUNT(*) FILTER (WHERE enddt < startdt) AS invalid_customer_periods,
    COUNT(*) FILTER (WHERE latitude NOT BETWEEN -90 AND 90) AS invalid_latitude,
    COUNT(*) FILTER (WHERE longitude NOT BETWEEN -180 AND 180) AS invalid_longitude
FROM public.customer;

SELECT
    gender,
    COUNT(*) AS customers
FROM public.customer
GROUP BY gender
ORDER BY customers DESC;

-- ================================================================
-- 10. PRODUCT VALIDITY
-- ================================================================

SELECT
    COUNT(*) FILTER (WHERE cost < 0) AS negative_product_cost,
    COUNT(*) FILTER (WHERE price < 0) AS negative_product_price,
    COUNT(*) FILTER (WHERE cost > price) AS cost_above_price,
    COUNT(*) FILTER (WHERE weight < 0) AS negative_weight
FROM public.product;

SELECT
    categoryname,
    COUNT(*) AS products,
    COUNT(DISTINCT subcategoryname) AS subcategories,
    COUNT(DISTINCT brand) AS brands
FROM public.product
GROUP BY categoryname
ORDER BY products DESC;

-- ================================================================
-- 11. STORE AND CHANNEL VALIDITY
-- ================================================================

SELECT
    CASE WHEN storekey = 999999 THEN 'Online' ELSE 'Physical' END AS channel,
    COUNT(DISTINCT orderkey) AS orders,
    COUNT(*) AS order_lines,
    COUNT(DISTINCT customerkey) AS customers,
    ROUND(CAST(SUM(quantity * netprice) AS numeric), 2) AS native_currency_revenue
FROM public.sales
GROUP BY 1
ORDER BY 1;

SELECT
    COUNT(*) AS total_stores,
    COUNT(*) FILTER (WHERE storekey = 999999) AS online_store_rows,
    COUNT(*) FILTER (WHERE storekey <> 999999 AND squaremeters IS NULL) AS physical_stores_missing_size,
    COUNT(*) FILTER (WHERE closedate < opendate) AS invalid_store_periods,
    COUNT(*) FILTER (WHERE closedate IS NOT NULL AND status IS NULL) AS closed_but_status_missing,
    COUNT(*) FILTER (WHERE closedate IS NULL AND status = 'Closed') AS active_date_but_closed_status
FROM public.store;

SELECT
    COALESCE(status, 'Active / unspecified') AS store_status,
    COUNT(*) AS stores
FROM public.store
GROUP BY COALESCE(status, 'Active / unspecified')
ORDER BY stores DESC;

-- ================================================================
-- 12. SALES GRAIN AND ORDER STRUCTURE
-- Confirm that one row is one order line, not one complete order.
-- ================================================================

SELECT
    COUNT(*) AS order_lines,
    COUNT(DISTINCT orderkey) AS orders,
    ROUND(CAST(COUNT(*) AS numeric) / NULLIF(COUNT(DISTINCT orderkey), 0), 2) AS average_lines_per_order,
    MAX(lines_per_order) AS maximum_lines_per_order
FROM (
    SELECT orderkey, COUNT(*) OVER (PARTITION BY orderkey) AS lines_per_order
    FROM public.sales
) x;

SELECT
    lines_per_order,
    COUNT(*) AS orders
FROM (
    SELECT orderkey, COUNT(*) AS lines_per_order
    FROM public.sales
    GROUP BY orderkey
) x
GROUP BY lines_per_order
ORDER BY lines_per_order;

-- ================================================================
-- 13. HIGH-LEVEL BUSINESS SANITY CHECK
-- ================================================================

SELECT
    CAST(EXTRACT(YEAR FROM orderdate) AS integer) AS order_year,
    COUNT(DISTINCT orderkey) AS orders,
    COUNT(DISTINCT customerkey) AS customers,
    SUM(quantity) AS units,
    ROUND(CAST(SUM(quantity * netprice) AS numeric), 2) AS revenue,
    ROUND(CAST(SUM(quantity * (netprice - unitcost)) AS numeric), 2) AS profit
FROM public.sales
GROUP BY EXTRACT(YEAR FROM orderdate)
ORDER BY order_year;
