import pandas as pd

from src.features.feature_engineering import (
    create_date_features,
    create_monthly_revenue_series,
)


def create_sample_data():
    dates = pd.date_range(
        start="2023-01-01",
        periods=36,
        freq="MS",
        tz="UTC",
    )

    return pd.DataFrame({
        "ordered_at": dates,
        "net_revenue": [1000 + i * 100 for i in range(36)],
    })


def test_create_date_features():
    df = create_sample_data()
    result = create_date_features(df)

    assert "year" in result.columns
    assert "month" in result.columns
    assert "day" in result.columns
    assert "day_of_week" in result.columns
    assert "quarter" in result.columns
    assert "week_of_year" in result.columns

    assert result["year"].between(2023, 2025).all()
    assert result["month"].between(1, 12).all()


def test_create_monthly_revenue_series():
    df = create_sample_data()
    monthly_revenue = create_monthly_revenue_series(df)

    assert len(monthly_revenue) == 36
    assert monthly_revenue.index.is_monotonic_increasing
    assert monthly_revenue.notna().all()
    assert monthly_revenue.iloc[0] == 1000
