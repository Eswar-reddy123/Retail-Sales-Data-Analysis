"""Centralized configuration for the Retail Sales Analytics project."""

from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data paths (Medallion architecture: raw -> processed)
DATA_DIR = BASE_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "retail_sales_dataset.csv"
FALLBACK_RAW_PATH = BASE_DIR / "retail_sales_dataset.csv"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
POWERBI_DATA_DIR = DATA_DIR / "powerbi"
CLEAN_DATA_PATH = PROCESSED_DATA_DIR / "retail_sales_clean.csv"
DQ_REPORT_PATH = PROCESSED_DATA_DIR / "data_quality_report.json"
SQLITE_DB_PATH = PROCESSED_DATA_DIR / "retail_analytics.db"

# SQL & Reports paths
SQL_DIR = BASE_DIR / "sql"
SCHEMA_SQL_PATH = SQL_DIR / "01_schema_ddl.sql"
KPI_SQL_PATH = SQL_DIR / "02_business_kpis.sql"

REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
KPI_SUMMARY_PATH = REPORTS_DIR / "kpi_summary.json"
EXECUTIVE_SUMMARY_PATH = REPORTS_DIR / "executive_summary.md"

# Expected raw schema
EXPECTED_COLUMNS = [
    "Transaction ID",
    "Date",
    "Customer ID",
    "Gender",
    "Age",
    "Product Category",
    "Quantity",
    "Price per Unit",
    "Total Amount",
]

# Standardized column mapping (snake_case for warehouse & Python)
COLUMN_RENAME_MAP = {
    "Transaction ID": "transaction_id",
    "Date": "transaction_date",
    "Customer ID": "customer_id",
    "Gender": "gender",
    "Age": "age",
    "Product Category": "product_category",
    "Quantity": "quantity",
    "Price per Unit": "unit_price",
    "Total Amount": "total_amount",
}

# Business segmentation rules
AGE_BINS = [17, 25, 35, 45, 55, 100]
AGE_LABELS = ["18-25", "26-35", "36-45", "46-55", "56+"]

PRICE_TIER_THRESHOLD = 100  # <= 100: Value/Standard, > 100: Premium

# Corporate chart color palette
PALETTE = {
    "primary": "#1E3A8A",
    "secondary": "#0EA5E9",
    "accent": "#F59E0B",
    "success": "#10B981",
    "danger": "#EF4444",
    "neutral": "#64748B",
    "categories": {
        "Electronics": "#1E3A8A",
        "Clothing": "#0EA5E9",
        "Beauty": "#F59E0B",
    },
    "genders": {
        "Female": "#0EA5E9",
        "Male": "#1E3A8A",
    },
}
