"""Market-level price comparison and ranking helpers."""

from __future__ import annotations

import pandas as pd

from src.data_cleaning import DataValidationError


def compare_markets(
    data: pd.DataFrame,
    commodity: str,
    start_date: pd.Timestamp | None = None,
    end_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    selected = data.loc[data["commodity"].astype("string").str.casefold() == commodity.casefold()]
    if start_date is not None or end_date is not None:
        if "date" not in selected:
            raise DataValidationError("Date filters require a dataset with a date column.")
        selected = selected.dropna(subset=["date"])
        if start_date is not None:
            selected = selected.loc[selected["date"] >= start_date]
        if end_date is not None:
            selected = selected.loc[selected["date"] <= end_date]
    if selected.empty:
        return pd.DataFrame(columns=["market", "observations", "average_modal_price"])
    group_fields = [field for field in ("state", "district", "market") if field in selected]
    result = (
        selected.groupby(group_fields, dropna=False)
        .agg(observations=("modal_price", "size"), average_modal_price=("modal_price", "mean"))
        .reset_index()
        .sort_values("average_modal_price", ascending=False)
    )
    result.insert(0, "rank", range(1, len(result) + 1))
    return result
