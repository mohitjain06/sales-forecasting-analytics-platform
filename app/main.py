import pandas as pd
from pathlib import Path

from fastapi import FastAPI, HTTPException

from src.data.preprocessing import (
    load_sales_data,
    preprocess_sales_data,
)
from src.features.feature_engineering import (
    create_monthly_revenue_series,
)
from src.models.predict import predict_future_revenue
from src.analytics.sales_analysis import calculate_sales_kpis


app = FastAPI(
    title="Sales Forecasting & Analytics API",
    description="API for sales analytics and revenue forecasting.",
    version="1.0.0",
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "ecommerce-sales-v1.0.1-analysis.xlsx"
)


def get_processed_data():
    df = load_sales_data(DATASET_PATH)
    return preprocess_sales_data(df)


@app.get("/")
def home():
    return {
        "message": "Sales Forecasting & Analytics API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Sales Forecasting API",
    }


@app.get("/analytics")
def sales_analytics():
    try:
        df = get_processed_data()
        return calculate_sales_kpis(df)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.get("/forecast")
def sales_forecast(steps: int = 6):
    if steps < 1 or steps > 12:
        raise HTTPException(
            status_code=400,
            detail="Forecast steps must be between 1 and 12.",
        )

    try:
        df = get_processed_data()

        monthly_revenue = create_monthly_revenue_series(df)

        predictions = predict_future_revenue(
            monthly_revenue,
            steps=steps,
        )

       
        forecast_start = predictions.index.min()
        forecast_end = predictions.index.max()
        current_month = pd.Timestamp.now(tz="UTC").normalize().replace(day=1)

        if forecast_end < current_month:
            period_status = "historical"
        elif forecast_start < current_month:
            period_status = "mixed"
        else:
            period_status = "future"

        return {
            "dataset_last_date": monthly_revenue.index.max().isoformat(),
            "forecast_horizon_months": steps,
            "forecast_start_date": forecast_start.isoformat(),
            "forecast_end_date": forecast_end.isoformat(),
            "forecast_period_status": period_status,
            "models": ["Seasonal Naive", "ARIMA"],
            "predictions": predictions.to_dict(orient="records"),
        }


    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )
