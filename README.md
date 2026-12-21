# 📊 RetailIQ — E-commerce Sales & Customer Analytics

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-purple)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Plotly](https://img.shields.io/badge/Plotly-Visualization-blue)
![Scikit Learn](https://img.shields.io/badge/Scikit--Learn-Machine%20Learning-orange)

## Project Overview

RetailIQ is an end-to-end E-commerce Business Intelligence
and Data Analytics project developed using Python.

The project analyses over 541,000 real-world retail transaction
records to identify sales trends, customer behaviour, product
performance, customer retention patterns and future sales demand.

It combines exploratory data analysis, customer segmentation,
interactive dashboards and machine learning forecasting.

## Business Objectives

- Identify revenue trends and sales opportunities.
- Discover high-performing products and international markets.
- Segment customers according to purchasing behaviour.
- Analyse customer retention and repeat purchases.
- Compare weekly sales forecasting methods.
- Automate business reporting.

## Key Business Metrics

| Metric | Result |
|---|---:|
| Original transaction records | 541,909 |
| Positive paid sales records | 530,104 |
| Gross sales | £10,666,684.54 |
| Total sales orders | 19,960 |
| Identified purchasing customers | 4,338 |
| Product codes | 3,922 |
| Countries | 38 |
| Average order value | £534.40 |
| Repeat purchase rate | 65.58% |

## Key Business Insights

- The United Kingdom contributed 84.61% of gross sales.
- November 2011 generated £1.51 million in gross sales.
- November sales increased by approximately 30.69%
  compared with October 2011.
- Thursday recorded the highest aggregate gross sales.
- 10 AM recorded the highest aggregate hourly sales.
- 21% of identified customers contributed 63.83%
  of identified customer revenue.
- 817 customers were classified as at risk.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and programming |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical calculations |
| Matplotlib | Forecast visualisation |
| Plotly | Interactive charts |
| Streamlit | Web dashboard |
| Scikit-learn | Machine learning |
| OpenPyXL | Excel reporting |
| Git and GitHub | Version control |

## Dashboard Features

### 1. Executive Overview

- Business KPI cards
- Monthly revenue trends
- Sales growth indicators
- Market comparison
- Interactive date and country filters

### 2. Sales Analytics

- Monthly sales analysis
- Day-wise sales performance
- Hourly sales analysis
- Order volume analysis

### 3. Product Analytics

- Top-performing products
- Product search
- Revenue ranking
- Quantity analysis

### 4. Geographical Analytics

- Interactive world map
- Country-wise sales
- International market comparison

### 5. Customer Segmentation

Customers are segmented using RFM analysis.

- Recency
- Frequency
- Monetary Value

| Customer Segment | Customers | Revenue Share |
|---|---:|---:|
| Champions | 911 | 63.83% |
| At Risk | 817 | 12.20% |
| Loyal Customers | 381 | 9.27% |
| Potential Loyalists | 484 | 6.58% |
| Regular Customers | 599 | 4.39% |
| Hibernating | 910 | 2.87% |
| New Customers | 236 | 0.86% |

Revenue shares refer to identified customer gross sales.

### 6. Customer Retention

- Cohort analysis
- Retention heatmap
- Weighted retention rates
- Customer acquisition trends

| Period | Retention Rate |
|---|---:|
| Month 1 | 23.65% |
| Month 3 | 26.92% |
| Month 6 | 28.73% |
| Month 9 | 35.79% |

Retention calculations account for available observation periods.

### 7. Machine Learning Forecasting

Three forecasting methods were compared using
12 weeks of chronological backtesting.

| Model | MAE | RMSE |
|---|---:|---:|
| Four-week Moving Average | £50,691.27 | £67,580.53 |
| Ridge Regression | £58,251.67 | £77,232.78 |
| Previous Week Baseline | £62,054.57 | £72,959.01 |

The four-week moving average achieved the lowest
historical mean absolute error.

Historical forecast for 5–11 December 2011: £349,862.60.

### 8. Automated Reporting

- Downloadable Excel reports
- CSV exports
- Interactive HTML charts
- Forecast performance reports

## Dataset

The project uses the UCI Online Retail Dataset.

- Records: 541,909
- Attributes: 8
- Period: December 2010 to December 2011
- Currency: British Pound (GBP)

Dataset source:

https://archive.ics.uci.edu/dataset/352/online+retail

Dataset citation:

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.
https://doi.org/10.24432/C5BW33

Dataset licence: CC BY 4.0.

## Installation

Clone the repository.

```bash
git clone https://github.com/data-nomadnerd/RetailIQ-Ecommerce-Analytics.git
```

Navigate to the project directory.

```bash
cd RetailIQ-Ecommerce-Analytics
```

Install dependencies.

```bash
python -m pip install -r requirements.txt
```

Download and extract the original dataset into:

```text
data/raw/Online Retail.xlsx
```

Run the analysis scripts in order.

```bash
python src/data_cleaning.py
python src/sales_analysis.py
python src/customer_analysis.py
python src/retention_analysis.py
python src/forecasting.py
```

Launch the dashboard.

```bash
python -m streamlit run retailiq_v2.py
```

## Methodology and Limitations

- Gross sales include positive paid transactions
  before cancellation deductions.
- Flagged duplicate rows are retained.
- Customer analytics exclude missing customer IDs.
- December 2011 is incomplete and excluded from
  complete-month comparisons.
- RFM segments use rule-based scoring.
- Forecasting results are historical estimates.
- Revenue figures do not represent profit.

## Skills Demonstrated

- Data Cleaning and Preprocessing
- Exploratory Data Analysis
- Business Intelligence
- Data Visualisation
- Customer Behaviour Analysis
- RFM Segmentation
- Cohort Analysis
- Feature Engineering
- Time Series Forecasting
- Machine Learning Model Evaluation
- Dashboard Development
- Automated Reporting

## Author

**Sahil Rautray**

Third-Year Electronics Engineering (VLSI) Student

Alard College of Engineering, Pune

Savitribai Phule Pune University

Interested in Data Analytics, Business Intelligence
and Artificial Intelligence.

GitHub: https://github.com/data-nomadnerd

## 🚀 Live Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://retailiq-sahil.streamlit.app/)

[Click here to explore the live interactive dashboard](https://retailiq-sahil.streamlit.app/)