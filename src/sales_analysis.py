# RetailIQ - Sales Analysis and Visualisation

import pandas as pd
import plotly.express as px
from pathlib import Path

print("=" * 60)
print("          RETAILIQ - SALES ANALYSIS")
print("=" * 60)

# Load cleaned sales dataset
df = pd.read_csv(
    "data/processed/cleaned_sales.csv",
    dtype={"InvoiceNo": "string", "StockCode": "string"}
)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print("\nDataset loaded successfully!")

# Create output folder
output = Path("reports")
output.mkdir(exist_ok=True)

# Dashboard colour theme
primary = "#2563EB"
secondary = "#10B981"
purple = "#8B5CF6"
orange = "#F59E0B"

# Common chart formatting
def save_chart(fig, filename):

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Arial",
            size=14,
            color="#1E293B"
        ),
        title_font_size=22,
        height=550,
        margin=dict(l=60, r=40, t=90, b=60)
    )

    fig.write_html(output / filename)

    print(f"Saved: {filename}")


# ==========================================
# 1. MONTHLY SALES TREND
# ==========================================

monthly_sales = (
    df.groupby("YearMonth", as_index=False)["TotalPrice"]
    .sum()
    .sort_values("YearMonth")
)

print("\nMONTHLY SALES")
print(monthly_sales.to_string(index=False))

fig1 = px.line(
    monthly_sales,
    x="YearMonth",
    y="TotalPrice",
    markers=True,
    title="Monthly Gross Sales Trend",
    labels={
        "YearMonth": "Month",
        "TotalPrice": "Gross Sales (£)"
    },
    color_discrete_sequence=[primary]
)

fig1.update_traces(
    line=dict(width=4),
    marker=dict(size=9)
)

fig1.update_yaxes(tickprefix="£", tickformat=",.0f")
fig1.update_xaxes(type="category")

fig1.add_annotation(
    x="2011-12",
    y=monthly_sales.iloc[-1]["TotalPrice"],
    text="Partial month",
    showarrow=True,
    ax=-60,
    ay=-50
)

save_chart(fig1, "monthly_sales.html")


# ==========================================
# 2. TOP 10 PRODUCTS BY REVENUE
# ==========================================

# Exclude common non-merchandise codes
excluded_codes = [
    "POST", "DOT", "M", "D", "C2",
    "BANK CHARGES", "AMAZONFEE",
    "CRUK", "PADS", "S"
]

products = df[
    ~df["StockCode"].isin(excluded_codes)
].copy()

top_products = (
    products.groupby("StockCode", as_index=False)
    .agg(
        Description=("Description", "first"),
        TotalPrice=("TotalPrice", "sum")
    )
    .nlargest(10, "TotalPrice")
)

print("\nTOP 10 PRODUCTS")
print(top_products.to_string(index=False))

fig2 = px.bar(
    top_products.sort_values("TotalPrice"),
    x="TotalPrice",
    y="Description",
    orientation="h",
    title="Top 10 Products by Gross Sales",
    labels={
        "TotalPrice": "Gross Sales (£)",
        "Description": "Product"
    },
    color_discrete_sequence=[secondary]
)

fig2.update_xaxes(tickprefix="£", tickformat=",.0f")
fig2.update_yaxes(automargin=True)

save_chart(fig2, "top_products.html")


# ==========================================
# 3. TOP 10 COUNTRIES BY REVENUE
# ==========================================

top_countries = (
    df.groupby("Country", as_index=False)["TotalPrice"]
    .sum()
    .nlargest(10, "TotalPrice")
)

print("\nTOP 10 COUNTRIES")
print(top_countries.to_string(index=False))

fig3 = px.bar(
    top_countries,
    x="Country",
    y="TotalPrice",
    title="Top 10 Countries by Gross Sales",
    labels={
        "Country": "Country",
        "TotalPrice": "Gross Sales (£)"
    },
    color_discrete_sequence=[purple]
)

fig3.update_yaxes(tickprefix="£", tickformat=",.0f")

save_chart(fig3, "top_countries.html")


# ==========================================
# 4. SALES BY DAY OF THE WEEK
# ==========================================

days = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

daily_sales = (
    df.groupby("DayName")["TotalPrice"]
    .sum()
    .reindex(days, fill_value=0)
    .reset_index()
)

print("\nDAY-WISE SALES")
print(daily_sales.to_string(index=False))

