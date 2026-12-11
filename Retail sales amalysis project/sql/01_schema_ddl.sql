-- ============================================================================
-- Retail Sales Analytics - Enterprise Star Schema DDL (SQLite)
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_monthly_kpis;
DROP VIEW IF EXISTS vw_sales_analytics;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;

-- 1. Date Dimension
CREATE TABLE dim_date (
    date_key      INTEGER PRIMARY KEY,
    full_date     TEXT    NOT NULL UNIQUE,
    year          INTEGER NOT NULL,
    quarter       INTEGER NOT NULL,
    year_quarter  TEXT    NOT NULL,
    month         INTEGER NOT NULL,
    month_name    TEXT    NOT NULL,
    year_month    TEXT    NOT NULL,
    day_of_month  INTEGER NOT NULL,
    day_of_week   INTEGER NOT NULL,
    day_name      TEXT    NOT NULL,
    is_weekend    INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    season        TEXT    NOT NULL
);

-- 2. Customer Dimension
CREATE TABLE dim_customer (
    customer_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   TEXT    NOT NULL UNIQUE,
    gender        TEXT    NOT NULL CHECK (gender IN ('Male', 'Female')),
    age           INTEGER NOT NULL CHECK (age >= 18 AND age <= 120),
    age_group     TEXT    NOT NULL
);

-- 3. Product Dimension (Category + SKU Price Point)
CREATE TABLE dim_product (
    product_key       INTEGER PRIMARY KEY AUTOINCREMENT,
    product_category  TEXT    NOT NULL,
    unit_price        REAL    NOT NULL CHECK (unit_price > 0),
    price_tier        TEXT    NOT NULL CHECK (price_tier IN ('Standard', 'Premium')),
    UNIQUE (product_category, unit_price)
);

-- 4. Fact Sales Table
CREATE TABLE fact_sales (
    transaction_id    INTEGER PRIMARY KEY,
    date_key          INTEGER NOT NULL,
    customer_key      INTEGER NOT NULL,
    product_key       INTEGER NOT NULL,
    quantity          INTEGER NOT NULL CHECK (quantity > 0),
    unit_price        REAL    NOT NULL CHECK (unit_price > 0),
    total_amount      REAL    NOT NULL CHECK (total_amount > 0),
    basket_size_tier  TEXT    NOT NULL,
    FOREIGN KEY (date_key)     REFERENCES dim_date(date_key),
    FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    FOREIGN KEY (product_key)  REFERENCES dim_product(product_key)
);

-- Indexes for analytical query performance
CREATE INDEX idx_fact_date     ON fact_sales(date_key);
CREATE INDEX idx_fact_customer ON fact_sales(customer_key);
CREATE INDEX idx_fact_product  ON fact_sales(product_key);
CREATE INDEX idx_dim_date_ym   ON dim_date(year_month);

-- 5. BI / Reporting Views
CREATE VIEW vw_sales_analytics AS
SELECT
    f.transaction_id,
    d.full_date AS transaction_date,
    d.year,
    d.quarter,
    d.year_quarter,
    d.month,
    d.month_name,
    d.year_month,
    d.day_name,
    d.is_weekend,
    d.season,
    c.customer_id,
    c.gender,
    c.age,
    c.age_group,
    p.product_category,
    p.price_tier,
    f.quantity,
    f.unit_price,
    f.total_amount,
    f.basket_size_tier
FROM fact_sales f
JOIN dim_date d     ON f.date_key = d.date_key
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_product p  ON f.product_key = p.product_key;

CREATE VIEW vw_monthly_kpis AS
SELECT
    d.year_month,
    COUNT(f.transaction_id)          AS total_orders,
    SUM(f.quantity)                  AS total_units,
    ROUND(SUM(f.total_amount), 2)    AS total_revenue,
    ROUND(AVG(f.total_amount), 2)    AS avg_order_value
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year_month
ORDER BY d.year_month;
