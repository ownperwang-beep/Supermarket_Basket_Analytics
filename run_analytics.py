
from pathlib import Path

from src.database_manager import DatabaseManager
from src.basket_analytics import BasketAnalytics


def display_results(title, rows, limit=10):
    """Display analytical results."""

    print(f"\n{'=' * 55}")
    print(title)
    print("=" * 55)

    for row in rows[:limit]:
        print(" | ".join(str(value) for value in row))


def main():
    base_dir = Path(__file__).resolve().parent

    database_path = (
        base_dir / "database" / "supermarket.db"
    )

    schema_path = (
        base_dir / "database" / "schema.sql"
    )

    # Check existing database
    if not database_path.is_file():
        raise FileNotFoundError(
            f"Database not found: {database_path}"
        )

    # Initialise analytics service
    manager = DatabaseManager(
        database_path,
        schema_path
    )

    analytics = BasketAnalytics(manager)

    # 1. Overview
    print("\nDATABASE OVERVIEW")

    for key, value in analytics.get_overview().items():
        print(f"{key}: {value}")

    # 2. Item frequency
    display_results(
        "TOP 10 ITEMS",
        analytics.get_top_items()
    )

    display_results(
        "LEAST POPULAR ITEMS",
        analytics.get_least_popular_items()
    )

    # 3. Active members
    display_results(
        "MOST ACTIVE MEMBERS",
        analytics.get_active_members()
    )

    # 4. Time analysis
    daily = analytics.get_daily_activity()
    monthly = analytics.get_monthly_activity()

    display_results(
        "DAILY BASKET ACTIVITY (FIRST 10)",
        daily
    )

    display_results(
        "MONTHLY BASKET ACTIVITY",
        monthly,
        limit=30
    )

    # 5. Basket sizes
    basket_sizes = analytics.get_basket_sizes()

    print("\nBASKET SIZE SUMMARY")

    if basket_sizes:
        total_purchases = sum(
            row[1] for row in basket_sizes
        )

        total_distinct_items = sum(
            row[2] for row in basket_sizes
        )

        total_baskets = len(basket_sizes)

        print(
            "Average purchase records per basket:",
            round(total_purchases / total_baskets, 2)
        )

        print(
            "Average distinct items per basket:",
            round(total_distinct_items / total_baskets, 2)
        )

    # 6. Item relationships
    display_results(
        "TOP 10 COMMON ITEM PAIRS",
        analytics.get_item_pairs()
    )

    display_results(
        "ITEMS RELATED TO WHOLE MILK",
        analytics.get_related_items("whole milk")
    )

    print("\nAnalytics completed successfully!")


if __name__ == "__main__":
    main()
