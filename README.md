# AI-Powered Agricultural Market Intelligence

An analytics project for cleaning agricultural market-price data, comparing reported
prices across Indian mandis, exploring historical movements, and evaluating an
experimental baseline forecast when dated observations are sufficient.

## Problem statement

Agricultural prices are distributed across datasets, reports, locations, and dates.
Inconsistent formats and incomplete context make it difficult to compare a selected
commodity across markets or understand its historical movement. This project provides
a repeatable data-cleaning workflow and interactive dashboard to explore these records.

## Objectives

- Compare reported modal prices for a commodity across markets and locations.
- Summarize minimum, maximum, and modal prices and calculate descriptive statistics.
- Explore dated price trends and commodity/state/district/market summaries.
- Evaluate an experimental baseline using chronological train/test splitting, MAE, and RMSE.
- Communicate the source, coverage, units, data quality, and limitations alongside results.

## Features

- CSV ingestion with common agricultural column aliases and canonical field names.
- Duplicate removal, numeric price parsing, date parsing, required-field checks, and data-quality reporting.
- Streamlit pages for overview KPIs, market comparison/ranking, price trends, commodity analysis, and forecasts.
- Cleaned CSV download to support downstream analysis and Power BI.
- Optional PostgreSQL landing-table schema and Power BI report guidance.
- No invented observations, silently imputed prices, or automatic price-unit assumptions.

## Technology

Python, Pandas, NumPy, scikit-learn, Streamlit, Matplotlib, Seaborn, SQL (PostgreSQL
schema supplied), Power BI Desktop, Git, and GitHub.

## Architecture

```text
CSV source → src/data_cleaning.py → validated canonical records
                                ├→ src/data_analysis.py / market_comparison.py
                                ├→ src/price_forecasting.py (dated series only)
                                └→ dashboard/app.py → Streamlit exploration
Cleaned CSV / PostgreSQL table → Power BI Desktop report (optional)
```

## Project structure

```text
data/                 Dataset intake notes; raw and processed data are git-ignored
dashboard/app.py      Interactive Streamlit dashboard
power_bi/             Power BI report setup and sample DAX measures
sql/schema.sql        Optional PostgreSQL landing table
src/                  Cleaning, analysis, comparison, and forecasting modules
tests/                Focused tests for the core data pipeline
```

## Installation

Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the dashboard

From the repository root:

```bash
streamlit run dashboard/app.py
```

Upload a CSV with at least commodity/crop, market/mandi, and modal-price columns.
Common aliases are recognized. State, district, date, min/max price, arrival, and unit
are optional. Enter the source and confirmed unit in the sidebar; the app does not infer
the unit from price values. Use the data-quality expander to review exclusions and
validation flags. Dates are necessary for trend and forecast analysis.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Dataset information

No source dataset was present when this repository was inspected. The app expects the
user to supply a CSV; it does not generate example prices. Consult `data/README.md` to
record the source, exact dataset title, download date, date coverage, and price unit.
AGMARKNET and data.gov.in are suggested sources, not datasets bundled with this project.
Different schemas (including market price-and-arrival reports) should be checked and
adapted explicitly rather than assumed to be interchangeable.

## Forecasting approach and limitations

The forecasting module aggregates observations by date, creates lag and calendar
features, and evaluates a Random Forest baseline on a chronological holdout. It requires
at least 12 distinct dated observations and reports one-step-ahead held-out predictions
with MAE and RMSE. The results are experimental, depend on the selected commodity and
market scope, and are not guaranteed future prices. They do not account for weather,
quality, arrival volumes, policy, transport, market fees, or other factors unless those
data are separately sourced and modeled.

A higher reported modal price does not guarantee higher farmer profit. Transport costs,
market fees, quality, quantity, and other expenses must be considered. A dataset without
a date column can support market comparisons but not trend analysis or forecasting.

## Screenshots

Add genuine screenshots of the dashboard here after loading and validating an authorized
source dataset. No screenshots or sample results are included because no dataset was
available during implementation.
<img width="1891" height="893" alt="image" src="https://github.com/user-attachments/assets/782590b7-0fe8-4f02-8998-5a446de16335" />
<img width="1891" height="893" alt="Screenshot 2026-12-28 195508" src="https://github.com/user-attachments/assets/29dd7cff-ccca-49fe-97d4-901d39b140a6" />


## Future scope

- Add source-specific import adapters after inspecting actual dataset schemas.
- Support database-backed refresh workflows and dataset lineage.
- Compare additional time-series baselines using walk-forward validation.
- Add arrival volume, weather, and transport-cost context where trustworthy data are available.
- Build and publish a Power BI `.pbix` report using a verified dataset and confirmed units.
