# RetailIQ - Customer Retention and Cohort Analysis

import pandas as pd
import plotly.express as px
from pathlib import Path

print("=" * 60)
print("       RETAILIQ - RETENTION ANALYSIS")
print("=" * 60)

# Load customer data
df = pd.read_csv(
    "data/processed/customer_data.csv",
    dtype={
        "CustomerID": "string",
        "InvoiceNo": "string"
    }
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"]
)

print("\nDataset loaded successfully!")

# Output folders
output = Path("reports")
processed = Path("data/processed")

output.mkdir(exist_ok=True)
processed.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. PREPARE MONTHLY CUSTOMER DATA
# ==========================================

df["InvoiceMonth"] = (
    df["InvoiceDate"].dt.to_period("M")
)

# Exclude incomplete December 2011
df = df[
    df["InvoiceMonth"] < pd.Period("2011-12", freq="M")
].copy()

# Identify first observed purchase month
df["CohortMonth"] = (
    df.groupby("CustomerID")["InvoiceMonth"]
    .transform("min")
)

print("\nCustomer cohorts created successfully!")

# ==========================================
# 2. CALCULATE COHORT INDEX
# ==========================================

df["CohortIndex"] = (
    (df["InvoiceMonth"].dt.year
     - df["CohortMonth"].dt.year) * 12
    +
    (df["InvoiceMonth"].dt.month
     - df["CohortMonth"].dt.month)
)

# Month 0 represents first purchase month
print("\nCohort index calculated!")

# ==========================================
# 3. COUNT UNIQUE CUSTOMERS
# ==========================================

cohort_data = (
    df.groupby(
        ["CohortMonth", "CohortIndex"]
    )["CustomerID"]
    .nunique()
    .reset_index()
)

cohort_counts = cohort_data.pivot(
    index="CohortMonth",
    columns="CohortIndex",
    values="CustomerID"
)

# Arrange all cohort periods
last_month = df["InvoiceMonth"].max()

max_index = int(df["CohortIndex"].max())

cohort_counts = cohort_counts.reindex(
    columns=range(max_index + 1)
)

# Fill observed months with zero when
# no customers returned.
# Keep future unobserved months blank.

for cohort in cohort_counts.index:

    available_months = (
        last_month.ordinal - cohort.ordinal
    )

    for month in cohort_counts.columns:

        if month <= available_months:

            if pd.isna(cohort_counts.loc[cohort, month]):

                cohort_counts.loc[cohort, month] = 0

print("\nCUSTOMER COHORT COUNT")
print("-" * 60)

print(cohort_counts.to_string())

# ==========================================
# 4. CALCULATE RETENTION RATE
# ==========================================

cohort_sizes = cohort_counts[0]

retention = (
    cohort_counts.div(cohort_sizes, axis=0)
    * 100
)

retention = retention.round(2)

print("\nCUSTOMER RETENTION PERCENTAGE")
print("-" * 60)

print(retention.to_string())

# Convert months into readable labels
retention.index = retention.index.astype(str)

cohort_counts.index = (
    cohort_counts.index.astype(str)
)

# ==========================================
# 5. RETENTION HEATMAP
# ==========================================

heatmap_data = retention.copy()

heatmap_data.columns = [
    f"M{month}"
    for month in heatmap_data.columns
]

fig1 = px.imshow(
    heatmap_data,
    text_auto=".1f",
    aspect="auto",
    color_continuous_scale="Blues",
    zmin=0,
    zmax=100,
    title="Customer Cohort Retention Heatmap (%)",
    labels={
        "x": "Months Since First Purchase",
        "y": "First Observed Purchase Month",
        "color": "Retention %"
    }
)

fig1.update_layout(
    template="plotly_white",
    height=650,
    title_font_size=22,
    plot_bgcolor="#F1F5F9"
)

fig1.update_xaxes(type="category")
fig1.update_yaxes(type="category")

fig1.write_html(
    output / "retention_heatmap.html"
)

print("\nRetention heatmap generated!")

# ==========================================
# 6. NEW CUSTOMER ACQUISITION
# ==========================================

new_customers = (
    df.groupby("CohortMonth")["CustomerID"]
    .nunique()
    .reset_index()
)

new_customers.columns = [
    "Month",
    "NewCustomers"
]

new_customers["Month"] = (
    new_customers["Month"].astype(str)
)

print("\nFIRST OBSERVED CUSTOMERS BY MONTH")
print("-" * 60)

print(new_customers.to_string(index=False))