fig4 = px.bar(
    daily_sales,
    x="DayName",
    y="TotalPrice",
    title="Gross Sales by Day of the Week",
    labels={
        "DayName": "Day",
        "TotalPrice": "Gross Sales (£)"
    },
    color_discrete_sequence=[orange]
)

fig4.update_yaxes(tickprefix="£", tickformat=",.0f")

save_chart(fig4, "daily_sales.html")


# ==========================================
# 5. SALES BY HOUR
# ==========================================

hourly_sales = (
    df.groupby("Hour", as_index=False)["TotalPrice"]
    .sum()
    .sort_values("Hour")
)

print("\nHOURLY SALES")
print(hourly_sales.to_string(index=False))

fig5 = px.area(
    hourly_sales,
    x="Hour",
    y="TotalPrice",
    title="Gross Sales by Hour",
    labels={
        "Hour": "Hour of Day",
        "TotalPrice": "Gross Sales (£)"
    },
    color_discrete_sequence=[primary]
)

fig5.update_xaxes(dtick=1)
fig5.update_yaxes(tickprefix="£", tickformat=",.0f")

save_chart(fig5, "hourly_sales.html")


# ==========================================
# 6. MONTHLY ORDER TREND
# ==========================================

monthly_orders = (
    df.groupby("YearMonth", as_index=False)["InvoiceNo"]
    .nunique()
    .sort_values("YearMonth")
)

monthly_orders = monthly_orders.rename(
    columns={"InvoiceNo": "TotalOrders"}
)

print("\nMONTHLY ORDERS")
print(monthly_orders.to_string(index=False))

fig6 = px.line(
    monthly_orders,
    x="YearMonth",
    y="TotalOrders",
    markers=True,
    title="Monthly Order Trend",
    labels={
        "YearMonth": "Month",
        "TotalOrders": "Total Orders"
    },
    color_discrete_sequence=[secondary]
)

fig6.update_traces(
    line=dict(width=4),
    marker=dict(size=9)
)

fig6.update_xaxes(type="category")

fig6.add_annotation(
    x="2011-12",
    y=monthly_orders.iloc[-1]["TotalOrders"],
    text="Partial month",
    showarrow=True,
    ax=-60,
    ay=-50
)

save_chart(fig6, "monthly_orders.html")


# ==========================================
# EXPORT ANALYSIS TO EXCEL
# ==========================================

with pd.ExcelWriter(
    output / "sales_analysis.xlsx",
    engine="openpyxl"
) as writer:

    monthly_sales.to_excel(
        writer, sheet_name="Monthly Sales", index=False
    )

    top_products.to_excel(
        writer, sheet_name="Top Products", index=False
    )

    top_countries.to_excel(
        writer, sheet_name="Top Countries", index=False
    )

    daily_sales.to_excel(
        writer, sheet_name="Daily Sales", index=False
    )

    hourly_sales.to_excel(
        writer, sheet_name="Hourly Sales", index=False
    )

    monthly_orders.to_excel(
        writer, sheet_name="Monthly Orders", index=False
    )


# ==========================================
# AUTOMATIC BUSINESS INSIGHTS
# ==========================================

# Exclude incomplete December 2011
complete_months = monthly_sales[
    monthly_sales["YearMonth"] != "2011-12"
]

best_month = complete_months.loc[
    complete_months["TotalPrice"].idxmax()
]

best_product = top_products.iloc[0]

best_country = top_countries.iloc[0]

best_day = daily_sales.loc[
    daily_sales["TotalPrice"].idxmax()
]

best_hour = hourly_sales.loc[
    hourly_sales["TotalPrice"].idxmax()
]

country_share = (
    best_country["TotalPrice"] /
    df["TotalPrice"].sum()
) * 100

print("\n" + "=" * 60)
print("           AUTOMATIC BUSINESS INSIGHTS")
print("=" * 60)

print(f"Best Sales Month: {best_month['YearMonth']}")

print(
    f"Highest Monthly Sales: "
    f"£{best_month['TotalPrice']:,.2f}"
)

print(f"Top Product: {best_product['Description']}")

print(
    f"Top Product Sales: "
    f"£{best_product['TotalPrice']:,.2f}"
)

print(f"Top Country: {best_country['Country']}")

print(f"Top Country Contribution: {country_share:.2f}%")

print(f"Highest Sales Day: {best_day['DayName']}")

print(f"Peak Sales Hour: {int(best_hour['Hour']):02d}:00")

print("\nInteractive Charts Generated: 6")

print("Excel Report Generated: sales_analysis.xlsx")

print("\n" + "=" * 60)
print("       SALES ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)