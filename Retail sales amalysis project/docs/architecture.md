# System & Data Architecture

## Overview

This project follows an enterprise **Medallion + Star Schema** analytics architecture:

```mermaid
flowchart LR
    A["Raw CSV (data/raw)"] --> B["Extract & Schema Check (src/etl/extract.py)"]
    B --> C["Transform, DQ Gates & Feature Engineering (src/etl/transform.py)"]
    C --> D["Clean Flat Table (data/processed/retail_sales_clean.csv)"]
    C --> E["DQ Audit JSON (data/processed/data_quality_report.json)"]
    C --> F["SQLite Star Schema DW (data/processed/retail_analytics.db)"]
    F --> G["SQL KPI Queries (sql/02_business_kpis.sql)"]
    F --> H["KPI Engine & Charts (src/analytics/)"]
    F --> I["Flask BI Dashboard (dashboard/app.py)"]
```

## Architectural Layers

1. **Raw Layer (`data/raw/`)**: Immutable copy of source operational CSV data.
2. **ETL & Quality Gate (`src/etl/`)**:
   - Validates column contract, data types, positive quantities/prices, age bounds, and arithmetic reconciliation (`quantity * unit_price == total_amount`).
   - Fails fast if any mandatory quality assertion fails, emitting `data_quality_report.json`.
   - Engineers calendar, demographic (`age_group`), pricing (`price_tier`), and basket (`basket_size_tier`) dimensions.
3. **Analytical Warehouse (`data/processed/retail_analytics.db`)**:
   - Modeled as a Star Schema (`dim_date`, `dim_customer`, `dim_product`, `fact_sales`) with indexed foreign keys and BI views (`vw_sales_analytics`, `vw_monthly_kpis`).
4. **Analytics & Reporting (`src/analytics/`, `reports/`)**:
   - Computes standardized KPIs in `kpi_summary.json` and renders executive charts in `reports/figures/`.
5. **Interactive BI Layer (`dashboard/`)**:
   - Flask REST API (`/api/filters`, `/api/analytics`, `/api/export`) backed by parameterized SQL queries against `vw_sales_analytics`, paired with an interactive frontend dashboard.
