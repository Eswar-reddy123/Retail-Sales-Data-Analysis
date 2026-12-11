"""Tests for KPI analytics engine and Flask BI Dashboard API."""

import json
import unittest

from config.settings import KPI_SUMMARY_PATH, SQLITE_DB_PATH
from dashboard.app import create_app
from src.analytics.kpi_engine import compute_all_kpis


class TestAnalyticsAndDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kpis = compute_all_kpis(db_path=SQLITE_DB_PATH, output_path=KPI_SUMMARY_PATH)
        cls.app = create_app(db_path=SQLITE_DB_PATH)
        cls.client = cls.app.test_client()

    def test_headline_kpis_reconcile(self):
        h = self.kpis["headline"]
        self.assertEqual(h["total_transactions"], 1000)
        self.assertEqual(h["unique_customers"], 1000)
        self.assertEqual(h["total_units_sold"], 2514)
        self.assertAlmostEqual(h["total_revenue"], 456000.0)

    def test_kpi_json_is_strict_rfc_compliant(self):
        raw = KPI_SUMMARY_PATH.read_text(encoding="utf-8")
        # Raises ValueError if NaN or Infinity is present
        parsed = json.loads(raw, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
        self.assertIsNone(parsed["monthly_trend"][0]["mom_growth_pct"])

    def test_dashboard_index_and_health(self):
        res_home = self.client.get("/")
        self.assertEqual(res_home.status_code, 200)
        self.assertIn(b"Retail Sales Performance Dashboard", res_home.data)

        res_health = self.client.get("/api/health")
        self.assertEqual(res_health.status_code, 200)
        self.assertEqual(res_health.get_json()["fact_sales_rows"], 1000)

    def test_filters_and_analytics_endpoints(self):
        res_filters = self.client.get("/api/filters")
        self.assertEqual(res_filters.status_code, 200)
        filters = res_filters.get_json()
        self.assertCountEqual(filters["categories"], ["Beauty", "Clothing", "Electronics"])

        res_all = self.client.get("/api/analytics")
        self.assertEqual(res_all.status_code, 200)
        payload = res_all.get_json()
        self.assertEqual(payload["headline"]["total_orders"], 1000)
        self.assertEqual(len(payload["by_season"]), 4)
        self.assertIn("mom_growth_pct", payload["monthly_trend"][0])

        res_elec = self.client.get("/api/analytics?category=Electronics&price_tier=Premium")
        self.assertEqual(res_elec.status_code, 200)
        data_elec = res_elec.get_json()
        self.assertGreater(data_elec["headline"]["total_orders"], 0)
        self.assertLess(data_elec["headline"]["total_orders"], 342)

    def test_export_csv_endpoint(self):
        res = self.client.get("/api/export?category=Beauty")
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/csv", res.content_type)
        lines = res.data.decode("utf-8").strip().splitlines()
        # Header + 307 Beauty transactions
        self.assertEqual(len(lines), 308)


if __name__ == "__main__":
    unittest.main()
