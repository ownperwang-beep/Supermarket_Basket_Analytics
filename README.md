
# Supermarket Basket Analytics

**WM9QF-15 | Programming for Artificial Intelligence | Individual Project**

## 1. Project Overview

Supermarket Basket Analytics is a Python-based application developed for managing, analysing, and visualising supermarket shopping transaction data.

The system uses SQLite for relational data storage, Pandas for data processing, NetworkX for graph analysis, Matplotlib for visualisation, and Streamlit for its interactive user interface.

The application supports:

- Loading and cleaning supermarket transaction data.
- Preserving and exporting complete cleaned records.
- Managing purchase records using SQLite.
- Searching and filtering shopping transactions.
- Performing Create, Read, Update, and Delete (CRUD) operations.
- Analysing purchasing patterns and customer activity.
- Identifying relationships between products.
- Exploring a weighted product co-occurrence graph.
- Executing Breadth-First Search (BFS) and Depth-First Search (DFS).
- Exporting search results to CSV and Excel.
- Running predefined read-only SQL queries.
- Recording selected application activities through logging.
- Evaluating performance through repeatable measurements.

The system is an educational AI-ready analytics prototype. It does not implement a trained machine learning model. Related-product recommendations are based on historical product co-occurrence.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| SQLite | Relational database |
| Pandas | Data loading, cleaning, processing, and export |
| Streamlit | Interactive web application |
| NetworkX | Graph representation and traversal |
| Matplotlib | Statistical charts and graph visualisation |
| OpenPyXL | Excel export |
| Pytest | Automated unit and integration testing |
| JSON | Application configuration |
| Python Logging | Application activity and error logging |

SQLite, JSON, Logging, and Pathlib are available through the Python standard library.

The project's third-party dependencies are listed in `requirements.txt`.

---

## 3. Dataset and Data Cleaning

### 3.1 Original Dataset

The source dataset is located at:

`data/Supermarket_dataset_PAI.csv`

It contains three original fields:

- `Member_number`: identifies a supermarket member.
- `Date`: represents the recorded transaction date.
- `itemDescription`: describes the purchased product.

The dataset contains 38,765 purchase records.

### 3.2 Data Cleaning Process

The system performs the following operations:

1. Loads the source CSV.
2. Validates required columns.
3. Checks missing and invalid records.
4. Converts dates into ISO `YYYY-MM-DD` format.
5. Standardises product descriptions.
6. Adds source row numbers.
7. Creates shopping basket identifiers.
8. Preserves original purchase records.
9. Prepares cleaned records for SQLite import and CSV export.

A shopping basket is identified by the combination of member number and transaction date.

For example:

`1808_20150721`

This represents records associated with member 1808 on 21 July 2015.

### 3.3 Data Cleaning Results

| Metric | Result |
|---|---:|
| Original records | 38,765 |
| Duplicate rows detected | 759 |
| Invalid records | 0 |
| Cleaned records | 38,765 |
| Unique members | 3,898 |
| Unique items | 167 |
| Shopping baskets | 14,963 |

No original purchase rows were removed.

### 3.4 Duplicate Handling

The cleaning process intentionally preserves duplicate records.

The source dataset does not indicate whether identical purchase rows represent accidental duplicates or multiple purchases of the same product.

Removing these records could therefore result in lost information.

However, graph-based co-occurrence analysis uses distinct products within each basket.

This prevents multiple occurrences of the same product from artificially increasing the relationship weight between two products.

### 3.5 Exporting the Complete Cleaned Dataset

The full cleaned dataset can be generated using:

```powershell
python export_cleaned_data.py
```

The script loads the original CSV, applies the existing data cleaning workflow, and exports the cleaned records.

Output file:

`outputs/cleaned_supermarket.csv`

The exported file contains:

- `Member_number`
- `Date`
- `itemDescription`
- `source_row_number`
- `basket_id`

The export preserves all 38,765 original purchase records.

It does not modify the source CSV or the SQLite database.

### 3.6 Dataset Limitations

The source data does not include product prices, revenue, profit, store locations, customer demographics, or payment information.

Consequently, this project focuses on shopping basket behaviour rather than financial performance.

Furthermore, the original dataset does not contain a unique transaction identifier.

Multiple shopping visits by the same customer on the same day may therefore be grouped into one basket.

---

## 4. System Architecture

The project follows a modular architecture.

