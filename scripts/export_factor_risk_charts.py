"""Render aggregate portfolio returns and residual diagnostics for the factor-risk article."""

import argparse
from datetime import timedelta
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from blog_charts import dates_with_opening_mark, series, write_chart
from figure_svg import save_svg, svg_path
from matplotlib.ticker import PercentFormatter


def portfolio_paths(daily: Path, portfolios: tuple) -> pl.DataFrame:
    names = [row[0] for row in portfolios]
    data = pl.read_parquet(daily, columns=["date", "arm", "schedule", "long_short_net"])
    rows = data.filter(pl.col("arm").is_in(names)).group_by("date", "arm").agg(
        pl.mean("long_short_net"), pl.len().alias("rows"), pl.col("schedule").n_unique().alias("offsets")
    )
    if rows.filter((pl.col("rows") != 3) | (pl.col("offsets") != 3)).height:
        raise ValueError("Expected one daily return from each of three schedules")
    return rows.pivot(on="arm", index="date", values="long_short_net").sort("date")


def export_interactive(returns, portfolios, output):
    dates = dates_with_opening_mark(returns["date"].to_list())
    lines = [
        series(key, label, role, [0.0, *returns[key]], additive=True, visible=visible)
        for key, label, role, _, visible in portfolios
    ]
    chart = {
        "kind": "performance",
        "series": [line["id"] for line in lines],
        "additive": True,
        "drawdown": True,
        "unit": "Net P&L (points)",
        "episodes": [["Validation", dates[0], "2021-12-31"],
                     ["Later period", "2021-12-31", dates[-1]]],
        "note": ("Cumulative P&L from equal capital in each schedule. "
                 "The article table averages each schedule’s own statistic."),
    }
    write_chart(output / "performance.json", dates, lines, {"performance": chart})


def render_performance(returns, portfolios, destination, *, colors, grid, mobile):
    dates = returns["date"].to_list()
    dates = [dates[0] - timedelta(days=1), *dates]
    fig, (growth, drawdown) = plt.subplots(
        2, 1, figsize=(4.5 if mobile else 8.4, 4.7),
        layout="constrained", sharex=True,
    )
    for (key, label, _, _, _), color, pattern in zip(
        portfolios[:3], colors, ("-", "--", "-."), strict=True,
    ):
        cumulative = np.r_[0.0, 100 * returns[key].cum_sum().to_numpy()]
        growth.plot(dates, cumulative, color=color, ls=pattern, lw=1.15)
        growth.annotate(
            label, (dates[-1], cumulative[-1]), xytext=(5, 0), textcoords="offset points",
            ha="left", va="center", annotation_clip=False,
            color=color, fontsize=9 if mobile else 10,
        )
        drawdown.plot(
            dates, cumulative - np.maximum.accumulate(cumulative),
            color=color, ls=pattern, lw=0.8, alpha=0.85,
        )
    for axis in (growth, drawdown):
        axis.spines[:].set_visible(False)
        axis.tick_params(which="both", length=0, pad=4)
        axis.grid(axis="y", color=grid, linewidth=0.6)
        axis.set_axisbelow(True)

    growth.set_title("Net P&L (points)", loc="left")
    growth.set_xlim(dates[0], dates[-1])
    drawdown.set_title("Drawdown (points)", loc="left")
    drawdown.xaxis.set_major_locator(mdates.YearLocator(10 if mobile else 5))
    drawdown.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    save_svg(fig, destination, transparent=True)


def render_persistence(clusters: pl.DataFrame, destination: Path, *, mobile: bool, dark: bool) -> None:
    """Compare the same stock pairs in two windows, indexed by the year they were grouped."""
    years = clusters["formation"].dt.year().to_numpy()
    start = clusters["fit_contrast"].to_numpy() * 100
    later = clusters["forward_contrast"].to_numpy() * 100
    threshold = clusters["within_sector_upper95"].to_numpy() * 100
    if not np.array_equal(years, np.arange(1998, 2025)):
        raise ValueError("Expected one December observation per year from 1998 through 2024")
    if not np.all((later > threshold) & (start > later) & (start <= 10) & (later > 0)):
        raise ValueError("Check the gap ordering, plot limits and shuffle comparison")
    ink, muted, grid, neutral, accent = (
        ("#d8dbe0", "#a6acb6", "#262d36", "#a3afbf", "#ff9879") if dark else
        ("#22252a", "#5c626c", "#e7eaef", "#6e7c8f", "#c35032")
    )
    style = {"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Arial"],
             "svg.fonttype": "none", "svg.hashsalt": "factor-risk-sizing",
             "font.size": 11 if mobile else 10.5, "text.color": ink}
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(4.1, 3.2) if mobile else (7.5, 3.55))
        fig.subplots_adjust(left=.095 if mobile else .05, right=.958 if mobile else .982, bottom=.14, top=.74)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", linewidth=.65, color=grid)
        ax.tick_params(length=0, pad=7, colors=muted)
        ax.set_xlim(years[0] - .65, years[-1] + .65)
        ax.set_ylim(0, 10)
        ax.set_yticks(range(0, 11, 2))
        ticks = [1998, 2005, 2012, 2019, 2024] if mobile else [1998, 2002, 2006, 2010, 2014, 2018, 2021, 2024]
        ax.set_xticks(ticks)
        ax.vlines(years, later, start, colors=neutral, alpha=.56, linewidth=.85)
        ax.plot(years, start, marker="o", markersize=4 if mobile else 4.5,
                color=neutral, linestyle="none", label="At year-end")
        ax.bar(years, later, width=.6, color=accent, label="One year later")
        fig.text(.01, .93, "Correlation gap (percentage points)", fontsize=12, ha="left")
        fig.legend(loc="upper left", bbox_to_anchor=(.01, .875), frameon=False,
                   borderaxespad=0, borderpad=0, ncol=2, labelcolor=ink,
                   handlelength=.85, handleheight=.8, handletextpad=.45, columnspacing=1.5)
        save_svg(fig, destination, transparent=True)


