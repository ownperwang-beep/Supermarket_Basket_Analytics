
"""
Export the complete cleaned supermarket dataset.

The original CSV and SQLite database are not modified.
"""

from pathlib import Path

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner


def main():
    base_dir = Path(__file__).resolve().parent

    source_path = (
        base_dir / "data" / "Supermarket_dataset_PAI.csv"
    )

    output_path = (
        base_dir / "outputs" / "cleaned_supermarket.csv"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load original data
    loader = DataLoader(source_path)
    raw_data = loader.load_data()

    # Clean data while preserving original purchase rows
    cleaner = DataCleaner(raw_data)
    cleaned_data = cleaner.clean_data()

    # Export complete cleaned data
    cleaned_data.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Verify the exported file
    import pandas as pd

    exported_data = pd.read_csv(output_path)

    if len(exported_data) != len(cleaned_data):
        raise ValueError(
            "Exported record count does not match cleaned data."
        )

    report = cleaner.get_report()

    print("=" * 55)
    print("CLEANED DATA EXPORT")
    print("=" * 55)

    print(f"Original records: {report['original_records']}")
    print(f"Duplicate rows: {report['duplicate_rows']}")
    print(f"Cleaned records: {len(cleaned_data)}")
    print(f"Exported records: {len(exported_data)}")

    print(f"\nOutput: {output_path}")
    print("\nExport completed successfully.")


if __name__ == "__main__":
    main()