Responsibilities are separated into data loading, cleaning, database management, analytics, algorithms, visualisation, configuration, logging, and user interaction.

### 4.1 Data Processing Flow

```text
Supermarket CSV Dataset
          |
          v
      DataLoader
          |
          v
      DataCleaner
          |
          +--------------------------+
          |                          |
          v                          v
Cleaned CSV Export             BasketRepository
          |                          |
          v                          v
outputs/cleaned_supermarket.csv SQLite Database
                                     |
                       +-------------+-------------+
                       |                           |
                       v                           v
                 BasketAnalytics            AlgorithmService
                       |                           |
                       v                           v
                 Statistical Data            Weighted Graph
                       |                           |
                       |                      BFS / DFS
                       |                           |
                       |                  Related-item Ranking
                       |                           |
                       +-------------+-------------+
                                     |
                                     v
                           VisualisationService
                                     |
                                     v
                             Streamlit Interface
                                (Five Pages)
```

### 4.2 Main Modules

| Module | Responsibility |
|---|---|
| `data_loader.py` | Loads CSV data and validates required fields |
| `data_cleaner.py` | Cleans records and generates shopping baskets |
| `database_manager.py` | Manages SQLite connections and schema initialisation |
| `basket_repository.py` | Executes SQL queries, imports records, and supports CRUD |
| `basket_analytics.py` | Produces basket and purchasing statistics |
| `algorithm_service.py` | Constructs the weighted graph and executes BFS/DFS |
| `visualisation_service.py` | Produces analytical charts and graph visualisations |
| `database_management_page.py` | Provides database searching, exporting, and CRUD interface |
| `data_sql_page.py` | Provides cleaning previews and predefined SQL queries |
| `config_manager.py` | Manages configuration settings |
| `logging_service.py` | Records selected application events |
| `performance_service.py` | Measures execution time and generates performance summaries |

The modular structure allows core processing and analytical components to operate independently of the Streamlit interface.

---

## 5. Database Design

The application uses SQLite for persistent storage.

Main database:

`database/supermarket.db`

Database schema:

`database/schema.sql`

### 5.1 Database Tables

| Table | Description |
|---|---|
| `members` | Stores unique supermarket member identifiers |
| `items` | Stores standardised product descriptions |
| `transactions` | Stores shopping basket identifiers, members, and dates |
| `basket_items` | Stores individual purchased products associated with baskets |

### 5.2 Database Relationships

The tables are connected through primary and foreign keys.

- One member can have multiple transactions.
- Each transaction represents a shopping basket.
- A shopping basket can contain multiple purchase records.
- A product can appear in multiple shopping baskets.

### 5.3 Database Integrity

The database contains:

| Table | Record Count |
|---|---:|
| members | 3,898 |
| items | 167 |
| transactions | 14,963 |
| basket_items | 38,765 |

Referential integrity was checked using:

```sql
PRAGMA foreign_key_check;
```

The check returned no foreign key violations.

### 5.4 SQL Operations

The database supports:

- Inserting purchase records.
- Retrieving records.
- Searching and filtering transactions.
- Updating purchased products.
- Deleting purchase records.
- Aggregating purchase statistics.

SQL queries are implemented in the repository layer.

### 5.5 Demo Database Isolation

The application uses a separate demonstration database for operations that modify records.

Original database:

`database/supermarket.db`

Demo database:

`outputs/demo_supermarket.db`

This separation prevents CRUD demonstrations from changing the original imported dataset.

---

## 6. Basket Analytics

The system provides descriptive analytics for understanding supermarket purchasing behaviour.

### 6.1 Available Analytics

- Overall database statistics.
- Most frequently purchased items.
- Least frequently purchased items.
- Most active members.
- Daily transaction activity.
- Monthly purchasing activity.
- Shopping basket size distribution.
- Common product pairs.
- Related-product analysis.

### 6.2 Visualisations

The application includes four main statistical charts:

1. Top Purchased Items.
2. Most Active Members.
3. Monthly Basket Activity.
4. Basket Size Distribution.

These charts allow users to inspect supermarket purchasing patterns through an interactive interface.

### 6.3 Example Analytical Findings

For the supplied dataset, the three most frequently purchased products are:

| Product | Purchase Records |
|---|---:|
| whole milk | 2,502 |
| other vegetables | 1,898 |
| rolls/buns | 1,716 |

These values represent purchase-record frequencies, not revenue or profit.

---

## 7. Graph Data Structure and Algorithms

