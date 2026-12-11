"""Extract step: loads raw retail sales data and validates source schema."""

import logging
from pathlib import Path
import pandas as pd

from config.settings import EXPECTED_COLUMNS, FALLBACK_RAW_PATH, RAW_DATA_PATH

logger = logging.getLogger(__name__)


def extract_raw_data(source_path: Path | None = None) -> pd.DataFrame:
    """Read raw CSV data and validate the expected column contract.

    Args:
        source_path: Optional explicit path to the raw CSV file.

    Returns:
        Raw pandas DataFrame.

    Raises:
        FileNotFoundError: If no source CSV file exists.
        ValueError: If the dataset is empty or missing expected columns.
    """
    if source_path is None:
        source_path = RAW_DATA_PATH if RAW_DATA_PATH.exists() else FALLBACK_RAW_PATH

    if not source_path.exists():
        raise FileNotFoundError(f"Raw dataset not found at {source_path}")

    logger.info("Extracting raw data from %s", source_path)
    df = pd.read_csv(source_path)

    if df.empty:
        raise ValueError("Extracted dataset is empty.")

    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns: {missing_cols}")

    logger.info("Extracted %d rows and %d columns.", len(df), len(df.columns))
    return df
