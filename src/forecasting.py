"""RetailIQ | Run from the project root with python src/forecasting.py.
Source: https://archive.ics.uci.edu/dataset/352/online+retail
Uses Step 8 gross sales, including flagged repeats, before cancellations.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from matplotlib.ticker import FuncFormatter
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

root = Path(__file__).resolve().parents[1]
reports = root / "reports"
reports.mkdir(exist_ok=True)
sales = pd.read_csv(root / "data/processed/cleaned_sales.csv",
                    usecols=["InvoiceDate", "TotalPrice"], parse_dates=["InvoiceDate"])
print(f"Input: {len(sales):,} lines | GBP {sales.TotalPrice.sum():,.2f}")

# Keep only full Monday-Sunday weeks inside the observation window.
# Days with no recorded sales within a week contribute zero.
daily = sales.set_index("InvoiceDate")["TotalPrice"].sort_index()
weekly = daily.resample("W-SUN").sum()
first = daily.index.min().normalize() + pd.Timedelta(days=6)
last = daily.index.max().normalize()
weekly = weekly.loc[first:last].round(2)
weekly.index.name = "WeekEnding"
if len(weekly) < 32:
    raise ValueError("Need at least 32 complete weeks. Check the Step 8 file.")

def predict(history):
    """Forecast the next week using only earlier weekly totals."""
    x = pd.concat([history.shift(i) for i in range(1, 5)], axis=1)
    x.columns = ["lag1", "lag2", "lag3", "lag4"]
    x = x.dropna()
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    model.fit(x, history.loc[x.index])
    next_x = pd.DataFrame([history.iloc[-4:][::-1].tolist()], columns=x.columns)
    return {"Last week": history.iloc[-1],
            "Four-week mean": history.tail(4).mean(),
            "Ridge": max(0.0, float(model.predict(next_x)[0]))}

# Expanding window: refit before each of the last 12 weeks.
rows = []
for i in range(len(weekly) - 12, len(weekly)):
    rows.append({"WeekEnding": weekly.index[i], "Actual": weekly.iloc[i],
                 **predict(weekly.iloc[:i])})
backtest = pd.DataFrame(rows).set_index("WeekEnding")
errors = backtest.drop(columns="Actual").sub(backtest.Actual, axis=0)
scores = pd.DataFrame({"MAE_GBP": errors.abs().mean(),
                       "RMSE_GBP": (errors.pow(2).mean()) ** 0.5})
scores = scores.sort_values("MAE_GBP")
winner = scores.index[0]
start = weekly.index[-1] + pd.Timedelta(days=1)
end = start + pd.Timedelta(days=6)
future = pd.DataFrame([{"Start": start.date(), "End": end.date(), **predict(weekly)}])
print(f"Complete weeks: {len(weekly)} | Backtest: {len(backtest)} weeks")
print(scores.round(2).to_string())
print("Lowest observed MAE:", winner)
print(f"Historical forecast {start.date()} to {end.date()}: GBP {future.at[0,winner]:,.2f}")
print("Partial final week excluded. No full-week actual available for this forecast.")
# The same 12 weeks are used for model comparison, not independent final validation.
backtest.round(2).to_csv(reports / "forecast_backtest.csv")
scores.round(2).to_csv(reports / "forecast_metrics.csv", index_label="Method")
future.round(2).to_csv(reports / "weekly_forecast.csv", index=False)
with pd.ExcelWriter(reports / "forecasting.xlsx", engine="openpyxl") as book:
    weekly.to_frame("GrossSales").to_excel(book, sheet_name="Weekly sales")
    backtest.round(2).to_excel(book, sheet_name="Backtest")
    scores.round(2).to_excel(book, sheet_name="Errors")
    future.round(2).to_excel(book, sheet_name="Forecast", index=False)

fig, ax = plt.subplots(figsize=(11,5.5), layout="constrained")
for name, color in zip(backtest, ["#112944", "#ca6702", "#7851a9", "#008473"]):
    ax.plot(backtest.index, backtest[name], label=name, color=color,
            lw=3 if name=="Actual" else 1.8, marker="o" if name=="Actual" else None)
ax.set_title("RetailIQ  |  Weekly gross sales and one-week forecasts", loc="left", pad=18)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k"))
ax.set_xticks(backtest.index)
ax.xaxis.set_major_formatter(dates.DateFormatter("%d %b"))
ax.set_xlabel("Week ending Sunday, 2011")
ax.grid(axis="y", alpha=.2)
ax.spines[["top","right"]].set_visible(False)
ax.legend(frameon=False, ncol=4, loc="upper left")
ax.set_ylim(0, backtest.max().max()*1.24)
fig.savefig(reports / "weekly_backtest.png", dpi=160)
plt.close(fig)
print("Saved chart, workbook and three CSV files in reports.")
