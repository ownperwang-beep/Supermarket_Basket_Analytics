
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = (
    BASE_DIR / "database" / "supermarket.db"
)

QUERIES = {
    "Q1 - Total Purchase Records": """
        SELECT COUNT(*)
        FROM basket_items
    """,

    "Q2 - Unique Members": """
        SELECT COUNT(*)
        FROM members
    """,

    "Q3 - Total Baskets": """
        SELECT COUNT(*)
        FROM transactions
    """,

    "Q4 - Top 10 Items": """
        SELECT
            i.item_description,
            COUNT(*) AS purchase_count
        FROM basket_items AS bi
        JOIN items AS i
            ON bi.item_id = i.item_id
        GROUP BY i.item_id, i.item_description
        ORDER BY purchase_count DESC, i.item_description
        LIMIT 10
    """,

    "Q5 - Member 1000 Records": """
        SELECT
            t.transaction_date,
            i.item_description
        FROM basket_items AS bi
        JOIN transactions AS t
            ON bi.basket_id = t.basket_id
        JOIN members AS m
            ON t.member_id = m.member_id
        JOIN items AS i
            ON bi.item_id = i.item_id
        WHERE m.member_number = ?
        ORDER BY t.transaction_date
        LIMIT 10
    """,

    "Q6 - January 2015 Daily Baskets": """
        SELECT
            transaction_date,
            COUNT(*) AS basket_count
        FROM transactions
        WHERE transaction_date
            BETWEEN ? AND ?
        GROUP BY transaction_date
        ORDER BY transaction_date
        LIMIT 10
    """,

    "Q7 - Largest Baskets": """
        SELECT
            t.basket_id,
            COUNT(*) AS basket_size
        FROM transactions AS t
        JOIN basket_items AS bi
            ON t.basket_id = bi.basket_id
        GROUP BY t.basket_id
        ORDER BY basket_size DESC, t.basket_id
        LIMIT 10
    """
}


def main():
    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    # Read-only connection prevents accidental changes
    database_uri = DATABASE_PATH.as_uri() + "?mode=ro"

    with sqlite3.connect(
        database_uri, uri=True
    ) as conn:

        for title, sql in QUERIES.items():
            print(f"\n{'=' * 50}")
            print(title)
            print("=" * 50)

            if title.startswith("Q5"):
                params = (1000,)
            elif title.startswith("Q6"):
                params = (
                    "2015-01-01",
                    "2015-01-31"
                )
            else:
                params = ()

            cursor = conn.execute(sql, params)

            print(" | ".join(
                column[0]
                for column in cursor.description
            ))

            for row in cursor.fetchall():
                print(" | ".join(
                    str(value) for value in row
                ))


if __name__ == "__main__":
    main()
