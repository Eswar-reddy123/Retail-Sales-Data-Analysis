"""Load step: writes clean CSV, DQ report, and Star Schema SQLite data warehouse."""

import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from config.settings import (
    CLEAN_DATA_PATH,
    DQ_REPORT_PATH,
    PROCESSED_DATA_DIR,
    SCHEMA_SQL_PATH,
    SQLITE_DB_PATH,
)

logger = logging.getLogger(__name__)


def load_outputs(
    df: pd.DataFrame,
    dq_report: dict[str, Any],
    clean_csv_path: Path = CLEAN_DATA_PATH,
    dq_report_path: Path = DQ_REPORT_PATH,
    db_path: Path = SQLITE_DB_PATH,
    schema_sql_path: Path = SCHEMA_SQL_PATH,
) -> dict[str, int]:
    """Persist processed dataset, data quality report, and SQLite Star Schema DW.

    Returns:
        Dictionary of table row counts loaded into the warehouse.
    """
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    clean_csv_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Clean CSV export
    export_df = df.copy()
    export_df["transaction_date"] = export_df["full_date"]
    export_df.to_csv(clean_csv_path, index=False)
    logger.info("Saved clean dataset to %s", clean_csv_path)

    # 2. Data quality audit report
    with open(dq_report_path, "w", encoding="utf-8") as f:
        json.dump(dq_report, f, indent=2)
    logger.info("Saved data quality report to %s", dq_report_path)

    # 3. Build Star Schema SQLite Data Warehouse
    schema_sql = schema_sql_path.read_text(encoding="utf-8")
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)

        # Populate dim_date
        dim_date = (
            df[
                [
                    "date_key",
                    "full_date",
                    "year",
                    "quarter",
                    "year_quarter",
                    "month",
                    "month_name",
                    "year_month",
                    "day_of_month",
                    "day_of_week",
                    "day_name",
                    "is_weekend",
                    "season",
                ]
            ]
            .drop_duplicates(subset=["date_key"])
            .sort_values("date_key")
        )
        dim_date.to_sql("dim_date", conn, if_exists="append", index=False)

        # Populate dim_customer
        dim_customer = (
            df[["customer_id", "gender", "age", "age_group"]]
            .drop_duplicates(subset=["customer_id"])
            .sort_values("customer_id")
        )
        dim_customer.to_sql("dim_customer", conn, if_exists="append", index=False)

        # Populate dim_product
        dim_product = (
            df[["product_category", "unit_price", "price_tier"]]
            .drop_duplicates(subset=["product_category", "unit_price"])
            .sort_values(["product_category", "unit_price"])
        )
        dim_product.to_sql("dim_product", conn, if_exists="append", index=False)

        # Lookup surrogate keys for fact_sales
        cust_map = pd.read_sql("SELECT customer_key, customer_id FROM dim_customer", conn)
        prod_map = pd.read_sql(
            "SELECT product_key, product_category, unit_price FROM dim_product", conn
        )

        fact_df = df.merge(cust_map, on="customer_id", how="left").merge(
            prod_map, on=["product_category", "unit_price"], how="left"
        )

        if fact_df["customer_key"].isna().any() or fact_df["product_key"].isna().any():
            raise ValueError("Surrogate key lookup failed during fact_sales load.")

        fact_sales = fact_df[
            [
                "transaction_id",
                "date_key",
                "customer_key",
                "product_key",
                "quantity",
                "unit_price",
                "total_amount",
                "basket_size_tier",
            ]
        ]
        fact_sales.to_sql("fact_sales", conn, if_exists="append", index=False)
        conn.commit()

        counts = {
            "dim_date": int(conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0]),
            "dim_customer": int(conn.execute("SELECT COUNT(*) FROM dim_customer").fetchone()[0]),
            "dim_product": int(conn.execute("SELECT COUNT(*) FROM dim_product").fetchone()[0]),
            "fact_sales": int(conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]),
        }
    finally:
        conn.close()

    logger.info("Loaded SQLite DW at %s: %s", db_path, counts)
    return counts