def risk_palette(dark: bool) -> tuple[str, str, str, str]:
    """Ink, factor target, sector and style factors, and grid."""
    if dark:
        return "#c3cad4", "#94bceb", "#ff9375", "#303844"
    return "#343b47", "#345f91", "#b44123", "#dce2eb"


def render_figures(returns, portfolios, clusters, output, dark, mobile):
    ink, blue, coral, grid = risk_palette(dark)
    style = {"font.size": 9 if mobile else 10, "text.color": ink, "xtick.color": ink,
             "ytick.color": ink, "axes.labelcolor": ink, "axes.titlecolor": ink,
             "svg.fonttype": "none", "svg.hashsalt": "factor-risk-sizing"}
    with plt.rc_context(style):
        render_performance(
            returns, portfolios, svg_path(output / "performance", mobile=mobile, dark=dark),
            colors=(ink, blue, coral), grid=grid, mobile=mobile,
        )
    render_persistence(clusters, svg_path(output / "residuals", mobile=mobile, dark=dark),
                       mobile=mobile, dark=dark)


def export_realized_risk(daily, portfolios, output, sessions, annualization, risk_budget):
    """Report each schedule's trailing net volatility, then average on common month ends."""
    names = [model[0] for model in portfolios]
    keys = ["arm", "schedule"]
    data = (
        pl.scan_parquet(daily).filter(pl.col("arm").is_in(names))
        .select("date", *keys, "long_short_net")
        .with_columns((pl.col("long_short_net").rolling_std(sessions, ddof=1)
                       .over(keys, order_by="date") * np.sqrt(annualization) * 100).alias("risk"))
        .drop_nulls("risk")
        .group_by("date", "arm").agg(pl.mean("risk"), pl.col("schedule").n_unique().alias("offsets"))
        .sort("date").collect()
    )
    if data["offsets"].min() != 3 or data["offsets"].max() != 3:
        raise ValueError("A forecast comparison needs three offset returns per stock model and date")
    monthly = (data.pivot(on="arm", index="date", values="risk").sort("date")
               .group_by(pl.col("date").dt.strftime("%Y-%m").alias("month"), maintain_order=True)
               .last())
    if any(monthly.select(names).null_count().row(0)):
        raise ValueError("Monthly risk comparisons must use identical endpoints")
    dates = monthly["date"].to_list()
    lines = [series(key, label, role, monthly[key].to_list(), dash=dash, visible=visible)
             for key, label, role, dash, visible in portfolios]
    budget_label = f"{risk_budget:.0%} budget"
    lines.append(series("budget", budget_label, "comparison", [100*risk_budget]*len(dates), dash="dot", visible=True))
    slug = "realized-risk"
    chart = {
        "kind": "values",
        "series": [line["id"] for line in lines],
        "unit": f"Trailing {sessions}-session net volatility (%)",
        "episodes": [["Through 2021", dates[0].isoformat(), "2021-12-31"],
                     ["After 2021", "2022-01-01", dates[-1].isoformat()]],
    }
    write_chart(output / (slug + ".json"), [date.isoformat() for date in dates], lines, {slug: chart})
    for mobile in (False, True):
        for dark in (False, True):
            ink, blue, coral, grid = risk_palette(dark)
            style = {"font.size":10.5 if mobile else 10, "svg.fonttype":"none", "svg.hashsalt":slug,
                     "text.color":ink, "xtick.color":ink, "ytick.color":ink, "axes.titlecolor":ink}
            with plt.rc_context(style):
                fig, ax = plt.subplots(figsize=(4.5 if mobile else 8.4, 3.8), layout="constrained")
                for (key, label, _, _, _), color, dash in zip(
                    portfolios[:3], (ink, blue, coral), ("-", "--", "-."), strict=True
                ):
                    ax.plot(dates, monthly[key].to_numpy(), lw=1.2, color=color, ls=dash, label=label)
                ax.axhline(risk_budget*100, ls=":", color=ink, lw=1, label=budget_label)
                ax.set_title(chart["unit"], loc="left", pad=8)
                ax.set_ylim(bottom=0)
                ax.set_xlim(dates[0], dates[-1])
                ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
                ax.xaxis.set_major_locator(mdates.YearLocator(6 if mobile else 5))
                ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
                ax.tick_params(length=0)
                ax.spines[:].set_visible(False)
                ax.grid(axis="y", color=grid, lw=.6)
                ax.set_axisbelow(True)
                fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=2,
                           frameon=False, fontsize=9.5 if mobile else 10, labelcolor=ink, columnspacing=1.1, handlelength=1.6)
                dest = svg_path(output / slug, mobile=mobile, dark=dark)
                save_svg(fig, dest, transparent=True)