The system uses a weighted undirected product co-occurrence graph.

### 7.1 Graph Representation

- Nodes represent unique products.
- Edges connect products purchased together.
- Edge weights represent the number of distinct baskets containing both products.

The graph is implemented using NetworkX.

### 7.2 Graph Statistics

| Metric | Value |
|---|---:|
| Nodes | 167 |
| Edges | 6,260 |
| Connected components | 1 |
| Isolated nodes | 0 |

### 7.3 Breadth-First Search

Breadth-First Search explores connected products level by level.

The implementation uses a queue-based approach.

For an adjacency-list representation, BFS has a time complexity of:

`O(V + E)`

### 7.4 Depth-First Search

Depth-First Search follows a connected path before exploring alternative paths.

The implementation uses a stack-based approach.

Its traversal time complexity is:

`O(V + E)`

### 7.5 Related-product Ranking

Related products are ranked using weighted edges connected directly to a selected product.

For example, the products most strongly associated with `whole milk` include:

| Related Product | Co-occurrence Count |
|---|---:|
| other vegetables | 222 |
| rolls/buns | 209 |
| soda | 174 |
| yogurt | 167 |
| sausage | 134 |

The recommendation ranking uses direct graph edge weights.

BFS and DFS demonstrate graph traversal rather than directly producing the ranked recommendation list.

### 7.6 Algorithm Limitations

Product co-occurrence does not establish causality.

The graph also does not account for product prices, profit margins, or individual customer preferences.

The recommendation method should therefore be interpreted as descriptive rather than predictive.

---

## 8. Streamlit Web Application

The interactive web application is implemented in:

`app.py`

### 8.1 Starting the Application

Run:

```powershell
python -m streamlit run app.py
```

The application normally becomes available at:

`http://localhost:8501`

### 8.2 Application Pages

The application contains five main pages.

#### Dashboard

Displays:

- Total purchase records.
- Unique members.
- Unique items.
- Total baskets.

#### Basket Analytics

Displays four analytical charts covering:

- Product popularity.
- Member activity.
- Monthly basket activity.
- Basket size distribution.

#### Item Relationships

Allows users to:

- Select a product.
- View the product relationship graph.
- Examine related products.
- Adjust the number of related items.
- Run BFS and DFS traversals.

#### Database Management

Supports:

- Searching purchase records.
- Filtering by member number.
- Filtering by item description.
- Filtering by transaction date range.
- Downloading CSV and Excel results.
- Creating demo purchase records.
- Updating demo purchase records.
- Deleting demo purchase records.
- Resetting the demonstration database.

Search and export functions use the original database.

CRUD demonstrations use a separate database copy.

#### Data & SQL Explorer

Allows users to:

- Load or refresh the supplied CSV dataset.
- Generate a data cleaning report.
- Preview cleaned records.
- Execute predefined read-only SQL queries.
- View database record counts.
- View item purchase rankings.
- View monthly basket activity.
- View active member queries.

The page also includes an explicitly confirmed option intended to synchronise cleaned source records with SQLite.

Loading the CSV for preview does not modify the original database.

SQL commands are restricted to predefined read-only statements.

The latest manual checks verified CSV loading, data cleaning previews, database record counts, and the Top 10 Purchased Items query.

The synchronisation button was not independently tested in that final manual walkthrough.

---

## 9. Installation Guide

### 9.1 Prerequisites

The project requires:

- Python 3.12 or a compatible version.
- The project source files.
- The supermarket dataset.
- A terminal or Python IDE.

### 9.2 Open the Project

Open the `Supermarket_Basket_Analytics` directory in PyCharm or a terminal.

### 9.3 Create a Virtual Environment

For Windows PowerShell:

```powershell
python -m venv .venv
```

### 9.4 Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 9.5 Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 9.6 Check Dependencies

```powershell
python -m pip check
```

### 9.7 Prepare the Database

If the project includes:

`database/supermarket.db`

the application can use the existing imported database.

If the database is not present, ensure the source CSV and SQL schema are available, then run:

```powershell
python import_to_database.py
```

### 9.8 Start Streamlit

```powershell
python -m streamlit run app.py
```

The sidebar provides access to the five application pages.

---

## 10. Python Command-line Scripts

The project also provides several command-line scripts.

