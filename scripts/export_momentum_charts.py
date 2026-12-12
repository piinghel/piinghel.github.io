"""Interactive displays for the momentum-crash article.

Both the daily momentum deciles and the relative portfolio P&L come from
the Ridge continuation, including the initial return in each series.
Only portfolio aggregates are exported.
"""
from __future__ import annotations

import datetime as dt
import itertools
import math
from dataclasses import dataclass
from pathlib import Path

import polars as pl
from blog_charts import dates_with_opening_mark, series, write_chart


@dataclass(frozen=True)
class MomentumEvidence:
    evidence: Path = Path("/Users/pjinghelbrecht/ResearchLocal/quant_research/projects/momentum_crashes_public/outputs/evidence")
    holdout: Path = Path("/Users/pjinghelbrecht/ResearchLocal/quant_research/data/runs/momentum_crash_holdout_20261001")
    stock_sizing: Path = Path("/Users/pjinghelbrecht/ResearchLocal/quant_research/data/runs/momentum_article_sizing_20261128/results/stock_sizing_daily.parquet")
    start: dt.date = dt.date(1998, 9, 1)
    end: dt.date = dt.date(2021, 12, 31)
    later_end: dt.date = dt.date(2026, 5, 27)
    risk_window: int = 126
    annual_sessions: int = 252
    target_volatility: float = 0.12
    name_cap: float = 0.04
    leg_cap: float = 1.0
    display_rules: tuple[tuple[str, str, str, str], ...] = (
        ("overlay", "score_overlay", "Score overlay", "strategy"),
        ("learned", "learned_interactions", "Learned interactions", "size"),
        ("cap", "optimizer_cap", "Optimizer cap", "cash"),
    )


def momentum_history(settings: MomentumEvidence) -> pl.DataFrame:
    """Apply a common risk target and exposure limits to both weighting rules."""
    stock_sized = pl.scan_parquet(settings.stock_sizing).select(
        "date", "stock_wml", "gross_winner", "gross_loser", "max_weight_winner",
        "max_weight_loser", "names_winner", "names_loser",
    )
    daily = (pl.scan_parquet(settings.holdout / "states/wml_returns.parquet")
             .join(stock_sized, on="date", how="left", validate="1:1")
             .sort("date").with_columns(month=pl.col("date").dt.truncate("1mo")))
    base_returns = ("wml", "stock_wml")
    risk_columns = [f"{column}_risk" for column in base_returns]
    month_end = (
        daily.with_columns(
            (pl.col(column).cast(pl.Float64).pow(2).rolling_mean(settings.risk_window)
             * settings.annual_sessions).sqrt().alias(risk)
            for column, risk in zip(base_returns, risk_columns, strict=True)
        )
        .group_by("month").agg(pl.col(risk_columns).last())
        .with_columns(pl.col("month").dt.offset_by("1mo"))
    )
    sample = daily.join(month_end, on="month", how="left", validate="m:1").filter(
        pl.col("date").is_between(settings.start, settings.later_end)
    )
    # Stock counts and exposures describe the month's opening target, set at
    # the preceding month-end in the archived holdings. They are not drifted weights.
    templates = (
        ("scaled", "wml", 1 / pl.min_horizontal("names_winner", "names_loser"), pl.lit(1.0)),
        ("scaled_stock", "stock_wml", pl.max_horizontal("max_weight_winner", "max_weight_loser"),
         pl.max_horizontal("gross_winner", "gross_loser")),
    )
    for result, column, max_weight, max_leg in templates:
        risk = pl.col(f"{column}_risk")
        multiplier = f"{result}_multiplier"
        sample = (
            sample.with_columns(pl.min_horizontal(
                settings.target_volatility / risk,
                settings.name_cap / max_weight,
                settings.leg_cap / max_leg,
            ).alias(multiplier))
            .with_columns(
                (pl.col(multiplier) * pl.col(column)).alias(result),
                (pl.col(multiplier) * max_weight).alias(f"{result}_max_weight"),
                (pl.col(multiplier) * max_leg).alias(f"{result}_max_leg"),
            )
        )
    history = sample.sort("date").collect()
    if history.is_empty():
        raise ValueError("No momentum returns in the requested period")
    required = [*risk_columns, "names_winner", "names_loser", "gross_winner", "gross_loser",
                "max_weight_winner", "max_weight_loser"]
    for column in required:
        if not all(value is not None and math.isfinite(value) and value > 0
                   for value in history[column]):
            raise ValueError(f"Missing or invalid sizing input: {column}")
    return history


