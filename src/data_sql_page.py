
"""
Streamlit page for CSV loading, cleaning preview,
database synchronisation and read-only SQL examples.
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
import streamlit as st

from src.data_loader import DataLoader
from src.data_cleaner import DataCleaner
from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository


SQL_EXAMPLES = {
    "Database Record Counts": """
        SELECT
            (SELECT COUNT(*) FROM members) AS members,
            (SELECT COUNT(*) FROM items) AS items,
            (SELECT COUNT(*) FROM transactions) AS baskets,
            (SELECT COUNT(*) FROM basket_items) AS records;
    """,

    "Top 10 Purchased Items": """
        SELECT
            i.item_description AS item,
            COUNT(*) AS purchase_count
        FROM basket_items AS bi
        JOIN items AS i ON bi.item_id = i.item_id
        GROUP BY i.item_id, i.item_description
        ORDER BY purchase_count DESC
        LIMIT 10;
    """,

    "Monthly Basket Activity": """
        SELECT
            SUBSTR(transaction_date, 1, 7) AS month,
            COUNT(*) AS basket_count
        FROM transactions
        GROUP BY SUBSTR(transaction_date, 1, 7)
        ORDER BY month;
    """,

    "Top 10 Most Active Members": """
        SELECT
            m.member_number,
            COUNT(*) AS purchase_count
        FROM basket_items AS bi
        JOIN transactions AS t ON bi.basket_id = t.basket_id
        JOIN members AS m ON t.member_id = m.member_id
        GROUP BY m.member_number
        ORDER BY purchase_count DESC
        LIMIT 10;
    """
}


def run_read_only_query(database_path, query):
    """Execute an approved query on a read-only database."""

    database_path = Path(database_path)

    if not database_path.is_file():
        raise FileNotFoundError(
            f"Database not found: {database_path}"
        )

    if query not in SQL_EXAMPLES.values():
        raise ValueError("This SQL query is not approved.")

    database_uri = database_path.resolve().as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as connection:
        return pd.read_sql_query(query, connection)


def render_data_sql_page(database_path, schema_path, logger):
    """
    Render data loading, cleaning and SQL query functions.

    Return True only if records were synchronised
    with the original database.
    """

    st.header("Data & SQL Explorer")

    st.write(
        "Load the supplied dataset, inspect cleaned records, "
        "and execute predefined read-only SQL queries."
    )

    database_path = Path(database_path)
    schema_path = Path(schema_path)

    csv_path = (
        database_path.parent.parent
        / "data"
        / "Supermarket_dataset_PAI.csv"
    )

    # ======================================
    # 1. CSV LOADING AND DATA CLEANING
    # ======================================

    st.subheader("Load / Refresh Dataset")

    st.caption(
        "This operation reloads the supplied CSV and "
        "prepares a cleaned preview. It does not change "
        "the SQLite database."
    )

    if st.button("Load / Refresh Source CSV"):

        try:
            loader = DataLoader(csv_path)
            raw_data = loader.load_data()

            cleaner = DataCleaner(raw_data)
            cleaned_data = cleaner.clean_data()

            st.session_state["sql_page_cleaned"] = cleaned_data
            st.session_state["sql_page_report"] = cleaner.get_report()

            logger.info("Source CSV loaded and cleaned")

            st.success(
                "Dataset loaded and cleaned successfully."
            )

        except (OSError, ValueError) as error:
            logger.exception("CSV loading failed")
            st.error(f"Unable to load dataset: {error}")

    cleaned_data = st.session_state.get("sql_page_cleaned")
    cleaning_report = st.session_state.get("sql_page_report")

    if cleaned_data is not None:

        st.subheader("Data Cleaning Report")

        report_df = pd.DataFrame([
            {"Metric": key, "Value": str(value)}
            for key, value in cleaning_report.items()
        ])

        st.dataframe(
            report_df,
            hide_index=True,
            use_container_width=True
        )

        st.subheader("Cleaned Records Preview")

        st.dataframe(
            cleaned_data.head(200),
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Only the first 200 cleaned records are shown. "
            "Original duplicate purchase rows are preserved."
        )

        # ==================================
        # 2. DATABASE SYNCHRONISATION
        # ==================================

        st.subheader("Synchronise Records to SQLite")

        st.caption(
            "Synchronisation inserts missing source records "
            "using the existing repository import rules. "
            "It does not delete or overwrite records."
        )

        confirmed = st.checkbox(
            "I confirm that I want to synchronise "
            "the cleaned source data with SQLite."
        )

        if st.button(
            "Synchronise Cleaned Records",
            disabled=not confirmed
        ):

            try:
                manager = DatabaseManager(
                    database_path, schema_path
                )

                manager.initialise_database()

                repository = BasketRepository(manager)

                counts = repository.import_data(cleaned_data)

                logger.info(
                    "Cleaned CSV records synchronised to SQLite"
                )

                st.success(
                    "Database synchronisation completed."
                )

                st.json(counts)

                return True

            except (OSError, ValueError, sqlite3.Error):
                logger.exception(
                    "Database synchronisation failed"
                )

                st.error(
                    "Unable to synchronise database records."
                )

    else:
        st.info(
            "Select 'Load / Refresh Source CSV' "
            "to inspect the cleaned data."
        )

    st.divider()

    # ======================================
    # 3. PREDEFINED SQL QUERIES
    # ======================================

    st.subheader("SQL Query Examples")

    st.caption(
        "Select a predefined read-only SQL query. "
        "Arbitrary SQL commands are not accepted."
    )

    selected_query = st.selectbox(
        "Select SQL Query",
        options=list(SQL_EXAMPLES.keys())
    )

    sql = SQL_EXAMPLES[selected_query]

    with st.expander("View SQL Statement"):
        st.code(sql.strip(), language="sql")

    if st.button("Run SQL Query"):

        try:
            results = run_read_only_query(
                database_path, sql
            )

            st.metric("Returned Rows", len(results))

            st.dataframe(
                results,
                hide_index=True,
                use_container_width=True
            )

            logger.info(
                "Read-only SQL example executed: %s",
                selected_query
            )

        except (
            OSError,
            ValueError,
            sqlite3.Error,
            pd.errors.DatabaseError
        ) as error:

            logger.exception("SQL example failed")

            st.error(
                f"Unable to execute SQL query: {error}"
            )

    return False
