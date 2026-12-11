"""Export Star Schema dimension and fact tables as CSVs ready for Power BI Desktop."""

import logging
import sqlite3
from pathlib import Path

import pandas as pd

from config.settings import POWERBI_DATA_DIR, SQLITE_DB_PATH

logger = logging.getLogger(__name__)

STAR_SCHEMA_TABLES = ("dim_date", "dim_customer", "dim_product", "fact_sales")


def export_powerbi_tables(
    db_path: Path = SQLITE_DB_PATH,
    output_dir: Path = POWERBI_DATA_DIR,
) -> dict[str, int]:
    """Export Star Schema tables from SQLite DW into Power BI-ready CSV files.

    Returns:
        Mapping of table name to exported row count.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    counts: dict[str, int] = {}
    try:
        for table in STAR_SCHEMA_TABLES:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            out_path = output_dir / f"{table}.csv"
            df.to_csv(out_path, index=False)
            counts[table] = len(df)
            logger.info("Exported %s (%d rows) to %s", table, len(df), out_path)
    finally:
        conn.close()
    return counts
