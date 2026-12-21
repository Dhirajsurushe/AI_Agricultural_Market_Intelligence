"""Summary metrics and time-based analysis for cleaned market data."""

from __future__ import annotations

import pandas as pd

from src.data_cleaning import DataValidationError


def overview_metrics(data: pd.DataFrame) -> dict[str, float | int]:
    if data.empty:
        raise DataValidationError("No records are available for analysis.")
    return {
        "markets": int(data["market"].nunique()),
        "commodities": int(data["commodity"].nunique()),
        "states": int(data["state"].nunique()) if "state" in data else 0,
        "average_modal_price": float(data["modal_price"].mean()),
    }


def price_summary(data: pd.DataFrame, group_by: str) -> pd.DataFrame:
    allowed = {"commodity", "state", "district", "market"}
    if group_by not in allowed or group_by not in data:
        raise DataValidationError(f"Cannot group the dataset by '{group_by}'.")
    return (
        data.groupby(group_by, dropna=False)
        .agg(
            observations=("modal_price", "size"),
            average_modal_price=("modal_price", "mean"),
            minimum_modal_price=("modal_price", "min"),
            maximum_modal_price=("modal_price", "max"),
        )
        .reset_index()
        .sort_values("average_modal_price", ascending=False)
    )


def monthly_price_trend(data: pd.DataFrame) -> pd.DataFrame:
    if "date" not in data:
        raise DataValidationError("Historical trends require a date column.")
    dated = data.dropna(subset=["date"]).copy()
    if dated.empty:
        raise DataValidationError("No valid dates are available for historical analysis.")
    dated["month"] = dated["date"].dt.to_period("M").dt.to_timestamp()
    return (
        dated.groupby("month", as_index=False)["modal_price"]
        .mean()
        .rename(columns={"modal_price": "average_modal_price"})
        .sort_values("month")
    )
