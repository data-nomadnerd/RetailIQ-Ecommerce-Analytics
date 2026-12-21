# ============================================================
# RETAILIQ V2
# E-commerce Sales & Customer Intelligence Dashboard
# ============================================================

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data/processed"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="RetailIQ | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM CSS STYLING
# ============================================================

st.markdown("""
<style>

.block-container {
    max-width: 1450px;
    padding-top: 4rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    border: 1px solid #8599af55;
    border-top: 4px solid #159a8b;
    border-radius: 14px;
    padding: 18px;
    background: #7899ad09;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.05);
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0px 8px 20px rgba(0,0,0,0.10);
}

[data-testid="stMetricValue"] {
    font-size: clamp(18px,2vw,30px);
    font-weight: 650;
    letter-spacing: -0.03em;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #8096a52a;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.45rem 0.65rem;
    border-radius: 8px;
    width: 100%;
}

[data-testid="stSidebar"] [role="radiogroup"]
label:has(input:checked) {
    background: #159a8b22;
    box-shadow: inset 3px 0 #159a8b;
}

[data-testid="stSidebar"] [role="radiogroup"]
label:hover {
    background: #159a8b12;
}

[data-testid="stSidebar"]
[data-testid="stSidebarUserContent"] {
    padding-top: 2.6rem;
}

h1 {
    font-size: 2rem !important;
    letter-spacing: -0.04em;
}

h3 {
    font-size: 1.22rem !important;
}

.stDownloadButton button {
    border-radius: 10px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. COLOUR PALETTE
# ============================================================

palette = [
    "#0B9886",
    "#5674CD",
    "#DB8C39",
    "#AA68AE",
    "#709AAC",
    "#CC5368",
    "#64748B"
]


# ============================================================
# 4. SIDEBAR NAVIGATION
# ============================================================

pages = [
    "Overview",
    "Sales",
    "Products",
    "Geography",
    "Customers",
    "Retention",
    "Forecasting",
    "Reports"
]

st.sidebar.markdown(
    """
    <div style="
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -1px;">
        Retail<span style="color:#10998b;">IQ</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.caption("BUSINESS INTELLIGENCE PLATFORM")

st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    pages
)

st.sidebar.divider()

st.sidebar.markdown("### Dataset Information")

st.sidebar.caption("Online Retail Dataset")

st.sidebar.caption("December 2010 – December 2011")

st.sidebar.markdown(
    "[UCI Machine Learning Repository ↗]"
    "(https://archive.ics.uci.edu/dataset/352/online+retail)"
)

st.sidebar.divider()

st.sidebar.caption(
    "Gross sales in GBP. Positive paid transactions "
    "before cancellations. Flagged duplicates retained."
)

st.sidebar.markdown("**Developed by Sahil Rautray**")

st.sidebar.caption("RetailIQ • Version 2.0")


# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def need(path):

    if not path.is_file():

        st.error(
            f"Missing file: {path.relative_to(ROOT)}. "
            "Run the corresponding analysis program first."
        )

        st.stop()

    return path


@st.cache_data(
    show_spinner="Loading sales records...",
    max_entries=2
)
def load_sales(path, modified):

    fields = [
        "InvoiceDate",
        "InvoiceNo",
        "Country",
        "CustomerID",
        "Description",
        "StockCode",
        "TotalPrice",
        "Quantity"
    ]

    return pd.read_csv(
        path,
        usecols=fields,
        parse_dates=["InvoiceDate"],
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "CustomerID": "string"
        }
    )


def cards(*items):

    columns = st.columns(len(items))

    for col, (label, value) in zip(columns, items):

        col.metric(label, value)


def draw(fig, height=350):

    fig.update_layout(
        height=height,
        margin=dict(
            t=20,
            r=20,
            b=15,
            l=10
        ),
        legend=dict(
            orientation="h",
            y=-0.22
        ),
        colorway=palette
    )

    st.plotly_chart(
        fig,
        config={
            "displaylogo": False,
            "responsive": True
        }
    )


