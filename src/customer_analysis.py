# RetailIQ - Customer Segmentation
# RFM Analysis

import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

print("=" * 60)
print("       RETAILIQ - CUSTOMER ANALYSIS")
print("=" * 60)

# Load customer dataset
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

print("\nCustomer dataset loaded successfully!")

# Create output directories
output = Path("reports")
processed = Path("data/processed")

output.mkdir(exist_ok=True)
processed.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. CALCULATE RFM VALUES
# ==========================================

# Use one day after the last transaction
snapshot_date = (
    df["InvoiceDate"].max().normalize()
    + pd.Timedelta(days=1)
)

rfm = (
    df.groupby("CustomerID", as_index=False)
    .agg(
        LastPurchase=("InvoiceDate", "max"),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalPrice", "sum")
    )
)

rfm["Recency"] = (
    snapshot_date
    - rfm["LastPurchase"].dt.normalize()
).dt.days

rfm["Monetary"] = rfm["Monetary"].round(2)

print("\nRFM VALUES")
print("-" * 60)

print(rfm.head(10).to_string(index=False))

# ==========================================
# 2. CALCULATE RFM SCORES
# ==========================================

# Percentile-based scoring from 1 to 5
# Customers with identical values receive
# identical scores.

def calculate_score(series, ascending=True):

    percentile = series.rank(
        method="average",
        pct=True,
        ascending=ascending
    )

    return np.ceil(percentile * 5).astype(int)


# Lower recency is better
rfm["R_Score"] = calculate_score(
    rfm["Recency"],
    ascending=False
)

# Higher frequency is better
rfm["F_Score"] = calculate_score(
    rfm["Frequency"]
)

# Higher spending is better
rfm["M_Score"] = calculate_score(
    rfm["Monetary"]
)

# Combined RFM score
rfm["RFM_Score"] = (
    rfm["R_Score"]
    + rfm["F_Score"]
    + rfm["M_Score"]
)

# Three-digit RFM code
rfm["RFM_Code"] = (
    rfm["R_Score"].astype(str)
    + rfm["F_Score"].astype(str)
    + rfm["M_Score"].astype(str)
)

print("\nRFM scores calculated successfully!")

# ==========================================
# 3. CUSTOMER SEGMENTATION
# ==========================================

def customer_segment(row):

    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 4:
        return "Loyal Customers"

    elif r >= 4 and row["Frequency"] == 1:
        return "New Customers"

    elif r >= 4 and row["Frequency"] >= 2:
        return "Potential Loyalists"

    elif r <= 2 and (f >= 3 or m >= 4):
        return "At Risk"

    elif r <= 2 and f <= 2:
        return "Hibernating"

    else:
        return "Regular Customers"


rfm["Segment"] = rfm.apply(
    customer_segment,
    axis=1
)

print("\nCustomer segmentation completed!")

# ==========================================
# 4. SEGMENT SUMMARY
# ==========================================

segment_summary = (
    rfm.groupby("Segment", as_index=False)
    .agg(
        Customers=("CustomerID", "count"),
        AverageRecency=("Recency", "mean"),
        AverageFrequency=("Frequency", "mean"),
        TotalRevenue=("Monetary", "sum"),
        AverageSpending=("Monetary", "mean")
    )
)

segment_summary["CustomerPercentage"] = (
    segment_summary["Customers"]
    / len(rfm) * 100
)

segment_summary["RevenuePercentage"] = (
    segment_summary["TotalRevenue"]
    / rfm["Monetary"].sum() * 100
)

segment_summary = (
    segment_summary.round(2)
    .sort_values("TotalRevenue", ascending=False)
)

print("\nCUSTOMER SEGMENTATION REPORT")
print("-" * 60)

print(segment_summary.to_string(index=False))

# ==========================================
# 5. CUSTOMER DISTRIBUTION DONUT CHART
# ==========================================

colors = {
    "Champions": "#2563EB",
    "Loyal Customers": "#10B981",
    "Potential Loyalists": "#8B5CF6",
    "New Customers": "#06B6D4",
    "At Risk": "#EF4444",
    "Hibernating": "#64748B",
    "Regular Customers": "#F59E0B"
}

fig1 = px.pie(
    segment_summary,
    names="Segment",
    values="Customers",
    title="Customer Segment Distribution",
    hole=0.55,
    color="Segment",
    color_discrete_map=colors
)

fig1.update_traces(
    textinfo="percent+label"
)

fig1.update_layout(
    template="plotly_white",
    height=600,
    title_font_size=22
)

fig1.write_html(
    output / "customer_segments.html"
)

# ==========================================
# 6. REVENUE BY CUSTOMER SEGMENT
# ==========================================

