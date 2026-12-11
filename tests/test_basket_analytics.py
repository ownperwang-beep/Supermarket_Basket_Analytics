
import pytest

from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository
from src.basket_analytics import BasketAnalytics


@pytest.fixture
def analytics(tmp_path):
    """Create an isolated database with known records."""

    from pathlib import Path

    root = Path(__file__).resolve().parents[1]

    manager = DatabaseManager(
        tmp_path / "analytics_test.db",
        root / "database" / "schema.sql"
    )

    manager.initialise_database()

    repository = BasketRepository(manager)

    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1001, "2015-01-01", "bread"
    )
    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1002, "2015-01-02", "milk"
    )
    repository.add_record(
        1002, "2015-01-02", "bread"
    )
    repository.add_record(
        1002, "2015-02-01", "eggs"
    )

    return BasketAnalytics(manager)


def test_overview(analytics):
    result = analytics.get_overview()

    assert result["total_records"] == 6
    assert result["unique_members"] == 2
    assert result["unique_items"] == 3
    assert result["total_baskets"] == 3


def test_top_items(analytics):
    result = analytics.get_top_items()

    assert result[0] == ("milk", 3)
    assert result[1] == ("bread", 2)


def test_monthly_activity(analytics):
    result = analytics.get_monthly_activity()

    assert result == [
        ("2015-01", 2),
        ("2015-02", 1)
    ]


def test_basket_sizes(analytics):
    result = analytics.get_basket_sizes()

    sizes = {
        row[0]: (row[1], row[2])
        for row in result
    }

    # Three purchase records but only two unique items
    assert sizes["1001_20150101"] == (3, 2)


def test_item_co_occurrence(analytics):
    result = analytics.get_item_pairs()

    assert any(
        set([row[0], row[1]]) == {"milk", "bread"}
        and row[2] == 2
        for row in result
    )

    related = analytics.get_related_items("milk")

    assert ("bread", 2) in related