def bars(df, x, y):

    fig = px.bar(
        df.sort_values(x),
        x=x,
        y=y,
        orientation="h",
        color_discrete_sequence=palette
    )

    fig.update_yaxes(type="category")

    draw(fig)


# ============================================================
# 6. PAGE TITLES
# ============================================================

titles = {
    "Overview": "Executive Overview",
    "Sales": "Sales Analytics",
    "Products": "Product Performance",
    "Geography": "Geographical Analytics",
    "Customers": "Customer Intelligence",
    "Retention": "Customer Retention",
    "Forecasting": "Sales Forecasting",
    "Reports": "Reports & Downloads"
}

st.title(titles[page])


# ============================================================
# 7. DATA LOADING AND FILTERS
# ============================================================

if page in pages[:4]:

    file = need(DATA / "sales_dashboard.csv.gz")

    d = load_sales(
        file,
        file.stat().st_mtime_ns
    )

    first = d.InvoiceDate.min().date()
    last = d.InvoiceDate.max().date()

    a, b = st.columns(2)

    period = a.date_input(
        "Invoice dates",
        (first, last),
        min_value=first,
        max_value=last,
        format="DD/MM/YYYY"
    )

    markets = b.multiselect(
        "Markets",
        sorted(d.Country.dropna().unique()),
        placeholder="All markets"
    )

    if len(period) != 2:

        st.info("Please select an end date.")

        st.stop()

    if markets:

        d = d[d.Country.isin(markets)]

    d = d[
        (d.InvoiceDate >= pd.Timestamp(period[0]))
        &
        (
            d.InvoiceDate <
            pd.Timestamp(period[1]) + pd.Timedelta(days=1)
        )
    ]

    if d.empty:

        st.info(
            "No sales available for these filters. "
            "Try a different date or country."
        )

        st.stop()

    total = d.TotalPrice.sum()

    orders = d.InvoiceNo.nunique()

    customers = d.CustomerID.nunique()

    average_order = total / orders

    # KPI cards

    cards(
        ("Gross Sales", f"£{total:,.2f}"),
        ("Total Orders", f"{orders:,}"),
        ("Known Customers", f"{customers:,}"),
        ("Average Order Value", f"£{average_order:,.2f}")
    )

    st.write("")

    # Monthly data preparation

    calendar = pd.period_range(
        period[0],
        period[1],
        freq="M"
    )

    monthly = (
        d.groupby(d.InvoiceDate.dt.to_period("M"))
        .agg(
            Sales=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique")
        )
        .reindex(calendar, fill_value=0)
    )

    monthly["Full"] = (
        (calendar.start_time.date >= period[0])
        &
        (calendar.end_time.date <= period[1])
    )

    monthly["Month"] = calendar.strftime("%b %y")

    monthly = monthly.reset_index(drop=True)

    monthly["Coverage"] = monthly.Full.map({
        True: "Full month",
        False: "Partial month"
    })

    # Country-wise performance

    countries = (
        d.groupby("Country", as_index=False)
        .agg(
            Sales=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique")
        )
        .sort_values("Sales", ascending=False)
    )

    countries["Share (%)"] = (
        100 * countries.Sales / total
    )


# ============================================================
# PAGE 1: EXECUTIVE OVERVIEW
# ============================================================

