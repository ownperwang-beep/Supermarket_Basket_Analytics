
"""
Main entry point for the Supermarket Basket Analytics project.

Functions:
1. Initialise the SQLite database.
2. Load and validate the supermarket CSV dataset.
3. Display the original dataset summary.
4. Clean the dataset.
5. Display the data cleaning report.
6. Generate and preview shopping baskets.
"""

import sqlite3
from pathlib import Path

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = (
    BASE_DIR
    / "data"
    / "Supermarket_dataset_PAI.csv"
)

DATABASE_DIR = BASE_DIR / "database"

DATABASE_PATH = (
    DATABASE_DIR / "supermarket.db"
)

SCHEMA_PATH = (
    DATABASE_DIR / "schema.sql"
)


# ==========================================
# 2. INITIALISE DATABASE
# ==========================================

def initialise_database():
    """
    Initialise the SQLite database using
    the existing SQL schema.
    """

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    sql_script = SCHEMA_PATH.read_text(
        encoding="utf-8"
    )

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute(
            "PRAGMA foreign_keys = ON;"
        )

        connection.executescript(
            sql_script
        )

        cursor = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name;
            """
        )

        tables = cursor.fetchall()

    print("\nDatabase Tables:")

    for table in tables:
        print(f"- {table[0]}")

    print("\nDatabase initialised successfully!")


# ==========================================
# 3. LOAD AND CLEAN DATA
# ==========================================

def process_supermarket_data():
    """
    Load, validate, clean and group
    supermarket transaction data.
    """

    # --------------------------------------
    # Step 1: Load CSV dataset
    # --------------------------------------

    loader = DataLoader(CSV_PATH)

    data = loader.load_data()

    print("\n" + "=" * 50)
    print("ORIGINAL DATASET")
    print("=" * 50)

    print("\nFirst five records:")
    print(data.head())

    # --------------------------------------
    # Step 2: Display original summary
    # --------------------------------------

    summary = loader.get_summary(data)

    print("\nDataset Summary:")

    for key, value in summary.items():
        print(f"{key}: {value}")

    # --------------------------------------
    # Step 3: Clean dataset
    # --------------------------------------

    cleaner = DataCleaner(data)

    cleaned_data = cleaner.clean_data()

    print("\n" + "=" * 50)
    print("DATA CLEANING")
    print("=" * 50)

    # --------------------------------------
    # Step 4: Display cleaning report
    # --------------------------------------

    cleaning_report = cleaner.get_report()

    print("\nData Cleaning Report:")

    for key, value in cleaning_report.items():
        print(f"{key}: {value}")

    # --------------------------------------
    # Step 5: Preview cleaned data
    # --------------------------------------

    print("\nFirst five cleaned records:")
    print(cleaned_data.head())

    # --------------------------------------
    # Step 6: Generate shopping baskets
    # --------------------------------------

    baskets = cleaner.get_baskets()

    print("\n" + "=" * 50)
    print("SHOPPING BASKETS")
    print("=" * 50)

    print("\nFirst five baskets:")
    print(baskets.head())

    print("\n" + "=" * 50)
    print("DATA PROCESSING COMPLETED")
    print("=" * 50)

    return cleaned_data, baskets


# ==========================================
# 4. MAIN PROGRAM
# ==========================================

def main():
    """
    Execute database initialisation and
    supermarket data processing.
    """

    initialise_database()

    process_supermarket_data()


if __name__ == "__main__":
    main()


