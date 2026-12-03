import sys
import pandas as pd
from pathlib import Path

# Anchor every path to this file so the pipeline works no matter where to run it from.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger

logger = get_logger(__name__)

def transform_data(df):
    logger.info("--- STEP 2: Transforming and cleaning data (Silver Layer) ---")
    
    # 1. Rename columns
    df = df.rename(columns={
        "Transaction ID": "transaction_id",
        "Customer ID": "customer_id",
        "Category": "category",
        "Item": "item",
        "Price Per Unit": "price_per_unit",
        "Quantity": "quantity",
        "Total Spent": "total_spent",
        "Payment Method": "payment_method",
        "Location": "location",
        "Transaction Date": "transaction_date",
        "Discount Applied": "discount_applied"
    })
    
    # 2. Cast data types
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["discount_applied"] = df["discount_applied"].astype("boolean")
    
    # 3. Reconstruct missing numeric values
    df["price_per_unit"] = df["price_per_unit"].fillna(df["total_spent"] / df["quantity"])
    df["total_spent"] = df["total_spent"].fillna(df["price_per_unit"] * df["quantity"])
    df["quantity"] = df["quantity"].fillna(df["total_spent"] / df["price_per_unit"])
    
    # 4. Fill missing items via lookup
    item_lookup = (
        df.dropna(subset=["item", "price_per_unit"])
        .drop_duplicates(subset=["category", "price_per_unit"])
        .set_index(["category", "price_per_unit"])["item"]
    )
    mask = df["item"].isna() & df["price_per_unit"].notna()
    df.loc[mask, "item"] = df.loc[mask].set_index(["category", "price_per_unit"]).index.map(item_lookup)
    
    # 5. Clean string whitespace
    str_cols = ["transaction_id", "customer_id", "category", "item", "payment_method", "location"]
    for col in str_cols:
        df[col] = df[col].str.strip()
        
    # 6. Feature Engineering
    df["year"] = df["transaction_dt"] = df["transaction_date"].dt.year
    df["month"] = df["transaction_date"].dt.month
    df["month_name"] = df["transaction_date"].dt.month_name()
    df["day_of_week"] = df["transaction_date"].dt.day_name()
    df["is_weekend"] = df["transaction_date"].dt.day_of_week >= 5
    
    df["customer_id"] = df["customer_id"].str.extract(r"(\d+)").astype("Int64")
    df["transaction_id"] = df["transaction_id"].str.extract(r"(\d+)").astype("Int64")
    
    # 7. Drop unrecoverable rows
    df = df.dropna(subset=["quantity", "total_spent"]).copy()
    df["quantity"] = df["quantity"].astype("int64")

    # 8. Save the transformed data to the silver layer
    file_name = "silver.parquet"
    silver_path = BASE_DIR / "data" / "silver" / file_name
    #silver_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(silver_path, index=False)
    logger.info(f"Transformed data saved as {file_name} in the silver layer.")

    logger.info(f"Transformed shape: {df.shape}")
    return df
