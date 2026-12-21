# RetailIQ - E-commerce Sales & Customer Analytics
# Step 1: Data Loading and Initial Data Analysis

import pandas as pd

print("=" * 60)
print("       RETAILIQ - DATA ANALYSIS REPORT")
print("=" * 60)

# Load the dataset
print("\nLoading dataset... Please wait.")

df = pd.read_excel("data/raw/Online Retail.xlsx")

print("\nDataset loaded successfully!")

# 1. Display dataset dimensions
print("\n1. DATASET DIMENSIONS")
print("-" * 40)

print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# 2. Display column names
print("\n2. COLUMN NAMES")
print("-" * 40)

for column in df.columns:
    print(column)

# 3. Display first 5 records
print("\n3. FIRST FIVE RECORDS")
print("-" * 40)

print(df.head())

# 4. Check data types
print("\n4. DATA TYPES")
print("-" * 40)

print(df.dtypes)

# 5. Check missing values
print("\n5. MISSING VALUES")
print("-" * 40)

print(df.isnull().sum())

# 6. Check duplicate records
print("\n6. DUPLICATE RECORDS")
print("-" * 40)

print("Total Duplicates:", df.duplicated().sum())

# 7. Statistical summary
print("\n7. STATISTICAL SUMMARY")
print("-" * 40)

print(df.describe())

# 8. Business overview
print("\n8. BUSINESS OVERVIEW")
print("-" * 40)

print("Unique Customers:", df["CustomerID"].nunique())
print("Unique Products/Codes:", df["StockCode"].nunique())
print("Total Countries:", df["Country"].nunique())
print("Unique Invoices:", df["InvoiceNo"].nunique())

# 9. Check invalid and negative values
print("\n9. DATA QUALITY CHECK")
print("-" * 40)

print("Negative Quantity:", (df["Quantity"] < 0).sum())
print("Zero Unit Price:", (df["UnitPrice"] == 0).sum())
print("Negative Unit Price:", (df["UnitPrice"] < 0).sum())

# 10. Check transaction period
print("\n10. TRANSACTION PERIOD")
print("-" * 40)

print("Start Date:", df["InvoiceDate"].min())
print("End Date:", df["InvoiceDate"].max())

print("\n" + "=" * 60)
print("       ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)

# ==========================================
# STEP 2: DATA CLEANING AND PREPROCESSING
# ==========================================

from pathlib import Path

print("\n" + "=" * 60)
print("          DATA CLEANING STARTED")
print("=" * 60)

# Create a copy to preserve original data
clean_df = df.copy()

# 1. Flag exact duplicate rows
clean_df["IsDuplicate"] = clean_df.duplicated()

print("\n1. Duplicate rows flagged:",
      clean_df["IsDuplicate"].sum())

# 2. Handle missing product descriptions
clean_df["Description"] = (
    clean_df["Description"].fillna("UNKNOWN PRODUCT")
)

print("2. Missing descriptions handled")

# 3. Clean product descriptions
clean_df["Description"] = (
    clean_df["Description"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# 4. Convert customer ID into nullable integer
clean_df["CustomerID"] = (
    clean_df["CustomerID"].astype("Int64")
)

print("3. Customer IDs formatted")

# 5. Format invoice numbers
clean_df["InvoiceNo"] = (
    clean_df["InvoiceNo"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# 6. Format stock codes
clean_df["StockCode"] = (
    clean_df["StockCode"]
    .astype("string")
    .str.strip()
)

# 7. Format invoice dates
clean_df["InvoiceDate"] = pd.to_datetime(
    clean_df["InvoiceDate"]
)

print("4. Data types corrected")

# 8. Identify cancelled invoices
clean_df["IsCancelled"] = (
    clean_df["InvoiceNo"].str.startswith("C")
)

# 9. Calculate transaction value
clean_df["TotalPrice"] = (
    clean_df["Quantity"] * clean_df["UnitPrice"]
).round(2)

print("5. Transaction values calculated")

# 10. Extract date information
clean_df["Year"] = clean_df["InvoiceDate"].dt.year

clean_df["Month"] = clean_df["InvoiceDate"].dt.month

clean_df["MonthName"] = (
    clean_df["InvoiceDate"].dt.month_name()
)

clean_df["Day"] = clean_df["InvoiceDate"].dt.day

clean_df["DayName"] = (
    clean_df["InvoiceDate"].dt.day_name()
)

clean_df["Hour"] = clean_df["InvoiceDate"].dt.hour

clean_df["YearMonth"] = (
    clean_df["InvoiceDate"].dt.strftime("%Y-%m")
)

print("6. Date features created")

# ==========================================
# CREATE SEPARATE DATASETS
# ==========================================

# Positive paid sales
sales_df = clean_df[
    (clean_df["Quantity"] > 0) &
    (clean_df["UnitPrice"] > 0) &
    (~clean_df["IsCancelled"])
].copy()

# Identified customer sales
customer_df = sales_df.dropna(
    subset=["CustomerID"]
).copy()

# Cancelled transactions
cancelled_df = clean_df[
    clean_df["IsCancelled"]
].copy()

# Records requiring further investigation
review_df = clean_df[
    (clean_df["UnitPrice"] <= 0) |
    (clean_df["Quantity"] <= 0) |
    (clean_df["IsDuplicate"])
].copy()

# ==========================================
# BUSINESS KPI CALCULATIONS
# ==========================================

total_revenue = sales_df["TotalPrice"].sum()

total_orders = sales_df["InvoiceNo"].nunique()

total_customers = customer_df["CustomerID"].nunique()

total_countries = sales_df["Country"].nunique()

total_products = sales_df["StockCode"].nunique()

average_order_value = (
    total_revenue / total_orders
    if total_orders else 0
)

# ==========================================
# SAVE PROCESSED DATASETS
# ==========================================

output_dir = Path("data/processed")

output_dir.mkdir(parents=True, exist_ok=True)

sales_df.to_csv(
    output_dir / "cleaned_sales.csv",
    index=False
)

customer_df.to_csv(
    output_dir / "customer_data.csv",
    index=False
)

cancelled_df.to_csv(
    output_dir / "cancelled_orders.csv",
    index=False
)

review_df.to_csv(
    output_dir / "review_data.csv",
    index=False
)

print("\nAll processed datasets saved successfully!")

# ==========================================
# FINAL CLEANING REPORT
# ==========================================

print("\n" + "=" * 60)
print("          FINAL DATA CLEANING REPORT")
print("=" * 60)

print(f"Original Records: {len(df):,}")

print(f"Sales Records: {len(sales_df):,}")

print(f"Customer Records: {len(customer_df):,}")

print(f"Cancelled Records: {len(cancelled_df):,}")

print(f"Review Records: {len(review_df):,}")

print("\n" + "=" * 60)
print("             BUSINESS KPI REPORT")
print("=" * 60)

print(f"Gross Sales: £{total_revenue:,.2f}")

print(f"Total Orders: {total_orders:,}")

print(f"Unique Customers: {total_customers:,}")

print(f"Product Codes: {total_products:,}")

print(f"Total Countries: {total_countries:,}")

print(f"Average Order Value: £{average_order_value:,.2f}")

print("\n" + "=" * 60)
print("      DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 60)