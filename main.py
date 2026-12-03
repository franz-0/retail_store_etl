import os
import subprocess
from src.extract import extract_data
from src.transform import transform_data
from src.load_duckdb import build_gold_layer
from utils.logger import get_logger

logger = get_logger(__name__)

def main():
    logger.info("Starting ETL process...")
    os.makedirs("data/bronze", exist_ok=True)
    os.makedirs("data/silver", exist_ok=True)
    os.makedirs("data/gold", exist_ok=True)
    
    # 1. Extract (Bronze Layer)
    df_raw = extract_data()
    df_raw.to_csv("data/bronze/bronze.csv", index=False)
    
    # 2. Transform (Silver Layer)
    df_silver = transform_data(df_raw)
    df_silver.to_parquet("data/silver/silver.parquet", index=False)
    
    # 3. Load (Gold Layer)
    build_gold_layer(parquet_path="data/silver/silver.parquet", db_path="data/gold/gold.duckdb")

    # 4. Visualization (Dashboard)
    subprocess.run(["streamlit", "run", "app.py"])

    logger.info("ETL process completed successfully.")

if __name__ == "__main__":
    main()