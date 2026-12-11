
from datetime import datetime


class BasketRepository:
    """
    Repository class for managing supermarket basket records.

    Supports:
    1. Bulk data import
    2. Searching and filtering records
    3. Creating new purchase records
    4. Updating existing purchase records
    5. Deleting purchase records
    """

    REQUIRED_COLUMNS = [
        "Member_number",
        "Date",
        "itemDescription",
        "source_row_number",
        "basket_id"
    ]

    def __init__(self, database_manager):
        self.database_manager = database_manager

    # ==========================================
    # 1. IMPORT DATA
    # ==========================================

    def import_data(self, data):
        """Import cleaned records into SQLite."""

        missing = [
            col for col in self.REQUIRED_COLUMNS
            if col not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing cleaned columns: {missing}"
            )

        if data[self.REQUIRED_COLUMNS].isna().any().any():
            raise ValueError(
                "Cleaned data contains missing required values."
            )

        if data["source_row_number"].duplicated().any():
            raise ValueError(
                "Duplicate source row numbers detected."
            )

        # Validate basket consistency
        basket_check = data.groupby("basket_id").agg(
            member_count=("Member_number", "nunique"),
            date_count=("Date", "nunique")
        )

        if (
            (basket_check["member_count"] != 1)
            | (basket_check["date_count"] != 1)
        ).any():
            raise ValueError(
                "Inconsistent basket identifiers detected."
            )

        conn = self.database_manager.get_connection()

        try:
            with conn:

                # 1. Insert members
                members = [
                    (int(number),)
                    for number in data[
                        "Member_number"
                    ].drop_duplicates()
                ]

                conn.executemany(
                    """
                    INSERT INTO members (member_number)
                    VALUES (?)
                    ON CONFLICT(member_number) DO NOTHING;
                    """,
                    members
                )

                # 2. Insert items
                items = [
                    (str(name),)
                    for name in data[
                        "itemDescription"
                    ].drop_duplicates()
                ]

                conn.executemany(
                    """
                    INSERT INTO items (item_description)
                    VALUES (?)
                    ON CONFLICT(item_description) DO NOTHING;
                    """,
                    items
                )

                # 3. Get member ID mappings
                member_ids = dict(
                    conn.execute(
                        """
                        SELECT member_number, member_id
                        FROM members;
                        """
                    ).fetchall()
                )

                # 4. Get item ID mappings
                item_ids = dict(
                    (
                        description, item_id
                    )
                    for item_id, description in conn.execute(
                        """
                        SELECT item_id, item_description
                        FROM items;
                        """
                    ).fetchall()
                )

                # 5. Insert transactions
                baskets = data[
                    ["basket_id", "Member_number", "Date"]
                ].drop_duplicates()

                transaction_rows = [
                    (
                        str(row.basket_id),
                        member_ids[int(row.Member_number)],
                        str(row.Date)
                    )
                    for row in baskets.itertuples(index=False)
                ]

                conn.executemany(
                    """
                    INSERT INTO transactions (
                        basket_id,
                        member_id,
                        transaction_date
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(basket_id) DO NOTHING;
                    """,
                    transaction_rows
                )

                # 6. Insert basket items
                purchase_rows = [
                    (
                        int(row.source_row_number),
                        str(row.basket_id),
                        item_ids[str(row.itemDescription)]
                    )
                    for row in data.itertuples(index=False)
                ]

                conn.executemany(
                    """
                    INSERT INTO basket_items (
                        source_row_number,
                        basket_id,
                        item_id
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(source_row_number) DO NOTHING;
                    """,
                    purchase_rows
                )

        finally:
            conn.close()

        return self.database_manager.get_table_counts()

    # ==========================================
    # 2. READ: SEARCH AND FILTER RECORDS
    # ==========================================

    def search_records(
        self,
        member_number=None,
        item_description=None,
        start_date=None,
        end_date=None
    ):
        """Search purchase records using optional filters."""

        sql = """
            SELECT
                bi.basket_item_id,
                m.member_number,
                t.transaction_date,
                i.item_description,
                t.basket_id
            FROM basket_items AS bi
            JOIN transactions AS t
                ON bi.basket_id = t.basket_id
            JOIN members AS m
                ON t.member_id = m.member_id
            JOIN items AS i
                ON bi.item_id = i.item_id
            WHERE 1 = 1
        """

        params = []

        if member_number is not None:
            sql += " AND m.member_number = ?"
            params.append(int(member_number))

        if item_description is not None:
            sql += " AND i.item_description = ?"
            params.append(
                str(item_description).strip().lower()
            )

        if start_date is not None:
            sql += " AND t.transaction_date >= ?"
            params.append(start_date)

        if end_date is not None:
            sql += " AND t.transaction_date <= ?"
            params.append(end_date)

        sql += """
            ORDER BY
                t.transaction_date,
                bi.basket_item_id
        """

        conn = self.database_manager.get_connection()

        try:
            cursor = conn.execute(sql, params)
            return cursor.fetchall()

        finally:
            conn.close()

    # ==========================================
    # 3. CREATE: ADD NEW PURCHASE RECORD
    # ==========================================

    def add_record(
        self,
        member_number,
        transaction_date,
        item_description
    ):
        """Add a new purchase record."""

        member_number = int(member_number)

        if member_number <= 0:
            raise ValueError(
                "Member number must be positive."
            )

        parsed_date = datetime.strptime(
            transaction_date,
            "%Y-%m-%d"
        ).date()

        if parsed_date.isoformat() != transaction_date:
            raise ValueError(
                "Use ISO date format YYYY-MM-DD."
            )

        item_description = (
            str(item_description).strip().lower()
        )

        if not item_description:
            raise ValueError(
                "Item description cannot be empty."
            )

        basket_id = (
            f"{member_number}_"
            f"{parsed_date.strftime('%Y%m%d')}"
        )

        conn = self.database_manager.get_connection()

        try:
            with conn:

                # Insert member if not already present
                conn.execute(
                    """
                    INSERT INTO members (member_number)
                    VALUES (?)
                    ON CONFLICT(member_number) DO NOTHING;
                    """,
                    (member_number,)
                )

                # Insert item if not already present
                conn.execute(
                    """
                    INSERT INTO items (item_description)
                    VALUES (?)
                    ON CONFLICT(item_description) DO NOTHING;
                    """,
                    (item_description,)
                )

                # Get member ID
                member_id = conn.execute(
                    """
                    SELECT member_id
                    FROM members
                    WHERE member_number = ?;
                    """,
                    (member_number,)
                ).fetchone()[0]

                # Get item ID
                item_id = conn.execute(
                    """
                    SELECT item_id
                    FROM items
                    WHERE item_description = ?;
                    """,
                    (item_description,)
                ).fetchone()[0]

                # Insert transaction if necessary
                conn.execute(
                    """
                    INSERT INTO transactions (
                        basket_id,
                        member_id,
                        transaction_date
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(basket_id) DO NOTHING;
                    """,
                    (
                        basket_id,
                        member_id,
                        transaction_date
                    )
                )

                # Insert purchase record
                cursor = conn.execute(
                    """
                    INSERT INTO basket_items (
                        basket_id,
                        item_id,
                        source_row_number
                    )
                    VALUES (?, ?, NULL);
                    """,
                    (basket_id, item_id)
                )

                record_id = cursor.lastrowid

            return record_id

        finally:
            conn.close()

    # ==========================================
    # 4. UPDATE: MODIFY PURCHASE RECORD
    # ==========================================

    def update_record(self, basket_item_id, new_item):
        """Update the item in an existing purchase record."""

        new_item = str(new_item).strip().lower()

        if not new_item:
            raise ValueError(
                "New item cannot be empty."
            )

        conn = self.database_manager.get_connection()

        try:
            with conn:

                # Check whether the record exists
                existing = conn.execute(
                    """
                    SELECT basket_item_id
                    FROM basket_items
                    WHERE basket_item_id = ?;
                    """,
                    (basket_item_id,)
                ).fetchone()

                if existing is None:
                    return False

                # Insert new item if necessary
                conn.execute(
                    """
                    INSERT INTO items (item_description)
                    VALUES (?)
                    ON CONFLICT(item_description) DO NOTHING;
                    """,
                    (new_item,)
                )

                # Get item ID
                item_id = conn.execute(
                    """
                    SELECT item_id
                    FROM items
                    WHERE item_description = ?;
                    """,
                    (new_item,)
                ).fetchone()[0]

                # Update purchase record
                conn.execute(
                    """
                    UPDATE basket_items
                    SET item_id = ?
                    WHERE basket_item_id = ?;
                    """,
                    (item_id, basket_item_id)
                )

            return True

        finally:
            conn.close()

    # ==========================================
    # 5. DELETE: REMOVE PURCHASE RECORD
    # ==========================================

    def delete_record(self, basket_item_id):
        """Delete a purchase record."""

        conn = self.database_manager.get_connection()

        try:
            with conn:

                # Find the associated basket
                result = conn.execute(
                    """
                    SELECT basket_id
                    FROM basket_items
                    WHERE basket_item_id = ?;
                    """,
                    (basket_item_id,)
                ).fetchone()

                if result is None:
                    return False

                basket_id = result[0]

                # Delete the purchase record
                conn.execute(
                    """
                    DELETE FROM basket_items
                    WHERE basket_item_id = ?;
                    """,
                    (basket_item_id,)
                )

                # Delete transaction only if basket is empty
                conn.execute(
                    """
                    DELETE FROM transactions
                    WHERE basket_id = ?
                    AND NOT EXISTS (
                        SELECT 1
                        FROM basket_items
                        WHERE basket_id = ?
                    );
                    """,
                    (basket_id, basket_id)
                )

            return True

        finally:
            conn.close()
