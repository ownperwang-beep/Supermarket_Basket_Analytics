
from pathlib import Path
import pandas as pd


class DataLoader:
    """
    Load and validate supermarket basket CSV data.
    """

    REQUIRED_COLUMNS = [
        "Member_number",
        "Date",
        "itemDescription"
    ]

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load_data(self):
        """Load CSV data and validate its structure."""

        # Check whether the file exists
        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"Dataset not found: {self.file_path}"
            )

        # Read the CSV file
        try:
            data = pd.read_csv(self.file_path)
        except (pd.errors.ParserError, UnicodeError) as error:
            raise ValueError(
                f"Unable to read CSV: {error}"
            ) from error

        # Check required columns
        missing_columns = [
            column
            for column in self.REQUIRED_COLUMNS
            if column not in data.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        # Check whether dataset is empty
        if data.empty:
            raise ValueError("The dataset is empty.")

        return data

    def get_summary(self, data):
        """Return basic dataset information."""

        return {
            "total_records": len(data),
            "unique_members": data["Member_number"].nunique(),
            "unique_items": data["itemDescription"].nunique(),
            "duplicate_rows": data.duplicated().sum()
        }
