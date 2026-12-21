import pandas as pd
import plotly.express as px
import streamlit as st


def render(df):

    st.title("Advanced Customer Analytics")

    st.caption(
        "Customer acquisition, retention, lifetime revenue "
        "and churn-risk analysis."
    )

    required = {
        "customer_id",
        "order_id",
        "ordered_at",
        "order_status",
        "net_revenue",
    }

    missing = required.difference(df.columns)

    if missing:
        st.error(f"Missing required columns: {sorted(missing)}")
        return

    data = df.copy()

    data["ordered_at"] = pd.to_datetime(
        data["ordered_at"],
        utc=True,
        errors="coerce",
    )

    data = data[
        data["order_status"].isin(
            ["completed", "partially_refunded"]
        )
    ].dropna(
        subset=["customer_id", "ordered_at"]
    )

    if data.empty:
        st.warning("No valid purchase data available.")
        return

    data["Month"] = (
        data["ordered_at"]
        .dt.tz_convert(None)
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # --------------------------------------------------
    # MONTHLY CUSTOMER ACQUISITION
    # --------------------------------------------------

    st.subheader("Monthly Customer Acquisition")

    first_purchase = (
        data.groupby("customer_id")["Month"]
        .min()
        .reset_index(name="First_Purchase_Month")
    )

    acquisition = (
        first_purchase.groupby("First_Purchase_Month")
        .size()
        .reset_index(name="New_Customers")
    )

    monthly_customers = (
        data.groupby("Month")["customer_id"]
        .nunique()
        .reset_index(name="Active_Customers")
    )

    acquisition = acquisition.merge(
        monthly_customers,
        left_on="First_Purchase_Month",
        right_on="Month",
        how="outer",
    )

    acquisition["New_Customers"] = (
        acquisition["New_Customers"].fillna(0)
    )

    acquisition["Active_Customers"] = (
        acquisition["Active_Customers"].fillna(0)
    )

    acquisition = acquisition.sort_values(
        "First_Purchase_Month"
    )

    fig = px.line(
        acquisition,
        x="First_Purchase_Month",
        y=["New_Customers", "Active_Customers"],
        markers=True,
        title="New vs Active Customers",
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    # --------------------------------------------------
    # COHORT RETENTION
    # --------------------------------------------------

    st.subheader("Customer Cohort Retention")

    cohort_data = data.merge(
        first_purchase,
        on="customer_id",
        how="left",
    )

    cohort_data["Cohort_Index"] = (
        (cohort_data["Month"].dt.year -
         cohort_data["First_Purchase_Month"].dt.year) * 12
        +
        (cohort_data["Month"].dt.month -
         cohort_data["First_Purchase_Month"].dt.month)
    )

    cohort_table = cohort_data.pivot_table(
        index="First_Purchase_Month",
        columns="Cohort_Index",
        values="customer_id",
        aggfunc="nunique",
    )

    cohort_size = cohort_table.iloc[:, 0]

    retention = cohort_table.divide(
        cohort_size,
        axis=0,
    ) * 100

    retention = retention.round(1)

    st.caption(
        "Each row represents customers acquired in that month. "
        "Percentages show how many returned in later months."
    )

    st.dataframe(
        retention.style.format("{:.1f}%"),
        width="stretch",
    )

    fig_cohort = px.imshow(
        retention,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="Blues",
        title="Cohort Retention Heatmap (%)",
        labels={
            "x": "Months Since First Purchase",
            "y": "Acquisition Cohort",
            "color": "Retention %",
        },
    )

    st.plotly_chart(fig_cohort, width="stretch")

    st.divider()

    # --------------------------------------------------
    # HISTORICAL CUSTOMER LIFETIME VALUE
    # --------------------------------------------------

    st.subheader("Historical Customer Lifetime Value")

    customer_value = (
        data.groupby("customer_id")
        .agg(
            Total_Orders=("order_id", "nunique"),
            Historical_Revenue=("net_revenue", "sum"),
            First_Purchase=("ordered_at", "min"),
            Last_Purchase=("ordered_at", "max"),
        )
        .reset_index()
    )

    customer_value["Historical_CLV"] = (
        customer_value["Historical_Revenue"]
    )

    customer_value["Average_Order_Value"] = (
        customer_value["Historical_Revenue"]
        / customer_value["Total_Orders"].clip(lower=1)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Historical CLV",
        f"{customer_value['Historical_CLV'].mean():,.2f}",
    )

    col2.metric(
        "Highest Customer Revenue",
        f"{customer_value['Historical_CLV'].max():,.2f}",
    )

    col3.metric(
        "Median Customer Revenue",
        f"{customer_value['Historical_CLV'].median():,.2f}",
    )

    fig_clv = px.histogram(
        customer_value,
        x="Historical_CLV",
        nbins=30,
        title="Historical Revenue per Customer",
    )

    st.plotly_chart(fig_clv, width="stretch")

    st.dataframe(
        customer_value.sort_values(
            "Historical_CLV",
            ascending=False,
        ).head(20),
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Historical CLV is cumulative observed net revenue per customer, "
        "not a future lifetime-value prediction or profit estimate."
    )

    st.divider()

    # --------------------------------------------------
    # CUSTOMER CHURN RISK
    # --------------------------------------------------

    st.subheader("Customer Churn Risk Analysis")

    reference_date = (
        data["ordered_at"].max() + pd.Timedelta(days=1)
    )

    churn = (
        data.groupby("customer_id")
        .agg(
            Last_Purchase=("ordered_at", "max"),
            Total_Orders=("order_id", "nunique"),
            Total_Revenue=("net_revenue", "sum"),
        )
        .reset_index()
    )

    churn["Days_Since_Last_Purchase"] = (
        reference_date - churn["Last_Purchase"]
    ).dt.days

    def churn_category(days):

        if days <= 30:
            return "Active"

        elif days <= 60:
            return "Low Risk"

        elif days <= 90:
            return "Medium Risk"

        return "High Risk"

    churn["Churn_Risk"] = (
        churn["Days_Since_Last_Purchase"]
        .apply(churn_category)
    )

    risk_summary = (
        churn.groupby("Churn_Risk")
        .agg(
            Customers=("customer_id", "count"),
            Revenue=("Total_Revenue", "sum"),
        )
        .reindex(
            ["Active", "Low Risk", "Medium Risk", "High Risk"],
            fill_value=0,
        )
        .reset_index()
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_risk = px.pie(
            risk_summary,
            names="Churn_Risk",
            values="Customers",
            hole=0.45,
            title="Customer Churn Risk Distribution",
        )

        st.plotly_chart(fig_risk, width="stretch")

    with col2:

        fig_revenue = px.bar(
            risk_summary,
            x="Churn_Risk",
            y="Revenue",
            title="Revenue by Churn Risk",
            text_auto=".2s",
        )

        st.plotly_chart(fig_revenue, width="stretch")

    st.dataframe(
        risk_summary,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Risk categories use days since last observed purchase. "
        "They are heuristic indicators, not validated churn predictions."
    )

    st.subheader("Customer Risk Details")

    st.dataframe(
        churn.sort_values(
            "Days_Since_Last_Purchase",
            ascending=False,
        ),
        width="stretch",
        hide_index=True,
    )

    # --------------------------------------------------
    # BUSINESS INTELLIGENCE
    # --------------------------------------------------

    st.divider()

    st.title("Business Intelligence")

    st.caption(
        "Strategic insights into revenue concentration, "
        "customer segments and business performance."
    )

    # Revenue by country
    country_bi = (
        data.groupby("country_code")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
            Customers=("customer_id", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    # Revenue by acquisition channel
    channel_bi = (
        data.groupby("acquisition_channel")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    ) if "acquisition_channel" in data.columns else pd.DataFrame()

    # Revenue by customer segment
    segment_bi = (
        data.groupby("customer_segment")
        .agg(
            Revenue=("net_revenue", "sum"),
            Orders=("order_id", "nunique"),
            Customers=("customer_id", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    ) if "customer_segment" in data.columns else pd.DataFrame()

    total_bi_revenue = data["net_revenue"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Business Revenue",
        f"{total_bi_revenue:,.2f}",
    )

    col2.metric(
        "Leading Country",
        country_bi.iloc[0]["country_code"],
    )

    col3.metric(
        "Countries Served",
        f"{data['country_code'].nunique():,}",
    )

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            px.bar(
                country_bi.head(10),
                x="country_code",
                y="Revenue",
                title="Top Countries by Revenue",
                text_auto=".2s",
            ),
            width="stretch",
        )

    with col2:

        if not channel_bi.empty:

            st.plotly_chart(
                px.pie(
                    channel_bi,
                    names="acquisition_channel",
                    values="Revenue",
                    hole=0.45,
                    title="Revenue Contribution by Channel",
                ),
                width="stretch",
            )

    if not segment_bi.empty:

        st.subheader("Customer Segment Performance")

        st.dataframe(
            segment_bi,
            width="stretch",
            hide_index=True,
        )

    st.subheader("Country Performance Details")

    st.dataframe(
        country_bi,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Strategic Business Insights")

    st.write(
        f"• Highest revenue country: "
        f"{country_bi.iloc[0]['country_code']}."
    )

    if not channel_bi.empty:

        st.write(
            f"• Leading acquisition channel: "
            f"{channel_bi.iloc[0]['acquisition_channel']}."
        )

    if not segment_bi.empty:

        st.write(
            f"• Highest revenue customer segment: "
            f"{segment_bi.iloc[0]['customer_segment']}."
        )