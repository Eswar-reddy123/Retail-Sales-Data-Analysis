"""End-to-end Retail Sales Analytics pipeline orchestrator."""

import logging
import sys
from pathlib import Path

# Ensure project root is importable when invoked as a script
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.kpi_engine import compute_all_kpis
from src.analytics.visualizations import generate_all_charts
from src.etl.export_powerbi import export_powerbi_tables
from src.etl.extract import extract_raw_data
from src.etl.load import load_outputs
from src.etl.transform import transform_data


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def run_pipeline() -> dict:
    """Execute full ETL -> Warehouse Load -> KPI Computation -> Chart Generation."""
    configure_logging()
    logger = logging.getLogger("pipeline")

    logger.info("Starting Retail Sales Analytics pipeline...")
    raw_df = extract_raw_data()
    clean_df, dq_report = transform_data(raw_df)
    table_counts = load_outputs(clean_df, dq_report)
    pbi_counts = export_powerbi_tables()
    kpis = compute_all_kpis()
    charts = generate_all_charts(kpis)

    logger.info(
        "Pipeline completed successfully | DW counts=%s | PBI exports=%s | Charts=%d",
        table_counts,
        pbi_counts,
        len(charts),
    )
    return {
        "dq_report": dq_report,
        "table_counts": table_counts,
        "powerbi_exports": pbi_counts,
        "kpis": kpis,
        "charts": [str(p) for p in charts],
    }


if __name__ == "__main__":
    run_pipeline()
