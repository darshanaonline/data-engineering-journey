"""
Analytical queries proving the star schema works.
Each query answers a real business question.
"""

import duckdb

DB_PATH = "olist/olist.duckdb"
con = duckdb.connect(DB_PATH)

def run(title, sql):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)
    result = con.execute(sql).df()
    print(result.to_string(index=False))

# ── Q1: Monthly revenue trend ─────────────────────────────────
run("Q1: Monthly revenue trend", """
    SELECT
        d.year,
        d.month,
        d.month_name,
        COUNT(DISTINCT fi.order_id)     AS orders,
        ROUND(SUM(fi.price), 2)         AS product_revenue,
        ROUND(SUM(fi.freight_value), 2) AS freight_revenue,
        ROUND(SUM(fi.total_value), 2)   AS total_revenue
    FROM fact_order_items fi
    JOIN dim_date d ON fi.purchase_date_key = d.date_key
    WHERE d.year BETWEEN 2017 AND 2018
    GROUP BY d.year, d.month, d.month_name
    ORDER BY d.year, d.month
""")

# ── Q2: Top 10 product categories by revenue ─────────────────
run("Q2: Top 10 product categories by revenue", """
    SELECT
        p.category_name_english,
        COUNT(DISTINCT fi.order_id)     AS orders,
        COUNT(*)                        AS items_sold,
        ROUND(SUM(fi.price), 2)         AS revenue,
        ROUND(AVG(fi.price), 2)         AS avg_item_price
    FROM fact_order_items fi
    JOIN dim_product p ON fi.product_key = p.product_key
    WHERE p.category_name_english != 'unknown'
    GROUP BY p.category_name_english
    ORDER BY revenue DESC
    LIMIT 10
""")

# ── Q3: Revenue by state ───────────────────────────────────────
run("Q3: Revenue by customer state", """
    SELECT
        c.state,
        COUNT(DISTINCT fi.order_id)     AS orders,
        ROUND(SUM(fi.total_value), 2)   AS revenue,
        ROUND(AVG(fi.total_value), 2)   AS avg_order_value
    FROM fact_order_items fi
    JOIN dim_customer c ON fi.customer_key = c.customer_key
    GROUP BY c.state
    ORDER BY revenue DESC
    LIMIT 10
""")

# ── Q4: Payment type breakdown ────────────────────────────────
run("Q4: Payment type breakdown", """
    SELECT
        pay.payment_type,
        COUNT(*)                        AS orders,
        ROUND(SUM(pay.total_value), 2)  AS total_revenue,
        ROUND(AVG(pay.installments), 1) AS avg_installments
    FROM fact_orders fo
    JOIN dim_payment pay ON fo.payment_key = pay.payment_key
    GROUP BY pay.payment_type
    ORDER BY orders DESC
""")

# ── Q5: Delivery performance ──────────────────────────────────
run("Q5: Delivery performance", """
    SELECT
        CASE
            WHEN days_vs_estimate < 0  THEN 'Early'
            WHEN days_vs_estimate = 0  THEN 'On time'
            WHEN days_vs_estimate <= 3 THEN 'Slightly late (1-3 days)'
            WHEN days_vs_estimate <= 7 THEN 'Late (4-7 days)'
            ELSE 'Very late (7+ days)'
        END                             AS delivery_performance,
        COUNT(*)                        AS orders,
        ROUND(AVG(days_to_delivery), 1) AS avg_days_to_delivery
    FROM fact_orders
    WHERE days_vs_estimate IS NOT NULL
    GROUP BY 1
    ORDER BY orders DESC
""")

# ── Q6: Review score by product category ─────────────────────
run("Q6: Average review score by category (top 10 by volume)", """
    SELECT
        p.category_name_english,
        COUNT(*)                        AS reviews,
        ROUND(AVG(r.review_score), 2)   AS avg_score,
        SUM(CASE WHEN r.review_score = 5 THEN 1 ELSE 0 END) AS five_stars,
        SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END) AS low_scores
    FROM fact_order_items fi
    JOIN dim_product p  ON fi.product_key  = p.product_key
    JOIN dim_review  r  ON fi.review_key   = r.review_key
    WHERE p.category_name_english != 'unknown'
    GROUP BY p.category_name_english
    HAVING COUNT(*) > 100
    ORDER BY reviews DESC
    LIMIT 10
""")

con.close()
print("\n" + "="*60)
print("  All queries complete.")
print("="*60)