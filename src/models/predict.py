
from pathlib import Path

import pandas as pd

from src.models.train import generate_forecasts


def predict_future_revenue(
    monthly_revenue: pd.Series,
    steps: int = 6,
) -> pd.DataFrame:
    """
    Generate future revenue predictions using selected models.
    """
    if monthly_revenue.empty:
        raise ValueError("Monthly revenue data cannot be empty.")

    if not isinstance(monthly_revenue.index, pd.DatetimeIndex):
        raise TypeError("Monthly revenue must have a DatetimeIndex.")

    if not monthly_revenue.index.is_monotonic_increasing:
        raise ValueError("Monthly revenue must be sorted by date.")

    predictions = generate_forecasts(
        monthly_revenue,
        steps=steps,
    )

    predictions["Forecast_Month"] = predictions.index

    return predictions


def save_forecasts(
    predictions: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    """
    Save forecast results as a CSV file.
    """
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    predictions.to_csv(
        output_path,
        index=False,
    )

    return output_path
