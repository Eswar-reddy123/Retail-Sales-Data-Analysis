# Retail Sales Analytics — Executive Summary

**Reporting Period:** 2023-01-01 to 2024-01-01  
**Data Quality Status:** All 8 automated quality checks passed (1,000 / 1,000 records validated)

---

## 1. Headline KPIs

| Metric | Value |
| :--- | ---: |
| **Total Revenue** | **\$456,000** |
| **Total Transactions** | **1,000** |
| **Unique Customers** | **1,000** |
| **Total Units Sold** | **2,514** |
| **Average Order Value (AOV)** | **\$456.00** |
| **Average Basket Size** | **2.51 units** |

> **Data Scope Caveat:** The dataset covers all 12 months of 2023 plus 2 transactions on `2024-01-01` (\$1,530). Month-over-month comparisons for `2024-01` reflect a single partial day and should be excluded from full-month trend evaluations.

---

## 2. Key Analytical Findings

### A. Price Tier Pareto Concentration (88/40 Rule)
- **Premium SKUs (> \$100: \$300 & \$500 price points)** account for **39.6%** of orders (396 transactions) but generate **88.36% of total revenue (\$402,900)** with an AOV of **\$1,017.42**.
- **Standard SKUs (<= \$100: \$25, \$30, \$50 price points)** represent **60.4%** of order volume (604 transactions) yet contribute only **11.64% of revenue (\$53,100)** with an AOV of **\$87.91**.

![Price Tier Mix](figures/price_tier_mix.png)

### B. Balanced Category Revenue with Distinct Gender Preferences
- **Electronics** leads slightly at **\$156,905** (34.41% share, 342 orders, AOV \$458.79).
- **Clothing** follows closely at **\$155,580** (34.12% share, highest volume at 351 orders and 894 units).
- **Beauty** contributes **\$143,515** (31.47% share, 307 orders) while achieving the **highest category AOV (\$467.48)**.
- **Gender Mix:** Female shoppers generate **\$232,840** (51.06%, led by Clothing at \$81,275), while Male shoppers generate **\$223,160** (48.94%, led by Electronics at \$80,170). Notably, Male Beauty orders have the highest gender-category AOV (**\$487.13**).

![Category Performance](figures/category_performance.png)

### C. Seasonality & Monthly Volatility
- **Peak Months:** **May 2023 (\$53,150; 105 orders; +56.92% MoM)**, **October 2023 (\$46,580; 96 orders; +97.21% MoM)**, and **December 2023 (\$44,690; 91 orders; +27.98% MoM)**.
- **Trough Month:** **September 2023 (\$23,620; 65 orders; -36.09% MoM)**.
- **Seasonal Ranking:** Winter leads (**\$125,730**, AOV \$495.00), ahead of Spring (\$116,010), Summer (\$109,140), and Fall (\$105,120).

![Monthly Revenue Trend](figures/monthly_revenue_trend.png)

### D. Customer Demographics & Day-of-Week Patterns
- **Top Demographic Segments:** **46–55** leads total order volume (229 orders, \$100,690), while **Female 26–35** is the highest-revenue single segment (**\$55,115**, 107 orders, AOV \$515.09), followed by **Female 46–55** (**\$53,310**, 119 orders).
- **Day of Week:** **Saturday** is the strongest day (**\$78,815**, 150 orders, AOV \$525.43), whereas **Thursday** is the weakest (**\$53,835**, 123 orders).

![Demographic Heatmap](figures/demographic_heatmap.png)
![Day of Week Analysis](figures/day_of_week_analysis.png)

---

## 3. Strategic Business Recommendations

1. **Protect & Grow the Premium Tier (88% of Revenue):** Prioritize inventory availability, targeted VIP promotions, and warranty/bundle upsells for \$300–\$500 items, as even a 5% conversion lift in Premium orders outweighs a 30% lift in Standard orders.
2. **Lift Standard-Tier Basket Value via Cross-Sell Bundles:** Standard-tier orders have an AOV of \$87.91 across 604 transactions. Introduce "Buy 3+ / Free Shipping" thresholds or add-on bundles at checkout to raise units per order above 2.51.
3. **Counter September & Mid-Week Softness:** Launch targeted mid-week (Wednesday–Thursday) flash promos and early-Fall September campaigns aimed at 26–35 and 46–55 cohorts to smooth monthly revenue dips.
4. **Tailor Category Merchandising by Segment:** Highlight Clothing and Beauty bundles for Female 26–35 and 46–55 segments, while targeting Male shoppers with high-ticket Electronics and premium grooming/Beauty sets.
5. **Instrument Repeat Customer Tracking:** Currently all 1,000 Customer IDs appear once (1:1 transaction ratio). Ensure POS/CRM identity resolution persists across visits so future cohorts support true LTV, churn, and RFM retention modeling.
