
from collections import deque
from itertools import combinations

import networkx as nx


class AlgorithmService:
    """
    Build and analyse an item co-occurrence graph.

    Nodes represent supermarket items.
    Edges represent items purchased in the same basket.
    Edge weights count distinct baskets containing each pair.
    """

    def __init__(self, database_manager):
        self.database_manager = database_manager
        self.graph = nx.Graph()

    def build_graph(self):
        """Construct a weighted undirected item graph."""

        conn = self.database_manager.get_connection()

        try:
            # Retrieve all known products
            items = conn.execute(
                """
                SELECT item_description
                FROM items
                ORDER BY item_description;
                """
            ).fetchall()

            # Retrieve distinct basket-item combinations
            records = conn.execute(
                """
                SELECT DISTINCT
                    bi.basket_id,
                    i.item_description
                FROM basket_items AS bi
                JOIN items AS i
                    ON bi.item_id = i.item_id
                ORDER BY
                    bi.basket_id,
                    i.item_description;
                """
            ).fetchall()

        finally:
            conn.close()

        # Rebuild from scratch for repeatability
        self.graph.clear()

        # Include isolated items as nodes
        self.graph.add_nodes_from(
            item_name for (item_name,) in items
        )

        # Group distinct items by basket
        baskets = {}

        for basket_id, item_name in records:
            baskets.setdefault(
                basket_id, set()
            ).add(item_name)

        # Build edges from all unique item pairs
        for basket_items in baskets.values():
            for item_a, item_b in combinations(
                sorted(basket_items), 2
            ):
                if self.graph.has_edge(item_a, item_b):
                    self.graph[item_a][item_b]["weight"] += 1
                else:
                    self.graph.add_edge(
                        item_a,
                        item_b,
                        weight=1
                    )

        return self.graph

    def _check_item(self, item_name):
        """Validate an item before graph operations."""

        if self.graph.number_of_nodes() == 0:
            raise RuntimeError(
                "Build the graph before running algorithms."
            )

        item_name = str(item_name).strip().lower()

        if item_name not in self.graph:
            raise ValueError(
                f"Item not found in graph: {item_name}"
            )

        return item_name

    # ==========================================
    # BREADTH-FIRST SEARCH
    # ==========================================

    def bfs_traversal(self, start_item):
        """Traverse reachable items breadth-first."""

        start_item = self._check_item(start_item)

        visited = {start_item}
        queue = deque([start_item])
        result = []

        while queue:
            current = queue.popleft()
            result.append(current)

            for neighbour in sorted(
                self.graph.neighbors(current)
            ):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)

        return result

    # ==========================================
    # DEPTH-FIRST SEARCH
    # ==========================================

    def dfs_traversal(self, start_item):
        """Traverse reachable items depth-first."""

        start_item = self._check_item(start_item)

        visited = set()
        result = []
        stack = [start_item]

        while stack:
            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)
            result.append(current)

            # Reverse order so traversal remains predictable
            neighbours = sorted(
                self.graph.neighbors(current),
                reverse=True
            )

            for neighbour in neighbours:
                if neighbour not in visited:
                    stack.append(neighbour)

        return result

    # ==========================================
    # RELATED ITEM RECOMMENDATION
    # ==========================================

    def get_related_items(self, item_name, top_k=10):
        """Rank directly connected products by edge weight."""

        item_name = self._check_item(item_name)

        if top_k <= 0:
            raise ValueError(
                "top_k must be a positive integer."
            )

        related_items = []

        for neighbour in self.graph.neighbors(item_name):
            weight = self.graph[item_name][neighbour]["weight"]

            related_items.append(
                (neighbour, weight)
            )

        related_items.sort(
            key=lambda pair: (-pair[1], pair[0])
        )

        return related_items[:top_k]

    # ==========================================
    # GRAPH STATISTICS
    # ==========================================

    def get_graph_statistics(self):
        """Return basic graph structure information."""

        if self.graph.number_of_nodes() == 0:
            raise RuntimeError(
                "Build the graph before requesting statistics."
            )

        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "isolated_nodes": nx.number_of_isolates(
                self.graph
            ),
            "connected_components": (
                nx.number_connected_components(self.graph)
            )
        }

    def get_edge_weight(self, item_a, item_b):
        """Return co-occurrence count for an item pair."""

        item_a = self._check_item(item_a)
        item_b = self._check_item(item_b)

        if not self.graph.has_edge(item_a, item_b):
            return 0

        return self.graph[item_a][item_b]["weight"]