fig2 = px.bar(
    segment_summary,
    x="Segment",
    y="TotalRevenue",
    color="Segment",
    color_discrete_map=colors,
    title="Gross Sales by Customer Segment",
    labels={
        "TotalRevenue": "Gross Sales (£)",
        "Segment": "Customer Segment"
    }
)

fig2.update_layout(
    template="plotly_white",
    height=550,
    showlegend=False,
    title_font_size=22
)

fig2.update_yaxes(
    tickprefix="£",
    tickformat=",.0f"
)

fig2.write_html(
    output / "segment_revenue.html"
)

# ==========================================
# 7. CUSTOMER BEHAVIOUR SCATTER PLOT
# ==========================================

fig3 = px.scatter(
    rfm,
    x="Recency",
    y="Monetary",
    size="Frequency",
    color="Segment",
    color_discrete_map=colors,
    hover_data=["RFM_Code"],
    title="Customer Behaviour Analysis",
    labels={
        "Recency": "Days Since Last Purchase",
        "Monetary": "Total Spending (£)"
    },
    size_max=45,
    opacity=0.7
)

fig3.update_layout(
    template="plotly_white",
    height=600,
    title_font_size=22
)

fig3.write_html(
    output / "customer_behaviour.html"
)

# ==========================================
# 8. TOP 10 CUSTOMERS
# ==========================================

top_customers = rfm.nlargest(
    10, "Monetary"
).copy()

top_customers["CustomerLabel"] = [
    f"Customer {i}"
    for i in range(1, len(top_customers) + 1)
]

fig4 = px.bar(
    top_customers,
    x="CustomerLabel",
    y="Monetary",
    title="Top 10 Customers by Gross Spending",
    color_discrete_sequence=["#2563EB"],
    labels={
        "CustomerLabel": "Customer",
        "Monetary": "Total Spending (£)"
    }
)

fig4.update_layout(
    template="plotly_white",
    height=550,
    title_font_size=22
)

fig4.update_yaxes(
    tickprefix="£",
    tickformat=",.0f"
)

fig4.write_html(
    output / "top_customers.html"
)

# ==========================================
# 9. SAVE RESULTS
# ==========================================

rfm.to_csv(
    processed / "rfm_analysis.csv",
    index=False
)

segment_summary.to_csv(
    processed / "segment_summary.csv",
    index=False
)

with pd.ExcelWriter(
    output / "customer_analysis.xlsx",
    engine="openpyxl"
) as writer:

    rfm.to_excel(
        writer,
        sheet_name="RFM Analysis",
        index=False
    )

    segment_summary.to_excel(
        writer,
        sheet_name="Segment Summary",
        index=False
    )

    top_customers.to_excel(
        writer,
        sheet_name="Top Customers",
        index=False
    )

# ==========================================
# 10. VALIDATE RESULTS
# ==========================================

assert len(rfm) == df["CustomerID"].nunique()

assert segment_summary["Customers"].sum() == len(rfm)

assert np.isclose(
    rfm["Monetary"].sum(),
    df["TotalPrice"].sum(),
    rtol=0,
    atol=0.01
)

# ==========================================
# 11. AUTOMATIC CUSTOMER INSIGHTS
# ==========================================

total_customers = len(rfm)

champions = (
    rfm["Segment"] == "Champions"
).sum()

at_risk = (
    rfm["Segment"] == "At Risk"
).sum()

repeat_customers = (
    rfm["Frequency"] > 1
).sum()

repeat_rate = (
    repeat_customers / total_customers * 100
)

average_spending = rfm["Monetary"].mean()

average_frequency = rfm["Frequency"].mean()

best_segment = segment_summary.iloc[0]

print("\n" + "=" * 60)
print("         AUTOMATIC CUSTOMER INSIGHTS")
print("=" * 60)

print(f"Total Customers: {total_customers:,}")

print(f"Champions: {champions:,}")

print(f"At Risk Customers: {at_risk:,}")

print(f"Repeat Customers: {repeat_customers:,}")

print(f"Repeat Purchase Rate: {repeat_rate:.2f}%")

print(
    f"Average Customer Spending: "
    f"£{average_spending:,.2f}"
)

print(
    f"Average Purchase Frequency: "
    f"{average_frequency:.2f}"
)

print(
    f"Highest Revenue Segment: "
    f"{best_segment['Segment']}"
)

print(
    f"Segment Revenue Contribution: "
    f"{best_segment['RevenuePercentage']:.2f}%"
)

print("\nData validation passed!")

print("Interactive Charts Generated: 4")

print("Excel Report Generated Successfully!")

print("\n" + "=" * 60)
print("     CUSTOMER ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)