
import os
import sqlite3

from contextlib import closing
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from src.database_manager import DatabaseManager
from src.basket_repository import BasketRepository
from src.logging_service import get_logger


# ==========================================
# 1. TABLE CONFIGURATION
# ==========================================

COLUMNS = [
    "Record ID",
    "Member Number",
    "Transaction Date",
    "Item Description",
    "Basket ID"
]


# ==========================================
# 2. CREATE DEMO DATABASE
# ==========================================

def create_demo_database(source_path, demo_path):
    """
    Create an independent SQLite database for
    CRUD demonstrations.

    The original database remains unchanged.
    SQLite connections are explicitly closed.
    """

    source_path = Path(source_path)
    demo_path = Path(demo_path)

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Source database not found: {source_path}"
        )

    demo_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = demo_path.with_suffix(
        ".tmp.db"
    )

    # Remove an old temporary database
    if temporary_path.exists():
        temporary_path.unlink()

    try:
        # Open the source database in read-only mode
        source_uri = (
            source_path.resolve().as_uri()
            + "?mode=ro"
        )

        # Close both connections before replacing files
        with closing(
            sqlite3.connect(source_uri, uri=True)
        ) as source:

            with closing(
                sqlite3.connect(temporary_path)
            ) as target:

                source.backup(target)
                target.commit()

        # Verify the temporary database
        with closing(
            sqlite3.connect(temporary_path)
        ) as connection:

            integrity = connection.execute(
                "PRAGMA integrity_check;"
            ).fetchone()[0]

            if integrity != "ok":
                raise sqlite3.DatabaseError(
                    f"Demo database integrity failed: {integrity}"
                )

            foreign_key_errors = connection.execute(
                "PRAGMA foreign_key_check;"
            ).fetchall()

            if foreign_key_errors:
                raise sqlite3.DatabaseError(
                    "Demo database contains foreign key errors."
                )

        # Replace only after connections are closed
        os.replace(
            temporary_path,
            demo_path
        )

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


# ==========================================
# 3. EXPORT CSV AND EXCEL
# ==========================================

def prepare_downloads(dataframe):
    """Convert query results into CSV and Excel."""

    csv_data = dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")

    excel_buffer = BytesIO()

    dataframe.to_excel(
        excel_buffer,
        index=False,
        engine="openpyxl"
    )

    return csv_data, excel_buffer.getvalue()


# ==========================================
# 4. DATABASE MANAGEMENT PAGE
# ==========================================

