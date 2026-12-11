"""Flask BI Dashboard API and Web Application backed by the SQLite Star Schema DW."""

import csv
import io
import sqlite3
import sys
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, render_template, request
from flask_cors import CORS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import SQLITE_DB_PATH


def create_app(db_path: Path | None = None) -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    CORS(app)
    app.config["DB_PATH"] = Path(db_path) if db_path else SQLITE_DB_PATH

    def get_conn() -> sqlite3.Connection:
        conn = sqlite3.connect(app.config["DB_PATH"])
        conn.row_factory = sqlite3.Row
        return conn

    def build_where_clause(args: dict[str, str]) -> tuple[str, list[Any]]:
        clauses: list[str] = []
        params: list[Any] = []

        if args.get("category") and args["category"] != "All":
            clauses.append("product_category = ?")
            params.append(args["category"])
        if args.get("gender") and args["gender"] != "All":
            clauses.append("gender = ?")
            params.append(args["gender"])
        if args.get("age_group") and args["age_group"] != "All":
            clauses.append("age_group = ?")
            params.append(args["age_group"])
        if args.get("price_tier") and args["price_tier"] != "All":
            clauses.append("price_tier = ?")
            params.append(args["price_tier"])
        if args.get("start_date"):
            clauses.append("transaction_date >= ?")
            params.append(args["start_date"])
        if args.get("end_date"):
            clauses.append("transaction_date <= ?")
            params.append(args["end_date"])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return where_sql, params

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/health")
    def health():
        conn = get_conn()
        try:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM fact_sales").fetchone()
            return jsonify({"status": "ok", "fact_sales_rows": row["cnt"]})
        finally:
            conn.close()

    @app.route("/api/filters")
    def get_filters():
        conn = get_conn()
        try:
            categories = [
                r["product_category"]
                for r in conn.execute(
                    "SELECT DISTINCT product_category FROM dim_product ORDER BY product_category"
                )
            ]
            genders = [
                r["gender"]
                for r in conn.execute("SELECT DISTINCT gender FROM dim_customer ORDER BY gender")
            ]
            age_groups = [
                r["age_group"]
                for r in conn.execute(
                    "SELECT DISTINCT age_group FROM dim_customer ORDER BY age_group"
                )
            ]
            price_tiers = [
                r["price_tier"]
                for r in conn.execute(
                    "SELECT DISTINCT price_tier FROM dim_product ORDER BY price_tier"
                )
            ]
            bounds = conn.execute(
                "SELECT MIN(full_date) AS min_date, MAX(full_date) AS max_date FROM dim_date"
            ).fetchone()
            return jsonify(
                {
                    "categories": categories,
                    "genders": genders,
                    "age_groups": age_groups,
                    "price_tiers": price_tiers,
                    "min_date": bounds["min_date"],
                    "max_date": bounds["max_date"],
                }
            )
        finally:
            conn.close()

    @app.route("/api/analytics")
    def get_analytics():
        where_sql, params = build_where_clause(request.args)
        conn = get_conn()
        try:
            headline = dict(
                conn.execute(
                    f"""
                    SELECT
                        COUNT(transaction_id) AS total_orders,
                        COALESCE(SUM(quantity), 0) AS total_units,
                        ROUND(COALESCE(SUM(total_amount), 0), 2) AS total_revenue,
                        ROUND(COALESCE(AVG(total_amount), 0), 2) AS avg_order_value,
                        ROUND(COALESCE(AVG(quantity), 0), 2) AS avg_basket_size
                    FROM vw_sales_analytics
                    {where_sql}
                    """,
                    params,
                ).fetchone()
            )

            monthly = [
                dict(r)
                for r in conn.execute(
                    f"""
                    WITH m AS (
                        SELECT
                            year_month,
                            COUNT(transaction_id) AS orders,
                            SUM(quantity) AS units_sold,
                            ROUND(SUM(total_amount), 2) AS revenue,
                            ROUND(AVG(total_amount), 2) AS aov
                        FROM vw_sales_analytics
                        {where_sql}
                        GROUP BY year_month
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
                    FROM m
                    ORDER BY year_month
                    """,
                    params,
                )
            ]

            by_category = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        product_category,
                        COUNT(transaction_id) AS orders,
                        SUM(quantity) AS units_sold,
                        ROUND(SUM(total_amount), 2) AS revenue,
                        ROUND(AVG(total_amount), 2) AS aov
                    FROM vw_sales_analytics
                    {where_sql}
                    GROUP BY product_category
                    ORDER BY revenue DESC
                    """,
                    params,
                )
            ]

            by_price_tier = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        price_tier,
                        COUNT(transaction_id) AS orders,
                        ROUND(SUM(total_amount), 2) AS revenue,
                        ROUND(AVG(total_amount), 2) AS aov
                    FROM vw_sales_analytics
                    {where_sql}
                    GROUP BY price_tier
                    ORDER BY revenue DESC
                    """,
                    params,
                )
            ]

            by_demographic = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        age_group,
                        gender,
                        COUNT(transaction_id) AS orders,
                        ROUND(SUM(total_amount), 2) AS revenue
                    FROM vw_sales_analytics
                    {where_sql}
                    GROUP BY age_group, gender
                    ORDER BY age_group, gender
                    """,
                    params,
                )
            ]

            by_dow = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        day_name,
                        is_weekend,
                        COUNT(transaction_id) AS orders,
                        ROUND(SUM(total_amount), 2) AS revenue
                    FROM vw_sales_analytics v
                    {where_sql}
                    GROUP BY day_name, is_weekend
                    ORDER BY CASE day_name
                        WHEN 'Monday' THEN 1
                        WHEN 'Tuesday' THEN 2
                        WHEN 'Wednesday' THEN 3
                        WHEN 'Thursday' THEN 4
                        WHEN 'Friday' THEN 5
                        WHEN 'Saturday' THEN 6
                        WHEN 'Sunday' THEN 7
                    END
                    """,
                    params,
                )
            ]

            by_season = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        season,
                        COUNT(transaction_id) AS orders,
                        SUM(quantity) AS units_sold,
                        ROUND(SUM(total_amount), 2) AS revenue,
                        ROUND(AVG(total_amount), 2) AS aov
                    FROM vw_sales_analytics
                    {where_sql}
                    GROUP BY season
                    ORDER BY CASE season
                        WHEN 'Winter' THEN 1
                        WHEN 'Spring' THEN 2
                        WHEN 'Summer' THEN 3
                        WHEN 'Fall' THEN 4
                    END
                    """,
                    params,
                )
            ]

            transactions = [
                dict(r)
                for r in conn.execute(
                    f"""
                    SELECT
                        transaction_id,
                        transaction_date,
                        customer_id,
                        gender,
                        age,
                        age_group,
                        product_category,
                        price_tier,
                        quantity,
                        unit_price,
                        total_amount
                    FROM vw_sales_analytics
                    {where_sql}
                    ORDER BY transaction_date DESC, transaction_id DESC
                    LIMIT 50
                    """,
                    params,
                )
            ]

            return jsonify(
                {
                    "headline": headline,
                    "monthly_trend": monthly,
                    "by_category": by_category,
                    "by_price_tier": by_price_tier,
                    "by_demographic": by_demographic,
                    "by_day_of_week": by_dow,
                    "by_season": by_season,
                    "transactions": transactions,
                }
            )
        finally:
            conn.close()

    @app.route("/api/export")
    def export_csv():
        where_sql, params = build_where_clause(request.args)
        conn = get_conn()
        try:
            rows = conn.execute(
                f"""
                SELECT
                    transaction_id,
                    transaction_date,
                    customer_id,
                    gender,
                    age,
                    age_group,
                    product_category,
                    price_tier,
                    quantity,
                    unit_price,
                    total_amount
                FROM vw_sales_analytics
                {where_sql}
                ORDER BY transaction_date DESC, transaction_id DESC
                """,
                params,
            ).fetchall()

            output = io.StringIO()
            writer = csv.writer(output)
            if rows:
                writer.writerow(rows[0].keys())
                for row in rows:
                    writer.writerow(tuple(row))
            else:
                writer.writerow(
                    [
                        "transaction_id",
                        "transaction_date",
                        "customer_id",
                        "gender",
                        "age",
                        "age_group",
                        "product_category",
                        "price_tier",
                        "quantity",
                        "unit_price",
                        "total_amount",
                    ]
                )

            return Response(
                output.getvalue(),
                mimetype="text/csv",
                headers={
                    "Content-Disposition": "attachment; filename=retail_sales_filtered.csv"
                },
            )
        finally:
            conn.close()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5050, debug=False)
