
import numpy as np
import pandas as pd
import pytest

from src.models.predict import (
    predict_future_revenue,
    save_forecasts,
)


def create_sample_data():
    dates = pd.date_range(
        start="2023-01-01",
        periods=36,
        freq="MS",
    )

    values = np.linspace(1_500_000, 1_700_000, 36)

    return pd.Series(
        values,
        index=dates,
        name="net_revenue",
    )


def test_predict_future_revenue():
    data = create_sample_data()

    predictions = predict_future_revenue(data, steps=6)

    assert predictions.shape == (6, 3)
    assert "Seasonal_Naive" in predictions.columns
    assert "ARIMA" in predictions.columns
    assert "Forecast_Month" in predictions.columns


def test_predict_rejects_unsorted_dates():
    data = create_sample_data().iloc[::-1]

    with pytest.raises(ValueError):
        predict_future_revenue(data)


def test_save_forecasts(tmp_path):
    predictions = pd.DataFrame({
        "Seasonal_Naive": [100, 200],
        "ARIMA": [110, 190],
    })

    output_path = tmp_path / "forecasts" / "forecast.csv"

    saved_path = save_forecasts(predictions, output_path)

    assert saved_path.exists()

    saved_data = pd.read_csv(saved_path)

    assert len(saved_data) == 2
