import os
from pathlib import Path
from io import BytesIO
from datetime import datetime

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from openpyxl.styles import Font, PatternFill, Alignment

from src.data.preprocessing import (
    load_sales_data,
    preprocess_sales_data,
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    page_icon="📊",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "ecommerce-sales-v1.0.1-analysis.xlsx"
)

API_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def get_sales_data():

    df = load_sales_data(DATASET_PATH)

    return preprocess_sales_data(df)


try:

    df = get_sales_data()

except Exception as error:

    st.error(f"Unable to load sales data: {error}")

    st.stop()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("📊 Sales Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Revenue Analytics",
        "Customer Analytics",
        "Advanced Customer Analytics",
        "Forecasting",
        "A/B Testing",
    ],
)


# ==================================================
# DATE RANGE FILTER
# ==================================================

min_date = df["ordered_at"].min().date()
max_date = df["ordered_at"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if len(date_range) == 2:

    start_date, end_date = date_range

    df = df[
        (df["ordered_at"] >= pd.Timestamp(start_date, tz="UTC"))
        &
        (
            df["ordered_at"]
            < pd.Timestamp(end_date, tz="UTC")
            + pd.Timedelta(days=1)
        )
    ]


st.sidebar.divider()

st.sidebar.caption(
    "Sales Forecasting & Analytics Platform"
)

st.sidebar.caption(
    "Historical data: 2023–2025"
)


# ==================================================
# HEADER
# ==================================================

st.title(
    "Sales Forecasting & Analytics Platform"
)

st.caption(
    "Monitor business performance, explore revenue trends "
    "and analyze monthly revenue forecasts."
)


# ==================================================
# DOWNLOAD REPORTS
# ==================================================

st.sidebar.divider()

st.sidebar.subheader(
    "Download Reports"
)


# CSV EXPORT

csv_data = df.to_csv(
    index=False
).encode("utf-8")

st.sidebar.download_button(
    label="Download CSV",
    data=csv_data,
    file_name="sales_report.csv",
    mime="text/csv",
    key="download_sales_csv",
)


# ==================================================
# EXCEL EXPORT
# ==================================================

try:

    excel_df = df.copy()

    for column in excel_df.columns:

        if isinstance(
            excel_df[column].dtype,
            pd.DatetimeTZDtype,
        ):

            excel_df[column] = (
                excel_df[column]
                .dt.tz_convert("UTC")
                .dt.tz_localize(None)
            )

        elif excel_df[column].dtype == "object":

            def make_excel_safe(value):

                if isinstance(value, datetime):

                    if value.tzinfo is not None:

                        return (
                            pd.Timestamp(value)
                            .tz_convert("UTC")
                            .tz_localize(None)
                        )

                return value

            excel_df[column] = (
                excel_df[column]
                .map(make_excel_safe)
            )

    if "ordered_at" in excel_df.columns:

        excel_df["ordered_at"] = (
            pd.to_datetime(
                excel_df["ordered_at"],
                utc=True,
            )
            .dt.tz_localize(None)
        )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl",
    ) as writer:

        excel_df.to_excel(
            writer,
            index=False,
            sheet_name="Sales Report",
        )

        worksheet = writer.sheets["Sales Report"]

        # Header formatting

        for cell in worksheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF",
            )

            cell.fill = PatternFill(
                start_color="1F4E78",
                end_color="1F4E78",
                fill_type="solid",
            )

            cell.alignment = Alignment(
                horizontal="center",
            )

        worksheet.freeze_panes = "A2"

        worksheet.auto_filter.ref = worksheet.dimensions

        # Column widths

        for column_cells in worksheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            column_letter = (
                column_cells[0].column_letter
            )

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max_length + 3,
                35,
            )

        # Currency formatting

        currency_columns = [
            "subtotal",
            "tax_amount",
            "shipping_amount",
            "gross_payment",
            "refund_amount",
            "net_revenue",
        ]

        for column_name in currency_columns:

            if column_name in excel_df.columns:

                column_index = (
                    excel_df.columns.get_loc(column_name) + 1
                )

                for row in range(
                    2,
                    worksheet.max_row + 1,
                ):

                    worksheet.cell(
                        row=row,
                        column=column_index,
                    ).number_format = '#,##0.00'

    excel_buffer.seek(0)

    st.sidebar.download_button(
        label="Download Excel",
        data=excel_buffer.getvalue(),
        file_name="sales_report.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        key="download_sales_excel",
    )

