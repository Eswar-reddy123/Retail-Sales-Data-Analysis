-- ============================================================================
-- Retail Sales Analytics - Production Business KPI Queries
-- ============================================================================

-- 1. Executive Headline KPIs
SELECT
    COUNT(transaction_id)                         AS total_transactions,
    COUNT(DISTINCT customer_key)                  AS unique_customers,
    SUM(quantity)                                 AS total_units_sold,
    ROUND(SUM(total_amount), 2)                   AS total_revenue,
    ROUND(AVG(total_amount), 2)                   AS avg_order_value,
    ROUND(AVG(quantity), 2)                       AS avg_basket_size
FROM fact_sales;

-- 2. Monthly Revenue Trend & Month-over-Month (MoM) Growth %
WITH monthly AS (
    SELECT
        d.year_month,
        COUNT(f.transaction_id)       AS orders,
        SUM(f.quantity)               AS units_sold,
        ROUND(SUM(f.total_amount), 2) AS revenue,
        ROUND(AVG(f.total_amount), 2) AS aov
    FROM fact_sales f
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    orders,
    units_sold,
    revenue,
    aov,
    LAG(revenue) OVER (ORDER BY year_month) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY year_month)) * 100.0
        / NULLIF(LAG(revenue) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly
ORDER BY year_month;

-- 3. Product Category Performance & Revenue Share
SELECT
    p.product_category,
    COUNT(f.transaction_id)       AS orders,
    SUM(f.quantity)               AS units_sold,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM fact_sales), 2) AS revenue_share_pct,
    ROUND(AVG(f.total_amount), 2) AS avg_order_value
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_category
ORDER BY revenue DESC;

-- 4. Price Tier Mix (Standard <= $100 vs Premium > $100)
SELECT
    p.price_tier,
    COUNT(f.transaction_id)       AS orders,
    ROUND(COUNT(f.transaction_id) * 100.0 / (SELECT COUNT(*) FROM fact_sales), 2) AS order_share_pct,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM fact_sales), 2) AS revenue_share_pct,
    ROUND(AVG(f.total_amount), 2) AS aov
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.price_tier
ORDER BY revenue DESC;

-- 5. Demographic Matrix: Age Group x Gender Performance
SELECT
    c.age_group,
    c.gender,
    COUNT(f.transaction_id)       AS orders,
    SUM(f.quantity)               AS units_sold,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(AVG(f.total_amount), 2) AS aov
FROM fact_sales f
JOIN dim_customer c ON f.customer_key = c.customer_key
GROUP BY c.age_group, c.gender
ORDER BY c.age_group, revenue DESC;

-- 6. Category Preference by Gender
SELECT
    c.gender,
    p.product_category,
    COUNT(f.transaction_id)       AS orders,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(AVG(f.total_amount), 2) AS aov
FROM fact_sales f
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_product p  ON f.product_key = p.product_key
GROUP BY c.gender, p.product_category
ORDER BY c.gender, revenue DESC;

-- 7. Weekday vs Weekend & Day-of-Week Seasonality
SELECT
    d.day_of_week,
    d.day_name,
    CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(f.transaction_id)       AS orders,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(AVG(f.total_amount), 2) AS aov
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.day_of_week, d.day_name, d.is_weekend
ORDER BY d.day_of_week;

-- 8. Quarterly & Seasonal Performance
SELECT
    d.year_quarter,
    d.season,
    COUNT(f.transaction_id)       AS orders,
    SUM(f.quantity)               AS units_sold,
    ROUND(SUM(f.total_amount), 2) AS revenue,
    ROUND(AVG(f.total_amount), 2) AS aov
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year_quarter, d.season
ORDER BY d.year_quarter, revenue DESC;
