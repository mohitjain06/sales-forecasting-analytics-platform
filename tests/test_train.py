
import numpy as np
import pandas as pd

from src.models.train import (
    forecast_seasonal_naive,
    forecast_arima,
    generate_forecasts,
)


def create_sample_data():
    dates = pd.date_range(
        start="2023-01-01",
        periods=36,
        freq="MS"
    )

    values = np.linspace(1_500_000, 1_700_000, 36)

    return pd.Series(
        values,
        index=dates,
        name="net_revenue"
    )


def test_seasonal_naive_forecast():
    data = create_sample_data()

    forecast = forecast_seasonal_naive(data, steps=6)

    assert len(forecast) == 6
    assert forecast.iloc[0] == data.iloc[-12]
    assert forecast.iloc[5] == data.iloc[-7]


def test_arima_forecast():
    data = create_sample_data()

    forecast = forecast_arima(data, steps=6)

    assert len(forecast) == 6
    assert np.isfinite(forecast).all()


def test_generate_forecasts():
    data = create_sample_data()

    result = generate_forecasts(data, steps=6)

    assert result.shape == (6, 2)
    assert "Seasonal_Naive" in result.columns
    assert "ARIMA" in result.columns
    assert result.index.is_monotonic_increasing