| Script | Purpose |
|---|---|
| `main.py` | Initialises the schema, loads and cleans data, and previews baskets |
| `import_to_database.py` | Imports supermarket records into SQLite |
| `export_cleaned_data.py` | Exports all cleaned records to CSV |
| `run_analytics.py` | Runs basket analytics |
| `run_graph.py` | Runs graph construction and algorithms |
| `run_sql_examples.py` | Demonstrates SQL queries |
| `run_performance.py` | Measures system performance |
| `app.py` | Runs the Streamlit application |

### Data Loading and Cleaning

```powershell
python main.py
```

### Import Records into SQLite

```powershell
python import_to_database.py
```

### Export Complete Cleaned Data

```powershell
python export_cleaned_data.py
```

### Run Basket Analytics

```powershell
python run_analytics.py
```

### Run Graph Analysis

```powershell
python run_graph.py
```

### Run SQL Examples

```powershell
python run_sql_examples.py
```

### Run Performance Evaluation

```powershell
python run_performance.py
```

All commands should be executed from the project root directory with the required Python environment activated.

---

## 11. Automated Testing

The project uses Pytest for unit and integration testing.

### 11.1 Run All Tests

```powershell
python -m pytest tests/ -v
```

### 11.2 Test Files

| Test File | Purpose |
|---|---|
| `test_data_loader.py` | CSV loading and validation |
| `test_data_cleaner.py` | Data cleaning, dates, duplicates, and basket grouping |
| `test_database_crud.py` | Database CRUD operations and filtering |
| `test_basket_analytics.py` | Basket analytics calculations |
| `test_algorithm_service.py` | Graph construction, BFS, DFS, and related-product analysis |
| `test_database_management_page.py` | Demo database isolation and export functions |
| `test_integration.py` | Cross-module integration and consistency |
| `test_system_services.py` | Configuration and logging |
| `test_performance.py` | Performance measurement utilities |

### 11.3 Latest Regression Test

The latest completed automated regression test reported:

```text
45 passed in 4.49s
```

The tests cover data loading, cleaning, database operations, analytics, graph algorithms, integration workflows, configuration, logging, and performance measurement utilities.

The automated tests do not provide complete end-to-end coverage of every Streamlit interface operation.

Selected interface functions were verified manually.

---

## 12. Performance Evaluation

The project includes a repeatable performance evaluation script:

`run_performance.py`

### 12.1 Testing Method

Each operation is measured ten times after one warm-up execution.

The evaluation uses `time.perf_counter()` and reports execution time in milliseconds.

### 12.2 Performance Results

| Operation | Mean (ms) | Standard Deviation (ms) |
|---|---:|---:|
| SQLite Query | 0.9213 | 0.0211 |
| Basket Analytics | 27.4788 | 0.4814 |
| Graph Construction | 67.4573 | 10.1227 |
| BFS Traversal | 1.1462 | 0.0110 |
| DFS Traversal | 1.8012 | 0.3296 |
| Related-item Ranking | 0.0675 | 0.0216 |

### 12.3 Main Findings

Graph Construction had the highest mean execution time.

Basket Analytics was the second most time-consuming operation.

BFS and DFS completed in relatively short execution times.

Related-item Ranking was the fastest measured operation.

The measurements indicate that constructing the graph requires more processing than operating on an already-built graph.

However, the results were obtained on one computer using a fixed dataset.

They do not represent multi-user server performance or full browser rendering time.

### 12.4 Generated Files

Performance results are saved in:

`outputs/performance/`

The generated files include:

- `performance_summary.csv`
- `performance_details.csv`
- `performance_comparison.png`

---

## 13. Configuration and Logging

### 13.1 Configuration

Application settings are stored in:

`config.json`

The configuration includes:

- Application settings.
- Database paths.
- Analytics parameters.
- Interface settings.
- Logging settings.

These settings are loaded by:

`src/config_manager.py`

### 13.2 Logging

Application logging is implemented in:

`src/logging_service.py`

The log file is stored at:

`outputs/logs/application.log`

Logging records selected events, including:

- Application page access.
- Graph analysis.
- Database Management activity.
- Demo CRUD operations.
- Selected errors.

A rotating file handler is used to manage log-file growth.

---

## 14. Project Structure

