"""KPI & statistical analytics engine querying the Star Schema SQLite warehouse."""

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from config.settings import KPI_SUMMARY_PATH, SQLITE_DB_PATH

logger = logging.getLogger(__name__)


def _query_df(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn, params=params)


def compute_all_kpis(
    db_path: Path = SQLITE_DB_PATH,
    output_path: Path | None = KPI_SUMMARY_PATH,
) -> dict[str, Any]:
    """Compute executive KPIs and breakdowns directly from the Star Schema DW."""
    conn = sqlite3.connect(db_path)
    try:
        headline_df = _query_df(
            conn,
            """
            SELECT
                COUNT(transaction_id)        AS total_transactions,
                COUNT(DISTINCT customer_key) AS unique_customers,
                SUM(quantity)                AS total_units_sold,
                ROUND(SUM(total_amount), 2)  AS total_revenue,
                ROUND(AVG(total_amount), 2)  AS avg_order_value,
                ROUND(AVG(quantity), 2)      AS avg_basket_size,
                MIN(d.full_date)             AS min_date,
                MAX(d.full_date)             AS max_date
            FROM fact_sales f
            JOIN dim_date d ON f.date_key = d.date_key
            """,
        )

        monthly_df = _query_df(
            conn,
            """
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
                ROUND(
                    (revenue - LAG(revenue) OVER (ORDER BY year_month)) * 100.0
                    / NULLIF(LAG(revenue) OVER (ORDER BY year_month), 0),
                    2
                ) AS mom_growth_pct
            FROM monthly
            ORDER BY year_month
            """,
        )

        category_df = _query_df(
            conn,
            """
            SELECT
                p.product_category,
                COUNT(f.transaction_id)       AS orders,
                SUM(f.quantity)               AS units_sold,
                ROUND(SUM(f.total_amount), 2) AS revenue,
                ROUND(SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM fact_sales), 2) AS revenue_share_pct,
                ROUND(AVG(f.total_amount), 2) AS aov
            FROM fact_sales f
            JOIN dim_product p ON f.product_key = p.product_key
            GROUP BY p.product_category
            ORDER BY revenue DESC
            """,
        )

        price_tier_df = _query_df(
            conn,
            """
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
            ORDER BY revenue DESC
            """,
        )

        demographic_df = _query_df(
            conn,
            """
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
            ORDER BY c.age_group, c.gender
            """,
        )

        gender_category_df = _query_df(
            conn,
            """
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
            ORDER BY c.gender, revenue DESC
            """,
        )

        dow_df = _query_df(
            conn,
            """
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
            ORDER BY d.day_of_week
            """,
        )

        season_df = _query_df(
            conn,
            """
            SELECT
                d.season,
                COUNT(f.transaction_id)       AS orders,
                SUM(f.quantity)               AS units_sold,
                ROUND(SUM(f.total_amount), 2) AS revenue,
                ROUND(AVG(f.total_amount), 2) AS aov
            FROM fact_sales f
            JOIN dim_date d ON f.date_key = d.date_key
            GROUP BY d.season
            ORDER BY revenue DESC
            """,
        )
    finally:
        conn.close()

    # Replace NaN in mom_growth_pct with None for strict JSON serialization
    monthly_records = [
        {k: (None if pd.isna(v) else v) for k, v in row.items()}
        for row in monthly_df.to_dict(orient="records")
    ]

    summary = {
        "headline": headline_df.iloc[0].to_dict(),
        "monthly_trend": monthly_records,
        "by_category": category_df.to_dict(orient="records"),
        "by_price_tier": price_tier_df.to_dict(orient="records"),
        "by_demographic": demographic_df.to_dict(orient="records"),
        "by_gender_category": gender_category_df.to_dict(orient="records"),
        "by_day_of_week": dow_df.to_dict(orient="records"),
        "by_season": season_df.to_dict(orient="records"),
    }

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        logger.info("Saved KPI summary to %s", output_path)

    return summary
