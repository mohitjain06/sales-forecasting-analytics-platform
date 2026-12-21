
import pytest

from src.experimentation.ab_testing import analyze_ab_test


def test_ab_test_significant_result():
    result = analyze_ab_test(100, 1000, 130, 1000)

    assert result["control_conversion_rate"] == 0.10
    assert result["treatment_conversion_rate"] == 0.13
    assert result["is_statistically_significant"] == True


def test_ab_test_no_significant_difference():
    result = analyze_ab_test(100, 1000, 102, 1000)

    assert result["is_statistically_significant"] == False


def test_ab_test_invalid_conversions():
    with pytest.raises(ValueError):
        analyze_ab_test(1100, 1000, 130, 1000)


def test_ab_test_invalid_visitors():
    with pytest.raises(ValueError):
        analyze_ab_test(100, 0, 130, 1000)
