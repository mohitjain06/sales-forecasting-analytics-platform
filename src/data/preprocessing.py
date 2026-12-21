
from pathlib import Path

import pandas as pd


def load_sales_data(file_path: str | Path) -> pd.DataFrame:
    """
    Load sales data from an Excel file.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    df = pd.read_excel(file_path)

    return df


def preprocess_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and prepare sales data for analysis and forecasting.
    """
    df = df.copy()

    required_columns = [
        "order_id",
        "ordered_at",
        "order_status",
        "net_revenue",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["ordered_at"] = pd.to_datetime(
        df["ordered_at"],
        utc=True,
        errors="coerce"
    )

    df["net_revenue"] = pd.to_numeric(
        df["net_revenue"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["order_id", "ordered_at", "net_revenue"]
    )

    df = df.sort_values("ordered_at").reset_index(drop=True)

    return df
