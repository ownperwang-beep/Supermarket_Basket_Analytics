
"""
Performance evaluation for Supermarket Basket Analytics.

Measures:
1. SQLite query
2. Basket analytics
3. Graph construction
4. BFS traversal
5. DFS traversal
6. Related-item ranking

Outputs:
- performance_summary.csv
- performance_details.csv
- performance_comparison.png

All database operations are read-only.
"""

import sqlite3

from contextlib import closing
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from src.config_manager import ConfigManager
from src.database_manager import DatabaseManager
from src.basket_analytics import BasketAnalytics
from src.algorithm_service import AlgorithmService

from src.performance_service import (
    measure_execution,
    make_summary_row,
    make_detail_rows
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

config = ConfigManager(
    BASE_DIR / "config.json"
)

DATABASE_PATH = config.get_path(
    "database", "path"
)

SCHEMA_PATH = config.get_path(
    "database", "schema_path"
)

OUTPUT_DIR = BASE_DIR / "outputs" / "performance"

RUNS = 10
WARMUP = 1

START_ITEM = "whole milk"


# ==========================================
# 2. SQLITE QUERY BENCHMARK
# ==========================================

def benchmark_sql_query():
    """
    Execute a parameterised read-only SQL query.

    Each call includes connection creation,
    query execution and connection closure.
    """

    database_uri = (
        DATABASE_PATH.resolve().as_uri()
        + "?mode=ro"
    )

    with closing(
        sqlite3.connect(
            database_uri,
            uri=True
        )
    ) as connection:

        cursor = connection.execute(
            """
            SELECT
                i.item_description,
                COUNT(*) AS purchase_count
            FROM basket_items AS bi
            JOIN items AS i
                ON bi.item_id = i.item_id
            WHERE i.item_description LIKE ?
            GROUP BY i.item_description
            ORDER BY purchase_count DESC
            LIMIT 10;
            """,
            ("%milk%",)
        )

        return cursor.fetchall()


# ==========================================
# 3. ANALYTICS BENCHMARK
# ==========================================

def benchmark_analytics(analytics):
    """
    Measure the retrieval of basket size
    statistics from the database.
    """

    return analytics.get_basket_sizes()


# ==========================================
# 4. GRAPH CONSTRUCTION
# ==========================================

def benchmark_graph_construction(manager):
    """
    Construct a new graph on each execution.

    This avoids measuring only access to
    an already-built graph.
    """

    service = AlgorithmService(manager)

    service.build_graph()

    return service.graph


# ==========================================
# 5. PERFORMANCE COMPARISON CHART
# ==========================================

def save_performance_chart(
    summary_df,
    output_path
):
    """Generate a horizontal performance chart."""

    chart_data = summary_df.sort_values(
        "Mean (ms)",
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=(11, 6)
    )

    ax.barh(
        chart_data["Operation"],
        chart_data["Mean (ms)"]
    )

    ax.set_xlabel(
        "Mean Execution Time (ms)"
    )

    ax.set_title(
        "Supermarket Analytics Performance Comparison"
    )

    ax.grid(
        axis="x",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    # A logarithmic scale makes both very fast
    # operations and graph construction visible.
    if (chart_data["Mean (ms)"] > 0).all():
        ax.set_xscale("log")

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ==========================================
# 6. RUN PERFORMANCE EVALUATION
# ==========================================

def main():

    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    manager = DatabaseManager(
        DATABASE_PATH,
        SCHEMA_PATH
    )

    analytics = BasketAnalytics(
        manager
    )

    # Build a graph once for traversal and
    # recommendation benchmarks.
    algorithm = AlgorithmService(
        manager
    )

    algorithm.build_graph()

    if START_ITEM not in algorithm.graph:
        raise ValueError(
            f"Graph item not found: {START_ITEM}"
        )

    # Each entry is one independent benchmark.
    benchmarks = [
        (
            "SQLite Query",
            benchmark_sql_query
        ),
        (
            "Basket Analytics",
            lambda: benchmark_analytics(
                analytics
            )
        ),
        (
            "Graph Construction",
            lambda: benchmark_graph_construction(
                manager
            )
        ),
        (
            "BFS Traversal",
            lambda: algorithm.bfs_traversal(
                START_ITEM
            )
        ),
        (
            "DFS Traversal",
            lambda: algorithm.dfs_traversal(
                START_ITEM
            )
        ),
        (
            "Related-item Ranking",
            lambda: algorithm.get_related_items(
                START_ITEM,
                top_k=10
            )
        )
    ]

    summary_rows = []
    detail_rows = []

    print("\nPERFORMANCE EVALUATION")
    print("=" * 60)

    print(f"Database: {DATABASE_PATH.name}")
    print(f"Measured runs: {RUNS}")
    print(f"Warm-up runs: {WARMUP}")
    print("=" * 60)

    for operation_name, operation in benchmarks:

        print(
            f"\nMeasuring: {operation_name}"
        )

        result = measure_execution(
            operation,
            runs=RUNS,
            warmup=WARMUP
        )

        summary_rows.append(
            make_summary_row(
                operation_name,
                result
            )
        )

        detail_rows.extend(
            make_detail_rows(
                operation_name,
                result
            )
        )

        print(
            f"Mean: {result['mean_ms']:.4f} ms"
        )

        print(
            f"Std Dev: {result['std_ms']:.4f} ms"
        )

        print(
            f"Min: {result['min_ms']:.4f} ms"
        )

        print(
            f"Max: {result['max_ms']:.4f} ms"
        )

    # ======================================
    # 7. SAVE OUTPUTS
    # ======================================

    summary_df = pd.DataFrame(
        summary_rows
    )

    details_df = pd.DataFrame(
        detail_rows
    )

    summary_path = (
        OUTPUT_DIR
        / "performance_summary.csv"
    )

    details_path = (
        OUTPUT_DIR
        / "performance_details.csv"
    )

    chart_path = (
        OUTPUT_DIR
        / "performance_comparison.png"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    details_df.to_csv(
        details_path,
        index=False
    )

    save_performance_chart(
        summary_df,
        chart_path
    )

    print("\n" + "=" * 60)
    print("PERFORMANCE RESULTS")
    print("=" * 60)

    print(
        summary_df.to_string(
            index=False
        )
    )

    print("\nOutput files:")
    print(summary_path)
    print(details_path)
    print(chart_path)

    print(
        "\nPerformance evaluation completed."
    )


if __name__ == "__main__":
    main()
