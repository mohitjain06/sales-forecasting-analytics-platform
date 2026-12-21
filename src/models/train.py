
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


def forecast_seasonal_naive(
    monthly_revenue: pd.Series,
    steps: int = 6,
) -> pd.Series:
    """
    Forecast future revenue using the Seasonal Naive method.
    Repeats values from the corresponding months of the previous year.
    """

    if len(monthly_revenue) < 12:
        raise ValueError("At least 12 months of data are required.")

    if steps < 1:
        raise ValueError("Forecast steps must be at least 1.")

    last_year_values = monthly_revenue.iloc[-12:]

    forecast_values = [
        last_year_values.iloc[i % 12]
        for i in range(steps)
    ]

    return pd.Series(forecast_values, name="Seasonal Naive")


def forecast_arima(
    monthly_revenue: pd.Series,
    steps: int = 6,
) -> pd.Series:
    """
    Train an ARIMA(1,1,1) model and forecast future revenue.
    """

    if len(monthly_revenue) < 12:
        raise ValueError("At least 12 months of data are required.")

    if steps < 1:
        raise ValueError("Forecast steps must be at least 1.")

    model = ARIMA(
        monthly_revenue,
        order=(1, 1, 1)
    )

    fitted_model = model.fit()

    forecast = fitted_model.forecast(steps=steps)
    forecast.name = "ARIMA"

    return forecast


def generate_forecasts(
    monthly_revenue: pd.Series,
    steps: int = 6,
) -> pd.DataFrame:
    """
    Generate forecasts using both selected candidate models.
    """

    seasonal_forecast = forecast_seasonal_naive(
        monthly_revenue, steps
    )

    arima_forecast = forecast_arima(
        monthly_revenue, steps
    )

    future_dates = pd.date_range(
        start=monthly_revenue.index[-1] + pd.offsets.MonthBegin(1),
        periods=steps,
        freq="MS",
    )

    return pd.DataFrame(
        {
            "Seasonal_Naive": seasonal_forecast.to_numpy(),
            "ARIMA": arima_forecast.to_numpy(),
        },
        index=future_dates,
    )
