# Retail Store ETL Pipeline

A Python ETL project that ingests retail transaction data from Kaggle, cleans and enriches it, creates analytics-ready tables in DuckDB, and presents the results in an interactive Streamlit dashboard.

The pipeline follows a **medallion architecture**:

| Layer | Storage | Purpose |
|---|---|---|
| Bronze | `data/bronze/bronze.csv` | Raw source data |
| Silver | `data/silver/silver.parquet` | Cleaned, standardized, and enriched transactions |
| Gold | `data/gold/gold.duckdb` | Aggregated tables for reporting |

The latest successful run contained 12,575 bronze records and 11,971 cleaned silver records.

## Dashboard

The Streamlit dashboard displays:

- Total revenue
- Total transactions
- Total units sold
- Revenue by product category
- Monthly revenue trends
- Revenue and ticket size by payment method

## Pipeline

1. **Extract**: `src/extract.py` downloads `retail_store_sales.csv` with `kagglehub` and writes `data/bronze/bronze.csv`.
2. **Transform**: `src/transform.py` standardizes column names and types, reconstructs missing numeric values, fills some missing item names, extracts date features, and removes unrecoverable sales rows.
3. **Load**: `src/load_duckdb.py` creates a DuckDB database containing the silver table and the following gold tables:
   - `silver_transactions`
   - `gold_sales_by_category`
   - `gold_monthly_revenue_trends`
   - `gold_payment_methods`
4. **Visualize**: `app.py` reads the DuckDB tables and builds the Streamlit dashboard.

## Project Structure

```text
retail_store_etl/
├── app.py                  # Streamlit dashboard
├── main.py                 # End-to-end ETL orchestrator
├── requirements.txt        # Python dependencies
├── src/
│   ├── extract.py          # Kaggle data download
│   ├── transform.py        # Cleaning and feature engineering
│   └── load_duckdb.py      # DuckDB gold-table creation
├── utils/
│   └── logger.py           # Shared console and file logger
├── data/
│   ├── bronze/
│   │   └── bronze.csv
│   ├── silver/
│   │   └── silver.parquet
│   └── gold/
│       └── gold.duckdb
├── logs/
│   └── etl_audit.log       # ETL execution audit trail
└── tests/
    ├── retailstore_etl.ipynb
    ├── bronze.csv
    ├── silver.parquet
    └── gold.duckdb
```

## Requirements

- Python 3.10 or newer
- A Kaggle account and API credentials
- Internet access for the initial Kaggle download

## Setup

From the project directory in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Configure Kaggle authentication before running the pipeline. Place `kaggle.json` at:

```text
%USERPROFILE%\.kaggle\kaggle.json
```

The credential file must use the format:

```json
{
  "username": "YOUR_KAGGLE_USERNAME",
  "key": "YOUR_KAGGLE_API_KEY"
}
```

Create the file from **Kaggle Account > API > Create New API Token**.

## Run the Project

Run the complete extraction, transformation, and load pipeline:

```powershell
python main.py
```

`main.py` also starts the Streamlit dashboard after the ETL process finishes.

To run or restart the dashboard with existing data:

```powershell
streamlit run app.py
```

Streamlit will print a local URL, typically `http://localhost:8501`.

## Run the Pipeline Parts Separately

The source modules can also be called from Python:

```powershell
python -c "from src.extract import extract_data; extract_data()"
python -c "from src.extract import extract_data; from src.transform import transform_data; transform_data(extract_data())"
python -c "from src.load_duckdb import build_gold_layer; build_gold_layer('data/silver/silver.parquet', 'data/gold/gold.duckdb')"
```

## Data Processing

During transformation, the pipeline:

- Converts the transaction date to a datetime
- Converts the discount field to a nullable boolean
- Standardizes transaction and customer identifiers
- Reconstructs price, quantity, or spending values where possible
- Infers missing item names from category and unit price
- Trims whitespace from key text fields
- Adds year, month, month name, day of week, weekend, and `transaction_dt` fields
- Drops rows that cannot provide a quantity or total spending value

## Generated Outputs

| Output | Description |
|---|---|
| `data/bronze/bronze.csv` | Raw Kaggle dataset |
| `data/silver/silver.parquet` | Cleaned and feature-engineered transactions |
| `data/gold/gold.duckdb` | Silver and aggregate gold tables |
| `logs/etl_audit.log` | Timestamped pipeline and dashboard activity |

## Re-run Behavior

Each run downloads the source dataset, replaces `bronze.csv`, rebuilds `silver.parquet`, and recreates the DuckDB gold tables. Existing gold tables are replaced rather than appended, so the dashboard reflects a fresh pipeline run.

## Source Dataset

The project uses the Kaggle dataset **Retail Store Sales - Dirty for Data Cleaning** by `ahmedmohamed2003`.

## Author: Francis Benitez

Built as part of my journey from IT Operations into Data Engineering, focusing on production-ready ETL pipelines and modern data engineering practices.