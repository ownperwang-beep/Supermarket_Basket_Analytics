
import pytest

from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository


@pytest.fixture
def repository(tmp_path):
    """Create an isolated SQLite database for testing."""

    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    schema_path = project_root / "database" / "schema.sql"
    database_path = tmp_path / "test_supermarket.db"

    manager = DatabaseManager(database_path, schema_path)
    manager.initialise_database()

    return BasketRepository(manager)


def test_create_record(repository):
    record_id = repository.add_record(
        1001, "2015-01-01", "milk"
    )

    records = repository.search_records(
        member_number=1001
    )

    assert len(records) == 1
    assert records[0][0] == record_id
    assert records[0][3] == "milk"


def test_read_record(repository):
    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1002, "2015-01-02", "bread"
    )

    records = repository.search_records(
        item_description="milk"
    )

    assert len(records) == 1
    assert records[0][1] == 1001


def test_update_record(repository):
    record_id = repository.add_record(
        1001, "2015-01-01", "milk"
    )

    updated = repository.update_record(
        record_id, "bread"
    )

    records = repository.search_records(
        member_number=1001
    )

    assert updated is True
    assert records[0][3] == "bread"


def test_delete_record(repository):
    record_id = repository.add_record(
        1001, "2015-01-01", "milk"
    )

    deleted = repository.delete_record(record_id)

    assert deleted is True
    assert repository.search_records(
        member_number=1001
    ) == []


def test_date_filter(repository):
    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1001, "2015-02-01", "bread"
    )

    records = repository.search_records(
        start_date="2015-01-01",
        end_date="2015-01-31"
    )

    assert len(records) == 1
    assert records[0][3] == "milk"


def test_duplicate_purchase(repository):
    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1001, "2015-01-01", "milk"
    )

    records = repository.search_records(
        member_number=1001
    )

    assert len(records) == 2


def test_invalid_date(repository):
    with pytest.raises(ValueError):
        repository.add_record(
            1001, "invalid-date", "milk"
        )
