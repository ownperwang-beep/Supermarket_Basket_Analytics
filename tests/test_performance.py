
"""
Unit tests for the performance measurement service.
"""

import pytest

from src.performance_service import (
    measure_execution,
    make_summary_row,
    make_detail_rows
)


# ==========================================
# TEST 1: MEASUREMENT STRUCTURE
# ==========================================

def test_performance_measurement():

    result = measure_execution(
        lambda: sum(range(100)),
        runs=5,
        warmup=1
    )

    assert result["runs"] == 5

    assert len(result["timings_ms"]) == 5

    assert result["mean_ms"] >= 0
    assert result["std_ms"] >= 0
    assert result["min_ms"] >= 0
    assert result["max_ms"] >= result["min_ms"]


# ==========================================
# TEST 2: INVALID INPUTS
# ==========================================

def test_invalid_performance_parameters():

    with pytest.raises(ValueError):
        measure_execution(
            lambda: None,
            runs=0
        )

    with pytest.raises(ValueError):
        measure_execution(
            lambda: None,
            warmup=-1
        )

    with pytest.raises(TypeError):
        measure_execution(
            "not a function"
        )


# ==========================================
# TEST 3: SUMMARY AND DETAIL OUTPUTS
# ==========================================

def test_performance_result_format():

    result = {
        "runs": 3,
        "mean_ms": 2.0,
        "std_ms": 0.5,
        "min_ms": 1.5,
        "max_ms": 2.5,
        "timings_ms": [1.5, 2.0, 2.5]
    }

    summary = make_summary_row(
        "Test Operation",
        result
    )

    details = make_detail_rows(
        "Test Operation",
        result
    )

    assert summary["Operation"] == "Test Operation"
    assert summary["Runs"] == 3
    assert summary["Mean (ms)"] == 2.0

    assert len(details) == 3

    assert details[0]["Run"] == 1
    assert details[0]["Time (ms)"] == 1.5

    assert details[-1]["Run"] == 3
    assert details[-1]["Time (ms)"] == 2.5