```text
Supermarket_Basket_Analytics/
|
|-- app.py
|-- main.py
|-- config.json
|-- README.md
|-- requirements.txt
|
|-- import_to_database.py
|-- export_cleaned_data.py
|-- run_analytics.py
|-- run_graph.py
|-- run_sql_examples.py
|-- run_performance.py
|
|-- data/
|   |-- Supermarket_dataset_PAI.csv
|
|-- database/
|   |-- schema.sql
|   |-- supermarket.db
|
|-- src/
|   |-- algorithm_service.py
|   |-- basket_analytics.py
|   |-- basket_repository.py
|   |-- config_manager.py
|   |-- data_cleaner.py
|   |-- data_loader.py
|   |-- data_sql_page.py
|   |-- database_management_page.py
|   |-- database_manager.py
|   |-- logging_service.py
|   |-- performance_service.py
|   |-- visualisation_service.py
|
|-- tests/
|   |-- test_algorithm_service.py
|   |-- test_basket_analytics.py
|   |-- test_data_cleaner.py
|   |-- test_data_loader.py
|   |-- test_database_crud.py
|   |-- test_database_management_page.py
|   |-- test_integration.py
|   |-- test_performance.py
|   |-- test_system_services.py
|
|-- outputs/
|   |-- cleaned_supermarket.csv
|   |-- demo_supermarket.db
|   |-- evidence/
|   |-- logs/
|   |   |-- application.log
|   |-- performance/
|       |-- performance_summary.csv
|       |-- performance_details.csv
|       |-- performance_comparison.png
```

The `.venv`, `.idea`, `.pytest_cache`, and `__pycache__` directories are not required in the final GitHub repository.

The demonstration database and log files may be generated or updated at runtime.

---

## 15. Testing and Debugging

The project uses unit testing, integration testing, manual interface verification, and performance evaluation.

One issue encountered during development was a Windows file-locking error while creating the demonstration SQLite database.

The error occurred because a temporary database file was still being held by an SQLite connection.

The database creation process was updated to close connections explicitly before replacing the temporary database file.

Further testing verified the isolation of the demonstration database from the original database.

Another issue involved repeated data cleaning in the original `main.py` workflow.

The cleaning operation was moved outside the dataset-summary loop, preventing unnecessary repeated processing.

The full automated regression test continued to pass after these changes.

---

## 16. Limitations

### 16.1 Dataset Scope

The system uses one supermarket transaction dataset and may not generalise directly to other retailers.

### 16.2 Basket Identification

Shopping baskets are identified using member number and date.

Multiple visits made by the same member on one day may be combined.

### 16.3 Duplicate Records

The source data cannot distinguish accidental duplicates from repeated purchases.

The system therefore preserves original purchase records.

### 16.4 Recommendation Method

Recommendations use historical co-occurrence counts.

They do not provide personalised machine learning predictions.

### 16.5 Scalability

Graph construction may become more computationally expensive as the number of products and shopping baskets increases.

### 16.6 Local Deployment

The application is designed as a local educational prototype.

It has not been evaluated as a large-scale, multi-user production system.

### 16.7 User Interface Testing

The core functionality was manually verified, but automated end-to-end interface testing is not included.

The synchronisation control on the Data & SQL Explorer page was not separately tested in the final manual walkthrough.

---

## 17. Future Improvements

Possible future improvements include:

- Testing larger supermarket datasets.
- Optimising database queries.
- Investigating additional database indexes.
- Evaluating more advanced recommendation methods.
- Introducing association rule mining.
- Adding authentication and user access control.
- Supporting concurrent users.
- Improving graph visualisation.
- Increasing automated interface test coverage.
- Comparing performance across different hardware environments.

These are potential future developments rather than completed features.

---

## 18. Academic Context and AI Collaboration

This project was developed for the University of Warwick WM9QF-15 Programming for Artificial Intelligence individual assessment.

The project demonstrates:

- Python programming.
- Object-oriented software design.
- Data loading and cleaning.
- Relational database management.
- SQL and CRUD operations.
- Graph algorithms.
- Data analysis and visualisation.
- Software testing and debugging.
- Configuration management and logging.
- Performance evaluation.

### AI Collaboration

AI tools were used to support selected development activities, including code drafting, debugging suggestions, documentation drafting, and review.

AI-assisted outputs were checked against the project's requirements, implementation, and recorded test results.

The final Reflective Report describes the actual use of AI tools, the verification process, and the developer's design decisions and critical evaluation.

The developer remains responsible for understanding and validating the submitted work.

### GitHub Repository Access

The GitHub repository contains the source code and installation instructions used to reproduce the project.

If the repository is private, authorised assessors must be given access using their verified GitHub accounts.

Passwords, API keys, and personal credentials should not be committed to the repository.
