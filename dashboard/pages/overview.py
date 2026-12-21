
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.utils.helpers import (
    calculate_sales_kpis,
    calculate_repeat_customer_metrics,
    calculate_monthly_revenue,
)


def render(df):

    st.title("Sales Forecasting & Analytics Platform")

    st.caption(
        "Monitor business performance, revenue trends "
        "and customer purchasing behavior."
    )

    if df.empty:
        st.warning(
            "No sales records available for the selected date range."
        )
        return

    # ==============================================
    # EXECUTIVE SUMMARY
    # ==============================================

    st.subheader("Executive Summary")

    kpis = calculate_sales_kpis(df)

    customer_metrics = calculate_repeat_customer_metrics(df)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Orders",
        f"{kpis['total_orders']:,}",
    )

    col2.metric(
        "Total Net Revenue",
        f"{kpis['total_revenue']:,.2f}",
    )

    col3.metric(
        "Average Order Value",
        f"{kpis['average_order_value']:,.2f}",
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Median Order Value",
        f"{kpis['median_order_value']:,.2f}",
    )

    col5.metric(
        "Refund Rate",
        f"{kpis['refund_rate']:.2f}%",
    )

    col6.metric(
        "Repeat Customer Rate",
        f"{customer_metrics['repeat_rate']:.2f}%",
    )

    st.caption(
        f"Unique Customers: {df['customer_id'].nunique():,}"
    )

    st.divider()

    # ==============================================
    # YEAR OVER YEAR REVENUE
    # ==============================================

    st.subheader("Year-over-Year Revenue Growth")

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

        fig_yearly.update_layout(
            xaxis_title="Year",
            yaxis_title="Net Revenue",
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

    # ==============================================
    # BUSINESS INSIGHTS
    # ==============================================

    st.subheader("Business Insights")

    col1, col2, col3 = st.columns(3)

    country_revenue = (
        df.groupby("country_code")["net_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    channel_revenue = (
        df.groupby("acquisition_channel")["net_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    segment_revenue = (
        df.groupby("customer_segment")["net_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    if not country_revenue.empty:

        col1.metric(
            "Top Country",
            str(country_revenue.index[0]).upper(),
            f"{country_revenue.iloc[0]:,.2f} Revenue",
        )

    if not channel_revenue.empty:

        col2.metric(
            "Top Acquisition Channel",
            str(channel_revenue.index[0]).title(),
            f"{channel_revenue.iloc[0]:,.2f} Revenue",
        )

    if not segment_revenue.empty:

        col3.metric(
            "Top Customer Segment",
            str(segment_revenue.index[0]).title(),
            f"{segment_revenue.iloc[0]:,.2f} Revenue",
        )

    if not yearly_revenue.empty:

        best_year = yearly_revenue.loc[
            yearly_revenue["Revenue"].idxmax()
        ]

        st.info(
            f"Best Revenue Year: {int(best_year['Year'])} "
            f"with revenue of {best_year['Revenue']:,.2f}"
        )

    st.divider()

    # ==============================================
    # MONTHLY REVENUE TREND
    # ==============================================

    st.subheader("Monthly Revenue Trend")

    monthly_revenue = calculate_monthly_revenue(df)

    fig_monthly = px.line(
        monthly_revenue,
        x="Month",
        y="Net Revenue",
        markers=True,
        title="Monthly Net Revenue",
    )

    fig_monthly.update_layout(
        xaxis_title="Month",
        yaxis_title="Net Revenue",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_monthly,
        width="stretch",
    )

    st.divider()

    # ==============================================
    # ORDER STATUS DISTRIBUTION
    # ==============================================

    st.subheader("Order Status Distribution")

    status_data = (
        df.groupby("order_status")["order_id"]
        .nunique()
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
        title="Order Status Distribution",
    )

    st.plotly_chart(
        fig_status,
        width="stretch",
    )

    st.divider()

    # ==============================================
    # BUSINESS PERFORMANCE TABLE
    # ==============================================

    st.subheader("Business Performance Summary")

    performance = pd.DataFrame({
        "Metric": [
            "Total Orders",
            "Net Revenue",
            "Average Order Value",
            "Median Order Value",
            "Refunded Orders",
            "Refund Rate",
            "Repeat Customer Rate",
        ],
        "Value": [
            f"{kpis['total_orders']:,}",
            f"{kpis['total_revenue']:,.2f}",
            f"{kpis['average_order_value']:,.2f}",
            f"{kpis['median_order_value']:,.2f}",
            f"{kpis['refunded_orders']:,}",
            f"{kpis['refund_rate']:.2f}%",
            f"{customer_metrics['repeat_rate']:.2f}%",
        ],
    })

    st.dataframe(
        performance,
        width="stretch",
        hide_index=True,
    )
