
import streamlit as st

from src.experimentation.ab_testing import analyze_ab_test


def render():

    st.title("A/B Testing & Experiment Analysis")

    st.caption(
        "Compare control and treatment groups "
        "using statistical hypothesis testing."
    )

    st.info(
        "Enter experiment results below. "
        "The default values are illustrative, not actual business data."
    )

    with st.form("ab_testing_form"):

        st.subheader("Experiment Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Control Group")

            control_visitors = st.number_input(
                "Control Visitors",
                min_value=1,
                value=1000,
                step=100,
            )

            control_conversions = st.number_input(
                "Control Conversions",
                min_value=0,
                value=100,
                step=10,
            )

        with col2:
            st.markdown("### Treatment Group")

            treatment_visitors = st.number_input(
                "Treatment Visitors",
                min_value=1,
                value=1000,
                step=100,
            )

            treatment_conversions = st.number_input(
                "Treatment Conversions",
                min_value=0,
                value=130,
                step=10,
            )

        significance_level = st.selectbox(
            "Significance Level",
            [0.01, 0.05, 0.10],
            index=1,
            format_func=lambda x: f"{x:.0%}",
        )

        submitted = st.form_submit_button(
            "Analyze Experiment",
            type="primary",
        )

    if submitted:

        try:
            result = analyze_ab_test(
                control_conversions=int(control_conversions),
                control_visitors=int(control_visitors),
                treatment_conversions=int(treatment_conversions),
                treatment_visitors=int(treatment_visitors),
                significance_level=significance_level,
            )

            st.divider()
            st.subheader("Experiment Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Control Conversion Rate",
                f"{result['control_conversion_rate']:.2%}",
            )

            col2.metric(
                "Treatment Conversion Rate",
                f"{result['treatment_conversion_rate']:.2%}",
            )

            col3.metric(
                "Relative Lift",
                (
                    f"{result['relative_lift_percent']:.2f}%"
                    if result["relative_lift_percent"] is not None
                    else "N/A"
                ),
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "P-value",
                f"{result['p_value']:.5f}",
            )

            col2.metric(
                "Z-statistic",
                f"{result['z_statistic']:.4f}",
            )

            st.write(
                "**Absolute Lift:** "
                f"{result['absolute_lift']:.2%}"
            )

            ci_low, ci_high = result["confidence_interval"]

            st.write(
                "**Confidence Interval:** "
                f"({ci_low:.2%}, {ci_high:.2%})"
            )

            if result["is_statistically_significant"]:
                st.success(
                    "Statistically significant difference detected."
                )
            else:
                st.warning(
                    "No statistically significant difference detected."
                )

            st.caption(
                "Statistical significance does not establish "
                "business impact or causality by itself."
            )

        except ValueError as error:
            st.error(str(error))
