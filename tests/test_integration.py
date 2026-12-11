
"""
Integration tests for Supermarket Basket Analytics.

Tests relationships between:
- Original CSV and SQLite
- SQLite and BasketAnalytics
- SQLite and AlgorithmService
- Graph construction and BFS/DFS
- Demo database and CRUD operations

The original database is never modified.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository
from src.basket_analytics import BasketAnalytics
from src.algorithm_service import AlgorithmService
from src.database_management_page import create_demo_database


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_PATH = (
    BASE_DIR / "data" / "Supermarket_dataset_PAI.csv"
)

DATABASE_PATH = (
    BASE_DIR / "database" / "supermarket.db"
)

SCHEMA_PATH = (
    BASE_DIR / "database" / "schema.sql"
)


# ==========================================
# 2. SHARED TEST FIXTURES
# ==========================================

@pytest.fixture(scope="module")
def database_manager():
    """
    Connect to the existing original database.
    Integration tests must not write to it.
    """

    assert DATABASE_PATH.is_file(), (
        f"Database does not exist: {DATABASE_PATH}"
    )

    return DatabaseManager(
        DATABASE_PATH,
        SCHEMA_PATH
    )


@pytest.fixture(scope="module")
def analytics_service(database_manager):
    """Create analytics service using real data."""

    return BasketAnalytics(database_manager)


@pytest.fixture(scope="module")
def algorithm_service(database_manager):
    """Build the graph once for integration tests."""

    service = AlgorithmService(database_manager)

    service.build_graph()

    return service


# ==========================================
# TEST 1: CSV AND SQLITE CONSISTENCY
# ==========================================

def test_csv_sqlite_consistency():
    """
    Verify that the number of source CSV rows
    matches the imported purchase record count.
    """

    assert CSV_PATH.is_file(), (
        f"CSV file does not exist: {CSV_PATH}"
    )

    source_df = pd.read_csv(CSV_PATH)

    with sqlite3.connect(
        f"{DATABASE_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    ) as connection:

        database_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items;
            """
        ).fetchone()[0]

    assert len(source_df) == database_count

    assert database_count == 38765


# ==========================================
# TEST 2: SQLITE AND BASKET ANALYTICS
# ==========================================

