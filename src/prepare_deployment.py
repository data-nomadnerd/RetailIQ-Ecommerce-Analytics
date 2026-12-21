import pandas as pd
from pathlib import Path

print("Preparing deployment dataset...")

data_path = Path("data/processed")

columns = [
    "InvoiceDate",
    "InvoiceNo",
    "Country",
    "CustomerID",
    "Description",
    "StockCode",
    "TotalPrice",
    "Quantity"
]

df = pd.read_csv(
    data_path / "cleaned_sales.csv",
    usecols=columns,
    dtype={
        "InvoiceNo": "string",
        "StockCode": "string",
        "CustomerID": "string"
    }
)

# Replace original customer identifiers
customer_codes = pd.factorize(df["CustomerID"])[0]

df["CustomerID"] = (
    pd.Series(customer_codes)
    .replace(-1, pd.NA)
    .astype("Int64")
)

# Replace original invoice identifiers
df["InvoiceNo"] = pd.factorize(df["InvoiceNo"])[0] + 1

# Save compressed dataset
output = data_path / "sales_dashboard.csv.gz"

df.to_csv(
    output,
    index=False,
    compression="gzip"
)

size = output.stat().st_size / (1024 * 1024)

print("\nDEPLOYMENT DATASET CREATED")

print(f"Total Records: {len(df):,}")

print(f"Total Sales: £{df['TotalPrice'].sum():,.2f}")

print(f"Total Customers: {df['CustomerID'].nunique():,}")

print(f"Total Orders: {df['InvoiceNo'].nunique():,}")

print(f"Compressed File Size: {size:.2f} MB")

print("\nDataset ready for deployment!")