if page == "Overview":

    full = monthly[monthly.Full]

    part = monthly[~monthly.Full]

    left, right = st.columns([1.35, 1])

    # Monthly sales chart

    with left, st.container(border=True):

        st.subheader("Monthly Gross Sales")

        if not full.empty:

            peak = full.loc[full.Sales.idxmax()]

            st.caption(
                f"Peak full month • {peak.Month} "
                f" | £{peak.Sales:,.0f}"
            )

            fig = px.line(
                full,
                x="Month",
                y="Sales",
                markers=True,
                color_discrete_sequence=palette
            )

            fig.update_traces(
                line_width=3,
                fill="tozeroy",
                fillcolor="rgba(11,152,134,0.10)",
                hovertemplate=(
                    "%{x} • £%{y:,.2f}"
                    "<extra></extra>"
                )
            )

            fig.update_xaxes(
                type="category",
                tickangle=-40,
                title=None
            )

            fig.update_yaxes(
                tickprefix="£",
                title=None,
                rangemode="tozero"
            )

            draw(fig, 300)

        else:

            st.caption(
                "Select a complete calendar month "
                "to view the monthly trend."
            )

        for row in part.itertuples():

            st.caption(
                f"Partial month • {row.Month} "
                f"| £{row.Sales:,.2f} included in totals, "
                "excluded from trend."
            )

    # Market performance

    with right, st.container(border=True):

        st.subheader("Market Performance")

        top = countries.iloc[0]

        st.caption(
            f"{top.Country} contributes "
            f"{top['Share (%)']:.2f}% of selected sales."
        )

        if len(countries) > 1:

            hide = st.checkbox(
                "Compare remaining markets",
                value=bool(top["Share (%)"] > 55)
            )

            ranking = (
                countries.iloc[1:6]
                if hide
                else countries.iloc[:5]
            )

        else:

            ranking = countries

        fig = px.bar(
            ranking.sort_values("Sales"),
            x="Sales",
            y="Country",
            orientation="h",
            color_discrete_sequence=["#5173C4"]
        )

        fig.update_traces(
            texttemplate="£%{x:,.0f}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "%{y} • £%{x:,.2f}"
                "<extra></extra>"
            )
        )

        fig.update_xaxes(
            title=None,
            visible=False,
            range=[
                0,
                ranking.Sales.max() * 1.65
            ]
        )

        fig.update_yaxes(
            title=None,
            type="category"
        )

        draw(fig, 270)

    # Automatic business insights

    st.subheader("Business Insights")

    if len(full) >= 2:

        previous = full.iloc[-2]

        current = full.iloc[-1]

        if previous.Sales > 0 and current.Orders > 0:

            growth = (
                current.Sales / previous.Sales - 1
            )

            volume = (
                current.Orders / previous.Orders - 1
            )

            value = (
                (1 + growth) / (1 + volume) - 1
            )

            st.caption(
                f"Comparing {current.Month} "
                f"with {previous.Month}"
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Sales Growth",
                f"{growth:.2%}",
                f"{growth:.2%}"
            )

            c2.metric(
                "Order Growth",
                f"{volume:.2%}",
                f"{volume:.2%}"
            )

            c3.metric(
                "Average Order Growth",
                f"{value:.2%}",
                f"{value:.2%}"
            )

    known_share = (
        d.loc[
            d.CustomerID.notna(),
            "TotalPrice"
        ].sum() / total
    )

    st.info(
        f"Customer IDs are available for "
        f"{known_share:.1%} of selected gross sales."
    )

    st.caption(
        "Customer segmentation, retention and forecasting "
        "use their original analysis periods."
    )


# ============================================================
# PAGE 2: SALES ANALYTICS
# ============================================================

