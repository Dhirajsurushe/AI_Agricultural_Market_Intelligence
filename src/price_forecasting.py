"""Experimental one-step-ahead price forecasting with chronological evaluation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from src.data_cleaning import DataValidationError

MIN_OBSERVATIONS = 12


@dataclass
class ForecastResult:
    predictions: pd.DataFrame
    mae: float
    rmse: float
    train_observations: int
    test_observations: int


def _make_features(series: pd.DataFrame) -> pd.DataFrame:
    ordered = series.sort_values("date").drop_duplicates("date", keep="last").copy()
    ordered["lag_1"] = ordered["modal_price"].shift(1)
    ordered["lag_2"] = ordered["modal_price"].shift(2)
    ordered["lag_3"] = ordered["modal_price"].shift(3)
    ordered["month"] = ordered["date"].dt.month
    ordered["day_of_year"] = ordered["date"].dt.day_of_year
    return ordered.dropna(subset=["lag_1", "lag_2", "lag_3"]).reset_index(drop=True)


def evaluate_forecast(data: pd.DataFrame) -> ForecastResult:
    if "date" not in data:
        raise DataValidationError("Forecasting requires dated observations.")
    series = (
        data.dropna(subset=["date", "modal_price"])
        .groupby("date", as_index=False)["modal_price"]
        .mean()
        .sort_values("date")
    )
    if len(series) < MIN_OBSERVATIONS:
        raise DataValidationError(
            f"Forecasting needs at least {MIN_OBSERVATIONS} distinct dated observations; "
            f"this selection has {len(series)}."
        )
    featured = _make_features(series)
    if len(featured) < 8:
        raise DataValidationError("Not enough usable observations remain after creating lag features.")

    split = max(1, int(len(featured) * 0.8))
    train = featured.iloc[:split]
    test = featured.iloc[split:]
    if test.empty:
        raise DataValidationError("Chronological split produced no test observations.")
    features = ["lag_1", "lag_2", "lag_3", "month", "day_of_year"]
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(train[features], train["modal_price"])
    predicted = model.predict(test[features])
    predictions = pd.DataFrame(
        {
            "date": test["date"].to_numpy(),
            "actual_price": test["modal_price"].to_numpy(),
            "predicted_price": predicted,
        }
    )
    return ForecastResult(
        predictions=predictions,
        mae=float(mean_absolute_error(test["modal_price"], predicted)),
        rmse=float(np.sqrt(np.mean((test["modal_price"] - predicted) ** 2))),
        train_observations=len(train),
        test_observations=len(test),
    )
