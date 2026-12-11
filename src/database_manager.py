
import sqlite3
from pathlib import Path


class DatabaseManager:
    """
    Manage SQLite connections and database schema.
    """

    def __init__(self, database_path, schema_path):
        self.database_path = Path(database_path)
        self.schema_path = Path(schema_path)

    def get_connection(self):
        """Create a SQLite connection."""

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        conn = sqlite3.connect(self.database_path)

        # Enable foreign key constraints
        conn.execute("PRAGMA foreign_keys = ON;")

        return conn

    def initialise_database(self):
        """Create database tables from schema.sql."""

        sql_script = self.schema_path.read_text(
            encoding="utf-8"
        )

        conn = self.get_connection()

        try:
            conn.executescript(sql_script)
            conn.commit()
        finally:
            conn.close()

    def get_table_counts(self):
        """Return the number of rows in each table."""

        tables = [
            "members",
            "items",
            "transactions",
            "basket_items"
        ]

        conn = self.get_connection()

        try:
            counts = {}

            for table in tables:
                cursor = conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                )

                counts[table] = cursor.fetchone()[0]

            return counts

        finally:
            conn.close()

    def check_integrity(self):
        """Check SQLite database integrity."""

        conn = self.get_connection()

        try:
            integrity = conn.execute(
                "PRAGMA integrity_check;"
            ).fetchone()[0]

            foreign_key_errors = conn.execute(
                "PRAGMA foreign_key_check;"
            ).fetchall()

            return {
                "integrity": integrity,
                "foreign_key_errors": foreign_key_errors
            }

        finally:
            conn.close()