elif page == "Sales":

    st.subheader("Sales Performance Analysis")

    group = st.radio(
        "Group by",
        ["Month", "Weekday", "Hour"],
        horizontal=True
    )

    metric = st.radio(
        "Measure",
        ["Sales", "Orders"],
        horizontal=True
    )

    table = monthly

    if group != "Month":

        dates = d.InvoiceDate.dt

        key = (
            dates.hour
            if group == "Hour"
            else dates.day_name()
        )

        table = d.groupby(key).agg(
            Sales=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique")
        )

        if group == "Weekday":

            table = table.reindex(
                [
                    "Monday",
                    "Tuesday",
                    "Wednesday",
                    "Thursday",
                    "Friday",
                    "Saturday",
                    "Sunday"
                ],
                fill_value=0
            )

        table = table.rename_axis(
            group
        ).reset_index()

    if group == "Month":

        chart = px.bar(
            table,
            x=group,
            y=metric,
            color="Coverage",
            color_discrete_map={
                "Full month": palette[0],
                "Partial month": "#D97706"
            }
        )

        chart.update_xaxes(
            categoryorder="array",
            categoryarray=table.Month.tolist()
        )

    else:

        chart = px.bar(
            table,
            x=group,
            y=metric,
            color_discrete_sequence=palette
        )

    chart.update_xaxes(type="category")

    if metric == "Sales":

        chart.update_yaxes(tickprefix="£")

    draw(chart, 420)

    st.caption(
        "December 2011 contains transactions "
        "through 9 December only."
    )

    st.subheader("Detailed Sales Report")

    st.dataframe(
        table.round(2),
        hide_index=True,
        width="stretch"
    )


# ============================================================
# PAGE 3: PRODUCT ANALYTICS
# ============================================================

elif page == "Products":

    st.subheader("Product Ranking")

    excluded = [
        "POST",
        "DOT",
        "M",
        "D",
        "C2",
        "BANK CHARGES",
        "AMAZONFEE",
        "CRUK",
        "PADS",
        "S"
    ]

    products = (
        d[~d.StockCode.isin(excluded)]
        .groupby("StockCode", as_index=False)
        .agg(
            Product=("Description", "first"),
            Sales=("TotalPrice", "sum"),
            Units=("Quantity", "sum")
        )
    )

    st.caption(
        "Product rankings exclude common service "
        "and adjustment codes."
    )

    search = st.text_input(
        "Search by product name or stock code",
        placeholder="Search products..."
    )

    products = products[
        (
            products.Product.fillna("")
            + " "
            + products.StockCode
        ).str.contains(
            search,
            case=False,
            regex=False
        )
    ]

    rank = st.radio(
        "Rank products by",
        ["Sales", "Units"],
        horizontal=True
    )

    if products.empty:

        st.info("No matching products found.")

    else:

        products = products.sort_values(
            rank,
            ascending=False
        )

        st.subheader("Top 10 Products")

        top_products = products.head(10)

        fig = px.bar(
            top_products.sort_values(rank),
            x=rank,
            y="StockCode",
            orientation="h",
            hover_data=["Product"],
            color_discrete_sequence=["#5674CD"]
        )

        fig.update_yaxes(type="category")

        if rank == "Sales":

            fig.update_xaxes(tickprefix="£")

        draw(fig, 450)

        st.subheader("Product Details")

        st.dataframe(
            products.round(2),
            hide_index=True,
            width="stretch"
        )


# ============================================================
# PAGE 4: GEOGRAPHICAL ANALYTICS
# ============================================================

elif page == "Geography":

    st.subheader("Global Sales Distribution")

    markets_map = countries.copy()

    if st.checkbox(
        "Exclude UK from map to compare smaller markets"
    ):

        markets_map = markets_map[
            markets_map.Country != "United Kingdom"
        ]

    markets_map["Market"] = (
        markets_map.Country.replace({
            "EIRE": "Ireland",
            "USA": "United States",
            "RSA": "South Africa",
            "Channel Islands": None,
            "European Community": None,
            "Unspecified": None
        })
    )

    if markets_map.Market.notna().any():

        fig = px.choropleth(
            markets_map.dropna(),
            locations="Market",
            locationmode="country names",
            color="Sales",
            color_continuous_scale="Teal",
            hover_data=[
                "Orders",
                "Country"
            ]
        )

        fig.update_geos(
            showframe=False,
            projection_type="natural earth"
        )

        draw(fig, 500)

    st.caption(
        "Map borders may require an internet connection. "
        "The table includes all selected markets."
    )

    st.subheader("Country-wise Performance")

    st.dataframe(
        countries.round(2),
        hide_index=True,
        width="stretch"
    )


