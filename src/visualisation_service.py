import networkx as nx
import matplotlib.pyplot as plt
from collections import Counter


class VisualisationService:
    """
    Generate analytical visualisations
    from supermarket basket statistics.
    """

    def plot_top_items(self, item_data):
        """Create a horizontal bar chart of popular items."""

        names = [row[0] for row in item_data]
        counts = [row[1] for row in item_data]

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.barh(names[::-1], counts[::-1])

        ax.set_title("Top 10 Most Purchased Items")
        ax.set_xlabel("Purchase Records")
        ax.set_ylabel("Items")

        fig.tight_layout()
        return fig

    def plot_monthly_activity(self, monthly_data):
        """Create a monthly basket activity line chart."""

        months = [row[0] for row in monthly_data]
        counts = [row[1] for row in monthly_data]

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.plot(months, counts, marker="o")

        ax.set_title("Monthly Basket Activity")
        ax.set_xlabel("Month")
        ax.set_ylabel("Number of Baskets")

        ax.tick_params(axis="x", rotation=60)

        fig.tight_layout()
        return fig

    def plot_active_members(self, member_data):
        """Create a bar chart of active members."""

        members = [str(row[0]) for row in member_data]
        purchases = [row[1] for row in member_data]

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(members, purchases)

        ax.set_title("Top 10 Most Active Members")
        ax.set_xlabel("Member Number")
        ax.set_ylabel("Purchase Records")

        ax.tick_params(axis="x", rotation=45)

        fig.tight_layout()
        return fig

    def plot_basket_distribution(self, basket_data):
        """Show the distribution of distinct basket items."""

        sizes = [row[2] for row in basket_data]

        distribution = Counter(sizes)

        x_values = sorted(distribution.keys())
        y_values = [
            distribution[size] for size in x_values
        ]

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(x_values, y_values)

        ax.set_title("Basket Size Distribution")
        ax.set_xlabel("Number of Distinct Items")
        ax.set_ylabel("Number of Baskets")

        ax.set_xticks(x_values)

        fig.tight_layout()
        return fig

    def plot_item_graph(self, graph, selected_item, related_items):
        """
        Visualise a selected item and its strongest
        direct co-occurrence relationships.
        """

        # Build a small subgraph for readability
        subgraph = nx.Graph()
        subgraph.add_node(selected_item)

        for item_name, weight in related_items:
            subgraph.add_edge(
                selected_item,
                item_name,
                weight=weight
            )

        # Use a fixed seed for reproducible layout
        positions = nx.spring_layout(
            subgraph,
            seed=42
        )

        fig, ax = plt.subplots(figsize=(10, 7))

        # Emphasise the selected item
        node_colours = [
            "#2E6DA4" if node == selected_item
            else "#A9C9E5"
            for node in subgraph.nodes()
        ]

        node_sizes = [
            2600 if node == selected_item
            else 1700
            for node in subgraph.nodes()
        ]

        # Scale edge widths according to weight
        weights = [
            subgraph[u][v]["weight"]
            for u, v in subgraph.edges()
        ]

        max_weight = max(weights, default=1)

        widths = [
            1.0 + 4.0 * weight / max_weight
            for weight in weights
        ]

        nx.draw_networkx_nodes(
            subgraph,
            positions,
            node_color=node_colours,
            node_size=node_sizes,
            ax=ax
        )

        nx.draw_networkx_edges(
            subgraph,
            positions,
            width=widths,
            edge_color="#8299B0",
            ax=ax
        )

        nx.draw_networkx_labels(
            subgraph,
            positions,
            font_size=8,
            ax=ax
        )

        edge_labels = {
            (u, v): data["weight"]
            for u, v, data in subgraph.edges(data=True)
        }

        nx.draw_networkx_edge_labels(
            subgraph,
            positions,
            edge_labels=edge_labels,
            font_size=8,
            ax=ax
        )

        ax.set_title(
            f"Item Relationships: {selected_item}"
        )

        ax.axis("off")
        fig.tight_layout()

        return fig
