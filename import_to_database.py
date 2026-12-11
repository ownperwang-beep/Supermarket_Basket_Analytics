
from pathlib import Path

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner
from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository


def main():
    base_dir = Path(__file__).resolve().parent

    csv_path = (
        base_dir / "data" / "Supermarket_dataset_PAI.csv"
    )

    database_path = (
        base_dir / "database" / "supermarket.db"
    )

    schema_path = (
        base_dir / "database" / "schema.sql"
    )

    # 1. Load CSV data
    loader = DataLoader(csv_path)
    raw_data = loader.load_data()

    # 2. Clean and prepare records
    cleaner = DataCleaner(raw_data)
    cleaned_data = cleaner.clean_data()

    print("Cleaned records:", len(cleaned_data))

    # 3. Initialise SQLite
    database_manager = DatabaseManager(
        database_path,
        schema_path
    )

    database_manager.initialise_database()

    # 4. Import cleaned records
    repository = BasketRepository(database_manager)

    counts = repository.import_data(cleaned_data)

    # 5. Verify row counts
    print("\nDatabase Table Counts:")

    for table, count in counts.items():
        print(f"{table}: {count}")

    expected_counts = {
        "members": cleaned_data["Member_number"].nunique(),
        "items": cleaned_data["itemDescription"].nunique(),
        "transactions": cleaned_data["basket_id"].nunique(),
        "basket_items": len(cleaned_data)
    }

    for table, expected in expected_counts.items():
        assert counts[table] == expected, (
            f"{table}: expected {expected}, "
            f"found {counts[table]}"
        )

    # 6. Verify database integrity
    result = database_manager.check_integrity()

    print("\nDatabase Integrity:")
    print("Integrity:", result["integrity"])
    print("Foreign key errors:", result["foreign_key_errors"])

    assert result["integrity"] == "ok"
    assert result["foreign_key_errors"] == []

    print("\nDatabase import verified successfully!")


if __name__ == "__main__":
    main()