fig2 = px.bar(
    new_customers,
    x="Month",
    y="NewCustomers",
    text="NewCustomers",
    title="First-Time Observed Customers by Month",
    labels={
        "Month": "Month",
        "NewCustomers": "Customers"
    },
    color_discrete_sequence=["#2563EB"]
)

fig2.update_traces(
    textposition="outside"
)

fig2.update_layout(
    template="plotly_white",
    height=550,
    title_font_size=22
)

fig2.update_xaxes(type="category")

fig2.write_html(
    output / "customer_acquisition.html"
)

print("Customer acquisition chart generated!")

# ==========================================
# 7. WEIGHTED CUSTOMER RETENTION CURVE
# ==========================================

retention_summary = []

for month in cohort_counts.columns:

    eligible = cohort_counts[month].notna()

    original_customers = (
        cohort_counts.loc[eligible, 0].sum()
    )

    active_customers = (
        cohort_counts.loc[eligible, month].sum()
    )

    retention_rate = (
        active_customers / original_customers
    ) * 100

    retention_summary.append({
        "Month": int(month),
        "EligibleCustomers": int(original_customers),
        "ActiveCustomers": int(active_customers),
        "RetentionRate": round(retention_rate, 2)
    })

retention_curve = pd.DataFrame(
    retention_summary
)

print("\nWEIGHTED CUSTOMER RETENTION")
print("-" * 60)

print(retention_curve.to_string(index=False))

fig3 = px.line(
    retention_curve,
    x="Month",
    y="RetentionRate",
    markers=True,
    title="Customer Retention Curve",
    labels={
        "Month": "Months Since First Purchase",
        "RetentionRate": "Retention Rate (%)"
    },
    hover_data=[
        "EligibleCustomers",
        "ActiveCustomers"
    ],
    color_discrete_sequence=["#10B981"]
)

fig3.update_traces(
    line=dict(width=4),
    marker=dict(size=10)
)

fig3.update_layout(
    template="plotly_white",
    height=550,
    title_font_size=22
)

fig3.update_xaxes(dtick=1)

fig3.update_yaxes(
    range=[0, 105],
    ticksuffix="%"
)

fig3.write_html(
    output / "retention_curve.html"
)

print("Retention curve generated!")

# ==========================================
# 8. SAVE CSV FILES
# ==========================================

retention.to_csv(
    processed / "retention_matrix.csv"
)

cohort_counts.to_csv(
    processed / "cohort_counts.csv"
)

new_customers.to_csv(
    processed / "customer_acquisition.csv",
    index=False
)

retention_curve.to_csv(
    processed / "retention_curve.csv",
    index=False
)

# ==========================================
# 9. EXPORT EXCEL REPORT
# ==========================================

with pd.ExcelWriter(
    output / "retention_analysis.xlsx",
    engine="openpyxl"
) as writer:

    retention.to_excel(
        writer,
        sheet_name="Retention Percentage"
    )

    cohort_counts.to_excel(
        writer,
        sheet_name="Cohort Counts"
    )

    new_customers.to_excel(
        writer,
        sheet_name="Customer Acquisition",
        index=False
    )

    retention_curve.to_excel(
        writer,
        sheet_name="Retention Curve",
        index=False
    )

# ==========================================
# 10. DATA VALIDATION
# ==========================================

assert (retention[0] == 100).all()

assert retention.max().max() <= 100

assert retention.min().min() >= 0

assert (
    new_customers["NewCustomers"].sum()
    == df["CustomerID"].nunique()
)

# ==========================================
# 11. AUTOMATIC BUSINESS INSIGHTS
# ==========================================

best_month = new_customers.loc[
    new_customers["NewCustomers"].idxmax()
]

print("\n" + "=" * 60)
print("        AUTOMATIC RETENTION INSIGHTS")
print("=" * 60)

print(
    f"Total Customers Analysed: "
    f"{df['CustomerID'].nunique():,}"
)

print(
    f"Total Customer Cohorts: "
    f"{len(cohort_counts)}"
)

print(
    f"Largest Observed Cohort: "
    f"{best_month['Month']}"
)

print(
    f"Largest Cohort Size: "
    f"{best_month['NewCustomers']:,}"
)

for month in [1, 3, 6, 9]:

    selected = retention_curve[
        retention_curve["Month"] == month
    ]

    if not selected.empty:

        rate = selected["RetentionRate"].iloc[0]

        print(
            f"Month {month} Retention: "
            f"{rate:.2f}%"
        )

print("\nData validation passed!")

print("Interactive Charts Generated: 3")

print("Excel Report Generated Successfully!")

print("\n" + "=" * 60)
print("    RETENTION ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)