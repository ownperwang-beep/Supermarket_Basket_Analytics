
import pandas as pd

from src.data_cleaner import DataCleaner


def create_sample_data():
    """Create sample supermarket records."""

    return pd.DataFrame({
        "Member_number": [1001, 1001, 1001, 1002],
        "Date": [
            "01-01-2015",
            "01-01-2015",
            "01-01-2015",
            "02-01-2015"
        ],
        "itemDescription": [
            " Milk ",
            "Bread",
            " Milk ",
            "Eggs"
        ]
    })


def test_date_conversion():
    """Test date conversion to ISO format."""

    cleaner = DataCleaner(create_sample_data())
    result = cleaner.clean_data()

    assert result.iloc[0]["Date"] == "2015-01-01"


def test_item_standardisation():
    """Test whitespace removal and lowercase."""

    cleaner = DataCleaner(create_sample_data())
    result = cleaner.clean_data()

    assert result.iloc[0]["itemDescription"] == "milk"
    assert result.iloc[1]["itemDescription"] == "bread"


def test_duplicate_preservation():
    """Test that duplicate records are preserved."""

    cleaner = DataCleaner(create_sample_data())
    result = cleaner.clean_data()

    report = cleaner.get_report()

    assert len(result) == 4
    assert report["duplicate_rows"] == 1


def test_basket_id_generation():
    """Test deterministic basket IDs."""

    cleaner = DataCleaner(create_sample_data())
    result = cleaner.clean_data()

    assert result.iloc[0]["basket_id"] == (
        "1001_20150101"
    )


def test_basket_grouping():
    """Test grouping of distinct items."""

    cleaner = DataCleaner(create_sample_data())
    cleaner.clean_data()

    baskets = cleaner.get_baskets()

    assert len(baskets) == 2

    basket = baskets[
        baskets["basket_id"] == "1001_20150101"
    ]

    assert basket.iloc[0]["items"] == [
        "bread", "milk"
    ]


def test_invalid_date():
    """Test removal of invalid dates."""

    data = pd.DataFrame({
        "Member_number": [1001, 1002],
        "Date": ["invalid-date", "01-01-2015"],
        "itemDescription": ["milk", "bread"]
    })

    cleaner = DataCleaner(data)
    result = cleaner.clean_data()

    report = cleaner.get_report()

    assert len(result) == 1
    assert report["invalid_records"] == 1


def test_missing_item():
    """Test handling of missing item names."""

    data = pd.DataFrame({
        "Member_number": [1001, 1002],
        "Date": ["01-01-2015", "02-01-2015"],
        "itemDescription": [None, "bread"]
    })

    cleaner = DataCleaner(data)
    result = cleaner.clean_data()

    assert len(result) == 1
    assert cleaner.get_report()["invalid_records"] == 1