except Exception as error:

    st.sidebar.error(
        f"Excel export failed: {type(error).__name__}: {error}"
    )


# ==================================================
# COMMON CUSTOMER DATA
# ==================================================

# Use completed and partially refunded orders
# for customer purchase analysis.

customer_source = df[
    df["order_status"].isin(
        ["completed", "partially_refunded"]
    )
].copy()


# ==================================================
# OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.subheader(
        "Executive Summary"
    )

    total_orders = df["order_id"].nunique()

    total_revenue = df["net_revenue"].sum()

    average_order_value = df["net_revenue"].mean()

    median_order_value = df["net_revenue"].median()

    total_customers = df["customer_id"].nunique()

    refunded_orders = df.loc[
        df["refund_amount"] > 0,
        "order_id",
    ].nunique()

    refund_rate = (
        refunded_orders / total_orders * 100
        if total_orders > 0
        else 0
    )

    customer_orders = (
        customer_source.groupby("customer_id")["order_id"]
        .nunique()
    )

    repeat_customers = (
        customer_orders >= 2
    ).sum()

    repeat_customer_rate = (
        repeat_customers / len(customer_orders) * 100
        if len(customer_orders) > 0
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Orders",
        f"{total_orders:,.0f}",
    )

    col2.metric(
        "Total Net Revenue",
        f"{total_revenue:,.2f}",
    )

    col3.metric(
        "Average Order Value",
        f"{average_order_value:,.2f}",
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Median Order Value",
        f"{median_order_value:,.2f}",
    )

    col5.metric(
        "Refund Rate",
        f"{refund_rate:.2f}%",
    )

    col6.metric(
        "Repeat Customer Rate",
        f"{repeat_customer_rate:.2f}%",
    )

    st.caption(
        f"Unique Customers: {total_customers:,}"
    )

    st.divider()

    # YEARLY REVENUE

    st.subheader(
        "Year-over-Year Revenue Growth"
    )

    yearly_revenue = (
        df.groupby(
            df["ordered_at"].dt.year
        )["net_revenue"]
        .sum()
        .reset_index()
    )

    yearly_revenue.columns = [
        "Year",
        "Revenue",
    ]

    yearly_revenue["Revenue Growth (%)"] = (
        yearly_revenue["Revenue"]
        .pct_change(fill_method=None)
        .mul(100)
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_yearly = px.bar(
            yearly_revenue,
            x="Year",
            y="Revenue",
            title="Annual Net Revenue",
            text_auto=".2s",
        )

        st.plotly_chart(
            fig_yearly,
            width="stretch",
        )

    with col2:

        st.dataframe(
            yearly_revenue,
            width="stretch",
            hide_index=True,
        )

    st.divider()

    # BUSINESS INSIGHTS

    st.subheader(
        "Business Insights"
    )

    if not df.empty:

        country_summary = (
            df.groupby("country_code")["net_revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        channel_summary = (
            df.groupby("acquisition_channel")["net_revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        segment_summary = (
            df.groupby("customer_segment")["net_revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        best_year = yearly_revenue.loc[
            yearly_revenue["Revenue"].idxmax()
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Top Country",
            country_summary.index[0],
            f"{country_summary.iloc[0]:,.2f} Revenue",
        )

        col2.metric(
            "Top Acquisition Channel",
            channel_summary.index[0],
            f"{channel_summary.iloc[0]:,.2f} Revenue",
        )

        col3.metric(
            "Top Customer Segment",
            segment_summary.index[0],
            f"{segment_summary.iloc[0]:,.2f} Revenue",
        )

        st.info(
            f"Best Revenue Year: {int(best_year['Year'])} "
            f"with revenue of {best_year['Revenue']:,.2f}"
        )

    st.divider()

    # MONTHLY REVENUE

    st.subheader(
        "Monthly Revenue Trend"
    )

    monthly_revenue = (
        df.set_index("ordered_at")["net_revenue"]
        .resample("MS")
        .sum()
        .reset_index()
    )

    monthly_revenue.columns = [
        "Month",
        "Net Revenue",
    ]

    fig = px.line(
        monthly_revenue,
        x="Month",
        y="Net Revenue",
        markers=True,
        title="Monthly Net Revenue",
    )

    fig.update_layout(
        hovermode="x unified",
    )

    st.plotly_chart(
        fig,
        width="stretch",
    )

    # ORDER STATUS

    st.subheader(
        "Order Status Distribution"
    )

    status_data = (
        df["order_status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = [
        "Order Status",
        "Orders",
    ]

    fig_status = px.pie(
        status_data,
        names="Order Status",
        values="Orders",
        hole=0.45,
    )

    st.plotly_chart(
        fig_status,
        width="stretch",
    )


# ==================================================
# REVENUE ANALYTICS PAGE
# ==================================================

elif page == "Revenue Analytics":

    st.subheader(
        "Revenue Analytics"
    )

    col1, col2 = st.columns(2)

    country_revenue = (
        df.groupby("country_code")["net_revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    channel_revenue = (
        df.groupby("acquisition_channel")["net_revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    with col1:

        fig_country = px.bar(
            country_revenue,
            x="country_code",
            y="net_revenue",
            title="Revenue by Country",
        )

        st.plotly_chart(
            fig_country,
            width="stretch",
        )

    with col2:

        fig_channel = px.bar(
            channel_revenue,
            x="acquisition_channel",
            y="net_revenue",
            title="Revenue by Acquisition Channel",
        )

        st.plotly_chart(
            fig_channel,
            width="stretch",
        )

    st.subheader(
        "Customer Segment Analysis"
    )

    segment_revenue = (
        df.groupby("customer_segment")
        .agg(
            Total_Revenue=("net_revenue", "sum"),
            Total_Orders=("order_id", "nunique"),
            Average_Revenue=("net_revenue", "mean"),
        )
        .reset_index()
        .sort_values(
            "Total_Revenue",
            ascending=False,
        )
    )

    st.dataframe(
        segment_revenue,
        width="stretch",
        hide_index=True,
    )


# ==================================================
# CUSTOMER ANALYTICS PAGE
# ==================================================

elif page == "Customer Analytics":

    st.title(
        "Customer Analytics"
    )

    st.caption(
        "Understand customer behavior, purchasing patterns "
        "and revenue contribution."
    )

    if customer_source.empty:

        st.warning(
            "No completed or partially refunded orders "
            "are available for the selected date range."
        )

        st.stop()

    # --------------------------------------------------
    # CUSTOMER SUMMARY
    # --------------------------------------------------

    customer_summary = (
        customer_source.groupby("customer_id")
        .agg(
            Total_Orders=("order_id", "nunique"),
            Total_Revenue=("net_revenue", "sum"),
            Last_Purchase=("ordered_at", "max"),
            First_Purchase=("ordered_at", "min"),
        )
        .reset_index()
    )

    total_customers = len(customer_summary)

    repeat_count = (
        customer_summary["Total_Orders"] >= 2
    ).sum()

    one_time_count = (
        customer_summary["Total_Orders"] == 1
    ).sum()

    repeat_rate = (
        repeat_count / total_customers * 100
        if total_customers > 0
        else 0
    )

    average_orders = (
        customer_summary["Total_Orders"].mean()
    )

    # --------------------------------------------------
    # CUSTOMER KPI CARDS
    # --------------------------------------------------

    st.subheader(
        "Customer Overview"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        f"{total_customers:,}",
    )

    col2.metric(
        "Repeat Customers",
        f"{repeat_count:,}",
    )

    col3.metric(
        "One-Time Customers",
        f"{one_time_count:,}",
    )

    col4.metric(
        "Repeat Customer Rate",
        f"{repeat_rate:.2f}%",
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Average Orders per Customer",
        f"{average_orders:.2f}",
    )

    col2.metric(
        "Customer Revenue",
        f"{customer_summary['Total_Revenue'].sum():,.2f}",
    )

    st.divider()

    # --------------------------------------------------
    # NEW VS REPEAT CUSTOMERS
    # --------------------------------------------------

    st.subheader(
        "New vs Repeat Customers"
    )

    customer_type = pd.DataFrame({
        "Customer Type": [
            "One-Time Customers",
            "Repeat Customers",
        ],
        "Customers": [
            one_time_count,
            repeat_count,
        ],
    })

    col1, col2 = st.columns(2)

    with col1:

        fig_customer_type = px.pie(
            customer_type,
            names="Customer Type",
            values="Customers",
            hole=0.45,
            title="Customer Distribution",
        )

        st.plotly_chart(
            fig_customer_type,
            width="stretch",
        )

    with col2:

        fig_customer_bar = px.bar(
            customer_type,
            x="Customer Type",
            y="Customers",
            title="Customer Count Comparison",
            text_auto=True,
        )

        st.plotly_chart(
            fig_customer_bar,
            width="stretch",
        )

    st.divider()

    # --------------------------------------------------
    # PURCHASE FREQUENCY
    # --------------------------------------------------

    st.subheader(
        "Customer Purchase Frequency"
    )

    purchase_frequency = (
        customer_summary["Total_Orders"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    purchase_frequency.columns = [
        "Number of Orders",
        "Number of Customers",
    ]

    fig_frequency = px.bar(
        purchase_frequency,
        x="Number of Orders",
        y="Number of Customers",
        title="Orders per Customer",
        text_auto=True,
    )

    st.plotly_chart(
        fig_frequency,
        width="stretch",
    )

    st.divider()

    # --------------------------------------------------
    # TOP 10 CUSTOMERS
    # --------------------------------------------------

    st.subheader(
        "Top 10 Customers by Revenue"
    )

    top_customers = (
        customer_summary
        .sort_values(
            "Total_Revenue",
            ascending=False,
        )
        .head(10)
    )

    fig_top_customers = px.bar(
        top_customers,
        x="customer_id",
        y="Total_Revenue",
        title="Top 10 Customers",
        text_auto=".2s",
    )

    st.plotly_chart(
        fig_top_customers,
        width="stretch",
    )

    st.dataframe(
        top_customers,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    # --------------------------------------------------
    # RFM CUSTOMER SEGMENTATION
    # --------------------------------------------------

    st.subheader(
        "RFM Customer Segmentation"
    )

    st.caption(
        "RFM means Recency, Frequency and Monetary Value. "
        "Scores are calculated using the selected date range."
    )

    reference_date = (
        customer_source["ordered_at"].max()
        + pd.Timedelta(days=1)
    )

    rfm = (
        customer_source.groupby("customer_id")
        .agg(
            Recency=("ordered_at", "max"),
            Frequency=("order_id", "nunique"),
            Monetary=("net_revenue", "sum"),
        )
        .reset_index()
    )

    rfm["Recency_Days"] = (
        reference_date - rfm["Recency"]
    ).dt.days

    # Rank customers into five groups

    rfm["R_Score"] = (
        rfm["Recency_Days"]
        .rank(method="first", ascending=False)
        .pipe(
            lambda values: pd.qcut(
                values,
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
            lambda values: pd.qcut(
                values,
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
            lambda values: pd.qcut(
                values,
                5,
                labels=[1, 2, 3, 4, 5],
            )
        )
        .astype(int)
    )

    def assign_rfm_segment(row):

        r = row["R_Score"]
        f = row["F_Score"]
        m = row["M_Score"]

        if r >= 4 and f >= 4 and m >= 4:

            return "Champions"

        elif f >= 4 and m >= 3:

            return "Loyal Customers"

        elif r >= 4 and f >= 3:

            return "Potential Loyalists"

        elif r >= 4 and f <= 2:

            return "New Customers"

        elif r <= 2 and f >= 3:

            return "At Risk"

        elif r <= 2 and f <= 2:

            return "Lost Customers"

        else:

            return "Regular Customers"

    rfm["Customer Segment"] = (
        rfm.apply(
            assign_rfm_segment,
            axis=1,
        )
    )

    rfm_summary = (
        rfm.groupby("Customer Segment")
        .agg(
            Customers=("customer_id", "count"),
            Revenue=("Monetary", "sum"),
        )
        .reset_index()
        .sort_values(
            "Customers",
            ascending=False,
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_rfm = px.bar(
            rfm_summary,
            x="Customer Segment",
            y="Customers",
            title="RFM Customer Segments",
            text_auto=True,
        )

        st.plotly_chart(
            fig_rfm,
            width="stretch",
        )

    with col2:

        fig_rfm_revenue = px.pie(
            rfm_summary,
            names="Customer Segment",
            values="Revenue",
            hole=0.45,
            title="Revenue by RFM Segment",
        )

        st.plotly_chart(
            fig_rfm_revenue,
            width="stretch",
        )

    st.dataframe(
        rfm_summary,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    # --------------------------------------------------
    # CUSTOMER REVENUE TABLE
    # --------------------------------------------------

    st.subheader(
        "Customer Revenue Details"
    )

    customer_details = customer_summary.copy()

    customer_details["Average_Order_Value"] = (
        customer_details["Total_Revenue"]
        / customer_details["Total_Orders"]
    )

    st.dataframe(
        customer_details.sort_values(
            "Total_Revenue",
            ascending=False,
        ),
        width="stretch",
        hide_index=True,
    )


# ==================================================
# FORECASTING PAGE
# ==================================================

elif page == "Forecasting":

    st.subheader(
        "Monthly Revenue Forecast"
    )

    forecast_steps = st.slider(
        "Forecast horizon (months)",
        min_value=1,
        max_value=12,
        value=6,
    )

    if st.button(
        "Generate Forecast",
        type="primary",
    ):

        try:

            response = requests.get(
                f"{API_URL}/forecast",
                params={
                    "steps": forecast_steps
                },
                timeout=180,
            )

            response.raise_for_status()

            forecast_data = response.json()

            st.session_state["forecast_data"] = (
                forecast_data
            )

        except requests.RequestException as error:

            st.error(
                f"Forecast API unavailable. "
                f"Check whether FastAPI is running. "
                f"Details: {error}"
            )

    if "forecast_data" in st.session_state:

        forecast_data = st.session_state[
            "forecast_data"
        ]

        st.info(
            f"Forecast period: "
            f"{forecast_data['forecast_start_date'][:10]} "
            f"to "
            f"{forecast_data['forecast_end_date'][:10]} "
            f"| Status: "
            f"{forecast_data['forecast_period_status']}"
        )

        st.caption(
            f"Historical data ends on: "
            f"{forecast_data['dataset_last_date'][:10]}"
        )

        forecast_df = pd.DataFrame(
            forecast_data["predictions"]
        )

        forecast_df["Forecast_Month"] = pd.to_datetime(
            forecast_df["Forecast_Month"],
            utc=True,
        )

        fig_forecast = px.line(
            forecast_df,
            x="Forecast_Month",
            y=[
                "Seasonal_Naive",
                "ARIMA",
            ],
            markers=True,
            title="Forecast Model Comparison",
        )

        fig_forecast.update_layout(
            xaxis_title="Forecast Month",
            yaxis_title="Predicted Net Revenue",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_forecast,
            width="stretch",
        )

        st.subheader(
            "Forecast Results"
        )

        st.dataframe(
            forecast_df,
            width="stretch",
            hide_index=True,
        )

        if (
            forecast_data["forecast_period_status"]
            == "historical"
        ):

            st.warning(
                "These predictions cover a historical period. "
                "Actual 2026 data is not available for verification."
            )
elif page == "Advanced Customer Analytics":

         from dashboard.pages.advanced import render

         render(df)

elif page == "A/B Testing":

    from dashboard.pages.ab_testing import render

    render()