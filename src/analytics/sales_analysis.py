
import pandas as pd


def calculate_sales_kpis(df: pd.DataFrame) -> dict:
    """
    Calculate key sales performance indicators.
    """

    required_columns = ["order_id", "net_revenue"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Required column '{column}' is missing.")

    return {
        "total_orders": int(df["order_id"].nunique()),
        "total_net_revenue": float(df["net_revenue"].sum()),
        "average_order_value": float(df["net_revenue"].mean()),
        "median_order_value": float(df["net_revenue"].median()),
    }


def revenue_by_dimension(
    df: pd.DataFrame,
    dimension: str,
) -> pd.DataFrame:
    """
    Calculate net revenue grouped by a selected dimension.
    """

    required_columns = [dimension, "net_revenue"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Required column '{column}' is missing.")

    result = (
        df.groupby(dimension, dropna=False)
        .agg(
            total_revenue=("net_revenue", "sum"),
            total_orders=("order_id", "nunique"),
            average_revenue=("net_revenue", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    return result
