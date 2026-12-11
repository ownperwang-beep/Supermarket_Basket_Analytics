
class BasketAnalytics:
    """
    Analyse supermarket basket data stored in SQLite.

    Uses DatabaseManager for database connections.
    """

    def __init__(self, database_manager):
        self.database_manager = database_manager

    def _execute_query(self, sql, params=()):
        """Execute a read-only SQL query."""

        conn = self.database_manager.get_connection()

        try:
            cursor = conn.execute(sql, params)
            return cursor.fetchall()
        finally:
            conn.close()

    # ==========================================
    # 1. OVERVIEW
    # ==========================================

    def get_overview(self):
        """Return basic database statistics."""

        sql = """
            SELECT
                (SELECT COUNT(*) FROM basket_items),
                (SELECT COUNT(*) FROM members),
                (SELECT COUNT(*) FROM items),
                (SELECT COUNT(*) FROM transactions)
        """

        result = self._execute_query(sql)[0]

        return {
            "total_records": result[0],
            "unique_members": result[1],
            "unique_items": result[2],
            "total_baskets": result[3]
        }

    # ==========================================
    # 2. MOST POPULAR ITEMS
    # ==========================================

    def get_top_items(self, limit=10):
        """Rank items by purchase-record frequency."""

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        sql = """
            SELECT
                i.item_description,
                COUNT(*) AS purchase_count
            FROM basket_items AS bi
            JOIN items AS i
                ON bi.item_id = i.item_id
            GROUP BY i.item_id, i.item_description
            ORDER BY
                purchase_count DESC,
                i.item_description
            LIMIT ?
        """

        return self._execute_query(sql, (limit,))

    # ==========================================
    # 3. LEAST POPULAR ITEMS
    # ==========================================

    def get_least_popular_items(self, limit=10):
        """Rank purchased items by lowest frequency."""

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        sql = """
            SELECT
                i.item_description,
                COUNT(*) AS purchase_count
            FROM basket_items AS bi
            JOIN items AS i
                ON bi.item_id = i.item_id
            GROUP BY i.item_id, i.item_description
            ORDER BY
                purchase_count ASC,
                i.item_description
            LIMIT ?
        """

        return self._execute_query(sql, (limit,))

    # ==========================================
    # 4. MOST ACTIVE MEMBERS
    # ==========================================

    def get_active_members(self, limit=10):
        """Rank members by number of purchase records."""

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        sql = """
            SELECT
                m.member_number,
                COUNT(bi.basket_item_id) AS purchase_count,
                COUNT(
                    DISTINCT t.basket_id
                ) AS basket_count
            FROM members AS m
            JOIN transactions AS t
                ON m.member_id = t.member_id
            JOIN basket_items AS bi
                ON t.basket_id = bi.basket_id
            GROUP BY m.member_id, m.member_number
            ORDER BY
                purchase_count DESC,
                m.member_number
            LIMIT ?
        """

        return self._execute_query(sql, (limit,))

    # ==========================================
    # 5. DAILY BASKET ACTIVITY
    # ==========================================

    def get_daily_activity(self):
        """Count baskets for each transaction date."""

        sql = """
            SELECT
                transaction_date,
                COUNT(*) AS basket_count
            FROM transactions
            GROUP BY transaction_date
            ORDER BY transaction_date
        """

        return self._execute_query(sql)

    # ==========================================
    # 6. MONTHLY BASKET ACTIVITY
    # ==========================================

    def get_monthly_activity(self):
        """Count baskets for each calendar month."""

        sql = """
            SELECT
                SUBSTR(transaction_date, 1, 7) AS month,
                COUNT(*) AS basket_count
            FROM transactions
            GROUP BY SUBSTR(transaction_date, 1, 7)
            ORDER BY month
        """

        return self._execute_query(sql)

    # ==========================================
    # 7. BASKET SIZE ANALYSIS
    # ==========================================

    def get_basket_sizes(self):
        """
        Return purchase-record count and
        distinct-item count for every basket.
        """

        sql = """
            SELECT
                t.basket_id,
                COUNT(bi.basket_item_id)
                    AS purchase_count,
                COUNT(DISTINCT bi.item_id)
                    AS distinct_item_count
            FROM transactions AS t
            LEFT JOIN basket_items AS bi
                ON t.basket_id = bi.basket_id
            GROUP BY t.basket_id
            ORDER BY t.basket_id
        """

        return self._execute_query(sql)

    # ==========================================
    # 8. COMMON ITEM PAIRS
    # ==========================================

    def get_item_pairs(self, limit=10):
        """
        Count item pairs appearing together
        in the same basket.

        Each item is counted once per basket.
        """

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        sql = """
            WITH distinct_basket_items AS (
                SELECT DISTINCT
                    basket_id,
                    item_id
                FROM basket_items
            )
            SELECT
                i1.item_description AS item_1,
                i2.item_description AS item_2,
                COUNT(*) AS co_occurrence
            FROM distinct_basket_items AS a
            JOIN distinct_basket_items AS b
                ON a.basket_id = b.basket_id
                AND a.item_id < b.item_id
            JOIN items AS i1
                ON a.item_id = i1.item_id
            JOIN items AS i2
                ON b.item_id = i2.item_id
            GROUP BY
                a.item_id,
                b.item_id
            ORDER BY
                co_occurrence DESC,
                item_1,
                item_2
            LIMIT ?
        """

        return self._execute_query(sql, (limit,))

    # ==========================================
    # 9. RELATED ITEMS
    # ==========================================

    def get_related_items(self, item_name, limit=10):
        """
        Find items frequently purchased together
        with a selected product.
        """

        if limit <= 0:
            raise ValueError("Limit must be positive.")

        item_name = str(item_name).strip().lower()

        if not item_name:
            raise ValueError("Item name cannot be empty.")

        sql = """
            WITH distinct_basket_items AS (
                SELECT DISTINCT
                    basket_id,
                    item_id
                FROM basket_items
            )
            SELECT
                related.item_description,
                COUNT(*) AS co_occurrence
            FROM distinct_basket_items AS target_basket
            JOIN items AS target
                ON target_basket.item_id = target.item_id
            JOIN distinct_basket_items AS other
                ON target_basket.basket_id = other.basket_id
                AND target_basket.item_id != other.item_id
            JOIN items AS related
                ON other.item_id = related.item_id
            WHERE target.item_description = ?
            GROUP BY
                related.item_id,
                related.item_description
            ORDER BY
                co_occurrence DESC,
                related.item_description
            LIMIT ?
        """

        return self._execute_query(
            sql, (item_name, limit)
        )
