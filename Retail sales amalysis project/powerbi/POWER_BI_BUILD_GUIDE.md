# Power BI Desktop Dashboard Build Guide

> **Note:** Power BI Desktop (`.pbix`) is a proprietary Windows desktop binary format and Power BI Desktop is not installed on this machine, so this repository provides the **complete Star Schema CSV data layer**, **Corporate Theme JSON**, **Power Query M scripts**, **DAX Measures library**, and this **3-page blueprint** to assemble the `.pbix` cleanly in Power BI Desktop.

---

## Step 1: Load the Star Schema Data Model

1. Open **Power BI Desktop** -> **Get Data** -> **Text/CSV** (or paste from [power_query_m.pq](power_query_m.pq) in **Blank Query -> Advanced Editor**).
2. Load all 4 files from `data/powerbi/`:
   - `dim_date.csv`
   - `dim_customer.csv`
   - `dim_product.csv`
   - `fact_sales.csv`
3. In **Model View**, verify the **Star Schema** `1 -> *` (Single-direction) relationships:

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : "date_key"
    dim_customer ||--o{ fact_sales : "customer_key"
    dim_product ||--o{ fact_sales : "product_key"
```

4. In **Table View**, select `dim_date` -> **Mark as date table** using `dim_date[full_date]`.
5. Set **Sort by Column**:
   - `dim_date[month_name]` -> sort by `dim_date[month]`
   - `dim_date[day_name]` -> sort by `dim_date[day_of_week]`

---

## Step 2: Apply Corporate Theme & Add DAX Measures

1. Go to **View -> Themes -> Browse for themes** and select [retail_corporate_theme.json](retail_corporate_theme.json).
2. Go to **Home -> Enter Data**, create an empty table named `_Measures`, and add the measures from [dax_measures.dax](dax_measures.dax). Format currency measures as `$#,##0` and percentages as `0.0%`.

---

## Step 3: Build the 3-Page Executive Report

### Page 1: Executive Overview
- **Top Slicer Bar:** `dim_date[year_month]`, `dim_product[product_category]`, `dim_product[price_tier]`, `dim_customer[gender]`, `dim_customer[age_group]`
- **KPI Cards Row (5 cards):**
  1. `Total Revenue` (\$456,000)
  2. `Total Orders` (1,000)
  3. `Average Order Value (AOV)` (\$456)
  4. `Total Units Sold` (2,514)
  5. `Premium Revenue Share %` (88.4%)
- **Visual 1 (Line & Clustered Column Chart):** Axis = `dim_date[year_month]`, Column Y = `Total Revenue`, Line Y = `MoM Revenue Growth %`
- **Visual 2 (Clustered Bar Chart):** Y-axis = `dim_product[product_category]`, X-axis = `Total Revenue`, Legend = `dim_customer[gender]`
- **Visual 3 (Donut Chart):** Legend = `dim_product[price_tier]`, Values = `Total Revenue` & `Total Orders` (Tooltip)
- **Visual 4 (Clustered Column Chart):** X-axis = `dim_date[season]`, Y-axis = `Total Revenue`

### Page 2: Customer & Demographic Deep-Dive
- **Matrix Visual (Heatmap):** Rows = `dim_customer[age_group]`, Columns = `dim_customer[gender]`, Values = `Total Revenue`, `Total Orders`, `Average Order Value (AOV)` (turn on Background Color conditional formatting on `Total Revenue`)
- **Clustered Column Chart:** X-axis = `dim_date[day_name]`, Y-axis = `Total Revenue` (highlight `is_weekend = 1`)
- **Stacked Bar Chart:** Y-axis = `dim_customer[age_group]`, X-axis = `Total Revenue`, Legend = `dim_product[product_category]`

### Page 3: Product, Pricing & Transaction Explorer
- **Scatter / Pareto Table:** Rows = `dim_product[product_category]` & `dim_product[unit_price]`, Values = `Total Orders`, `Total Units Sold`, `Total Revenue`, `Category Revenue Share %`
- **Detail Table:** `fact_sales[transaction_id]`, `dim_date[full_date]`, `dim_customer[customer_id]`, `dim_customer[gender]`, `dim_customer[age_group]`, `dim_product[product_category]`, `dim_product[price_tier]`, `fact_sales[quantity]`, `fact_sales[unit_price]`, `fact_sales[total_amount]`
