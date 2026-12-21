
import pandas as pd


def create_date_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create calendar-based features from the ordered_at column.
    """
    df = df.copy()

    if "ordered_at" not in df.columns:
        raise ValueError("Required column 'ordered_at' is missing.")

    df["ordered_at"] = pd.to_datetime(
        df["ordered_at"],
        utc=True,
        errors="coerce"
    )

    if df["ordered_at"].isna().any():
        raise ValueError("Invalid or missing dates found in ordered_at.")

    df["year"] = df["ordered_at"].dt.year
    df["month"] = df["ordered_at"].dt.month
    df["day"] = df["ordered_at"].dt.day
    df["day_of_week"] = df["ordered_at"].dt.day_of_week
    df["quarter"] = df["ordered_at"].dt.quarter
    df["week_of_year"] = (
        df["ordered_at"].dt.isocalendar().week.astype(int)
    )

    return df


def create_monthly_revenue_series(
    df: pd.DataFrame
) -> pd.Series:
    """
    Aggregate order-level net revenue into monthly revenue.
    """
    required_columns = ["ordered_at", "net_revenue"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Required column '{column}' is missing.")

    monthly_revenue = (
        df.set_index("ordered_at")["net_revenue"]
        .resample("MS")
        .sum()
    )

    monthly_revenue.name = "net_revenue"

    return monthly_revenue
