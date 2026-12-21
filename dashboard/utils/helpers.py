
import pandas as pd


VALID_PURCHASE_STATUSES = [
    "completed",
    "partially_refunded",
]


def filter_purchase_data(df):
    """
    Keep only completed and partially refunded orders
    for customer purchase analysis.
    """
    return df[
        df["order_status"].isin(VALID_PURCHASE_STATUSES)
    ].copy()


def filter_date_range(df, start_date=None, end_date=None):
    """
    Filter records using an inclusive date range.
    """
    result = df.copy()

    if start_date is not None:
        start = pd.Timestamp(start_date)

        if start.tzinfo is None:
            start = start.tz_localize("UTC")
        else:
            start = start.tz_convert("UTC")

        result = result[
            result["ordered_at"] >= start
        ]

    if end_date is not None:
        end = pd.Timestamp(end_date)

        if end.tzinfo is None:
            end = end.tz_localize("UTC")
        else:
            end = end.tz_convert("UTC")

        end = end + pd.Timedelta(days=1)

        result = result[
            result["ordered_at"] < end
        ]

    return result


def calculate_sales_kpis(df):
    """
    Calculate the main sales KPIs.
    """
    total_orders = df["order_id"].nunique()

    total_revenue = df["net_revenue"].sum()

    average_order_value = (
        df["net_revenue"].mean()
        if not df.empty else 0
    )

    median_order_value = (
        df["net_revenue"].median()
        if not df.empty else 0
    )

    refunded_orders = df.loc[
        df["refund_amount"] > 0,
        "order_id",
    ].nunique()

    refund_rate = (
        refunded_orders / total_orders * 100
        if total_orders else 0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "average_order_value": average_order_value,
        "median_order_value": median_order_value,
        "refunded_orders": refunded_orders,
        "refund_rate": refund_rate,
    }


def calculate_customer_summary(df):
    """
    Calculate customer-level purchase and revenue metrics.
    Uses valid purchase statuses only.
    """
    purchases = filter_purchase_data(df)

    if purchases.empty:
        return pd.DataFrame(
            columns=[
                "customer_id",
                "Total_Orders",
                "Total_Revenue",
                "First_Purchase",
                "Last_Purchase",
            ]
        )

    summary = (
        purchases.groupby("customer_id")
        .agg(
            Total_Orders=("order_id", "nunique"),
            Total_Revenue=("net_revenue", "sum"),
            First_Purchase=("ordered_at", "min"),
            Last_Purchase=("ordered_at", "max"),
        )
        .reset_index()
    )

    return summary


def calculate_repeat_customer_metrics(df):
    """
    Calculate one-time and repeat customer metrics.
    """
    customers = calculate_customer_summary(df)

    total_customers = len(customers)

    repeat_customers = int(
        (customers["Total_Orders"] >= 2).sum()
    )

    one_time_customers = int(
        (customers["Total_Orders"] == 1).sum()
    )

    repeat_rate = (
        repeat_customers / total_customers * 100
        if total_customers else 0
    )

    average_orders = (
        customers["Total_Orders"].mean()
        if total_customers else 0
    )

    return {
        "total_customers": total_customers,
        "repeat_customers": repeat_customers,
        "one_time_customers": one_time_customers,
        "repeat_rate": repeat_rate,
        "average_orders": average_orders,
    }


def calculate_monthly_revenue(df):
    """
    Calculate monthly net revenue.
    """
    if df.empty:
        return pd.DataFrame(
            columns=["Month", "Net Revenue"]
        )

    monthly = (
        df.set_index("ordered_at")["net_revenue"]
        .resample("MS")
        .sum()
        .reset_index()
    )

    monthly.columns = [
        "Month",
        "Net Revenue",
    ]

    return monthly


def calculate_rfm(df):
    """
    Calculate Recency, Frequency and Monetary values
    and assign illustrative customer segments.
    """
    purchases = filter_purchase_data(df)

    if purchases.empty:
        return pd.DataFrame()

    reference_date = (
        purchases["ordered_at"].max()
        + pd.Timedelta(days=1)
    )

    rfm = (
        purchases.groupby("customer_id")
        .agg(
            Last_Purchase=("ordered_at", "max"),
            Frequency=("order_id", "nunique"),
            Monetary=("net_revenue", "sum"),
        )
        .reset_index()
    )

    rfm["Recency_Days"] = (
        reference_date - rfm["Last_Purchase"]
    ).dt.days

    # Higher recency score means a more recent purchase.
    rfm["R_Score"] = (
        rfm["Recency_Days"]
        .rank(method="first", ascending=False)
        .pipe(
            lambda x: pd.qcut(
                x,
                5,
                labels=[1, 2, 3, 4, 5],
            )
        )
        .astype(int)
    )

    rfm["F_Score"] = (
        rfm["Frequency"]
        .rank(method="first")
        .pipe(
            lambda x: pd.qcut(
                x,
                5,
                labels=[1, 2, 3, 4, 5],
            )
        )
        .astype(int)
    )

    rfm["M_Score"] = (
        rfm["Monetary"]
        .rank(method="first")
        .pipe(
            lambda x: pd.qcut(
                x,
                5,
                labels=[1, 2, 3, 4, 5],
            )
        )
        .astype(int)
    )

    def assign_segment(row):

        r = row["R_Score"]
        f = row["F_Score"]
        m = row["M_Score"]

        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"

        if f >= 4 and m >= 3:
            return "Loyal Customers"

        if r >= 4 and f >= 3:
            return "Potential Loyalists"

        if r >= 4 and f <= 2:
            return "New Customers"

        if r <= 2 and f >= 3:
            return "At Risk"

        if r <= 2 and f <= 2:
            return "Lost Customers"

        return "Regular Customers"

    rfm["Customer Segment"] = rfm.apply(
        assign_segment,
        axis=1,
    )

    return rfm


def calculate_cohort_retention(df):
    """
    Build monthly customer cohort retention.

    Cohort month is the month of the customer's first
    observed valid purchase in the supplied dataset.
    """
    purchases = filter_purchase_data(df)

    if purchases.empty:
        return pd.DataFrame()

    purchases["Order_Month"] = (
        purchases["ordered_at"]
        .dt.to_period("M")
    )

    first_purchase = (
        purchases.groupby("customer_id")["Order_Month"]
        .min()
        .rename("Cohort_Month")
    )

    purchases = purchases.join(
        first_purchase,
        on="customer_id",
    )

    purchases["Cohort_Index"] = (
        purchases["Order_Month"].astype("int64")
        - purchases["Cohort_Month"].astype("int64")
        + 1
    )

    cohort_data = (
        purchases.groupby(
            ["Cohort_Month", "Cohort_Index"]
        )["customer_id"]
        .nunique()
        .reset_index()
    )

    cohort_counts = cohort_data.pivot(
        index="Cohort_Month",
        columns="Cohort_Index",
        values="customer_id",
    )

    cohort_sizes = cohort_counts.iloc[:, 0]

    retention = cohort_counts.divide(
        cohort_sizes,
        axis=0,
    ) * 100

    retention.index = retention.index.astype(str)

    return retention
