import unittest

import pandas as pd

from src.data_cleaning import DataValidationError, clean_market_data
from src.market_comparison import compare_markets
from src.price_forecasting import evaluate_forecast


class CleaningTests(unittest.TestCase):
    def test_normalizes_aliases_prices_and_duplicates(self):
        result = clean_market_data(
            pd.DataFrame(
                {
                    "Crop Name": ["Wheat", "Wheat", None],
                    "Mandi Name": ["A", "A", "B"],
                    "Modal Price": ["₹2,100", "₹2,100", "1500"],
                    "Arrival Date": ["2024-01-02", "2024-01-02", "invalid"],
                }
            )
        )
        self.assertEqual(len(result.data), 1)
        self.assertEqual(result.data.iloc[0]["modal_price"], 2100)
        self.assertEqual(result.report["exact_duplicates_removed"], 1)
        self.assertEqual(result.report["invalid_dates"], 1)
        self.assertEqual(result.report["rows_missing_required_fields_removed"], 1)

    def test_requires_core_fields(self):
        with self.assertRaises(DataValidationError):
            clean_market_data(pd.DataFrame({"Crop": ["Wheat"], "Price": [100]}))


class AnalysisTests(unittest.TestCase):
    def test_comparison_ranks_average_modal_price(self):
        data = pd.DataFrame(
            {
                "commodity": ["Wheat", "Wheat", "Wheat"],
                "market": ["A", "A", "B"],
                "state": ["S", "S", "T"],
                "modal_price": [10, 20, 25],
            }
        )
        result = compare_markets(data, "Wheat")
        self.assertEqual(result.iloc[0]["market"], "B")
        self.assertEqual(result.iloc[0]["rank"], 1)

    def test_forecast_uses_chronological_holdout(self):
        dates = pd.date_range("2022-01-01", periods=30, freq="D")
        data = pd.DataFrame(
            {"date": dates, "modal_price": range(100, 130)}
        )
        result = evaluate_forecast(data)
        self.assertGreater(result.train_observations, result.test_observations)
        self.assertEqual(result.predictions.iloc[0]["date"], dates[24])
        self.assertGreaterEqual(result.mae, 0)
        self.assertGreaterEqual(result.rmse, 0)


if __name__ == "__main__":
    unittest.main()