def render_fixed_book(data, output, *, dark, mobile):
    ink, _, after_color, grid = risk_palette(dark)
    before_color = "#a3afbf" if dark else "#586678"
    style = {"font.size": 10.5, "svg.fonttype": "none", "svg.hashsalt": "ridge-fixed-book",
             "text.color": ink, "axes.titlecolor": ink, "axes.labelcolor": ink,
             "xtick.color": ink, "ytick.color": ink}
    holdings = data.filter(pl.col("book") == "shrinkage")
    periods = (("development", "2000–2021"), ("later", "2022–May 2026"))
    with plt.rc_context(style):
        fig, axes = plt.subplots(2, 1, figsize=(4.6 if mobile else 7.5, 5.2),
                                 layout="constrained", sharex=True, gridspec_kw={"hspace": 0.1})
        bounds = holdings.select("raw", "calibrated", "realized_variance").to_numpy() * 100
        lo, hi = np.floor(bounds.min()), np.ceil(bounds.max())
        for ax, (period, heading) in zip(axes, periods, strict=True):
            rows = holdings.filter(pl.col("period") == period)
            if len(rows) != 2 or rows["realized_variance"].n_unique() != 1:
                raise ValueError("Fixed-book methods must share exactly one realized outcome")
            observed = 100 * rows["realized_variance"][0]
            ax.axvline(observed, color=ink, linestyle=(0, (3, 3)), linewidth=1, zorder=0)
            ax.set_title(f"{heading}  ·  realized {observed:.2f}%", loc="left", fontsize=11)
            for y, (arm, label) in enumerate((("factor_target", "Factor target"), ("shrinkage", "Stock shrinkage"))):
                row = rows.filter(pl.col("model") == arm)
                if len(row) != 1:
                    raise ValueError("Missing covariance estimate in fixed-book comparison")
                raw, corrected = 100 * row.select("raw", "calibrated").to_numpy()[0]
                ax.plot([raw, corrected], [y, y], color=before_color, alpha=.5, linewidth=1.5, zorder=1)
                ax.scatter(raw, y, marker="o", facecolor="#0d1117" if dark else "white", edgecolor=before_color, linewidth=1.5,
                           s=42, label="Original forecast" if y == 0 else None, zorder=2)
                ax.scatter(corrected, y, marker="D", color=after_color, s=27,
                           label="After calibration" if y == 0 else None, zorder=3)
            ax.set(yticks=(0, 1), yticklabels=("Factor target", "Stock shrinkage"), ylim=(-.38, 1.4),
                   xlim=(lo - .15, hi + .15), xticks=np.arange(lo, hi + 1))
            ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
            ax.tick_params(length=0, pad=5, labelbottom=True)
            ax.grid(axis="x", lw=.5, color=grid)
            ax.spines[:].set_visible(False)
        axes[-1].set_xlabel("Annualized gross-return risk")
        fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center",
                   frameon=False, ncol=2, handlelength=.9)
        path = svg_path(output / "fixed-book", mobile=mobile, dark=dark)
        save_svg(fig, path, transparent=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in [
        "daily", "pair-history", "clusters",
        "fixed-book-forecasts", "output",
    ]:
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    portfolios = (("shrinkage", "Stock shrinkage", "strategy", "solid", True),
                  ("factor_target", "Factor target", "long", "dash", True),
                  ("factor", "Sector + style", "hedged", "dashdot", True),
                  ("volatility", "Volatility scaling", "short", "dot", False))
    returns = portfolio_paths(args.daily, portfolios)
    export_interactive(returns, portfolios, args.output)
    export_realized_risk(args.daily, portfolios, args.output, 252, 252, .07)
    calibration = pl.read_csv(args.fixed_book_forecasts)
    pairs = pl.read_csv(args.pair_history, try_parse_dates=True).sort("decision")
    # The all-pairs comparison is now reported in the paragraph above Figure 2.
    raw = pairs["raw_pair_correlation"].to_numpy()
    residual = pairs["residual_pair_correlation"].to_numpy()
    print(f"Mean pair correlations, {pairs['decision'][0]} to {pairs['decision'][-1]}: "
          f"stocks {raw.min():.2%} to {raw.max():.2%}, residuals {residual.min():.2%} to {residual.max():.2%}")
    clusters = pl.read_csv(args.clusters, try_parse_dates=True).sort("formation")
    for mobile in [False, True]:
        for dark in [False, True]:
            render_figures(returns, portfolios, clusters, args.output, dark, mobile)
            render_fixed_book(calibration, args.output, dark=dark, mobile=mobile)


if __name__ == "__main__":
    main()
