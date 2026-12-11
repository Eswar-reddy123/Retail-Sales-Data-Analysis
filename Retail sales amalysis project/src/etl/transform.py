"""Transform step: data cleaning, quality validation, and feature engineering."""

import logging
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from config.settings import (
    AGE_BINS,
    AGE_LABELS,
    COLUMN_RENAME_MAP,
    PRICE_TIER_THRESHOLD,
)

logger = logging.getLogger(__name__)


def _assign_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Fall"


def _assign_basket_tier(quantity: int) -> str:
    if quantity == 1:
        return "Single"
    if quantity <= 3:
        return "Multi"
    return "Bulk"


def run_data_quality_checks(df: pd.DataFrame) -> dict[str, Any]:
    """Execute automated data quality assertions on standardized dataframe."""
    null_counts = {col: int(cnt) for col, cnt in df.isnull().sum().items()}
    total_nulls = sum(null_counts.values())
    duplicate_tx = int(df["transaction_id"].duplicated().sum())
    invalid_dates = int(df["transaction_date"].isna().sum())
    invalid_ages = int(((df["age"] < 18) | (df["age"] > 100)).sum())
    non_positive_qty = int((df["quantity"] <= 0).sum())
    non_positive_price = int((df["unit_price"] <= 0).sum())
    amount_mismatch = int(
        ((df["quantity"] * df["unit_price"] - df["total_amount"]).abs() > 1e-6).sum()
    )
    invalid_gender = int((~df["gender"].isin(["Male", "Female"])).sum())

    checks = [
        {"name": "no_missing_values", "passed": total_nulls == 0, "metric": total_nulls},
        {"name": "unique_transaction_id", "passed": duplicate_tx == 0, "metric": duplicate_tx},
        {"name": "valid_dates", "passed": invalid_dates == 0, "metric": invalid_dates},
        {"name": "valid_age_range_18_100", "passed": invalid_ages == 0, "metric": invalid_ages},
        {"name": "positive_quantity", "passed": non_positive_qty == 0, "metric": non_positive_qty},
        {"name": "positive_unit_price", "passed": non_positive_price == 0, "metric": non_positive_price},
        {"name": "amount_reconciliation", "passed": amount_mismatch == 0, "metric": amount_mismatch},
        {"name": "valid_gender_values", "passed": invalid_gender == 0, "metric": invalid_gender},
    ]

    all_passed = all(c["passed"] for c in checks)
    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "row_count": int(len(df)),
        "all_passed": all_passed,
        "checks": checks,
    }


def transform_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean, validate, and enrich raw retail transactions.

    Args:
        raw_df: Raw DataFrame from extract step.

    Returns:
        Tuple of (transformed DataFrame, data quality report dict).

    Raises:
        ValueError: If any mandatory data quality check fails.
    """
    df = raw_df.copy()
    df = df.rename(columns=COLUMN_RENAME_MAP)

    # Trim string fields and standardize types
    for col in ("customer_id", "gender", "product_category"):
        df[col] = df[col].astype(str).str.strip()

    df["transaction_id"] = pd.to_numeric(df["transaction_id"], errors="raise").astype(int)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], format="%Y-%m-%d", errors="coerce")
    df["age"] = pd.to_numeric(df["age"], errors="raise").astype(int)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="raise").astype(int)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="raise").astype(float)
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="raise").astype(float)

    dq_report = run_data_quality_checks(df)
    if not dq_report["all_passed"]:
        failed = [c["name"] for c in dq_report["checks"] if not c["passed"]]
        raise ValueError(f"Data quality checks failed: {failed}")

    # Feature Engineering
    dt = df["transaction_date"]
    df["date_key"] = dt.dt.strftime("%Y%m%d").astype(int)
    df["full_date"] = dt.dt.strftime("%Y-%m-%d")
    df["year"] = dt.dt.year
    df["quarter"] = dt.dt.quarter
    df["year_quarter"] = df["year"].astype(str) + "-Q" + df["quarter"].astype(str)
    df["month"] = dt.dt.month
    df["month_name"] = dt.dt.strftime("%b")
    df["year_month"] = dt.dt.strftime("%Y-%m")
    df["day_of_month"] = dt.dt.day
    df["day_of_week"] = dt.dt.dayofweek
    df["day_name"] = dt.dt.strftime("%A")
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["season"] = df["month"].map(_assign_season)

    df["age_group"] = pd.cut(
        df["age"], bins=AGE_BINS, labels=AGE_LABELS, right=True
    ).astype(str)
    df["price_tier"] = df["unit_price"].apply(
        lambda p: "Premium" if p > PRICE_TIER_THRESHOLD else "Standard"
    )
    df["basket_size_tier"] = df["quantity"].apply(_assign_basket_tier)

    logger.info(
        "Transformed %d rows; all %d DQ checks passed.",
        len(df),
        len(dq_report["checks"]),
    )
    return df, dq_report
