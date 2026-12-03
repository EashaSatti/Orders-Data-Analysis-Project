"""
Orders Dataset Cleaning
Run: %run cleaning.py  (inside Jupyter) OR python cleaning.py

The original orders_raw.csv is read only.
Cleaning is performed on a copy and saved to orders_cleaned.csv.
"""

import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
RAW_FILE = PROJECT_DIR / "orders_raw.csv"
CLEAN_FILE = PROJECT_DIR / "orders_cleaned.csv"

# 1. Read raw data and create a separate working copy
df_raw = pd.read_csv(RAW_FILE)
df = df_raw.copy()

# 2. Remove exact duplicate rows
df = df.drop_duplicates().copy()

# 3. Standardize city names
city_map = {"khi": "Karachi", "lhr": "Lahore", "isb": "Islamabad"}
df["city"] = df["city"].astype("string").str.strip().str.lower()
df["city"] = df["city"].replace(city_map).str.title()

# 4. Standardize category names
df["category"] = (
    df["category"].astype("string").str.strip().str.lower().str.title()
)

# 5. Parse dates safely based on their actual source format
# ISO dates are YYYY-MM-DD; slash dates are DD/MM/YYYY.
# Parsing each format separately prevents month/day swapping.
date_text = df["order_date"].astype("string").str.strip()
iso_mask = date_text.str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
slash_mask = date_text.str.match(r"^\d{2}/\d{2}/\d{4}$", na=False)

parsed_dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
parsed_dates.loc[iso_mask] = pd.to_datetime(
    date_text.loc[iso_mask], format="%Y-%m-%d", errors="coerce"
)
parsed_dates.loc[slash_mask] = pd.to_datetime(
    date_text.loc[slash_mask], format="%d/%m/%Y", errors="coerce"
)
df["order_date"] = parsed_dates

# 6. Convert unit_price to numeric
price_text = (
    df["unit_price"].astype("string")
    .str.replace(r"(?i)\brs\.?\s*", "", regex=True)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["unit_price"] = pd.to_numeric(price_text, errors="coerce")

# 7. Mark invalid quantities (zero or negative) as missing
df.loc[df["quantity"] <= 0, "quantity"] = pd.NA
df["quantity"] = df["quantity"].astype("Int64")

# 8. Mark ratings outside the valid 1–5 scale as missing
df.loc[~df["rating"].between(1, 5), "rating"] = pd.NA

# 9. Keep genuine missing values as missing; do not invent replacements

# 10. Save to a NEW cleaned file; raw file is never overwritten
df.to_csv(CLEAN_FILE, index=False)

# 11. Print validation information
print("CLEANING COMPLETED")
print("------------------")
print("Raw rows:", len(df_raw))
print("Cleaned rows:", len(df))
print("Exact duplicate rows removed:", df_raw.duplicated().sum())
print("Raw file unchanged: True (read-only source)")
print("Cleaned file saved to:", CLEAN_FILE)
print("Date range:", df["order_date"].min(), "to", df["order_date"].max())
print("\nRemaining missing values:")
print(df.isna().sum())
print("\nCleaned data preview:")
print(df.head())
print("\nCleaned data types:")
print(df.dtypes)
