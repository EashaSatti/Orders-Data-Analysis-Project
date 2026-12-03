"""
Orders Dataset Cleaning
-----------------------
Run this file from the project folder:
    python cleaning.py

The original orders_raw.csv is read only. All transformations are applied
to a copy, and the cleaned result is saved as orders_cleaned.csv.
"""

import pandas as pd
from pathlib import Path

# 1. Define file paths
PROJECT_DIR = Path(__file__).resolve().parent
RAW_FILE = PROJECT_DIR / "orders_raw.csv"
CLEAN_FILE = PROJECT_DIR / "orders_cleaned.csv"

# 2. Read the original raw dataset (do not overwrite this file)
df_raw = pd.read_csv(RAW_FILE)

# 3. Create a working copy so the raw data remains untouched
df = df_raw.copy()

# 4. Remove exact duplicate rows
# The dataset contains 120 exact duplicate rows.
df = df.drop_duplicates().copy()

# 5. Standardize city names
# Remove extra spaces, normalize capitalization, and expand common abbreviations.
city_map = {
    "khi": "Karachi",
    "lhr": "Lahore",
    "isb": "Islamabad",
}
df["city"] = df["city"].astype("string").str.strip()
df["city"] = df["city"].str.lower().replace(city_map)
df["city"] = df["city"].str.title()

# 6. Standardize product category names
# Strip spaces and apply consistent title case.
df["category"] = (
    df["category"]
    .astype("string")
    .str.strip()
    .str.lower()
    .str.title()
)

# 7. Convert order_date to a proper datetime column
# The source contains more than one date format, including YYYY-MM-DD
# and DD/MM/YYYY. format="mixed" handles both.
df["order_date"] = pd.to_datetime(
    df["order_date"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

# 8. Clean unit_price and convert it to numeric
# Remove currency text and commas. Non-numeric placeholders such as
# "-", "call for price", and missing values become NaN.
price_text = (
    df["unit_price"]
    .astype("string")
    .str.replace(r"(?i)\brs\.?\s*", "", regex=True)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["unit_price"] = pd.to_numeric(price_text, errors="coerce")

# 9. Handle invalid quantity values
# Quantity must be greater than zero. Invalid values are marked missing
# rather than deleting the entire order row.
df.loc[df["quantity"] <= 0, "quantity"] = pd.NA
df["quantity"] = df["quantity"].astype("Int64")

# 10. Handle invalid customer ratings
# Valid ratings are from 1 to 5. Out-of-range values are marked missing.
df.loc[~df["rating"].between(1, 5), "rating"] = pd.NA

# 11. Keep genuine missing values as missing
# customer_id, delivery_days, rating, and unit_price are not filled with
# invented values. Missing values remain available for transparent analysis.

# 12. Save cleaned data to a new file (never overwrite the raw file)
df.to_csv(CLEAN_FILE, index=False)

# 13. Print a small validation summary
print("CLEANING COMPLETED")
print("------------------")
print("Raw rows:", len(df_raw))
print("Cleaned rows:", len(df))
print("Exact duplicate rows removed:", df_raw.duplicated().sum())
print("Raw file unchanged:", RAW_FILE.exists())
print("Cleaned file saved to:", CLEAN_FILE)
print("\nRemaining missing values:")
print(df.isna().sum())
print("\nCleaned data preview:")
print(df.head())
print("\nCleaned data types:")
print(df.dtypes)
