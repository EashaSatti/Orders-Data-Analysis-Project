"""
ORDERS DATASET — EXPLORATORY DATA ANALYSIS
Run after cleaning.py:
    %run analysis.py

Input:
    orders_cleaned.csv

Outputs:
    charts/category_sales.png
    charts/monthly_sales.png
    charts/payment_methods.png
    findings.txt

Sales is calculated as quantity * unit_price. Rows with missing quantity
or unit_price are excluded from sales calculations, not assigned invented values.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent
CLEAN_FILE = PROJECT_DIR / "orders_cleaned.csv"
CHART_DIR = PROJECT_DIR / "charts"
FINDINGS_FILE = PROJECT_DIR / "findings.txt"

if not CLEAN_FILE.exists():
    raise FileNotFoundError(
        "orders_cleaned.csv not found. Run cleaning.py first and keep this script in the same folder."
    )

df = pd.read_csv(CLEAN_FILE, parse_dates=["order_date"])

# 1. Calculate order sales (quantity multiplied by unit price)
df["sales"] = df["quantity"] * df["unit_price"]

# Keep only records with a valid sales value for sales-based analysis
sales_df = df.dropna(subset=["sales", "order_date"]).copy()

# Create output folder for charts
CHART_DIR.mkdir(exist_ok=True)

# 2. Chart 1 — Sales by product category
category_sales = (
    sales_df.groupby("category", dropna=False)["sales"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
category_sales.plot(kind="bar")
plt.title("Total Sales by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Sales (Rs)")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "category_sales.png", dpi=150)
plt.close()

# 3. Chart 2 — Monthly sales trend
monthly_sales = (
    sales_df.set_index("order_date")
    .resample("MS")["sales"]
    .sum()
)

plt.figure(figsize=(10, 6))
monthly_sales.plot(kind="line", marker="o")
plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Sales (Rs)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(CHART_DIR / "monthly_sales.png", dpi=150)
plt.close()

# 4. Chart 3 — Orders by payment method
payment_counts = df["payment"].value_counts()

plt.figure(figsize=(9, 6))
payment_counts.plot(kind="bar")
plt.title("Orders by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Number of Orders")
plt.xticks(rotation=25, ha="right")
plt.tight_layout()
plt.savefig(CHART_DIR / "payment_methods.png", dpi=150)
plt.close()

# 5. Calculate evidence-based findings
top_category = category_sales.index[0]
top_category_sales = float(category_sales.iloc[0])

top_payment = payment_counts.index[0]
top_payment_count = int(payment_counts.iloc[0])
payment_share = top_payment_count / len(df) * 100

peak_month = monthly_sales.idxmax()
peak_month_label = peak_month.strftime("%B %Y")
peak_month_sales = float(monthly_sales.max())

valid_sales_orders = int(sales_df.shape[0])
missing_sales_orders = int(df["sales"].isna().sum())
total_sales = float(sales_df["sales"].sum())

findings = [
    "ORDERS DATASET — KEY FINDINGS",
    "=" * 36,
    "",
    f"1. {top_category} generated the highest total sales: Rs {top_category_sales:,.0f}.",
    f"2. {top_payment} was the most frequently used payment method: "
    f"{top_payment_count:,} orders ({payment_share:.1f}% of all cleaned orders).",
    f"3. {peak_month_label} had the highest monthly sales: Rs {peak_month_sales:,.0f}.",
    "",
    "SUPPORTING METRICS",
    f"Cleaned order rows: {len(df):,}",
    f"Rows included in sales calculations: {valid_sales_orders:,}",
    f"Rows excluded from sales calculations due to missing quantity or unit_price: {missing_sales_orders:,}",
    f"Total calculated sales (valid rows only): Rs {total_sales:,.0f}",
    "",
    "INTERPRETATION NOTE",
    "Sales is calculated as quantity multiplied by unit_price. Records with missing quantity "
    "or unit_price are excluded from sales totals. These results describe the available dataset "
    "and do not establish the reason behind sales changes.",
]

FINDINGS_FILE.write_text("\n".join(findings), encoding="utf-8")

# 6. Print results
print("ANALYSIS COMPLETED")
print("------------------")
print("Cleaned rows:", len(df))
print("Rows used for sales analysis:", valid_sales_orders)
print("Rows excluded from sales analysis:", missing_sales_orders)
print("Total calculated sales (valid rows only): Rs", f"{total_sales:,.0f}")
print("\nCategory sales:")
print(category_sales)
print("\nMonthly sales:")
print(monthly_sales)
print("\nPayment method counts:")
print(payment_counts)
print("\nKEY FINDINGS")
for line in findings[4:7]:
    print(line)
print("\nCharts saved in:", CHART_DIR)
print("Findings saved in:", FINDINGS_FILE)
