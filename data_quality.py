"""
DATA QUALITY REPORT — ORDERS DATASET

Run this after cleaning.py:
    %run data_quality.py

Required files in the same folder:
    orders_raw.csv
    orders_cleaned.csv

Outputs:
    data_quality_summary.csv
    data_quality_report.txt

This script only reads the raw and cleaned CSV files. It does not modify them.
"""

from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
RAW_FILE = PROJECT_DIR / "orders_raw.csv"
CLEAN_FILE = PROJECT_DIR / "orders_cleaned.csv"
SUMMARY_FILE = PROJECT_DIR / "data_quality_summary.csv"
REPORT_FILE = PROJECT_DIR / "data_quality_report.txt"

# 1. Load both datasets without changing either file
raw = pd.read_csv(RAW_FILE)
clean = pd.read_csv(CLEAN_FILE)

# 2. Calculate raw and cleaned missing values column by column
all_columns = list(dict.fromkeys(list(raw.columns) + list(clean.columns)))
missing_rows = []

for column in all_columns:
    missing_rows.append({
        "check": "Missing values",
        "column": column,
        "raw_value": int(raw[column].isna().sum()) if column in raw.columns else None,
        "cleaned_value": int(clean[column].isna().sum()) if column in clean.columns else None,
        "notes": "Missing values are reported, not automatically filled."
    })

# 3. Calculate key data-quality checks
checks = [
    {
        "check": "Total rows",
        "column": "All",
        "raw_value": len(raw),
        "cleaned_value": len(clean),
        "notes": "Number of records before and after cleaning."
    },
    {
        "check": "Total columns",
        "column": "All",
        "raw_value": len(raw.columns),
        "cleaned_value": len(clean.columns),
        "notes": "Number of fields before and after cleaning."
    },
    {
        "check": "Exact duplicate rows",
        "column": "All",
        "raw_value": int(raw.duplicated().sum()),
        "cleaned_value": int(clean.duplicated().sum()),
        "notes": "Exact duplicate records should be removed."
    },
    {
        "check": "Duplicate order IDs",
        "column": "order_id",
        "raw_value": int(raw["order_id"].duplicated().sum()),
        "cleaned_value": int(clean["order_id"].duplicated().sum()),
        "notes": "Repeated order IDs are counted as duplicate occurrences."
    },
    {
        "check": "Invalid quantity values (<= 0)",
        "column": "quantity",
        "raw_value": int((pd.to_numeric(raw["quantity"], errors="coerce") <= 0).sum()),
        "cleaned_value": int((pd.to_numeric(clean["quantity"], errors="coerce") <= 0).sum()),
        "notes": "Quantity must be greater than zero; invalid values are set to missing."
    },
    {
        "check": "Invalid rating values (outside 1–5)",
        "column": "rating",
        "raw_value": int((~pd.to_numeric(raw["rating"], errors="coerce").between(1, 5)).sum()
                         - pd.to_numeric(raw["rating"], errors="coerce").isna().sum()),
        "cleaned_value": int((~pd.to_numeric(clean["rating"], errors="coerce").between(1, 5)).sum()
                             - pd.to_numeric(clean["rating"], errors="coerce").isna().sum()),
        "notes": "Only non-missing ratings outside the 1–5 scale are counted as invalid."
    },
]

summary = pd.DataFrame(checks + missing_rows)

# 4. Add data-type comparison for each column
dtype_rows = []
for column in all_columns:
    dtype_rows.append({
        "check": "Data type",
        "column": column,
        "raw_value": str(raw[column].dtype) if column in raw.columns else "Not present",
        "cleaned_value": str(clean[column].dtype) if column in clean.columns else "Not present",
        "notes": "Compare source and cleaned data types."
    })

summary = pd.concat([summary, pd.DataFrame(dtype_rows)], ignore_index=True)

# 5. Save machine-readable quality summary
summary.to_csv(SUMMARY_FILE, index=False)

# 6. Create a readable text report
raw_missing_total = int(raw.isna().sum().sum())
clean_missing_total = int(clean.isna().sum().sum())
exact_duplicates_removed = int(raw.duplicated().sum()) - int(clean.duplicated().sum())

report_lines = [
    "ORDERS DATASET — DATA QUALITY REPORT",
    "=" * 42,
    "",
    "DATASET SIZE",
    f"Raw rows: {len(raw)}",
    f"Cleaned rows: {len(clean)}",
    f"Raw columns: {len(raw.columns)}",
    f"Cleaned columns: {len(clean.columns)}",
    "",
    "DUPLICATE CHECK",
    f"Exact duplicate rows in raw data: {int(raw.duplicated().sum())}",
    f"Exact duplicate rows in cleaned data: {int(clean.duplicated().sum())}",
    f"Reduction in exact duplicate rows: {exact_duplicates_removed}",
    f"Duplicate order ID occurrences in raw data: {int(raw['order_id'].duplicated().sum())}",
    f"Duplicate order ID occurrences in cleaned data: {int(clean['order_id'].duplicated().sum())}",
    "",
    "MISSING VALUES",
    f"Missing cells in raw data: {raw_missing_total}",
    f"Missing cells in cleaned data: {clean_missing_total}",
    "",
    "MISSING VALUES BY COLUMN (RAW -> CLEANED)",
]

for column in all_columns:
    raw_count = int(raw[column].isna().sum()) if column in raw.columns else 0
    clean_count = int(clean[column].isna().sum()) if column in clean.columns else 0
    report_lines.append(f"{column}: {raw_count} -> {clean_count}")

report_lines += [
    "",
    "INVALID VALUE CHECKS",
    f"Invalid quantity values in raw data (<= 0): {int((pd.to_numeric(raw['quantity'], errors='coerce') <= 0).sum())}",
    f"Invalid quantity values in cleaned data (<= 0): {int((pd.to_numeric(clean['quantity'], errors='coerce') <= 0).sum())}",
    f"Invalid non-missing ratings in raw data (outside 1–5): {int((~pd.to_numeric(raw['rating'], errors='coerce').between(1, 5)).sum() - pd.to_numeric(raw['rating'], errors='coerce').isna().sum())}",
    f"Invalid non-missing ratings in cleaned data (outside 1–5): {int((~pd.to_numeric(clean['rating'], errors='coerce').between(1, 5)).sum() - pd.to_numeric(clean['rating'], errors='coerce').isna().sum())}",
    "",
    "DATE RANGE (CLEANED)",
    f"Start: {pd.to_datetime(clean['order_date'], errors='coerce').min()}",
    f"End: {pd.to_datetime(clean['order_date'], errors='coerce').max()}",
    "",
    "NOTE",
    "Missing values are documented and intentionally left missing where no reliable replacement was available.",
    "This report reads the raw and cleaned files; it does not modify either dataset.",
]

REPORT_FILE.write_text("\n".join(report_lines), encoding="utf-8")

# 7. Display completion message
print("DATA QUALITY REPORT CREATED")
print("---------------------------")
print("Raw rows:", len(raw))
print("Cleaned rows:", len(clean))
print("Raw missing cells:", raw_missing_total)
print("Cleaned missing cells:", clean_missing_total)
print("Exact duplicate rows in raw:", int(raw.duplicated().sum()))
print("Exact duplicate rows in cleaned:", int(clean.duplicated().sum()))
print("\nFiles created:")
print(SUMMARY_FILE)
print(REPORT_FILE)