DEFAULT_EVIDENCE = MomentumEvidence()


def export(assets: Path, *, settings: MomentumEvidence = DEFAULT_EVIDENCE) -> None:
    wml = momentum_history(settings)
    dates = dates_with_opening_mark(wml["date"].to_list())
    paths = [
        series("wml", "Equal weight", "strategy", [0.0, *wml["wml"]]),
        series("scaled", "Portfolio scaling", "size", [0.0, *wml["scaled"]]),
        series("stock", "Stock sizing", "cash", [0.0, *wml["scaled_stock"]]),
        series("winners", "Winners", "long", [0.0, *wml["winners"]], visible=False),
        series("losers", "Losers", "short", [0.0, *wml["losers"]], visible=False, dash="dash"),
    ]
    write_chart(assets / "crash-2009.json", dates, paths, {"crash": {
        "kind": "performance", "series": [item["id"] for item in paths],
        "seriesButtons": True, "showLegend": False, "drawdown": True, "referenceLevel": 100,
        "dateTicks": [dates[0], "2005-01-01", "2010-01-01", "2015-01-01", "2022-01-01", "2026-01-01"],
        "mobileDateTicks": [dates[0], "2009-01-01", "2022-01-01", "2026-01-01"],
        "episodes": [["Validation", dates[0], settings.end.isoformat()],
                  ["Later", settings.end.isoformat(), dates[-1]],
                  ["2009 rebound", "2009-03-06", "2009-05-29"],
                  ["2020", "2019-12-31", "2020-12-31"],
                  ["2021", "2020-12-31", "2021-12-31"],
                  ["2022", "2021-12-31", "2022-12-30"],
                  ["2026 to May", "2025-12-31", dates[-1]]],
        "marker": "2022-01-01", "unit": "Gross wealth index (start = 100)"}})

    export_added(assets, settings)


def export_added(assets: Path, settings: MomentumEvidence) -> None:
    # Differencing the verified cumulative path preserves the original three-schedule
    # denominator, including zero cash before each schedule's first genuine trade.
    saved = pl.scan_csv(settings.holdout / "chart_added_pnl.csv", try_parse_dates=True).filter(
        pl.col("variant").is_in([rule for _, rule, _, _ in settings.display_rules])).collect()
    added = []
    dates: list[str] = []
    for key, rule, label, role in settings.display_rules:
        frame = saved.filter(pl.col("variant") == rule).sort("date")
        current = dates_with_opening_mark(frame["date"].to_list())
        if dates and dates != current:
            raise ValueError("Calendars differ")
        dates = current
        points = [0.0, *frame["points"].to_list()]
        values = [0.0, *[(b - a) / 100 for a, b in itertools.pairwise(points)]]
        added.append(series(key, label, role, values, additive=True, drawdown=False,
                            dash="dash" if key == "overlay" else "solid"))
    if not dates:
        raise ValueError("Choose at least one rule for the comparison with Ridge")
    write_chart(assets / "value-added.json", dates, added, {"added": {
        "kind": "performance", "series": [s["id"] for s in added], "additive": True,
        "unit": "Added P&L vs baseline (points)", "statistics": False, "zeroReference": True,
        "showWindow": False, "dateLabelSpacing": 10,
        "dateTicks": [dates[0], "2005-01-01", "2010-01-01", "2015-01-01", "2020-01-01", "2026-01-01"],
        "mobileDateTicks": [dates[0], "2009-01-01", "2022-01-01", "2026-01-01"],
        "seriesButtons": True, "showLegend": False,
        "start": dates[0], "marker": "2022-01-01", "shade": [["2022-01-01", dates[-1]]],
        "episodes": [["Validation", dates[0], "2021-12-31"], ["Test: 2022–2026", "2021-12-31", dates[-1]]],
        "note": "Daily net return differences against Ridge, summed in points of capital and averaged across three schedules. Shading begins in January 2022."}})


if __name__ == "__main__":
    export(Path("assets/momentum-crashes-ridge"))
