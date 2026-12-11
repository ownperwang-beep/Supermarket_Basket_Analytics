
"""
Supermarket Basket Analytics System

WM9QF-15 Programming for Artificial Intelligence

Streamlit application pages:
1. Dashboard
2. Basket Analytics
3. Item Relationships
4. Database Management
5. Data & SQL Explorer
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.database_manager import DatabaseManager
from src.basket_analytics import BasketAnalytics
from src.algorithm_service import AlgorithmService
from src.visualisation_service import VisualisationService
from src.database_management_page import render_database_management
from src.data_sql_page import render_data_sql_page

from src.config_manager import ConfigManager
from src.logging_service import setup_logging


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

config = ConfigManager(
    BASE_DIR / "config.json"
)

DATABASE_PATH = config.get_path(
    "database",
    "path"
)

SCHEMA_PATH = config.get_path(
    "database",
    "schema_path"
)

# Initialise application logger
logger = setup_logging(config)


# ==========================================
# 2. STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title=config.get(
        "interface",
        "page_title",
        "Supermarket Basket Analytics"
    ),
    page_icon="🛒",
    layout="wide"
)


# ==========================================
# 3. INITIALISE SERVICES
# ==========================================

@st.cache_resource
def get_analytics_service():
    """
    Initialise and cache the analytics service.

    The database is accessed through
    DatabaseManager.
    """

    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    manager = DatabaseManager(
        DATABASE_PATH,
        SCHEMA_PATH
    )

    return BasketAnalytics(manager)


@st.cache_resource
def get_algorithm_service():
    """
    Build and cache the weighted product
    co-occurrence graph.
    """

    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    manager = DatabaseManager(
        DATABASE_PATH,
        SCHEMA_PATH
    )

    service = AlgorithmService(manager)

    service.build_graph()

    return service


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title(
    config.get(
        "application",
        "name",
        "Supermarket Analytics"
    )
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Basket Analytics",
        "Item Relationships",
        "Database Management",
        "Data & SQL Explorer"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "WM9QF-15 Programming for Artificial Intelligence"
)

st.sidebar.caption(
    "Version: "
    + str(
        config.get(
            "application",
            "version",
            "1.0.0"
        )
    )
)


# ==========================================
# 5. MAIN APPLICATION
# ==========================================

st.title(
    "Supermarket Basket Analytics System"
)

st.write(
    "A Python-based system for managing and "
    "analysing supermarket shopping basket data."
)


try:

    # Initialise analytics service
    analytics = get_analytics_service()

    # ======================================
    # PAGE 1: DASHBOARD
    # ======================================

    if page == "Dashboard":

        logger.info(
            "Dashboard page accessed"
        )

        st.header("Database Overview")

        overview = analytics.get_overview()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Purchase Records",
                f"{overview['total_records']:,}"
            )

        with col2:
            st.metric(
                "Unique Members",
                f"{overview['unique_members']:,}"
            )

        with col3:
            st.metric(
                "Unique Items",
                f"{overview['unique_items']:,}"
            )

        with col4:
            st.metric(
                "Total Baskets",
                f"{overview['total_baskets']:,}"
            )

        st.divider()

        st.subheader("Project Overview")

        st.write(
            "This system uses SQLite for data storage, "
            "Python for basket analytics, and graph "
            "algorithms to explore relationships "
            "between supermarket products."
        )

        st.info(
            "Select a section from the sidebar "
            "to explore the application."
        )

    # ======================================
    # PAGE 2: BASKET ANALYTICS
    # ======================================

    elif page == "Basket Analytics":

        logger.info(
            "Basket Analytics page accessed"
        )

        st.header("Basket Analytics")

        visualisation = VisualisationService()

        top_items_limit = config.get(
            "analytics",
            "top_items_limit",
            10
        )

        top_members_limit = config.get(
            "analytics",
            "top_members_limit",
            10
        )

        # ----------------------------------
        # 1. TOP ITEMS CHART
        # ----------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Top 10 Items")

            fig = visualisation.plot_top_items(
                analytics.get_top_items(
                    limit=top_items_limit
                )
            )

            st.pyplot(fig)

            plt.close(fig)

        # ----------------------------------
        # 2. ACTIVE MEMBERS CHART
        # ----------------------------------

        with col2:

            st.subheader("Most Active Members")

            fig = visualisation.plot_active_members(
                analytics.get_active_members(
                    limit=top_members_limit
                )
            )

            st.pyplot(fig)

            plt.close(fig)

        st.divider()

        # ----------------------------------
        # 3. MONTHLY ACTIVITY CHART
        # ----------------------------------

        col3, col4 = st.columns(2)

        with col3:

            st.subheader(
                "Monthly Basket Activity"
            )

            fig = visualisation.plot_monthly_activity(
                analytics.get_monthly_activity()
            )

            st.pyplot(fig)

            plt.close(fig)

        # ----------------------------------
        # 4. BASKET DISTRIBUTION CHART
        # ----------------------------------

        with col4:

            st.subheader(
                "Basket Size Distribution"
            )

            fig = visualisation.plot_basket_distribution(
                analytics.get_basket_sizes()
            )

            st.pyplot(fig)

            plt.close(fig)

        logger.info(
            "Basket Analytics charts generated"
        )

    # ======================================
    # PAGE 3: ITEM RELATIONSHIPS
    # ======================================

    elif page == "Item Relationships":

        logger.info(
            "Item Relationships page accessed"
        )

        st.header("Item Relationships")

        st.write(
            "Explore products purchased together "
            "using a weighted co-occurrence graph."
        )

        algorithm = get_algorithm_service()

        visualisation = VisualisationService()

        # ----------------------------------
        # 1. GRAPH STATISTICS
        # ----------------------------------

        statistics = algorithm.get_graph_statistics()

        stat1, stat2, stat3, stat4 = st.columns(4)

        with stat1:
            st.metric(
                "Graph Nodes",
                statistics["nodes"]
            )

        with stat2:
            st.metric(
                "Graph Edges",
                statistics["edges"]
            )

        with stat3:
            st.metric(
                "Connected Components",
                statistics["connected_components"]
            )

        with stat4:
            st.metric(
                "Isolated Nodes",
                statistics["isolated_nodes"]
            )

        st.divider()

        # ----------------------------------
        # 2. PRODUCT SELECTION
        # ----------------------------------

        item_names = sorted(
            algorithm.graph.nodes()
        )

        default_index = (
            item_names.index("whole milk")
            if "whole milk" in item_names
            else 0
        )

        default_top_k = config.get(
            "analytics",
            "graph_top_k",
            10
        )

        max_top_k = config.get(
            "analytics",
            "graph_max_top_k",
            15
        )

        col1, col2 = st.columns(2)

        with col1:

            selected_item = st.selectbox(
                "Select a Product",
                options=item_names,
                index=default_index
            )

        with col2:

            top_k = st.slider(
                "Number of Related Items",
                min_value=1,
                max_value=max_top_k,
                value=default_top_k
            )

        # ----------------------------------
        # 3. RELATED ITEM RANKING
        # ----------------------------------

        related_items = algorithm.get_related_items(
            selected_item,
            top_k=top_k
        )

        # ----------------------------------
        # 4. GRAPH VISUALISATION
        # ----------------------------------

        st.subheader(
            "Product Co-occurrence Graph"
        )

        fig = visualisation.plot_item_graph(
            algorithm.graph,
            selected_item,
            related_items
        )

        st.pyplot(fig)

        plt.close(fig)

        st.caption(
            "Edges show direct co-purchases. "
            "Edge weights represent the number "
            "of distinct baskets containing "
            "both products."
        )

        # ----------------------------------
        # 5. RELATED PRODUCTS TABLE
        # ----------------------------------

        st.subheader(
            "Top Related Products"
        )

        if related_items:

            related_df = pd.DataFrame(
                related_items,
                columns=[
                    "Related Product",
                    "Co-occurrence Count"
                ]
            )

            st.dataframe(
                related_df,
                hide_index=True,
                use_container_width=True
            )

        else:

            st.info(
                "No directly related products found."
            )

        st.divider()

        # ----------------------------------
        # 6. BFS AND DFS ALGORITHMS
        # ----------------------------------

        st.subheader(
            "Graph Traversal Algorithms"
        )

        bfs_result = algorithm.bfs_traversal(
            selected_item
        )

        dfs_result = algorithm.dfs_traversal(
            selected_item
        )

        bfs_col, dfs_col = st.columns(2)

        with bfs_col:

            st.markdown(
                "**Breadth-First Search (BFS)**"
            )

            st.metric(
                "Visited Nodes",
                len(bfs_result)
            )

            st.write(
                "First 15 visited products:"
            )

            st.code(
                "\n".join(
                    bfs_result[:15]
                )
            )

        with dfs_col:

            st.markdown(
                "**Depth-First Search (DFS)**"
            )

            st.metric(
                "Visited Nodes",
                len(dfs_result)
            )

            st.write(
                "First 15 visited products:"
            )

            st.code(
                "\n".join(
                    dfs_result[:15]
                )
            )

        st.caption(
            "BFS explores products level by level, "
            "while DFS follows deeper paths first. "
            "Recommendations are ranked by edge weight, "
            "rather than traversal order."
        )

        logger.info(
            "Graph analysis completed successfully"
        )

    # ======================================
    # PAGE 4: DATABASE MANAGEMENT
    # ======================================

    elif page == "Database Management":

        logger.info(
            "Database Management page accessed"
        )

        render_database_management(
            DATABASE_PATH,
            SCHEMA_PATH
        )

    # ======================================
    # PAGE 5: DATA & SQL EXPLORER
    # ======================================

    elif page == "Data & SQL Explorer":

        logger.info(
            "Data & SQL Explorer page accessed"
        )

        database_updated = render_data_sql_page(
            DATABASE_PATH,
            SCHEMA_PATH,
            logger
        )

        # Clear cached services after any
        # confirmed database synchronisation.
        # This ensures updated database records
        # are reflected in analytics and graphs.

        if database_updated:

            logger.info(
                "Database synchronisation completed; "
                "refreshing cached services"
            )

            get_analytics_service.clear()
            get_algorithm_service.clear()

            st.rerun()


# ==========================================
# 6. ERROR HANDLING
# ==========================================

except Exception as error:

    logger.exception(
        "Application operation failed"
    )

    st.error(
        "An application error occurred. "
        "Please check the application log."
    )

    st.caption(
        f"Error type: {type(error).__name__}"
    )
