# Retail Sales Data Analytics Project

An end-to-end, production-structured **Retail Sales Analytics** platform built with company-standard engineering practices: automated ETL with data quality gates, a Star Schema SQLite data warehouse, production SQL KPI queries, statistical visualizations, an interactive Flask BI dashboard, and automated unit/integration tests.

---

## Project Structure

```text
├── config/
│   └── settings.py                  # Centralized paths, schemas & business segmentation rules
├── data/
│   ├── raw/                         # Immutable source CSV
│   ├── processed/                   # Clean CSV, DQ audit JSON, SQLite Star Schema DW
│   └── powerbi/                     # Exported Star Schema CSVs (fact_sales, dim_date, dim_customer, dim_product)
├── powerbi/
│   ├── POWER_BI_BUILD_GUIDE.md      # 3-page Power BI Desktop blueprint & relationships
│   ├── dax_measures.dax             # Enterprise DAX measures library
│   ├── power_query_m.pq             # Power Query M ingestion scripts
│   └── retail_corporate_theme.json  # Importable Power BI corporate color & card theme
├── sql/
│   ├── 01_schema_ddl.sql            # Star Schema DDL (dim_date, dim_customer, dim_product, fact_sales + views)
│   └── 02_business_kpis.sql         # Executive KPI, MoM growth, demographic & seasonality SQL queries
├── src/
│   ├── etl/                         # Modular Extract, Transform (+DQ checks), Load
│   ├── analytics/                   # KPI engine & Matplotlib executive visualizations
│   └── run_pipeline.py              # Single-command end-to-end orchestrator
├── dashboard/
│   ├── app.py                       # Flask REST API + interactive BI web dashboard
│   ├── templates/index.html
│   └── static/
├── reports/
│   ├── executive_summary.md         # Executive insights & strategic recommendations
│   ├── kpi_summary.json             # Strict JSON KPI snapshot
│   └── figures/                     # High-DPI PNG charts
├── tests/
│   ├── test_etl.py                  # ETL & Star Schema integrity tests
│   └── test_analytics.py            # KPI reconciliation & Flask API endpoint tests
└── docs/
    ├── architecture.md              # Medallion + Star Schema architecture
    └── data_dictionary.md           # Full schema & feature definitions
```

---

## Quickstart

### 1. Run the End-to-End Analytics Pipeline
Builds the clean dataset, runs 8 automated data-quality assertions, loads the SQLite Star Schema warehouse, computes KPIs, and generates all charts:

```powershell
python src/run_pipeline.py
```

### 2. Launch the Interactive BI Dashboard
Starts the local Flask BI server on `http://127.0.0.1:5050`:

```powershell
python dashboard/app.py
```

Features:
- Multi-dimensional filters (Category, Gender, Age Group, Price Tier, Date Range)
- Live KPI cards & interactive Canvas charts with hover tooltips
- Filtered transaction table & one-click CSV export (`/api/export`)

### 3. Run the Automated Test Suite

```powershell
python -m unittest discover -s tests -v
```

---

## Key Business Highlights (FY 2023 Snapshot)

- **Total Revenue:** \$456,000 across **1,000 transactions** (2,514 units; **\$456.00 AOV**).
- **88/40 Pareto Mix:** Premium items (> \$100) represent **39.6%** of orders yet drive **88.36% of total revenue** (\$402,900).
- **Category Balance:** Electronics (**\$156,905**, 34.41%), Clothing (**\$155,580**, 34.12%), and Beauty (**\$143,515**, 31.47%, highest AOV at \$467.48).
- **Peak Timing:** May 2023 (\$53,150) and October 2023 (\$46,580) lead monthly revenue; Saturday (\$78,815) is the top day of the week.

See [reports/executive_summary.md](reports/executive_summary.md) for the complete analysis and recommendations.
