import pandas as pd
import pytest

from src.data.preprocessing import (
    load_sales_data,
    preprocess_sales_data,
)


@pytest.fixture
def sample_sales_file(tmp_path):
    df = pd.DataFrame({
        "order_id": [2, 1, 3],
        "ordered_at": [
            "2023-02-01",
            "2023-01-01",
            "invalid-date",
        ],
        "order_status": ["completed", "completed", "cancelled"],
        "net_revenue": [200, 100, 50],
    })

    file_path = tmp_path / "sample_sales.xlsx"
    df.to_excel(file_path, index=False)

    return file_path


def test_load_sales_data(sample_sales_file):
    df = load_sales_data(sample_sales_file)

    assert not df.empty
    assert "order_id" in df.columns
    assert len(df) == 3


def test_preprocess_sales_data(sample_sales_file):
    df = load_sales_data(sample_sales_file)
    processed_df = preprocess_sales_data(df)

    assert len(processed_df) == 2
    assert processed_df["ordered_at"].notna().all()
    assert processed_df["net_revenue"].notna().all()
    assert processed_df["ordered_at"].is_monotonic_increasing
