import sys
import kagglehub
from kagglehub import KaggleDatasetAdapter
from pathlib import Path

# Anchor every path to this file so the pipeline works no matter where to run it from.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from utils.logger import get_logger

logger = get_logger(__name__)

def extract_data():
    logger.info("--- STEP 1: Extracting data from Kaggle ---")
    
    # Specify the Kaggle dataset and file path
    file_path = "retail_store_sales.csv"
    df = kagglehub.dataset_load(
        KaggleDatasetAdapter.PANDAS,
        "ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning",
        file_path
    )

    # Save the extracted data to the bronze layer
    file_name = "bronze.csv"
    bronze_path = BASE_DIR / "data" / "bronze" / file_name
    #bronze_path.parent.mkdir(parents=True, exist_ok=True)

    # Save the DataFrame to CSV
    df.to_csv(bronze_path, index=False)

    logger.info(f"Data extracted and saved as {file_name} in the bronze layer.")
    logger.info(f"Extracted shape: {df.shape}")
    return df
