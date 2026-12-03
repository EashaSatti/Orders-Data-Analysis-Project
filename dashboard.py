"""
ORDERS DATASET — STREAMLIT DASHBOARD
Run from the project folder:
    streamlit run dashboard.py
Install:
    pip install streamlit pandas matplotlib
"""

from pathlib import Path
import pandas as pd
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent
CLEAN_FILE = PROJECT_DIR / "orders_cleaned.csv"

st.set_page_config(page_title="Orders Analysis Dashboard", page_icon="📊", layout="wide")
st.title("📊 E-commerce Orders Dashboard")
st.caption("Explore cleaned orders, sales performance, ratings and returns.")

@st.cache_data
def load_data(file_path):
    data = pd.read_csv(file_path, parse_dates=["order_date"])
    data["sales"] = data["quantity"] * data["unit_price"]
    return data

if not CLEAN_FILE.exists():
    st.error("orders_cleaned.csv was not found. Run cleaning.py first.")
    st.stop()

df = load_data(CLEAN_FILE)

# Sidebar filters
st.sidebar.header("Dashboard Filters")
min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range", value=(min_date, max_date),
    min_value=min_date, max_value=max_date
)
cities = sorted(df["city"].dropna().unique())
categories = sorted(df["category"].dropna().unique())
payments = sorted(df["payment"].dropna().unique())

selected_cities = st.sidebar.multiselect("City", cities, default=cities)
selected_categories = st.sidebar.multiselect("Product category", categories, default=categories)
selected_payments = st.sidebar.multiselect("Payment method", payments, default=payments)
return_filter = st.sidebar.selectbox("Return status", ["All orders", "Returned only", "Not returned"])

# Apply filters
filtered = df.copy()
if len(date_range) == 2:
    filtered = filtered[filtered["order_date"].dt.date.between(date_range[0], date_range[1])]
filtered = filtered[
    filtered["city"].isin(selected_cities)
    & filtered["category"].isin(selected_categories)
    & filtered["payment"].isin(selected_payments)
]
if return_filter == "Returned only":
    filtered = filtered[filtered["is_returned"] == True]
elif return_filter == "Not returned":
    filtered = filtered[filtered["is_returned"] == False]

# KPI metrics
valid_sales = filtered["sales"].dropna()
total_sales = valid_sales.sum()
average_order_value = valid_sales.mean() if len(valid_sales) else 0
average_rating = filtered["rating"].mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Orders", f"{len(filtered):,}")
k2.metric("Total Sales", f"Rs {total_sales:,.0f}")
k3.metric("Average Order Value", f"Rs {average_order_value:,.0f}")
k4.metric("Average Rating", f"{average_rating:.2f} / 5" if pd.notna(average_rating) else "N/A")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Sales by Product Category")
    category_sales = (
        filtered.dropna(subset=["sales"]).groupby("category")["sales"]
        .sum().sort_values(ascending=False)
    )
    if not category_sales.empty:
        st.bar_chart(category_sales)
    else:
        st.info("No sales data for these filters.")

with right:
    st.subheader("Monthly Sales Trend")
    monthly_sales = (
        filtered.dropna(subset=["sales"]).set_index("order_date")
        .resample("MS")["sales"].sum()
    )
    if not monthly_sales.empty:
        st.line_chart(monthly_sales)
    else:
        st.info("No sales data for these filters.")

left, right = st.columns(2)
with left:
    st.subheader("Orders by Payment Method")
    payment_counts = filtered["payment"].value_counts()
    if not payment_counts.empty:
        st.bar_chart(payment_counts)
    else:
        st.info("No payment data for these filters.")

with right:
    st.subheader("Return Status")
    return_counts = filtered["is_returned"].map(
        {True: "Returned", False: "Not returned"}
    ).value_counts()
    if not return_counts.empty:
        st.bar_chart(return_counts)
    else:
        st.info("No return data for these filters.")

st.subheader("Filtered Orders Data")
columns_to_show = [
    "order_id", "order_date", "customer_id", "city", "category",
    "quantity", "unit_price", "sales", "payment",
    "delivery_days", "rating", "is_returned"
]
st.dataframe(filtered[columns_to_show], use_container_width=True, hide_index=True)
st.caption(
    f"Showing {len(filtered):,} of {len(df):,} cleaned orders. "
    "Sales = quantity × unit price; rows missing either value are excluded from sales totals."
)
