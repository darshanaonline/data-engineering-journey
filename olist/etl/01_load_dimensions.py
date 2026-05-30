import duckdb
import pandas as pd
from datetime import date, timedelta

DB_PATH = "olist/olist.duckdb"
DATA_PATH ="olist/data"
con = duckdb.connect(DB_PATH)

# Run the schema DDL first (safe to re-run — DDL uses DROP IF EXISTS)
print("Creating schema...")
with open("olist/schema/01_create_tables.sql", "r", encoding="utf-8") as f:
    con.execute(f.read())
print("  Schema created.\n")



# ── DIM_DATE ──────────────────────────────────────────────────
# Generate one row per day for the full range of the dataset
# Olist data runs 2016-2018, but we generate through 2020 for safety
print("Loading dim_date...")

start = date(2016, 1, 1)
end   = date(2020, 12, 31)
days  = []

current = start
while current <= end:
    days.append({
        "date_key":     int(current.strftime("%Y%m%d")),
        "full_date":    current,
        "year":         current.year,
        "quarter":      (current.month - 1) // 3 + 1,
        "month":        current.month,
        "month_name":   current.strftime("%B"),
        "day_of_month": current.day,
        "day_of_week":  current.weekday(),        # 0=Monday
        "day_name":     current.strftime("%A"),
        "is_weekend":   current.weekday() >= 5,
        "week_of_year": int(current.strftime("%W")),
    })
    current += timedelta(days=1)

    dim_date = pd.DataFrame(days)
con.execute("DELETE FROM dim_date")
con.register("dim_date_staging", dim_date)
con.execute("INSERT INTO dim_date SELECT * FROM dim_date_staging")
print(f"  {len(dim_date):,} date rows loaded.\n")



# ── DIM_CUSTOMER ──────────────────────────────────────────────
print("Loading dim_customer...")

customers_raw = con.execute(f"""
    SELECT DISTINCT
        customer_id,
        customer_unique_id,
        customer_zip_code_prefix  AS zip_code_prefix,
        customer_city             AS city,
        customer_state            AS state
    FROM read_csv_auto('{DATA_PATH}/olist_customers_dataset.csv')
""").df()

# Add surrogate key (row number starting at 1)
customers_raw.insert(0, "customer_key", range(1, len(customers_raw) + 1))

con.execute("DELETE FROM dim_customer")
con.register("customers_staging", customers_raw)
con.execute("INSERT INTO dim_customer SELECT * FROM customers_staging")
print(f"  {len(customers_raw):,} customers loaded.\n")


# ── DIM_PRODUCT ───────────────────────────────────────────────
print("Loading dim_product...")

products_raw = con.execute(f"""
    SELECT
        p.product_id,
        p.product_category_name           AS category_name_portuguese,
        COALESCE(t.product_category_name_english, 'unknown') AS category_name_english,
        p.product_name_lenght             AS name_length,
        p.product_description_lenght      AS description_length,
        p.product_photos_qty              AS photos_qty,
        p.product_weight_g                AS weight_g,
        p.product_length_cm               AS length_cm,
        p.product_height_cm               AS height_cm,
        p.product_width_cm                AS width_cm
    FROM read_csv_auto('{DATA_PATH}/olist_products_dataset.csv') p
    LEFT JOIN read_csv_auto('{DATA_PATH}/product_category_name_translation.csv') t
        ON p.product_category_name = t.product_category_name
""").df()

products_raw.insert(0, "product_key", range(1, len(products_raw) + 1))

con.execute("DELETE FROM dim_product")
con.register("products_staging", products_raw)
con.execute("INSERT INTO dim_product SELECT * FROM products_staging")
print(f"  {len(products_raw):,} products loaded.\n")


# ── DIM_SELLER ────────────────────────────────────────────────
print("Loading dim_seller...")

sellers_raw = con.execute(f"""
    SELECT
        seller_id,
        seller_zip_code_prefix  AS zip_code_prefix,
        seller_city             AS city,
        seller_state            AS state
    FROM read_csv_auto('{DATA_PATH}/olist_sellers_dataset.csv')
""").df()

sellers_raw.insert(0, "seller_key", range(1, len(sellers_raw) + 1))

con.execute("DELETE FROM dim_seller")
con.register("sellers_staging", sellers_raw)
con.execute("INSERT INTO dim_seller SELECT * FROM sellers_staging")
print(f"  {len(sellers_raw):,} sellers loaded.\n")


# ── DIM_PAYMENT ───────────────────────────────────────────────
print("Loading dim_payment...")

payments_raw = con.execute(f"""
    SELECT
        order_id,
        -- For orders with multiple payment types, take the dominant one
        MAX(payment_type)                       AS payment_type,
        MAX(payment_installments)               AS installments,
        ROUND(SUM(payment_value), 2)            AS total_value,
        COUNT(*)                                AS payment_count
    FROM read_csv_auto('{DATA_PATH}/olist_order_payments_dataset.csv')
    GROUP BY order_id
""").df()

payments_raw.insert(0, "payment_key", range(1, len(payments_raw) + 1))

con.execute("DELETE FROM dim_payment")
con.register("payments_staging", payments_raw)
con.execute("INSERT INTO dim_payment SELECT * FROM payments_staging")
print(f"  {len(payments_raw):,} payment rows loaded.\n")


# ── DIM_REVIEW ────────────────────────────────────────────────
print("Loading dim_review...")

reviews_raw = con.execute(f"""
    SELECT
        review_id,
        order_id,
        review_score,
        (review_comment_message IS NOT NULL
         AND review_comment_message != '')      AS has_comment,
        TRY_CAST(review_creation_date AS DATE)  AS creation_date,
        TRY_CAST(review_answer_timestamp AS DATE) AS answer_date
    FROM read_csv_auto('{DATA_PATH}/olist_order_reviews_dataset.csv')
    QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_creation_date DESC) = 1
""").df()

reviews_raw.insert(0, "review_key", range(1, len(reviews_raw) + 1))

con.execute("DELETE FROM dim_review")
con.register("reviews_staging", reviews_raw)
con.execute("INSERT INTO dim_review SELECT * FROM reviews_staging")
print(f"  {len(reviews_raw):,} reviews loaded.\n")


# ── SUMMARY ───────────────────────────────────────────────────
print("=" * 50)
print("DIMENSION LOAD COMPLETE")
print("=" * 50)
for tbl in ["dim_date", "dim_customer", "dim_product", "dim_seller", "dim_payment", "dim_review"]:
    count = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    print(f"  {tbl:<25} {count:>8,} rows")

con.close()
print("\nNext: run olist/etl/02_load_facts.py")