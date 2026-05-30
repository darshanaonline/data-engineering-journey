DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_review;
DROP TABLE IF EXISTS dim_payment;
DROP TABLE IF EXISTS dim_seller;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key        INTEGER PRIMARY KEY,
    full_date       DATE,
    year            INTEGER,
    quarter         INTEGER,
    month           INTEGER,
    month_name      VARCHAR,
    day_of_month    INTEGER,
    day_of_week     INTEGER,
    day_name        VARCHAR,
    is_weekend      BOOLEAN,
    week_of_year    INTEGER
);

CREATE TABLE dim_customer (
    customer_key          INTEGER PRIMARY KEY,
    customer_id           VARCHAR,
    customer_unique_id    VARCHAR,
    zip_code_prefix       VARCHAR,
    city                  VARCHAR,
    state                 VARCHAR
);

CREATE TABLE dim_product (
    product_key               INTEGER PRIMARY KEY,
    product_id                VARCHAR,
    category_name_portuguese  VARCHAR,
    category_name_english     VARCHAR,
    name_length               INTEGER,
    description_length        INTEGER,
    photos_qty                INTEGER,
    weight_g                  INTEGER,
    length_cm                 INTEGER,
    height_cm                 INTEGER,
    width_cm                  INTEGER
);

CREATE TABLE dim_seller (
    seller_key       INTEGER PRIMARY KEY,
    seller_id        VARCHAR,
    zip_code_prefix  VARCHAR,
    city             VARCHAR,
    state            VARCHAR
);

CREATE TABLE dim_payment (
    payment_key       INTEGER PRIMARY KEY,
    order_id          VARCHAR,
    payment_type      VARCHAR,
    installments      INTEGER,
    total_value       DECIMAL(10,2),
    payment_count     INTEGER
);

CREATE TABLE dim_review (
    review_key          INTEGER PRIMARY KEY,
    review_id           VARCHAR,
    order_id            VARCHAR,
    review_score        INTEGER,
    has_comment         BOOLEAN,
    creation_date       DATE,
    answer_date         DATE
);

CREATE TABLE fact_order_items (
    order_item_key    INTEGER PRIMARY KEY,
    order_id          VARCHAR,
    order_item_id     INTEGER,
    customer_key      INTEGER,
    product_key       INTEGER,
    seller_key        INTEGER,
    payment_key       INTEGER,
    review_key        INTEGER,
    purchase_date_key INTEGER,
    price             DECIMAL(10,2),
    freight_value     DECIMAL(10,2),
    total_value       DECIMAL(10,2)
);

CREATE TABLE fact_orders (
    order_key                    INTEGER PRIMARY KEY,
    order_id                     VARCHAR,
    customer_key                 INTEGER,
    payment_key                  INTEGER,
    review_key                   INTEGER,
    purchase_date_key            INTEGER,
    approved_date_key            INTEGER,
    delivered_carrier_date_key   INTEGER,
    delivered_customer_date_key  INTEGER,
    estimated_delivery_date_key  INTEGER,
    order_status                 VARCHAR,
    days_to_delivery             INTEGER,
    days_vs_estimate             INTEGER
);