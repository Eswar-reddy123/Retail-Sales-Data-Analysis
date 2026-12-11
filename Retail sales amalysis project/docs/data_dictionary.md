# Enterprise Data Dictionary

## 1. Raw Source (`data/raw/retail_sales_dataset.csv`)

| Raw Column | Type | Description |
| :--- | :--- | :--- |
| `Transaction ID` | Integer | Unique identifier for each retail sale |
| `Date` | Date (`YYYY-MM-DD`) | Transaction calendar date |
| `Customer ID` | String | Unique customer identifier |
| `Gender` | String | Customer gender (`Male` / `Female`) |
| `Age` | Integer | Customer age in years (18–64) |
| `Product Category` | String | Product line (`Beauty`, `Clothing`, `Electronics`) |
| `Quantity` | Integer | Units purchased in transaction (1–4) |
| `Price per Unit` | Numeric | Unit selling price (\$25, \$30, \$50, \$300, \$500) |
| `Total Amount` | Numeric | Transaction revenue (`Quantity * Price per Unit`) |

---

## 2. Star Schema Data Warehouse (`data/processed/retail_analytics.db`)

### `fact_sales`
| Column | Type | Key / Rule | Description |
| :--- | :--- | :--- | :--- |
| `transaction_id` | INTEGER | PK | Unique transaction ID |
| `date_key` | INTEGER | FK -> `dim_date` | Surrogate date key (`YYYYMMDD`) |
| `customer_key` | INTEGER | FK -> `dim_customer` | Surrogate customer key |
| `product_key` | INTEGER | FK -> `dim_product` | Surrogate product key |
| `quantity` | INTEGER | `> 0` | Units purchased |
| `unit_price` | REAL | `> 0` | Unit price (\$) |
| `total_amount` | REAL | `> 0` | Line total (\$) |
| `basket_size_tier` | TEXT | Derived | `Single` (1), `Multi` (2–3), `Bulk` (4+) |

### `dim_date`
| Column | Type | Description |
| :--- | :--- | :--- |
| `date_key` | INTEGER (PK) | `YYYYMMDD` integer key |
| `full_date` | TEXT | ISO date `YYYY-MM-DD` |
| `year`, `quarter`, `month` | INTEGER | Calendar numeric attributes |
| `year_quarter`, `year_month` | TEXT | Period labels (`2023-Q4`, `2023-11`) |
| `month_name`, `day_name` | TEXT | Short month & full weekday name |
| `day_of_week` | INTEGER | `0` = Monday ... `6` = Sunday |
| `is_weekend` | INTEGER | `1` for Saturday/Sunday, else `0` |
| `season` | TEXT | `Winter`, `Spring`, `Summer`, `Fall` |

### `dim_customer`
| Column | Type | Description |
| :--- | :--- | :--- |
| `customer_key` | INTEGER (PK) | Surrogate auto-increment key |
| `customer_id` | TEXT (UNIQUE) | Source customer ID |
| `gender` | TEXT | `Male` or `Female` |
| `age` | INTEGER | Age in years (18–120) |
| `age_group` | TEXT | `18-25`, `26-35`, `36-45`, `46-55`, `56+` |

### `dim_product`
| Column | Type | Description |
| :--- | :--- | :--- |
| `product_key` | INTEGER (PK) | Surrogate auto-increment key |
| `product_category` | TEXT | Category name |
| `unit_price` | REAL | SKU price point |
| `price_tier` | TEXT | `Standard` (<= \$100) or `Premium` (> \$100) |
