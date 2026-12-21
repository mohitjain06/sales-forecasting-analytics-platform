
import pandas as pd
import pytest

from src.analytics.sales_analysis import (
    calculate_sales_kpis,
    revenue_by_dimension,
)


def create_sample_data():
    return pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "net_revenue": [100, 200, 300, 400],
        "country_code": ["US", "GB", "US", "GB"],
    })


def test_calculate_sales_kpis():
    df = create_sample_data()

    result = calculate_sales_kpis(df)

    assert result["total_orders"] == 4
    assert result["total_net_revenue"] == 1000
    assert result["average_order_value"] == 250
    assert result["median_order_value"] == 250


def test_revenue_by_dimension():
    df = create_sample_data()

    result = revenue_by_dimension(df, "country_code")

    assert len(result) == 2
    assert result.iloc[0]["country_code"] == "GB"
    assert result.iloc[0]["total_revenue"] == 600
    assert result.iloc[1]["total_revenue"] == 400


def test_revenue_by_dimension_invalid_column():
    df = create_sample_data()

    with pytest.raises(ValueError):
        revenue_by_dimension(df, "invalid_column")
