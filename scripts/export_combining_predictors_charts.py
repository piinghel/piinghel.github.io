"""Export the finalized regression comparison, without rerunning any portfolios."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

import polars as pl
from blog_charts import (
    market_series,
    returns_from_wealth,
    series,
    statistics,
    write_chart,
)


def export(article: Path, assets: Path, market: Path) -> None:
    growth = pl.scan_csv(article / "growth_drawdown.csv").sort("date").collect()
    models = [("ridge_0p1", "Ridge", "strategy"), ("equal_weight", "Equal-weight", "comparison")]
    dates = growth.filter(pl.col("model") == models[0][0])["date"].to_list()
    anchor = (date.fromisoformat(dates[0]) - timedelta(days=1)).isoformat()
    paths = []
    for key, label, role in models:
        part = growth.filter(pl.col("model") == key)
        if part["date"].to_list() != dates:
            raise ValueError("Model calendars differ")
        returns = returns_from_wealth(part["growth_index"].to_list())
        paths.append(series(key, label, role, returns))
    paths.append(market_series(market, dates))
    episodes = [["1998–2021", anchor, "2021-12-31"], ["After 2021", "2021-12-31", dates[-1]],
                ["2008–09", "2007-12-31", "2009-12-31"], ["2020–21", "2019-12-31", "2021-12-31"]]
    write_chart(
        assets / "performance.json",
        [anchor, *dates],
        paths,
        {
            "performance": {
                "kind": "performance",
                "series": [s["id"] for s in paths],
                "log": True,
                "drawdown": True,
                "marker": "2022-01-03",
                "episodes": episodes,
                "note": "Compounded mean daily net P&L across three schedules; zero-cash Sharpe. Table 4 reports per-schedule statistics.",
            }
        },
    )
    bars = []
    calendar = None
    expected = pl.scan_csv(article / "deciles/decile_metrics.csv").collect()
    for key, label, role in models:
        score = "ridge" if key.startswith("ridge") else key
        daily = pl.scan_parquet(article / f"deciles/{score}_decile_daily.parquet").sort("date").collect()
        for decile in range(1, 11):
            part = daily.filter(pl.col("decile") == decile)
            current = [d.isoformat() for d in part["date"]]
            if calendar is not None and current != calendar:
                raise ValueError("Decile calendars differ")
            calendar = current
            values = part["ret"].to_list()
            for period, begin, end in [("development", "1998-01-01", "2021-12-31"), ("later", "2022-01-01", dates[-1])]:
                result = statistics([v for d, v in zip(calendar, values) if begin <= d <= end])
                row = expected.filter((pl.col("score") == score) & (pl.col("decile") == decile) & (pl.col("period") == period)).row(0, named=True)
                for metric in ("annual_return", "volatility", "sharpe"):
                    if abs(result[metric] - row[metric]) > 1e-6:
                        raise ValueError(f"Decile metric mismatch: {score}, {decile}, {period}, {metric}")
            bars.append(series(f"{score}_{decile}", f"{label} · {decile}", role, values, group=label, category=str(decile)))
    if not calendar:
        raise ValueError("No decile dates to export")
    # The bar chart includes its start date. Performance windows start at the
    # opening NAV mark, so each decile window starts on the following session.
    decile_episodes = [
        [label, next(day for day in calendar if day > start), end] for label, start, end in episodes
    ]
    write_chart(
        assets / "deciles.json",
        calendar,
        bars,
        {
            "deciles": {
                "kind": "grouped-bars",
                "series": [s["id"] for s in bars],
                "episodes": decile_episodes,
                "note": "Before costs. Daily decile returns averaged across three schedules; zero-cash Sharpe.",
            }
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--article", required=True, type=Path)
    parser.add_argument("--assets", type=Path, default=Path("assets/combining-predictors"))
    parser.add_argument("--market", type=Path, default=Path("assets/low-volatility-sizing/performance.json"))
    args = parser.parse_args()
    export(args.article, args.assets, args.market)
