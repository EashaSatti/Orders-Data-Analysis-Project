# Orders Data Analysis Project

## Project Overview
This project focuses on analyzing an e-commerce orders dataset using Python. It includes data cleaning, data quality assessment, exploratory data analysis, visualizations, and an interactive Streamlit dashboard.

## Dataset Information
- Original records: 5,120
- Cleaned records: 5,000
- Original columns: 11
- Exact duplicate rows removed: 120
- Date range: January 2026 – June 2026

## Tools and Technologies
- Python
- Pandas
- Matplotlib
- Streamlit
- Jupyter Notebook
- VS Code

## Project Tasks

### Task 1: Data Understanding
- Loaded and explored the raw dataset.
- Checked dataset shape, columns, data types, and missing values.
- Identified data quality issues.

### Task 2: Data Cleaning
- Removed duplicate records.
- Standardized city and category names.
- Corrected date formats.
- Cleaned currency values.
- Handled invalid quantities and ratings.
- Saved the cleaned dataset as `orders_cleaned.csv`.
- Preserved the original raw dataset.

### Task 3: Data Quality Summary
- Compared raw and cleaned datasets.
- Checked missing values and duplicate records.
- Generated a data quality summary CSV and text report.

### Task 4: Data Analysis and Visualization
- Analyzed sales by category.
- Analyzed monthly sales trends.
- Analyzed payment methods.
- Created charts and saved findings.

### Task 5: Interactive Dashboard
Created an interactive Streamlit dashboard with:
- Total Orders
- Total Sales
- Average Order Value
- Average Rating
- Date range filters
- City, category, and payment method filters
- Return status filter
- Interactive charts and filtered data table

## Key Findings
- Total calculated sales: Rs 36,044,790
- Highest sales category: Electronics
- Highest sales month: March 2026
- Most commonly used payment method: Cash on Delivery

## Project Structure

```text
Orders_Project_Week1/
│
├── orders_raw.csv
├── orders_cleaned.csv
├── cleaning.py
├── data_quality.py
├── data_quality_summary.csv
├── data_quality_report.txt
├── analysis.py
├── findings.txt
├── dashboard.py
├── README.md
│
└── charts/
    ├── category_sales.png
    ├── monthly_sales.png
    └── payment_methods.png
```

## Installation

Install the required libraries:

```bash
pip install pandas matplotlib streamlit
```

## How to Run the Project

Run the following commands in the project folder:

```bash
python cleaning.py
python data_quality.py
python analysis.py
streamlit run dashboard.py
```

After running the dashboard command, open the local URL displayed in the terminal to view the interactive dashboard.

## Conclusion

This project demonstrates the complete data analysis workflow, from raw data exploration and cleaning to visualization and interactive dashboard development using Python.