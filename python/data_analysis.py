
"""
PROJECT: E-Commerce Revenue & Fulfilment Intelligence
DATASET: Brazilian Olist E-Commerce
TOOLS: Python, DuckDB, Pandas

Purpose:
1. Inspect database tables
2. Perform data quality checks
3. Analyze monthly sales performance
4. Analyze product categories
5. Analyze delivery performance
6. Analyze delivery status vs customer satisfaction
7. Export analysis results for Power BI
"""

from pathlib import Path
import duckdb
import pandas as pd


# ============================================================
# SECTION 1: PROJECT PATHS AND DATABASE CONNECTION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "ecommerce_analytics.duckdb"

OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(
        f"DuckDB database not found: {DB_PATH}"
    )

con = duckdb.connect(
    database=str(DB_PATH),
    read_only=True
)

print("=" * 60)
print("E-COMMERCE REVENUE & FULFILMENT INTELLIGENCE")
print("=" * 60)

print("\nDatabase connected successfully!")


# ============================================================
# SECTION 2: DATASET OVERVIEW
# ============================================================

print("\nSECTION 2: DATASET OVERVIEW")

tables = con.execute("""
    SHOW TABLES
""").fetchdf()

print("\nAvailable database tables:")
print(tables)

print("\nTable record counts:")

for table in tables["name"]:
    count = con.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()[0]

    print(f"{table}: {count:,} records")


# ============================================================
# SECTION 3: DATA QUALITY CHECKS
# ============================================================

print("\nSECTION 3: DATA QUALITY CHECKS")

# Check duplicate order IDs

duplicate_orders = con.execute("""
    SELECT
        COUNT(*) AS duplicate_order_ids
    FROM (
        SELECT order_id
        FROM orders
        GROUP BY order_id
        HAVING COUNT(*) > 1
    )
""").fetchdf()

print("\nDuplicate order IDs:")
print(duplicate_orders)


# Check missing important order dates

missing_dates = con.execute("""
    SELECT
        COUNT(*) AS total_orders,

        COUNT(*) FILTER (
            WHERE order_approved_at IS NULL
        ) AS missing_approved_date,

        COUNT(*) FILTER (
            WHERE order_delivered_carrier_date IS NULL
        ) AS missing_carrier_date,

        COUNT(*) FILTER (
            WHERE order_delivered_customer_date IS NULL
        ) AS missing_delivery_date

    FROM orders
""").fetchdf()

print("\nMissing date information:")
print(missing_dates)


# Check order status distribution

status_distribution = con.execute("""
    SELECT
        order_status,
        COUNT(*) AS total_orders,

        ROUND(
            COUNT(*) * 100.0 /
            SUM(COUNT(*)) OVER (),
            2
        ) AS percentage

    FROM orders
    GROUP BY order_status
    ORDER BY total_orders DESC
""").fetchdf()

print("\nOrder status distribution:")
print(status_distribution)


# ============================================================
# SECTION 4: MONTHLY SALES PERFORMANCE
# ============================================================

print("\nSECTION 4: MONTHLY SALES PERFORMANCE")

monthly_performance = con.execute("""
    SELECT
        DATE_TRUNC(
            'month',
            o.order_purchase_timestamp
        ) AS order_month,

        COUNT(DISTINCT o.order_id)
            AS delivered_orders,

        ROUND(
            SUM(oi.price),
            2
        ) AS merchandise_value

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_status = 'delivered'

    GROUP BY 1
    ORDER BY 1
""").fetchdf()

print(monthly_performance.head())

monthly_performance.to_csv(
    OUTPUT_DIR / "monthly_performance.csv",
    index=False
)


# ============================================================
# SECTION 5: PRODUCT CATEGORY PERFORMANCE
# ============================================================

print("\nSECTION 5: PRODUCT CATEGORY PERFORMANCE")

category_performance = con.execute("""
    SELECT

        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'Unknown'
        ) AS category,

        COUNT(DISTINCT o.order_id)
            AS delivered_orders,

        COUNT(oi.order_item_id)
            AS items_sold,

        ROUND(
            SUM(oi.price),
            2
        ) AS merchandise_value

    FROM orders o

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name =
           ct.product_category_name

    WHERE o.order_status = 'delivered'

    GROUP BY 1
    ORDER BY merchandise_value DESC
""").fetchdf()

print(category_performance.head(10))

category_performance.to_csv(
    OUTPUT_DIR / "category_performance.csv",
    index=False
)


# ============================================================
# SECTION 6: DELIVERY PERFORMANCE
# ============================================================

print("\nSECTION 6: DELIVERY PERFORMANCE")

delivery_performance = con.execute("""
    SELECT

        order_id,

        DATE_DIFF(
            'day',
            order_purchase_timestamp,
            order_delivered_customer_date
        ) AS purchase_to_delivery_days,

        CASE
            WHEN order_delivered_customer_date >
                 order_estimated_delivery_date
            THEN 'Late'

            ELSE 'On time or early'
        END AS delivery_status

    FROM orders

    WHERE order_status = 'delivered'

      AND order_delivered_customer_date IS NOT NULL

      AND order_estimated_delivery_date IS NOT NULL
""").fetchdf()

print("\nDelivery performance sample:")
print(delivery_performance.head())

delivery_performance.to_csv(
    OUTPUT_DIR / "delivery_performance.csv",
    index=False
)


# Average delivery time

average_delivery = con.execute("""
    SELECT
        ROUND(
            AVG(purchase_to_delivery_days),
            2
        ) AS average_delivery_days

    FROM (
        SELECT
            DATE_DIFF(
                'day',
                order_purchase_timestamp,
                order_delivered_customer_date
            ) AS purchase_to_delivery_days

        FROM orders

        WHERE order_status = 'delivered'

          AND order_delivered_customer_date IS NOT NULL
    )
""").fetchdf()

print("\nAverage delivery time:")
print(average_delivery)


# ============================================================
# SECTION 7: DELIVERY STATUS VS CUSTOMER SATISFACTION
# ============================================================

print("\nSECTION 7: DELIVERY VS CUSTOMER SATISFACTION")

delivery_review_summary = con.execute("""
    WITH reviews_per_order AS (

        SELECT

            order_id,

            AVG(review_score)
                AS avg_review_score,

            MAX(
                CASE
                    WHEN review_score = 1 THEN 1
                    ELSE 0
                END
            ) AS has_one_star,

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

        ROUND(
            AVG(avg_review_score),
            2
        ) AS avg_review_score,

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

    ORDER BY delivery_status

""").fetchdf()

print(delivery_review_summary)

delivery_review_summary.to_csv(
    OUTPUT_DIR / "delivery_review_summary.csv",
    index=False
)


# ============================================================
# SECTION 8: EXPORT SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)

print("\nGenerated CSV files:")

print("1. monthly_performance.csv")
print("2. category_performance.csv")
print("3. delivery_performance.csv")
print("4. delivery_review_summary.csv")

print(f"\nOutput folder: {OUTPUT_DIR}")

print("\nAll analysis results exported successfully!")


# ============================================================
# CLOSE DATABASE CONNECTION
# ============================================================

con.close()

print("\nDatabase connection closed.")
print("Python analysis script finished.")
