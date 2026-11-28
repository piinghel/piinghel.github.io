import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from blog_charts import series, statistics, write_chart
from export_momentum_charts import MomentumEvidence, momentum_history
from export_predictor_data import export_results


class ChartExportTests(unittest.TestCase):
    def test_momentum_sizing_uses_the_previous_month_and_caps_each_template(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            states = root / "states"
            states.mkdir()
            dates = [date(2025, 1, 30), date(2025, 1, 31), date(2025, 2, 3),
                     date(2025, 2, 28), date(2025, 3, 3)]
            pl.DataFrame({"date": dates, "wml": [0.02, 0.02, 0.5, 0.5, 0.2]}).write_parquet(
                states / "wml_returns.parquet"
            )
            stock = root / "stock.parquet"
            pl.DataFrame({
                "date": dates, "stock_wml": [0.005, 0.005, 0.4, 0.4, 0.2],
                "gross_winner": 0.6, "gross_loser": 0.5,
                "max_weight_winner": 0.03, "max_weight_loser": 0.02,
                "names_winner": 100, "names_loser": 100,
            }).write_parquet(stock)
            history = momentum_history(MomentumEvidence(
                holdout=root, stock_sizing=stock, start=dates[2], later_end=dates[-1],
                risk_window=2, annual_sessions=1, target_volatility=0.01,
            ))

        self.assertEqual(history["date"].to_list(), dates[2:])
        for index in (0, 1):
            self.assertAlmostEqual(history["scaled_multiplier"][index], 0.5)
            self.assertAlmostEqual(history["scaled_stock_multiplier"][index], 0.04 / 0.03)
            self.assertAlmostEqual(history["scaled_stock_max_weight"][index], 0.04)
        self.assertAlmostEqual(history["scaled_multiplier"][2], 0.02)
        self.assertAlmostEqual(history["scaled_stock_multiplier"][2], 0.025)

    def test_coefficients_rank_by_magnitude_and_keep_refits_aligned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "ridge_coefficients_by_refit.csv"
            source.write_text(
                "feature,fold_id,test_date,coefficient\n"
                "positive,2,2024-01-01,0.1\nnegative,2,2024-01-01,-0.3\n"
                "positive,1,2022-01-01,0.2\nnegative,1,2022-01-01,-0.4\n"
            )
            catalogue = root / "predictors.csv"
            catalogue.write_text(
                "predictor,theme,description\npositive,Theme,Positive\nnegative,Theme,Negative\n"
            )
            chart = export_results(root, catalogue)["charts"]["coefficients"]
            self.assertEqual(chart["rows"], ["Negative", "Positive"])
            self.assertEqual(chart["columns"], ["2022", "2024"])
            self.assertEqual(chart["values"], [[-0.4, -0.3], [0.2, 0.1]])
            direction, size = export_results(root, catalogue)["charts"]["stability"]["panels"]
            self.assertEqual((direction["x"], direction["y"]), ([2024], [0.99]))
            self.assertEqual((size["x"], size["y"]), ([2022, 2024], [1.0, 0.707]))
            source.write_text(source.read_text().replace("negative,2,2024-01-01,-0.3\n", ""))
            with self.assertRaisesRegex(ValueError, "same refit dates"):
                export_results(root, catalogue)

    def test_rejects_invalid_returns_and_unapproved_metadata(self):
        for value in [float("nan"), float("inf"), -1]:
            with self.assertRaises(ValueError):
                series("test", "Test", "strategy", [value])
        with self.assertRaises(ValueError):
            series("test", "Test", "strategy", [0], raw_metadata="private")

    def test_chart_scale_is_applied_once_when_written(self):
        points = series("book", "Book", "strategy", [0.02, -0.01])
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "book.json"
            write_chart(out, ["2025-01-02", "2025-01-03"], [points], {}, scale=100)
            chart = json.loads(out.read_text())
        self.assertEqual(chart["series"][0]["values"], [2, -1])
        self.assertEqual(chart["scale"], 100)
        self.assertEqual(points["values"], [0.02, -0.01])

    def test_rejects_missing_calendar_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                write_chart(Path(temp) / "test.json", ["2025-01-01", "2025-01-02"],
                            [series("test", "Test", "strategy", [0])], {})

    def test_decile_full_window_matches_article(self):
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root / "assets/low-volatility-sizing/deciles.json").read_text())
        values = [statistics([v / data["scale"] for v in s["values"]]) for s in data["series"] if s["id"].startswith("decile_")]
        self.assertEqual([f'{values[i]["sharpe"]:.2f}' for i in [0, 9]], ["0.90", "0.20"])
        self.assertEqual(f'{values[-1]["annual_return"] * 100:.1f}', "0.3")
        self.assertEqual(f'{min(v["annual_return"] for v in values[:7]) * 100:.1f}', "10.5")
        self.assertEqual(f'{max(v["annual_return"] for v in values[:7]) * 100:.1f}', "11.6")