# ============================================================
# PAGE 5: CUSTOMER INTELLIGENCE
# ============================================================

elif page == "Customers":

    st.caption(
        "RFM segmentation • All identified customers "
        "through 9 December 2011"
    )

    segments = pd.read_csv(
        need(DATA / "segment_summary.csv")
    )

    top = segments.loc[
        segments.TotalRevenue.idxmax()
    ]

    cards(
        (
            "Total Customers",
            f"{segments.Customers.sum():,}"
        ),
        (
            "Highest Revenue Segment",
            top.Segment
        ),
        (
            "Revenue Contribution",
            f"{top.RevenuePercentage:.2f}%"
        )
    )

    st.write("")

    left, right = st.columns(2)

    with left, st.container(border=True):

        st.subheader("Customer Distribution")

        fig = px.pie(
            segments,
            names="Segment",
            values="Customers",
            hole=0.55,
            color_discrete_sequence=palette
        )

        draw(fig, 420)

    with right, st.container(border=True):

        st.subheader("Revenue by Segment")

        fig = px.bar(
            segments,
            x="Segment",
            y="TotalRevenue",
            color="Segment",
            color_discrete_sequence=palette
        )

        fig.update_layout(showlegend=False)

        fig.update_yaxes(tickprefix="£")

        draw(fig, 420)

    st.subheader("Customer Share vs Revenue Share")

    chart = segments.melt(
        id_vars="Segment",
        value_vars=[
            "CustomerPercentage",
            "RevenuePercentage"
        ],
        var_name="Share",
        value_name="Percent"
    )

    chart["Share"] = chart.Share.map({
        "CustomerPercentage": "Customers",
        "RevenuePercentage": "Gross Sales"
    })

    fig = px.bar(
        chart,
        x="Segment",
        y="Percent",
        color="Share",
        barmode="group",
        color_discrete_sequence=palette
    )

    fig.update_yaxes(ticksuffix="%")

    draw(fig, 420)

    st.subheader("Customer Segmentation Report")

    st.dataframe(
        segments,
        hide_index=True,
        width="stretch"
    )

    st.success(
        f"{top.Segment} represent "
        f"{top.CustomerPercentage:.2f}% of customers "
        f"and contribute {top.RevenuePercentage:.2f}% "
        "of identified customer sales."
    )


# ============================================================
# PAGE 6: CUSTOMER RETENTION
# ============================================================

elif page == "Retention":

    st.caption(
        "First observed purchase cohorts • "
        "December 2010 to November 2011"
    )

    matrix = pd.read_csv(
        need(DATA / "retention_matrix.csv"),
        index_col=0
    )

    curve = pd.read_csv(
        need(DATA / "retention_curve.csv")
    ).set_index("Month")

    cards(
        *[
            (
                f"Month {i} Retention",
                f"{curve.loc[i, 'RetentionRate']:.2f}%"
            )
            for i in (1, 3, 6, 9)
        ]
    )

    st.write("")

    st.subheader("Customer Retention Heatmap")

    matrix.columns = [
        "M" + str(c)
        for c in matrix.columns
    ]

    fig = px.imshow(
        matrix,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="Teal",
        zmin=0,
        zmax=100,
        labels={
            "color": "Retention %"
        }
    )

    fig.update_yaxes(type="category")

    draw(fig, 500)

    st.caption(
        "Blank cells represent unobserved periods. "
        "Each month uses eligible customer cohorts only."
    )

    st.subheader("Customer Retention Curve")

    fig = px.line(
        curve.reset_index(),
        x="Month",
        y="RetentionRate",
        markers=True,
        color_discrete_sequence=palette,
        hover_data=[
            "EligibleCustomers",
            "ActiveCustomers"
        ]
    )

    fig.update_traces(
        line_width=3,
        marker_size=9
    )

    fig.update_yaxes(
        ticksuffix="%",
        range=[0, 105]
    )

    fig.update_xaxes(dtick=1)

    draw(fig, 400)

    st.info(
        "Later months include fewer eligible cohorts. "
        "Month 11 covers only the December 2010 cohort."
    )

    st.dataframe(
        curve,
        width="stretch"
    )


