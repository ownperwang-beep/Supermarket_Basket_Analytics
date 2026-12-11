
import sqlite3
from io import BytesIO

import pandas as pd

from src.database_management_page import (
    create_demo_database,
    prepare_downloads
)


# ==========================================
# TEST 1: DEMO DATABASE ISOLATION
# ==========================================

def test_demo_database_is_independent(tmp_path):
    """
    Verify that the demo database is independent
    from the original SQLite database.

    Changes made to the demo database must not
    affect the original database.
    """

    # Create temporary database paths
    source_path = tmp_path / "original.db"
    demo_path = tmp_path / "demo.db"

    # Create a sample original database
    with sqlite3.connect(source_path) as conn:

        conn.execute(
            """
            CREATE TABLE sample (
                id INTEGER PRIMARY KEY,
                item_name TEXT NOT NULL
            );
            """
        )

        conn.execute(
            """
            INSERT INTO sample (id, item_name)
            VALUES (?, ?);
            """,
            (1, "milk")
        )

    # Create a separate demo database
    create_demo_database(
        source_path,
        demo_path
    )

    # Verify the demo database was created
    assert demo_path.exists()

    # Modify only the demo database
    with sqlite3.connect(demo_path) as conn:

        conn.execute(
            """
            INSERT INTO sample (id, item_name)
            VALUES (?, ?);
            """,
            (2, "bread")
        )

    # Check original database
    with sqlite3.connect(source_path) as conn:

        original_records = conn.execute(
            """
            SELECT id, item_name
            FROM sample
            ORDER BY id;
            """
        ).fetchall()

    # Check demo database
    with sqlite3.connect(demo_path) as conn:

        demo_records = conn.execute(
            """
            SELECT id, item_name
            FROM sample
            ORDER BY id;
            """
        ).fetchall()

    # Original data must remain unchanged
    assert original_records == [
        (1, "milk")
    ]

    # Demo database contains the additional record
    assert demo_records == [
        (1, "milk"),
        (2, "bread")
    ]


# ==========================================
# TEST 2: CSV AND EXCEL EXPORT
# ==========================================

def test_csv_excel_export():
    """
    Verify that CSV and Excel exports preserve
    the original records and column structure.
    """

    # Prepare sample purchase records
    sample_data = pd.DataFrame(
        {
            "Record ID": [1, 2, 3],
            "Member Number": [1001, 1002, 1003],
            "Transaction Date": [
                "2015-01-01",
                "2015-01-02",
                "2015-01-03"
            ],
            "Item Description": [
                "whole milk",
                "bread",
                "yogurt"
            ],
            "Basket ID": [
                "1001_20150101",
                "1002_20150102",
                "1003_20150103"
            ]
        }
    )

    # Generate CSV and Excel files in memory
    csv_data, excel_data = prepare_downloads(
        sample_data
    )

    # Verify that both exports contain data
    assert len(csv_data) > 0
    assert len(excel_data) > 0

    # Read the CSV export
    csv_result = pd.read_csv(
        BytesIO(csv_data)
    )

    # Read the Excel export
    excel_result = pd.read_excel(
        BytesIO(excel_data)
    )

    # Verify column names
    assert list(csv_result.columns) == list(
        sample_data.columns
    )

    assert list(excel_result.columns) == list(
        sample_data.columns
    )

    # Verify record counts
    assert len(csv_result) == 3
    assert len(excel_result) == 3

    # Verify CSV data matches source
    pd.testing.assert_frame_equal(
        csv_result,
        sample_data
    )

    # Verify Excel data matches source
    pd.testing.assert_frame_equal(
        excel_result,
        sample_data
    )
