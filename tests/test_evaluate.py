
import pytest

from src.models.evaluate import evaluate_forecast


def test_evaluate_forecast():
    actual = [100, 200, 300, 400]
    predicted = [110, 190, 310, 390]

    result = evaluate_forecast(
        actual,
        predicted,
        "Test Model"
    )

    assert result["Model"] == "Test Model"
    assert result["MAE"] == 10.0
    assert result["RMSE"] == 10.0
    assert result["MAPE"] > 0


def test_evaluate_forecast_rejects_zero_actual():
    actual = [100, 0, 300]
    predicted = [110, 10, 310]

    with pytest.raises(ValueError):
        evaluate_forecast(actual, predicted, "Test Model")


def test_evaluate_forecast_rejects_different_lengths():
    actual = [100, 200, 300]
    predicted = [110, 190]

    with pytest.raises(ValueError):
        evaluate_forecast(actual, predicted, "Test Model")
