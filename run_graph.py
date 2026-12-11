
from pathlib import Path

from src.database_manager import DatabaseManager
from src.algorithm_service import AlgorithmService


def main():
    base_dir = Path(__file__).resolve().parent

    database_path = (
        base_dir / "database" / "supermarket.db"
    )

    schema_path = (
        base_dir / "database" / "schema.sql"
    )

    if not database_path.is_file():
        raise FileNotFoundError(
            f"Database not found: {database_path}"
        )

    manager = DatabaseManager(
        database_path,
        schema_path
    )

    algorithm = AlgorithmService(manager)

    # Step 1: Build graph
    algorithm.build_graph()

    # Step 2: Display graph statistics
    print("\nGRAPH STATISTICS")

    statistics = algorithm.get_graph_statistics()

    for key, value in statistics.items():
        print(f"{key}: {value}")

    # Step 3: Check known item relationships
    print("\nEDGE WEIGHT VERIFICATION")

    pairs = [
        ("whole milk", "other vegetables"),
        ("whole milk", "rolls/buns"),
        ("whole milk", "yogurt")
    ]

    for item_a, item_b in pairs:
        weight = algorithm.get_edge_weight(
            item_a, item_b
        )

        print(f"{item_a} + {item_b}: {weight}")

    # Step 4: BFS
    print("\nBFS TRAVERSAL")

    bfs_result = algorithm.bfs_traversal(
        "whole milk"
    )

    print("Visited nodes:", len(bfs_result))
    print("First 15 nodes:", bfs_result[:15])

    # Step 5: DFS
    print("\nDFS TRAVERSAL")

    dfs_result = algorithm.dfs_traversal(
        "whole milk"
    )

    print("Visited nodes:", len(dfs_result))
    print("First 15 nodes:", dfs_result[:15])

    # Step 6: Related item recommendation
    print("\nTOP 10 RELATED ITEMS")

    related = algorithm.get_related_items(
        "whole milk",
        top_k=10
    )

    for item, weight in related:
        print(f"{item}: {weight}")

    # Step 7: Verify important edge weights
    assert algorithm.get_edge_weight(
        "whole milk", "other vegetables"
    ) == 222

    assert algorithm.get_edge_weight(
        "whole milk", "rolls/buns"
    ) == 209

    assert algorithm.get_edge_weight(
        "whole milk", "yogurt"
    ) == 167

    print("\nGraph verification successful!")


if __name__ == "__main__":
    main()
