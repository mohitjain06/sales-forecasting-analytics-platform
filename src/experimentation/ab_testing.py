
import numpy as np
from statsmodels.stats.proportion import (
    proportions_ztest,
    confint_proportions_2indep,
)


def analyze_ab_test(
    control_conversions: int,
    control_visitors: int,
    treatment_conversions: int,
    treatment_visitors: int,
    significance_level: float = 0.05,
) -> dict:
    """Compare control and treatment conversion rates."""

    if not (0 <= control_conversions <= control_visitors):
        raise ValueError("Invalid control conversion count.")

    if not (0 <= treatment_conversions <= treatment_visitors):
        raise ValueError("Invalid treatment conversion count.")

    if control_visitors <= 0 or treatment_visitors <= 0:
        raise ValueError("Visitor counts must be positive.")

    if not 0 < significance_level < 1:
        raise ValueError("Significance level must be between 0 and 1.")

    control_rate = control_conversions / control_visitors
    treatment_rate = treatment_conversions / treatment_visitors

    counts = np.array([treatment_conversions, control_conversions])
    visitors = np.array([treatment_visitors, control_visitors])

    z_stat, p_value = proportions_ztest(
        counts,
        visitors,
        alternative="two-sided",
    )

    ci_low, ci_high = confint_proportions_2indep(
        treatment_conversions,
        treatment_visitors,
        control_conversions,
        control_visitors,
        method="newcomb",
        alpha=significance_level,
    )

    absolute_lift = treatment_rate - control_rate
    relative_lift = (
        (absolute_lift / control_rate) * 100
        if control_rate > 0
        else None
    )

    return {
        "control_conversion_rate": control_rate,
        "treatment_conversion_rate": treatment_rate,
        "absolute_lift": absolute_lift,
        "relative_lift_percent": relative_lift,
        "z_statistic": float(z_stat),
        "p_value": float(p_value),
        "confidence_interval": (float(ci_low), float(ci_high)),
        "significance_level": significance_level,
        "is_statistically_significant": p_value < significance_level,
    }
