
import pandas as pd
import pytest

from src.data_loader import DataLoader


def test_load_valid_csv(tmp_path):
    """Test loading a valid CSV file."""

    file_path = tmp_path / "test.csv"

    data = pd.DataFrame({
        "Member_number": [1001, 1002],
        "Date": ["01-01-2015", "02-01-2015"],
        "itemDescription": ["milk", "bread"]
    })

    data.to_csv(file_path, index=False)

    loader = DataLoader(file_path)
    result = loader.load_data()

    assert len(result) == 2
    assert list(result.columns) == [
        "Member_number",
        "Date",
        "itemDescription"
    ]


def test_missing_file(tmp_path):
    """Test handling of a missing CSV file."""

    file_path = tmp_path / "missing.csv"

    loader = DataLoader(file_path)

    with pytest.raises(FileNotFoundError):
        loader.load_data()


def test_missing_columns(tmp_path):
    """Test validation of required columns."""

    file_path = tmp_path / "invalid.csv"

    data = pd.DataFrame({
        "Member_number": [1001],
        "Date": ["01-01-2015"]
    })

    data.to_csv(file_path, index=False)

    loader = DataLoader(file_path)

    with pytest.raises(ValueError):
        loader.load_data()


def test_empty_dataset(tmp_path):
    """Test handling of an empty dataset."""

    file_path = tmp_path / "empty.csv"

    data = pd.DataFrame(columns=[
        "Member_number",
        "Date",
        "itemDescription"
    ])

    data.to_csv(file_path, index=False)

    loader = DataLoader(file_path)

    with pytest.raises(ValueError):
        loader.load_data()


def test_dataset_summary(tmp_path):
    """Test basic dataset statistics."""

    file_path = tmp_path / "summary.csv"

    data = pd.DataFrame({
        "Member_number": [1001, 1001, 1002],
        "Date": [
            "01-01-2015",
            "01-01-2015",
            "02-01-2015"
        ],
        "itemDescription": [
            "milk", "milk", "bread"
        ]
    })

    data.to_csv(file_path, index=False)

    loader = DataLoader(file_path)
    result = loader.load_data()
    summary = loader.get_summary(result)

    assert summary["total_records"] == 3
    assert summary["unique_members"] == 2
    assert summary["unique_items"] == 2
    assert summary["duplicate_rows"] == 1
