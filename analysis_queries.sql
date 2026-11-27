
-- ============================================================
-- PROJECT: E-Commerce Revenue & Fulfilment Intelligence
-- DATABASE: DuckDB
-- DATASET: Brazilian Olist E-Commerce
-- PURPOSE: Business Analysis using SQL
-- ============================================================


-- ============================================================
-- SECTION 1: DATASET OVERVIEW
-- ============================================================

-- Check total records in each dataset

SELECT 'customers' AS table_name, COUNT(*) AS total_records FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'order_payments', COUNT(*) FROM order_payments
UNION ALL
SELECT 'order_reviews', COUNT(*) FROM order_reviews
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers
UNION ALL
SELECT 'category_translation', COUNT(*) FROM category_translation;


-- ============================================================
-- SECTION 2: DATA QUALITY CHECKS
-- ============================================================

-- Check duplicate order IDs

SELECT
    order_id,
    COUNT(*) AS duplicate_count
FROM orders
GROUP BY order_id
HAVING COUNT(*) > 1;


-- Check missing values in important order dates

SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE order_approved_at IS NULL) AS missing_approved_date,
    COUNT(*) FILTER (WHERE order_delivered_carrier_date IS NULL) AS missing_carrier_date,
    COUNT(*) FILTER (WHERE order_delivered_customer_date IS NULL) AS missing_delivery_date
FROM orders;


-- Check order status distribution

SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;


-- ============================================================
-- SECTION 3: SALES & REVENUE ANALYSIS
-- ============================================================

-- Total merchandise value from delivered orders
-- Merchandise value excludes freight charges.

SELECT
    ROUND(SUM(oi.price), 2) AS merchandise_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered';


-- Total delivered orders

SELECT
    COUNT(*) AS delivered_orders
FROM orders
WHERE order_status = 'delivered';


-- Monthly merchandise value

SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp) AS order_month,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(oi.price), 2) AS merchandise_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1;


-- ============================================================
-- SECTION 4: PRODUCT CATEGORY ANALYSIS
-- ============================================================

-- Product category performance

SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS category,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    COUNT(oi.order_item_id) AS items_sold,
    ROUND(SUM(oi.price), 2) AS merchandise_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY merchandise_value DESC;


-- Top 10 product categories by merchandise value

SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS category,
    ROUND(SUM(oi.price), 2) AS merchandise_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY merchandise_value DESC
LIMIT 10;


-- ============================================================
-- SECTION 5: DELIVERY PERFORMANCE ANALYSIS
-- ============================================================

-- Average delivery time

SELECT
    ROUND(
        AVG(
            DATE_DIFF(
                'day',
                order_purchase_timestamp,
                order_delivered_customer_date
            )
        ),
        2
    ) AS average_delivery_days
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;


-- Delivery performance: Late vs On Time or Early

SELECT
    CASE
        WHEN order_delivered_customer_date > order_estimated_delivery_date
            THEN 'Late'
        ELSE 'On time or early'
    END AS delivery_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
GROUP BY 1
ORDER BY total_orders DESC;


-- ============================================================
-- SECTION 6: DELIVERY STATUS VS CUSTOMER SATISFACTION
-- ============================================================

-- Aggregate reviews at order level to avoid duplicate
-- order records when joining reviews with orders.

WITH reviews_per_order AS (
    SELECT
        order_id,
        AVG(review_score) AS avg_review_score,
        MAX(CASE WHEN review_score = 1 THEN 1 ELSE 0 END)
            AS has_one_star,
        COUNT(*) AS review_records
    FROM order_reviews
    GROUP BY order_id
),

delivery_reviews AS (
    SELECT
        o.order_id,
        CASE
            WHEN o.order_delivered_customer_date >
                 o.order_estimated_delivery_date
                THEN 'Late'
            ELSE 'On time or early'
        END AS delivery_status,
        r.avg_review_score,
        r.has_one_star,
        r.review_records
    FROM orders o
    JOIN reviews_per_order r
        ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
)

SELECT
    delivery_status,
    COUNT(*) AS orders_with_reviews,
    ROUND(AVG(avg_review_score), 2) AS avg_review_score_per_order,
    ROUND(
        AVG(has_one_star) * 100,
        2
    ) AS percent_orders_with_one_star,
    ROUND(
        AVG(review_records),
        2
    ) AS avg_review_records_per_order
FROM delivery_reviews
GROUP BY delivery_status
ORDER BY delivery_status;


-- ============================================================
-- END OF PROJECT SQL ANALYSIS
-- ============================================================
