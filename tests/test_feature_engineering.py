
from pathlib import Path

from src.data.preprocessing import (
    load_sales_data,
    preprocess_sales_data,
)
from src.features.feature_engineering import (
    create_date_features,
    create_monthly_revenue_series,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = (
    PROJECT_ROOT / "data" / "ecommerce-sales-v1.0.1-analysis.xlsx"
)


def test_create_date_features():
    df = load_sales_data(DATASET_PATH)
    df = preprocess_sales_data(df)

    result = create_date_features(df)

    expected_columns = [
        "year",
        "month",
        "day",
        "day_of_week",
        "quarter",
        "week_of_year",
    ]

    for column in expected_columns:
        assert column in result.columns

    assert result["year"].between(2023, 2025).all()
    assert result["month"].between(1, 12).all()


def test_create_monthly_revenue_series():
    df = load_sales_data(DATASET_PATH)
    df = preprocess_sales_data(df)

    monthly_revenue = create_monthly_revenue_series(df)

    assert len(monthly_revenue) == 36
    assert monthly_revenue.index.is_monotonic_increasing
    assert monthly_revenue.notna().all()
