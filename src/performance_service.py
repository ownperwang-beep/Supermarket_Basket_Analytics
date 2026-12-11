
"""
Performance measurement utilities.

This module provides reusable benchmarking
functions for the supermarket analytics project.
"""

import statistics
import time


def measure_execution(
    operation,
    runs=10,
    warmup=1
):
    """
    Measure execution time of a callable.

    Parameters
    ----------
    operation:
        Function to measure.

    runs:
        Number of measured executions.

    warmup:
        Number of unmeasured executions.

    Returns
    -------
    dict:
        Timing statistics in milliseconds.
    """

    if not callable(operation):
        raise TypeError(
            "operation must be callable."
        )

    if type(runs) is not int or runs <= 0:
        raise ValueError(
            "runs must be a positive integer."
        )

    if type(warmup) is not int or warmup < 0:
        raise ValueError(
            "warmup must be a non-negative integer."
        )

    # Warm-up runs are excluded from results.
    for _ in range(warmup):
        operation()

    timings = []

    for _ in range(runs):

        start = time.perf_counter()

        operation()

        elapsed = time.perf_counter() - start

        timings.append(elapsed * 1000)

    return {
        "runs": runs,
        "mean_ms": statistics.mean(timings),
        "std_ms": statistics.pstdev(timings),
        "min_ms": min(timings),
        "max_ms": max(timings),
        "timings_ms": timings
    }


def make_summary_row(operation_name, result):
    """
    Convert timing results into a CSV-ready row.
    """

    return {
        "Operation": operation_name,
        "Runs": result["runs"],
        "Mean (ms)": round(
            result["mean_ms"], 4
        ),
        "Std Dev (ms)": round(
            result["std_ms"], 4
        ),
        "Min (ms)": round(
            result["min_ms"], 4
        ),
        "Max (ms)": round(
            result["max_ms"], 4
        )
    }


def make_detail_rows(operation_name, result):
    """
    Convert individual timings into rows
    for detailed performance analysis.
    """

    return [
        {
            "Operation": operation_name,
            "Run": index,
            "Time (ms)": round(elapsed, 6)
        }
        for index, elapsed in enumerate(
            result["timings_ms"],
            start=1
        )
    ]
