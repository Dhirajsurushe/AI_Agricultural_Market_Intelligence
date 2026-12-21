# Power BI report setup

The Streamlit dashboard is the runnable interactive app in this repository. A Power BI
Desktop report can use the cleaned CSV downloaded from the app or the optional
PostgreSQL table defined in `sql/schema.sql`.

## Suggested report pages

1. **Overview** — cards for distinct markets, commodities, states, and average modal price.
2. **Market comparison** — modal price by market, with commodity, state, district, and date slicers.
3. **Price trends** — average modal price over time; only enable when dates are available.
4. **Commodity analysis** — minimum, maximum, and modal price summaries.
5. **Forecast evaluation** — actual versus held-out experimental predictions and MAE/RMSE.

Confirm the source price unit and record source/date coverage before publishing. Do not
interpret a higher modal price as higher net income; transport, fees, quality, and other
costs are not included.

## Example DAX measures

```DAX
Average Modal Price = AVERAGE(market_prices[modal_price])
Market Count = DISTINCTCOUNT(market_prices[market])
Commodity Count = DISTINCTCOUNT(market_prices[commodity])
State Count = DISTINCTCOUNT(market_prices[state])
Minimum Reported Price = MIN(market_prices[min_price])
Maximum Reported Price = MAX(market_prices[max_price])
```

For CSV import, update field references to the imported table name. Use Power BI date
hierarchies only after validating the source dates and the dataset's coverage.
