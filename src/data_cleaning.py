"""Normalize and validate agricultural market-price CSV data."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import pandas as pd


ALIASES = {
    "commodity": {"commodity", "crop", "commodity_name", "crop_name"},
    "state": {"state", "state_name"},
    "district": {"district", "district_name"},
    "market": {"market", "mandi", "market_name", "mandi_name"},
    "date": {"date", "price_date", "arrival_date", "reported_date"},
    "min_price": {"min_price", "minimum_price", "min", "minimum"},
    "max_price": {"max_price", "maximum_price", "max", "maximum"},
    "modal_price": {"modal_price", "model_price", "modal", "price", "modalprice"},
    "arrival": {"arrival", "arrivals", "arrival_quantity"},
    "unit": {"unit", "price_unit", "unit_of_measure"},
}
REQUIRED_COLUMNS = {"commodity", "market", "modal_price"}
PRICE_COLUMNS = {"min_price", "max_price", "modal_price"}


class DataValidationError(ValueError):
    """Raised when a dataset cannot be interpreted as market-price data."""


@dataclass
class CleaningResult:
    data: pd.DataFrame
    report: dict[str, Any]


def _canonical_header(value: object) -> str:
    header = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")
    for canonical, aliases in ALIASES.items():
        if header == canonical or header in aliases:
            return canonical
    return header


def _numeric_price(series: pd.Series) -> pd.Series:
    # Remove common display formatting (currency symbols, thousands separators).
    cleaned = series.astype("string").str.replace(",", "", regex=False)
    cleaned = cleaned.str.replace(r"[^0-9.\-]", "", regex=True)
    cleaned = cleaned.replace({"": pd.NA, "-": pd.NA, ".": pd.NA})
    return pd.to_numeric(cleaned, errors="coerce")


def clean_market_data(frame: pd.DataFrame) -> CleaningResult:
    """Return canonicalized records and an explicit report of excluded/invalid data."""
    if frame.empty:
        raise DataValidationError("The uploaded dataset has no rows.")

    data = frame.copy()
    data.columns = [_canonical_header(column) for column in data.columns]
    duplicates = pd.Index(data.columns)[pd.Index(data.columns).duplicated()].unique().tolist()
    if duplicates:
        raise DataValidationError(
            "Multiple source columns map to the same field: " + ", ".join(duplicates)
        )

    missing_columns = sorted(REQUIRED_COLUMNS - set(data.columns))
    if missing_columns:
        raise DataValidationError(
            "Required columns not found: "
            + ", ".join(missing_columns)
            + ". Recognized fields include crop/commodity, market/mandi, and modal price."
        )

    original_rows = len(data)
    exact_duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()

    for column in ("commodity", "state", "district", "market", "unit"):
        if column in data:
            data[column] = data[column].astype("string").str.strip()
            data[column] = data[column].replace("", pd.NA)

    invalid_date_count = 0
    if "date" in data:
        raw_dates = data["date"].copy()
        data["date"] = pd.to_datetime(raw_dates, errors="coerce", dayfirst=True)
        invalid_date_count = int((raw_dates.notna() & data["date"].isna()).sum())

    invalid_price_counts: dict[str, int] = {}
    for column in PRICE_COLUMNS.intersection(data.columns):
        raw_values = data[column]
        parsed = _numeric_price(raw_values)
        invalid_price_counts[column] = int((raw_values.notna() & parsed.isna()).sum())
        negative = parsed < 0
        invalid_price_counts[column] += int(negative.sum())
        parsed = parsed.mask(negative)
        data[column] = parsed

    missing_required = data[list(REQUIRED_COLUMNS)].isna().any(axis=1)
    missing_required_count = int(missing_required.sum())
    data = data.loc[~missing_required].copy()
    if data.empty:
        raise DataValidationError(
            "No usable rows remain: each row needs a commodity, market, and non-negative modal price."
        )

    quality_flags = pd.Series(False, index=data.index)
    if {"min_price", "max_price"}.issubset(data.columns):
        quality_flags |= data["min_price"].notna() & data["max_price"].notna() & (
            data["min_price"] > data["max_price"]
        )
    if {"min_price", "modal_price"}.issubset(data.columns):
        quality_flags |= data["min_price"].notna() & (
            data["modal_price"] < data["min_price"]
        )
    if {"max_price", "modal_price"}.issubset(data.columns):
        quality_flags |= data["max_price"].notna() & (
            data["modal_price"] > data["max_price"]
        )

    ordered_columns = [
        column
        for column in (
            "date",
            "state",
            "district",
            "market",
            "commodity",
            "min_price",
            "max_price",
            "modal_price",
            "arrival",
            "unit",
        )
        if column in data
    ]
    other_columns = [column for column in data.columns if column not in ordered_columns]
    data = data[ordered_columns + other_columns].reset_index(drop=True)

    report = {
        "input_rows": original_rows,
        "exact_duplicates_removed": exact_duplicates,
        "rows_missing_required_fields_removed": missing_required_count,
        "invalid_dates": invalid_date_count,
        "invalid_or_negative_prices": invalid_price_counts,
        "rows_with_price_range_flags": int(quality_flags.sum()),
        "output_rows": len(data),
        "has_date_column": "date" in data.columns,
    }
    return CleaningResult(data=data, report=report)
