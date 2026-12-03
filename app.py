
import duckdb
import pandas as pd
import streamlit as st
from utils.logger import get_logger

logger = get_logger(__name__)

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Retail Store Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Retail Store Performance Dashboard")
st.markdown("Interactive executive dashboard powered by **DuckDB** and **Streamlit** (Gold Layer).")

# --- DATABASE CONNECTION ---
@st.cache_resource
def load_data():
    logger.info("--- STEP 4: Launching Streamlit Dashboard ---")
    con = duckdb.connect("data/gold/gold.duckdb", read_only=True)
    df_category = con.execute("SELECT * FROM gold_sales_by_category").df()
    df_monthly = con.execute("SELECT * FROM gold_monthly_revenue_trends").df()
    df_payment = con.execute("SELECT * FROM gold_payment_methods").df()
    con.close()
    
    # Format monthly timeline
    df_monthly["period"] = pd.to_datetime(
        df_monthly["sale_year"].astype(str) + "-" + df_monthly["sale_month"].astype(str) + "-01"
    )
    df_monthly = df_monthly.sort_values("period")
    return df_category, df_monthly, df_payment

df_category, df_monthly, df_payment = load_data()

# --- TOP-LEVEL METRICS ---
col1, col2, col3 = st.columns(3)
with col1:
    total_rev = df_category["total_revenue"].sum()
    st.metric("Total Revenue", f"${total_rev:,.2f}")
with col2:
    total_txns = df_category["total_transactions"].sum()
    st.metric("Total Transactions", f"{total_txns:,}")
with col3:
    total_units = df_category["total_units_sold"].sum()
    st.metric("Total Units Sold", f"{total_units:,}")

st.divider()

# --- LAYOUT: CHARTS ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("🛍️ Revenue by Product Category")
    # Streamlit's native bar chart replaces matplotlib cleanly
    st.bar_chart(df_category.set_index("category")["total_revenue"], horizontal=True)

with col_right:
    st.subheader("📈 Monthly Revenue Trends")
    st.line_chart(df_monthly.set_index("period")["monthly_revenue"])

# --- PAYMENT METHODS SECTION ---
st.subheader("💳 Performance by Payment Method")
st.dataframe(df_payment, use_container_width=True)

logger.info("Dashboard successfully generated and displayed in Streamlit.")