def render_database_management(
    database_path,
    schema_path
):
    """
    Render the Streamlit database management page.

    Original database:
        Search and export only.

    Demo database:
        Create, Update, Delete and verification.
    """

    logger = get_logger()

    st.header("Database Management")

    st.write(
        "Search supermarket records, export results, "
        "and demonstrate database CRUD operations."
    )

    database_path = Path(database_path)
    schema_path = Path(schema_path)

    if not database_path.is_file():
        logger.error(
            "Original database file not found"
        )

        st.error(
            "The original SQLite database was not found."
        )
        return

    # Initialise original database repository
    manager = DatabaseManager(
        database_path,
        schema_path
    )

    repository = BasketRepository(manager)

    # ======================================
    # 5. SEARCH AND FILTERING
    # ======================================

    st.subheader("Search & Filtering")

    st.caption(
        "Searches use the original database. "
        "This section does not modify records."
    )

    with st.form("search_form"):

        col1, col2 = st.columns(2)

        with col1:
            member_input = st.text_input(
                "Member Number (optional)",
                placeholder="e.g. 1000"
            )

        with col2:
            item_input = st.text_input(
                "Item Description (optional)",
                placeholder="e.g. whole milk"
            )

        use_dates = st.checkbox(
            "Filter by Date Range"
        )

        start_date = None
        end_date = None

        if use_dates:

            date_col1, date_col2 = st.columns(2)

            with date_col1:
                start_date = st.date_input(
                    "Start Date",
                    value="2015-01-01"
                )

            with date_col2:
                end_date = st.date_input(
                    "End Date",
                    value="2015-12-31"
                )

        search_button = st.form_submit_button(
            "Search Records"
        )

    if search_button:

        try:
            member_number = None

            if member_input.strip():

                member_number = int(
                    member_input.strip()
                )

                if member_number <= 0:
                    raise ValueError(
                        "Member number must be positive."
                    )

            if (
                use_dates
                and start_date > end_date
            ):
                raise ValueError(
                    "Start date cannot be after end date."
                )

            st.session_state["record_filters"] = {
                "member_number": member_number,

                "item_description": (
                    item_input.strip() or None
                ),

                "start_date": (
                    start_date.isoformat()
                    if use_dates else None
                ),

                "end_date": (
                    end_date.isoformat()
                    if use_dates else None
                )
            }

            logger.info(
                "Database search filters applied"
            )

        except ValueError as error:

            logger.warning(
                "Invalid search input: %s",
                type(error).__name__
            )

            st.error(str(error))

    filters = st.session_state.get(
        "record_filters",
        {
            "member_number": None,
            "item_description": None,
            "start_date": None,
            "end_date": None
        }
    )

    try:
        records = repository.search_records(
            **filters
        )

        result_df = pd.DataFrame(
            records,
            columns=COLUMNS
        )

        st.metric(
            "Matching Purchase Records",
            f"{len(result_df):,}"
        )

        st.caption(
            "Displaying up to 200 records. "
            "Exports include all matching records."
        )

        st.dataframe(
            result_df.head(200),
            hide_index=True,
            use_container_width=True
        )

    except (sqlite3.Error, ValueError) as error:

        logger.error(
            "Database search failed: %s",
            type(error).__name__
        )

        st.error(
            "Unable to search database records."
        )
        return

    # ======================================
    # 6. CSV AND EXCEL EXPORT
    # ======================================

    st.subheader("Export Search Results")

    try:
        csv_data, excel_data = prepare_downloads(
            result_df
        )

        export_col1, export_col2 = st.columns(2)

        with export_col1:

            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="supermarket_search_results.csv",
                mime="text/csv",
                use_container_width=True
            )

        with export_col2:

            st.download_button(
                label="Download Excel",
                data=excel_data,
                file_name="supermarket_search_results.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                use_container_width=True
            )

    except (OSError, ValueError, ImportError) as error:

        logger.error(
            "Data export preparation failed: %s",
            type(error).__name__
        )

        st.error(
            "Unable to prepare export files."
        )

    st.divider()

    # ======================================
    # 7. DEMO DATABASE CONFIGURATION
    # ======================================

    st.subheader("CRUD Demonstration")

    st.warning(
        "Create, Update and Delete operations "
        "are performed only on a separate "
        "demo database. The original database "
        "remains unchanged."
    )

    demo_path = (
        database_path.parent.parent
        / "outputs"
        / "demo_supermarket.db"
    )

    if not demo_path.is_file():

        if st.button(
            "Create Demo Database",
            type="primary"
        ):

            try:
                create_demo_database(
                    database_path,
                    demo_path
                )

                logger.info(
                    "Demo database created successfully"
                )

                st.success(
                    "Demo database created successfully."
                )

                st.rerun()

            except (OSError, sqlite3.Error) as error:

                logger.error(
                    "Demo database creation failed: %s",
                    type(error).__name__
                )

                st.error(
                    "Unable to create demo database."
                )

        st.info(
            "Create the demo database before testing CRUD."
        )

        return

    # Demo database services
    demo_manager = DatabaseManager(
        demo_path,
        schema_path
    )

    demo_repository = BasketRepository(
        demo_manager
    )

    st.success(
        "Demo database is ready. CRUD changes "
        "will not affect the original dataset."
    )

    # ======================================
    # 8. RESET DEMO DATABASE
    # ======================================

    reset_confirmed = st.checkbox(
        "I understand that resetting will "
        "erase all changes in the demo database."
    )

    if st.button(
        "Reset Demo Database",
        disabled=not reset_confirmed
    ):

        try:
            create_demo_database(
                database_path,
                demo_path
            )

            logger.info(
                "Demo database reset successfully"
            )

            st.success(
                "Demo database reset successfully."
            )

            st.rerun()

        except (OSError, sqlite3.Error) as error:

            logger.error(
                "Demo database reset failed: %s",
                type(error).__name__
            )

            st.error(
                "Unable to reset demo database."
            )

    # ======================================
    # 9. CRUD TABS
    # ======================================

    create_tab, update_tab, delete_tab = st.tabs(
        ["Create", "Update", "Delete"]
    )

    # --------------------------------------
    # CREATE RECORD
    # --------------------------------------

    with create_tab:

        st.markdown(
            "**Create a Purchase Record**"
        )

        with st.form("create_record_form"):

            new_member = st.number_input(
                "Member Number",
                min_value=1,
                value=1000,
                step=1
            )

            new_date = st.date_input(
                "Transaction Date",
                value="2015-01-01",
                key="create_date"
            )

            new_item = st.text_input(
                "Item Description",
                placeholder="e.g. whole milk"
            )

            create_submitted = st.form_submit_button(
                "Create Record"
            )

        if create_submitted:

            try:
                record_id = demo_repository.add_record(
                    int(new_member),
                    new_date.isoformat(),
                    new_item
                )

                logger.info(
                    "Demo database CREATE completed successfully"
                )

                st.success(
                    f"Record created. ID: {record_id}"
                )

            except (ValueError, sqlite3.Error) as error:

                logger.error(
                    "Demo CREATE operation failed: %s",
                    type(error).__name__
                )

                st.error(
                    "Unable to create record. "
                    "Please check your input."
                )

    # --------------------------------------
    # UPDATE RECORD
    # --------------------------------------

    with update_tab:

        st.markdown(
            "**Update a Purchase Record**"
        )

        with st.form("update_record_form"):

            update_id = st.number_input(
                "Record ID to Update",
                min_value=1,
                value=1,
                step=1
            )

            replacement_item = st.text_input(
                "New Item Description"
            )

            confirm_update = st.checkbox(
                "I confirm this update "
                "in the demo database."
            )

            update_submitted = st.form_submit_button(
                "Update Record"
            )

        if update_submitted:

            if not confirm_update:

                logger.warning(
                    "Demo UPDATE cancelled: not confirmed"
                )

                st.error(
                    "Please confirm the update."
                )

            else:

                try:
                    updated = demo_repository.update_record(
                        int(update_id),
                        replacement_item
                    )

                    if updated:

                        logger.info(
                            "Demo database UPDATE completed successfully"
                        )

                        st.success(
                            "Record updated successfully."
                        )

                    else:

                        logger.warning(
                            "Demo UPDATE failed: record not found"
                        )

                        st.warning(
                            "Record ID not found."
                        )

                except (ValueError, sqlite3.Error) as error:

                    logger.error(
                        "Demo UPDATE operation failed: %s",
                        type(error).__name__
                    )

                    st.error(
                        "Unable to update record."
                    )

    # --------------------------------------
    # DELETE RECORD
    # --------------------------------------

    with delete_tab:

        st.markdown(
            "**Delete a Purchase Record**"
        )

        with st.form("delete_record_form"):

            delete_id = st.number_input(
                "Record ID to Delete",
                min_value=1,
                value=1,
                step=1
            )

            confirm_delete = st.checkbox(
                "I understand this record will "
                "be deleted from the demo database."
            )

            delete_submitted = st.form_submit_button(
                "Delete Record"
            )

        if delete_submitted:

            if not confirm_delete:

                logger.warning(
                    "Demo DELETE cancelled: not confirmed"
                )

                st.error(
                    "Please confirm the deletion."
                )

            else:

                try:
                    deleted = demo_repository.delete_record(
                        int(delete_id)
                    )

                    if deleted:

                        logger.info(
                            "Demo database DELETE completed successfully"
                        )

                        st.success(
                            "Record deleted successfully."
                        )

                    else:

                        logger.warning(
                            "Demo DELETE failed: record not found"
                        )

                        st.warning(
                            "Record ID not found."
                        )

                except (ValueError, sqlite3.Error) as error:

                    logger.error(
                        "Demo DELETE operation failed: %s",
                        type(error).__name__
                    )

                    st.error(
                        "Unable to delete record."
                    )

    # ======================================
    # 10. DEMO DATABASE VERIFICATION
    # ======================================

    st.divider()

    st.subheader(
        "Demo Database Verification"
    )

    try:
        demo_counts = demo_manager.get_table_counts()

        counts_df = pd.DataFrame(
            [
                {
                    "Table": table_name,
                    "Record Count": count
                }
                for table_name, count in demo_counts.items()
            ]
        )

        st.dataframe(
            counts_df,
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Counts are read from the demo database. "
            "The original database remains unchanged."
        )

    except sqlite3.Error as error:

        logger.error(
            "Demo database verification failed: %s",
            type(error).__name__
        )

        st.error(
            "Unable to verify demo database."
        )
