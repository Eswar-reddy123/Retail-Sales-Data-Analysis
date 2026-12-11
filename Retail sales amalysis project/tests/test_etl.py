"""Unit and integration tests for the Retail Sales ETL pipeline."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from config.settings import BASE_DIR, SCHEMA_SQL_PATH
from src.etl.export_powerbi import export_powerbi_tables
from src.etl.extract import extract_raw_data
from src.etl.load import load_outputs
from src.etl.transform import transform_data


class TestRetailETL(unittest.TestCase):
    def test_extract_raw_data(self):
        df = extract_raw_data()
        self.assertEqual(len(df), 1000)
        self.assertIn("Transaction ID", df.columns)
        self.assertIn("Total Amount", df.columns)

    def test_transform_valid_data(self):
        raw_df = extract_raw_data()
        clean_df, dq = transform_data(raw_df)
        self.assertTrue(dq["all_passed"])
        self.assertEqual(dq["row_count"], 1000)
        for col in ("age_group", "price_tier", "basket_size_tier", "season", "is_weekend"):
            self.assertIn(col, clean_df.columns)
        self.assertSetEqual(set(clean_df["price_tier"].unique()), {"Standard", "Premium"})

    def test_transform_rejects_amount_mismatch(self):
        raw_df = extract_raw_data().head(5).copy()
        raw_df.loc[0, "Total Amount"] = 999999
        with self.assertRaises(ValueError):
            transform_data(raw_df)

    def test_transform_rejects_underage(self):
        raw_df = extract_raw_data().head(5).copy()
        raw_df.loc[0, "Age"] = 12
        with self.assertRaises(ValueError):
            transform_data(raw_df)

    def test_load_star_schema_integrity(self):
        raw_df = extract_raw_data()
        clean_df, dq = transform_data(raw_df)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            db_path = tmp_dir / "test_dw.db"
            counts = load_outputs(
                clean_df,
                dq,
                clean_csv_path=tmp_dir / "clean.csv",
                dq_report_path=tmp_dir / "dq.json",
                db_path=db_path,
                schema_sql_path=SCHEMA_SQL_PATH,
            )
            self.assertEqual(counts["fact_sales"], 1000)
            self.assertEqual(counts["dim_customer"], 1000)
            self.assertEqual(counts["dim_product"], 15)
            self.assertGreater(counts["dim_date"], 300)

            conn = sqlite3.connect(db_path)
            try:
                rev = conn.execute("SELECT SUM(total_amount) FROM vw_sales_analytics").fetchone()[0]
                self.assertAlmostEqual(rev, 456000.0)
            finally:
                conn.close()

            pbi_counts = export_powerbi_tables(db_path=db_path, output_dir=tmp_dir / "pbi")
            self.assertEqual(pbi_counts["fact_sales"], 1000)
            self.assertEqual(pbi_counts["dim_customer"], 1000)
            self.assertEqual(pbi_counts["dim_product"], 15)
            pbi_fact = pd.read_csv(tmp_dir / "pbi" / "fact_sales.csv")
            self.assertAlmostEqual(float(pbi_fact["total_amount"].sum()), 456000.0)

    def test_powerbi_theme_valid_json(self):
        import json

        theme_path = BASE_DIR / "powerbi" / "retail_corporate_theme.json"
        theme = json.loads(theme_path.read_text(encoding="utf-8"))
        self.assertIn("dataColors", theme)
        self.assertIn("visualStyles", theme)


if __name__ == "__main__":
    unittest.main()
