
import pytest

from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository
from src.algorithm_service import AlgorithmService


@pytest.fixture
def algorithm(tmp_path):
    """Create a test graph from a small SQLite database."""

    from pathlib import Path

    root = Path(__file__).resolve().parents[1]

    manager = DatabaseManager(
        tmp_path / "graph_test.db",
        root / "database" / "schema.sql"
    )

    manager.initialise_database()

    repository = BasketRepository(manager)

    # Basket 1
    repository.add_record(
        1001, "2015-01-01", "milk"
    )
    repository.add_record(
        1001, "2015-01-01", "bread"
    )
    repository.add_record(
        1001, "2015-01-01", "milk"
    )

    # Basket 2
    repository.add_record(
        1002, "2015-01-02", "milk"
    )
    repository.add_record(
        1002, "2015-01-02", "bread"
    )
    repository.add_record(
        1002, "2015-01-02", "eggs"
    )

    # Isolated product
    repository.add_record(
        1003, "2015-01-03", "butter"
    )

    service = AlgorithmService(manager)
    service.build_graph()

    return service


def test_graph_nodes(algorithm):
    assert algorithm.graph.number_of_nodes() == 4


def test_graph_edges(algorithm):
    assert algorithm.graph.has_edge(
        "milk", "bread"
    )

    assert algorithm.graph.has_edge(
        "milk", "eggs"
    )

    assert not algorithm.graph.has_edge(
        "butter", "milk"
    )


def test_edge_weights(algorithm):
    # Duplicate milk in basket 1 is not counted twice
    assert algorithm.get_edge_weight(
        "milk", "bread"
    ) == 2

    assert algorithm.get_edge_weight(
        "milk", "eggs"
    ) == 1


def test_bfs_traversal(algorithm):
    result = algorithm.bfs_traversal("milk")

    assert result[0] == "milk"
    assert set(result) == {"milk", "bread", "eggs"}
    assert "butter" not in result


def test_dfs_traversal(algorithm):
    result = algorithm.dfs_traversal("milk")

    assert result[0] == "milk"
    assert set(result) == {"milk", "bread", "eggs"}
    assert len(result) == 3


def test_related_items(algorithm):
    result = algorithm.get_related_items("milk")

    assert result[0] == ("bread", 2)
    assert ("eggs", 1) in result


def test_unknown_item(algorithm):
    with pytest.raises(ValueError):
        algorithm.bfs_traversal("unknown product")

    with pytest.raises(ValueError):
        algorithm.dfs_traversal("unknown product")


def test_graph_statistics(algorithm):
    statistics = algorithm.get_graph_statistics()

    assert statistics["nodes"] == 4
    assert statistics["edges"] == 3
    assert statistics["isolated_nodes"] == 1
    assert statistics["connected_components"] == 2