def test_database_analytics_consistency(
    analytics_service
):
    """
    Compare BasketAnalytics results with
    independent SQL queries.
    """

    overview = analytics_service.get_overview()

    with sqlite3.connect(
        f"{DATABASE_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    ) as connection:

        sql_counts = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM members),
                (SELECT COUNT(*) FROM items),
                (SELECT COUNT(*) FROM transactions),
                (SELECT COUNT(*) FROM basket_items);
            """
        ).fetchone()

    members, items, baskets, records = sql_counts

    assert overview["unique_members"] == members
    assert overview["unique_items"] == items
    assert overview["total_baskets"] == baskets
    assert overview["total_records"] == records

    assert sql_counts == (
        3898,
        167,
        14963,
        38765
    )


# ==========================================
# TEST 3: SQLITE AND GRAPH WEIGHTS
# ==========================================

def test_database_graph_consistency(
    algorithm_service
):
    """
    Verify a real graph edge weight using SQL.

    Co-occurrence is based on distinct baskets,
    rather than duplicated purchase rows.
    """

    item_a = "whole milk"
    item_b = "other vegetables"

    graph = algorithm_service.graph

    assert graph.has_node(item_a)
    assert graph.has_node(item_b)
    assert graph.has_edge(item_a, item_b)

    graph_weight = graph[item_a][item_b]["weight"]

    with sqlite3.connect(
        f"{DATABASE_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    ) as connection:

        sql_weight = connection.execute(
            """
            SELECT COUNT(*)
            FROM (
                SELECT DISTINCT bi1.basket_id
                FROM basket_items AS bi1
                JOIN items AS i1
                    ON bi1.item_id = i1.item_id
                WHERE i1.item_description = ?
                  AND EXISTS (
                      SELECT 1
                      FROM basket_items AS bi2
                      JOIN items AS i2
                          ON bi2.item_id = i2.item_id
                      WHERE bi2.basket_id = bi1.basket_id
                        AND i2.item_description = ?
                  )
            ) AS matching_baskets;
            """,
            (item_a, item_b)
        ).fetchone()[0]

    assert graph_weight == sql_weight
    assert graph_weight == 222


# ==========================================
# TEST 4: GRAPH, BFS AND DFS
# ==========================================

def test_graph_traversal_integration(
    algorithm_service
):
    """
    Check that BFS and DFS traverse the same
    connected component in the generated graph.
    """

    graph = algorithm_service.graph

    start_item = "whole milk"

    bfs_result = algorithm_service.bfs_traversal(
        start_item
    )

    dfs_result = algorithm_service.dfs_traversal(
        start_item
    )

    assert bfs_result[0] == start_item
    assert dfs_result[0] == start_item

    # All items in this dataset form one component.
    assert len(bfs_result) == 167
    assert len(dfs_result) == 167

    # Every item must be visited only once.
    assert len(bfs_result) == len(set(bfs_result))
    assert len(dfs_result) == len(set(dfs_result))

    # The traversal orders may differ, but the
    # visited products must be identical.
    assert set(bfs_result) == set(dfs_result)

    assert set(bfs_result) == set(graph.nodes())


# ==========================================
# TEST 5: DEMO DATABASE CRUD ISOLATION
# ==========================================

def test_demo_database_crud_isolation(tmp_path):
    """
    Create a temporary demo database from
    the original dataset.

    Perform Create, Update and Delete in
    the demo copy only.

    Confirm that the original database
    remains unchanged.
    """

    demo_path = tmp_path / "integration_demo.db"

    # Count original purchase records
    with sqlite3.connect(
        f"{DATABASE_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    ) as connection:

        original_count_before = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items;
            """
        ).fetchone()[0]

    # Create a separate database copy
    create_demo_database(
        DATABASE_PATH,
        demo_path
    )

    assert demo_path.is_file()

    demo_manager = DatabaseManager(
        demo_path,
        SCHEMA_PATH
    )

    demo_repository = BasketRepository(
        demo_manager
    )

    # CREATE
    record_id = demo_repository.add_record(
        9999999,
        "2015-01-01",
        "integration test product"
    )

    assert record_id is not None

    with sqlite3.connect(demo_path) as connection:

        created_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items
            WHERE basket_item_id = ?;
            """,
            (record_id,)
        ).fetchone()[0]

    assert created_count == 1

    # UPDATE
    updated = demo_repository.update_record(
        record_id,
        "updated integration product"
    )

    assert updated is True

    with sqlite3.connect(demo_path) as connection:

        updated_item = connection.execute(
            """
            SELECT i.item_description
            FROM basket_items AS bi
            JOIN items AS i
                ON bi.item_id = i.item_id
            WHERE bi.basket_item_id = ?;
            """,
            (record_id,)
        ).fetchone()

    assert updated_item is not None
    assert updated_item[0] == (
        "updated integration product"
    )

    # DELETE
    deleted = demo_repository.delete_record(
        record_id
    )

    assert deleted is True

    with sqlite3.connect(demo_path) as connection:

        final_demo_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items;
            """
        ).fetchone()[0]

        deleted_record_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items
            WHERE basket_item_id = ?;
            """,
            (record_id,)
        ).fetchone()[0]

    assert deleted_record_count == 0
    assert final_demo_count == original_count_before

    # Verify original database is unchanged
    with sqlite3.connect(
        f"{DATABASE_PATH.resolve().as_uri()}?mode=ro",
        uri=True
    ) as connection:

        original_count_after = connection.execute(
            """
            SELECT COUNT(*)
            FROM basket_items;
            """
        ).fetchone()[0]

    assert original_count_after == original_count_before
    assert original_count_after == 38765
