"""
Load fact tables into DuckDB.
Run AFTER 01_load_dimensions.py.
"""

import duckdb
import pandas as pd

DB_PATH   = "olist/olist.duckdb"
DATA_PATH = "olist/data"

con = duckdb.connect(DB_PATH)


# ── FACT_ORDER_ITEMS ──────────────────────────────────────────
print("Loading fact_order_items...")

fact_items = con.execute(f"""
    SELECT
        -- surrogate keys via lookups
        ROW_NUMBER() OVER ()                        AS order_item_key,
        oi.order_id,
        oi.order_item_id,

        -- FK: customer (via orders)
        COALESCE(c.customer_key, -1)                AS customer_key,

        -- FK: product
        COALESCE(p.product_key, -1)                 AS product_key,

        -- FK: seller
        COALESCE(s.seller_key, -1)                  AS seller_key,

        -- FK: payment
        COALESCE(pay.payment_key, -1)               AS payment_key,

        -- FK: review
        COALESCE(rev.review_key, -1)                AS review_key,

        -- FK: date (purchase date)
        COALESCE(
            CAST(STRFTIME(o.order_purchase_timestamp::TIMESTAMP, '%Y%m%d') AS INTEGER),
            19000101
        )                                           AS purchase_date_key,

        -- measures
        oi.price,
        oi.freight_value,
        ROUND(oi.price + oi.freight_value, 2)       AS total_value

    FROM read_csv_auto('{DATA_PATH}/olist_order_items_dataset.csv') oi

    -- join to orders to get customer_id and purchase date
    LEFT JOIN read_csv_auto('{DATA_PATH}/olist_orders_dataset.csv') o
        ON oi.order_id = o.order_id

    -- lookup surrogate keys
    LEFT JOIN dim_customer c  ON o.customer_id   = c.customer_id
    LEFT JOIN dim_product  p  ON oi.product_id   = p.product_id
    LEFT JOIN dim_seller   s  ON oi.seller_id    = s.seller_id
    LEFT JOIN dim_payment  pay ON oi.order_id    = pay.order_id
    LEFT JOIN dim_review   rev ON oi.order_id    = rev.order_id
""").df()

con.execute("DELETE FROM fact_order_items")
con.register("items_staging", fact_items)
con.execute("INSERT INTO fact_order_items SELECT * FROM items_staging")
print(f"  {len(fact_items):,} order item rows loaded.\n")


# ── FACT_ORDERS ───────────────────────────────────────────────
print("Loading fact_orders...")

fact_orders = con.execute(f"""
    SELECT
        ROW_NUMBER() OVER ()                        AS order_key,
        o.order_id,

        -- FK lookups
        COALESCE(c.customer_key, -1)                AS customer_key,
        COALESCE(pay.payment_key, -1)               AS payment_key,
        COALESCE(rev.review_key, -1)                AS review_key,

        -- date keys (YYYYMMDD integers)
        COALESCE(CAST(STRFTIME(o.order_purchase_timestamp::TIMESTAMP, '%Y%m%d') AS INTEGER), 19000101)          AS purchase_date_key,
        COALESCE(CAST(STRFTIME(o.order_approved_at::TIMESTAMP, '%Y%m%d') AS INTEGER), 19000101)                 AS approved_date_key,
        COALESCE(CAST(STRFTIME(o.order_delivered_carrier_date::TIMESTAMP, '%Y%m%d') AS INTEGER), 19000101)      AS delivered_carrier_date_key,
        COALESCE(CAST(STRFTIME(o.order_delivered_customer_date::TIMESTAMP, '%Y%m%d') AS INTEGER), 19000101)     AS delivered_customer_date_key,
        COALESCE(CAST(STRFTIME(o.order_estimated_delivery_date::TIMESTAMP, '%Y%m%d') AS INTEGER), 19000101)     AS estimated_delivery_date_key,

        -- measures
        o.order_status,

        -- days from purchase to actual delivery
        CASE
            WHEN o.order_delivered_customer_date IS NOT NULL
             AND o.order_purchase_timestamp IS NOT NULL
            THEN DATEDIFF('day',
                o.order_purchase_timestamp::TIMESTAMP,
                o.order_delivered_customer_date::TIMESTAMP)
        END                                         AS days_to_delivery,

        -- positive = delivered late, negative = delivered early
        CASE
            WHEN o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
            THEN DATEDIFF('day',
                o.order_estimated_delivery_date::TIMESTAMP,
                o.order_delivered_customer_date::TIMESTAMP)
        END                                         AS days_vs_estimate

    FROM read_csv_auto('{DATA_PATH}/olist_orders_dataset.csv') o
    LEFT JOIN dim_customer c   ON o.customer_id  = c.customer_id
    LEFT JOIN dim_payment  pay ON o.order_id     = pay.order_id
    LEFT JOIN dim_review   rev ON o.order_id     = rev.order_id
""").df()

con.execute("DELETE FROM fact_orders")
con.register("orders_staging", fact_orders)
con.execute("INSERT INTO fact_orders SELECT * FROM orders_staging")
print(f"  {len(fact_orders):,} order rows loaded.\n")


# ── SUMMARY ───────────────────────────────────────────────────
print("=" * 50)
print("FACT LOAD COMPLETE")
print("=" * 50)
for tbl in ["fact_order_items", "fact_orders"]:
    count = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    print(f"  {tbl:<25} {count:>8,} rows")

con.close()
print("\nNext: run olist/queries/analytical_queries.py")