# ============================================================
# PAGE 7: MACHINE LEARNING FORECASTING
# ============================================================

elif page == "Forecasting":

    st.caption(
        "Historical forecasting • One week ahead "
        "• 12 weekly comparisons"
    )

    scores = pd.read_csv(
        need(REPORTS / "forecast_metrics.csv")
    ).sort_values("MAE_GBP")

    test = pd.read_csv(
        need(REPORTS / "forecast_backtest.csv")
    )

    future = pd.read_csv(
        need(REPORTS / "weekly_forecast.csv")
    ).iloc[0]

    best = scores.iloc[0]

    cards(
        (
            "Best Performing Model",
            best.Method
        ),
        (
            "Mean Absolute Error",
            f"£{best.MAE_GBP:,.2f}"
        ),
        (
            "Forecasted Sales",
            f"£{future[best.Method]:,.2f}"
        )
    )

    st.write("")

    st.info(
        f"Forecast period: {future.Start} "
        f"to {future.End}"
    )

    st.subheader("Actual vs Predicted Sales")

    fig = px.line(
        test,
        x="WeekEnding",
        y=list(test.columns[1:]),
        markers=True,
        labels={
            "value": "Gross Sales (£)",
            "variable": "Model",
            "WeekEnding": "Week Ending"
        },
        color_discrete_sequence=palette
    )

    fig.update_yaxes(tickprefix="£")

    draw(fig, 450)

    st.subheader("Model Performance Comparison")

    fig2 = px.bar(
        scores,
        x="Method",
        y=["MAE_GBP", "RMSE_GBP"],
        barmode="group",
        labels={
            "value": "Prediction Error (£)",
            "variable": "Error Metric"
        },
        color_discrete_sequence=[
            "#5674CD",
            "#0B9886"
        ]
    )

    draw(fig2, 380)

    st.dataframe(
        scores,
        hide_index=True,
        width="stretch"
    )

    st.success(
        f"{best.Method} achieved the lowest "
        "mean absolute error in the historical comparison."
    )

    st.caption(
        "The same 12 weeks were used to compare "
        "and select models. The final forecast week "
        "does not have complete actual sales data."
    )


# ============================================================
# PAGE 8: REPORTS AND DOWNLOADS
# ============================================================

elif page == "Reports":

    st.caption(
        "Download analytical reports and summary datasets. "
        "Reports cover their original analysis periods."
    )

    report_groups = [

        (
            "Excel Reports",
            REPORTS,
            [
                "sales_analysis.xlsx",
                "forecasting.xlsx"
            ]
        ),

        (
            "Customer Analysis Reports",
            DATA,
            [
                "segment_summary.csv",
                "retention_matrix.csv",
                "retention_curve.csv",
                "customer_acquisition.csv",
                "cohort_counts.csv"
            ]
        ),

        (
            "Machine Learning Reports",
            REPORTS,
            [
                "forecast_metrics.csv",
                "weekly_forecast.csv",
                "forecast_backtest.csv"
            ]
        )
    ]

    for title, folder, names in report_groups:

        st.subheader(title)

        for name in names:

            path = folder / name

            if path.exists():

                st.download_button(
                    label=f"Download {name}",
                    data=path.read_bytes(),
                    file_name=name,
                    key=f"download_{name}"
                )

            else:

                st.caption(f"{name} unavailable")

    st.divider()

    st.info(
        "Individual customer records are excluded "
        "from these downloads."
    )


# ============================================================
# 8. DASHBOARD FOOTER
# ============================================================

st.divider()

st.caption(
    "RetailIQ v2.0 • Developed by Sahil Rautray "
    "• Python | Pandas | Plotly | Streamlit "
    "• Data source: UCI Online Retail"
)