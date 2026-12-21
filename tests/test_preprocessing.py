
from pathlib import Path

from src.data.preprocessing import (
    load_sales_data,
    preprocess_sales_data,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = (
    PROJECT_ROOT / "data" / "ecommerce-sales-v1.0.1-analysis.xlsx"
)


def test_load_sales_data():
    df = load_sales_data(DATASET_PATH)

    assert not df.empty
    assert "order_id" in df.columns


def test_preprocess_sales_data():
    df = load_sales_data(DATASET_PATH)
    processed_df = preprocess_sales_data(df)

    assert not processed_df.empty
    assert processed_df["ordered_at"].notna().all()
    assert processed_df["net_revenue"].notna().all()
    assert processed_df["ordered_at"].is_monotonic_increasing
