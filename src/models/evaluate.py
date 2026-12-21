
import numpy as np
import pandas as pd

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
)


def evaluate_forecast(
    actual: pd.Series,
    predicted: pd.Series,
    model_name: str,
) -> dict:
    """
    Evaluate a forecasting model using MAE, RMSE and MAPE.
    """

    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted lengths must match.")

    if len(actual) == 0:
        raise ValueError("Actual and predicted cannot be empty.")

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Actual and predicted must contain finite values.")

    if np.any(actual == 0):
        raise ValueError("MAPE cannot be calculated when actual values contain zero.")

    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    mape = np.mean(np.abs((actual - predicted) / actual)) * 100

    return {
        "Model": model_name,
        "MAE": float(mae),
        "RMSE": float(rmse),
        "MAPE": float(mape),
    }
