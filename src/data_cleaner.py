import pandas as pd


class DataCleaner:
    """
    Clean supermarket basket data while preserving
    the original purchase records.
    """

    REQUIRED_COLUMNS = [
        "Member_number",
        "Date",
        "itemDescription"
    ]

    def __init__(self, data):
        self.raw_data = data.copy()
        self.cleaned_data = None
        self.report = {}

    def clean_data(self):
        """Validate and prepare basket records."""

        data = self.raw_data.copy()

        # 1. Validate required columns
        missing_columns = [
            col for col in self.REQUIRED_COLUMNS
            if col not in data.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing columns: {missing_columns}"
            )

        # 2. Record original data quality statistics
        self.report["original_records"] = len(data)
        self.report["duplicate_rows"] = int(
            data.duplicated().sum()
        )

        self.report["missing_values"] = (
            data[self.REQUIRED_COLUMNS]
            .isna()
            .sum()
            .to_dict()
        )

        # 3. Preserve original row identity
        data["source_row_number"] = range(
            1, len(data) + 1
        )

        # 4. Standardise item descriptions
        data["itemDescription"] = (
            data["itemDescription"]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        # Treat empty item names as missing
        data["itemDescription"] = (
            data["itemDescription"]
            .replace("", pd.NA)
        )

        # 5. Convert member numbers
        data["Member_number"] = pd.to_numeric(
            data["Member_number"],
            errors="coerce"
        )

        invalid_members = (
            data["Member_number"].isna()
            | (data["Member_number"] % 1 != 0)
        )

        # 6. Convert dates (DD-MM-YYYY)
        data["Date"] = pd.to_datetime(
            data["Date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        # 7. Identify invalid records
        invalid_records = (
            invalid_members
            | data["Date"].isna()
            | data["itemDescription"].isna()
        )

        self.report["invalid_records"] = int(
            invalid_records.sum()
        )

        # Exclude invalid records from the prepared view
        # Raw records remain preserved in self.raw_data
        data = data.loc[~invalid_records].copy()

        data["Member_number"] = (
            data["Member_number"].astype(int)
        )

        # 8. Generate deterministic Basket ID
        data["basket_id"] = (
            data["Member_number"].astype(str)
            + "_"
            + data["Date"].dt.strftime("%Y%m%d")
        )

        # 9. Convert dates to ISO format
        data["Date"] = (
            data["Date"].dt.strftime("%Y-%m-%d")
        )

        # 10. Final data quality summary
        self.report["cleaned_records"] = len(data)

        self.report["unique_members"] = (
            data["Member_number"].nunique()
        )

        self.report["unique_items"] = (
            data["itemDescription"].nunique()
        )

        self.report["total_baskets"] = (
            data["basket_id"].nunique()
        )

        self.cleaned_data = data

        return data

    def get_report(self):
        """Return the data cleaning report."""
        return self.report.copy()

    def get_baskets(self):
        """Group distinct items within each basket."""

        if self.cleaned_data is None:
            raise ValueError(
                "Run clean_data() before get_baskets()."
            )

        baskets = (
            self.cleaned_data
            .groupby("basket_id")["itemDescription"]
            .apply(lambda items: sorted(set(items)))
            .reset_index(name="items")
        )

        return baskets
