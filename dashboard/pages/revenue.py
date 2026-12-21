
import pandas as pd
import plotly.express as px
import streamlit as st


def render(df):

    st.title("Revenue Analytics")

    st.caption(
        "Analyze revenue across countries, acquisition channels "
        "and customer segments."
    )

    if df.empty:

        st.warning(
            "No revenue data available for the selected date range."
        )

        return

    # ==============================================
    # REVENUE KPIs
    # ==============================================

    total_revenue = df["net_revenue"].sum()

    total_orders = df["order_id"].nunique()

    average_revenue = (
        df["net_revenue"].mean()
        if total_orders > 0
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Net Revenue",
        f"{total_revenue:,.2f}",
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,}",
    )

    col3.metric(
        "Average Revenue per Order",
        f"{average_revenue:,.2f}",
    )

    st.divider()

    # ==============================================
    # COUNTRY-WISE REVENUE
    # ==============================================

    st.subheader("Country-wise Revenue")

    country_revenue = (
        df.groupby("country_code")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values(
            "Revenue",
            ascending=False,
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_country = px.bar(
            country_revenue,
            x="country_code",
            y="Revenue",
            title="Revenue by Country",
            text_auto=".2s",
        )

        fig_country.update_layout(
            xaxis_title="Country",
            yaxis_title="Net Revenue",
        )

        st.plotly_chart(
            fig_country,
            width="stretch",
        )

    with col2:

        fig_country_pie = px.pie(
            country_revenue,
            names="country_code",
            values="Revenue",
            hole=0.45,
            title="Country Revenue Contribution",
        )

        st.plotly_chart(
            fig_country_pie,
            width="stretch",
        )

    st.dataframe(
        country_revenue,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    # ==============================================
    # CHANNEL-WISE REVENUE
    # ==============================================

    st.subheader("Acquisition Channel Analysis")

    channel_revenue = (
        df.groupby("acquisition_channel")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values(
            "Revenue",
            ascending=False,
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_channel = px.bar(
            channel_revenue,
            x="acquisition_channel",
            y="Revenue",
            title="Revenue by Acquisition Channel",
            text_auto=".2s",
        )

        fig_channel.update_layout(
            xaxis_title="Acquisition Channel",
            yaxis_title="Net Revenue",
        )

        st.plotly_chart(
            fig_channel,
            width="stretch",
        )

    with col2:

        fig_channel_pie = px.pie(
            channel_revenue,
            names="acquisition_channel",
            values="Revenue",
            hole=0.45,
            title="Channel Revenue Contribution",
        )

        st.plotly_chart(
            fig_channel_pie,
            width="stretch",
        )

    st.dataframe(
        channel_revenue,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    # ==============================================
    # CUSTOMER SEGMENT REVENUE
    # ==============================================

    st.subheader("Customer Segment Analysis")

    segment_revenue = (
        df.groupby("customer_segment")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
            Customers=("customer_id", "nunique"),
        )
        .reset_index()
        .sort_values(
            "Revenue",
            ascending=False,
        )
    )

    segment_revenue["Revenue Share (%)"] = (
        segment_revenue["Revenue"]
        / total_revenue * 100
        if total_revenue != 0
        else 0
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_segment = px.bar(
            segment_revenue,
            x="customer_segment",
            y="Revenue",
            title="Revenue by Customer Segment",
            text_auto=".2s",
        )

        st.plotly_chart(
            fig_segment,
            width="stretch",
        )

    with col2:

        fig_segment_pie = px.pie(
            segment_revenue,
            names="customer_segment",
            values="Revenue",
            hole=0.45,
            title="Segment Revenue Contribution",
        )

        st.plotly_chart(
            fig_segment_pie,
            width="stretch",
        )

    st.dataframe(
        segment_revenue,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    # ==============================================
    # MONTHLY REVENUE BY COUNTRY
    # ==============================================

    st.subheader("Monthly Revenue by Country")

    monthly_country = (
        df.assign(
            Month=df["ordered_at"].dt.strftime("%Y-%m")
        )
        .groupby(
            ["Month", "country_code"]
        )["net_revenue"]
        .sum()
        .reset_index()
    )

    fig_monthly_country = px.line(
        monthly_country,
        x="Month",
        y="net_revenue",
        color="country_code",
        markers=True,
        title="Monthly Country Revenue Trends",
    )

    st.plotly_chart(
        fig_monthly_country,
        width="stretch",
    )

    st.divider()

    # ==============================================
    # REVENUE PERFORMANCE SUMMARY
    # ==============================================

    st.subheader("Revenue Performance Summary")

    summary = pd.DataFrame({
        "Category": [
            "Total Revenue",
            "Total Orders",
            "Average Order Revenue",
            "Top Country",
            "Top Acquisition Channel",
            "Top Customer Segment",
        ],
        "Value": [
            f"{total_revenue:,.2f}",
            f"{total_orders:,}",
            f"{average_revenue:,.2f}",
            str(country_revenue.iloc[0]["country_code"]),
            str(channel_revenue.iloc[0]["acquisition_channel"]),
            str(segment_revenue.iloc[0]["customer_segment"]),
        ],
    })

    st.dataframe(
        summary,
        width="stretch",
        hide_index=True,
    )
