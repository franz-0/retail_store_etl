import sys
import duckdb
from pathlib import Path

# Anchor every path to this file so the pipeline works no matter where to run it from.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger

logger = get_logger(__name__)

def build_gold_layer(parquet_path, db_path):
    logger.info("--- STEP 3: Building Gold Layer in DuckDB ---")

    con = duckdb.connect(db_path)
    
    # Load silver parquet into physical table
    con.execute(f"""
        CREATE OR REPLACE TABLE silver_transactions AS 
        SELECT * FROM read_parquet('{parquet_path}');
    """)
    logger.info(f"Silver data loaded into DuckDB from {parquet_path}.")
    
    # Build Gold Table 1: Sales by Category
    con.execute("""
        CREATE OR REPLACE TABLE gold_sales_by_category AS
        SELECT 
            category,
            COUNT(transaction_id) AS total_transactions,
            SUM(quantity) AS total_units_sold,
            ROUND(SUM(total_spent), 2) AS total_revenue,
            ROUND(AVG(total_spent), 2) AS avg_transaction_value
        FROM silver_transactions
        GROUP BY category
        ORDER BY total_revenue DESC;
    """)
    logger.info("Gold table 'gold_sales_by_category' successfully generated inside DuckDB.")
    
    # Build Gold Table 2: Monthly Revenue Trends
    con.execute("""
        CREATE OR REPLACE TABLE gold_monthly_revenue_trends AS
        SELECT 
            EXTRACT(YEAR FROM transaction_date) AS sale_year,
            EXTRACT(MONTH FROM transaction_date) AS sale_month,
            COUNT(transaction_id) AS total_transactions,
            ROUND(SUM(total_spent), 2) AS monthly_revenue
        FROM silver_transactions
        GROUP BY sale_year, sale_month
        ORDER BY sale_year, sale_month;
    """)
    logger.info("Gold table 'gold_monthly_revenue_trends' successfully generated inside DuckDB.")
    
    # Build Gold Table 3: Performance by Payment Method
    con.execute("""
        CREATE OR REPLACE TABLE gold_payment_methods AS
        SELECT 
            payment_method,
            COUNT(transaction_id) AS total_transactions,
            ROUND(SUM(total_spent), 2) AS total_revenue,
            ROUND(AVG(total_spent), 2) AS avg_ticket_size
        FROM silver_transactions
        GROUP BY payment_method
        ORDER BY total_revenue DESC;
    """)
    logger.info("Gold table 'gold_payment_methods' successfully generated inside DuckDB.")
    
    logger.info("Gold tables successfully generated inside DuckDB.")
    con.close()
