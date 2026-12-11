// ============================================================================
// Power Query M Scripts — Retail Sales Star Schema Ingestion
// Update `BaseFolder` below if your repository path differs.
// ============================================================================

// --- Query 1: dim_date ---
let
    BaseFolder = "D:\Retail sales amalysis project\data\powerbi\",
    Source = Csv.Document(File.Contents(BaseFolder & "dim_date.csv"), [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"date_key", Int64.Type},
        {"full_date", type date},
        {"year", Int64.Type},
        {"quarter", Int64.Type},
        {"year_quarter", type text},
        {"month", Int64.Type},
        {"month_name", type text},
        {"year_month", type text},
        {"day_of_month", Int64.Type},
        {"day_of_week", Int64.Type},
        {"day_name", type text},
        {"is_weekend", Int64.Type},
        {"season", type text}
    })
in
    Typed

// --- Query 2: dim_customer ---
let
    BaseFolder = "D:\Retail sales amalysis project\data\powerbi\",
    Source = Csv.Document(File.Contents(BaseFolder & "dim_customer.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"customer_key", Int64.Type},
        {"customer_id", type text},
        {"gender", type text},
        {"age", Int64.Type},
        {"age_group", type text}
    })
in
    Typed

// --- Query 3: dim_product ---
let
    BaseFolder = "D:\Retail sales amalysis project\data\powerbi\",
    Source = Csv.Document(File.Contents(BaseFolder & "dim_product.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"product_key", Int64.Type},
        {"product_category", type text},
        {"unit_price", Currency.Type},
        {"price_tier", type text}
    })
in
    Typed

// --- Query 4: fact_sales ---
let
    BaseFolder = "D:\Retail sales amalysis project\data\powerbi\",
    Source = Csv.Document(File.Contents(BaseFolder & "fact_sales.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"transaction_id", Int64.Type},
        {"date_key", Int64.Type},
        {"customer_key", Int64.Type},
        {"product_key", Int64.Type},
        {"quantity", Int64.Type},
        {"unit_price", Currency.Type},
        {"total_amount", Currency.Type},
        {"basket_size_tier", type text}
    })
in
    Typed
