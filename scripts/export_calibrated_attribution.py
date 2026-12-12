"""Export a single reconciled calibrated Ridge portfolio for both attribution articles."""

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from attribution_intervals import chart_intervals, fit_chart_intervals
from blog_charts import dates_with_opening_mark, series, write_chart
from export_ridge_family_history import draw as draw_family_fallback
from figure_svg import save_svg, svg_path
from render_attribution_pnl import palette, plot_books, style_axis
from render_attribution_themes import paired_periods, theme_overview


def load_books(daily_path, factors_path, arm, families):
    raw = pl.read_parquet(daily_path).filter(pl.col("arm") == arm)
    if (
        raw.group_by("date")
        .agg(pl.len().alias("rows"), pl.col("schedule").n_unique())
        .filter((pl.col("rows") != 3) | (pl.col("schedule") != 3))
        .height
    ):
        raise ValueError("Expected one return per date and schedule")
    if (
        raw.group_by("date")
        .agg(pl.col("benchmark").n_unique())
        .filter(pl.col("benchmark") != 1)
        .height
    ):
        raise ValueError("Schedules disagree on the benchmark")
    daily = (
        raw.group_by("date")
        .agg(pl.exclude("arm", "schedule", "date").mean())
        .sort("date")
    )
    slices = pl.read_parquet(factors_path).filter(pl.col("arm") == arm)
    if set(slices["family"]) != set(
        families
    ) or slices.height != daily.height * 6 * len(families):
        raise ValueError("Incomplete factor partition")
    known = raw.select("date", "schedule", "long_gross", "short_gross")
    checks = (
        slices.group_by("date", "schedule", "view")
        .agg(pl.col("pnl").sum())
        .join(known, on=["date", "schedule"], validate="m:1")
        .with_columns(
            pl.when(pl.col("view") == "long")
            .then(pl.col("long_gross"))
            .otherwise(-pl.col("short_gross"))
            .alias("native")
        )
    )
    if ((checks["pnl"] - checks["native"]).abs() > 1e-10).any():
        raise ValueError("Factor contributions differ from native leg returns")
    difference = (
        daily["long_gross"]
        - daily["short_gross"]
        - daily["fees"]
        - daily["long_short_net"]
    )
    if (difference.abs() > 1e-10).any():
        raise ValueError("Long, short and dated fees differ from net returns")
    views = {}
    for side, cost in (
        ("long", pl.col("long_net") - pl.col("long_gross")),
        ("short", pl.col("short_gross") - pl.col("short_net")),
    ):
        frame = (
            slices.filter(pl.col("view") == side)
            .group_by("date", "family")
            .agg(pl.col("pnl").mean())
            .pivot(on="family", index="date", values="pnl")
            .join(daily.select("date", cost.alias("cost")), on="date", validate="1:1")
            .sort("date")
        )
        views[side] = frame
    views["total"] = views["long"].select(
        "date", *[(pl.col(k) + views["short"][k]).alias(k) for k in (*families, "cost")]
    )
    exposures = (
        slices.filter(pl.col("family").is_in(families[:7]))
        .group_by("family", "view")
        .agg(
            pl.when(pl.col("view").first() == "short")
            .then(-pl.col("capital_loading").mean())
            .otherwise(pl.col("capital_loading").mean())
            .alias("loading")
        )
    )
    return daily, views, exposures


def classify(daily, episode_path):
    """Reuse market-only episode dates and classify each active return once."""
    dates = daily["date"].cast(pl.String).to_list()
    episodes = pl.read_csv(episode_path).filter(
        pl.col("leg") == "total", pl.col("theme") == "Book net"
    )
    masks, observations = {}, {}
    for name, key in (
        ("decline", "declines"),
        ("strong rally", "rallies"),
        ("volatility spike", "spikes"),
    ):
        windows = (
            episodes.filter(pl.col("regime") == name)
            .select("start", "end")
            .unique()
            .sort("start")
            .rows()
        )
        windows = [
            np.asarray([start <= day <= end for day in dates]) for start, end in windows
        ]
        if not windows:
            raise ValueError(f"No benchmark episodes for {name}")
        prior = (
            np.logical_or.reduce(list(masks.values()))
            if masks
            else np.zeros(len(dates), dtype=bool)
        )
        masks[key] = np.logical_or.reduce(windows) & ~prior
        selected = [mask & ~prior for mask in windows if (mask & ~prior).any()]
        observations[key] = {
            "episodes": len(selected),
            "losses": int(
                sum(
                    daily["long_short_net"].to_numpy()[mask].sum() < 0
                    for mask in selected
                )
            ),
        }
    masks["base"] = ~np.logical_or.reduce(list(masks.values()))
    if not np.all(np.vstack(list(masks.values())).sum(axis=0) == 1):
        raise ValueError("Regime days must be exclusive")
    return masks, observations


def drawdown_windows(daily):
    cumulative = np.r_[0.0, daily["long_short_net"].cum_sum().to_numpy()]
    drawdown = cumulative - np.maximum.accumulate(cumulative)
    underwater = drawdown < 0
    edges = np.flatnonzero(np.diff(np.r_[False, underwater, False]))
    episodes = []
    for first, end in edges.reshape(-1, 2):
        trough = first + int(np.argmin(drawdown[first:end]))
        episodes.append((float(drawdown[trough]), first - 1, trough))
    dates = dates_with_opening_mark(daily["date"].to_list())
    if len(episodes) < 2:
        raise ValueError("Expected two separate drawdowns")
    return [
        (dates[peak], dates[trough], depth)
        for depth, peak, trough in sorted(episodes)[:2]
    ]


def report(
    daily, books, exposures, masks, observations, windows, fields, group, annual
):
    dates = daily["date"].cast(pl.String)
    gross = daily["long_short_gross"]
    selectors = {
        "full": np.ones(daily.height, dtype=bool),
        "development": np.asarray(dates <= "2021-12-31"),
        "later": np.asarray(dates >= "2022-01-01"),
        **masks,
    }
    selectors.update(
        {f"{a}/{b}": np.asarray((dates > a) & (dates <= b)) for a, b, _ in windows}
    )
    out = {"periods": {}, "windows": windows}
    for name, keep in selectors.items():
        sub = daily.filter(keep)
        ref = gross.filter(keep)
        factor_rows = {}
        for key in [*fields, *group, "cost"]:
            columns = group.get(key, [key])
            by_leg = {}
            for side, frame in books.items():
                values = (
                    frame.filter(keep).select(pl.sum_horizontal(columns)).to_series()
                )
                covariance = np.cov(values.to_numpy(), ref.to_numpy(), ddof=1)[0, 1]
                by_leg[side] = {
                    "annual_pp": float(values.mean() * annual * 100),
                    "total_pp": float(values.sum() * 100),
                    "variance_pct": float(100 * covariance / ref.var()),
                }
            factor_rows[key] = by_leg
        control = {
            col: float(sub[col].sum() * 100)
            for col in ("long_gross", "short_gross", "long_short_net", "benchmark")
        }
        control["short_gross"] *= -1
        out["periods"][name] = dict(
            factors=factor_rows,
            book=control,
            sessions=sub.height,
            **observations.get(name, {}),
        )
    out["exposures"] = exposures.sort("family", "view").to_dicts()
    return out


def export(output, daily, books, masks, windows, labels, components, fit_evidence):
    days = daily["date"].to_list()
    dates = [day.isoformat() for day in days]
    first = dates[0]
    episodes = [
        ["Through 2021", first, "2021-12-31"],
        ["2022–2026", "2022-01-01", dates[-1]],
    ]
    all_rows = {}
    for side, frame in books.items():
        lines = [
            series(
                f"{side}_{key}",
                name,
                role,
                frame.select(pl.sum_horizontal(components.get(key, [key])))
                .to_series()
                .to_list(),
            )
            for key, (name, role) in labels.items()
        ]
        total_columns = [key for key in labels if key not in components]
        if side != "total":
            lines.append(
                series(
                    side + "_gross",
                    "Leg, gross",
                    "strategy",
                    frame.select(pl.sum_horizontal(total_columns))
                    .to_series()
                    .to_list(),
                )
            )
        lines.append(
            series(
                side + "_book",
                "Portfolio, net" if side == "total" else f"{side.title()} leg, net",
                "strategy",
                frame.select(pl.sum_horizontal([*total_columns, "cost"]))
                .to_series()
                .to_list(),
            )
        )
        all_rows[side] = lines
    keys = [k for k in labels if not any(k in comp for comp in components.values())]
    view = {
        "series": keys,
        "components": components,
        "episodes": episodes,
        "controlsInline": True,
        "replaceExpandedComponents": True,
    }
    charts = {
        "themes": dict(
            view,
            kind="attribution",
            legSource="/assets/portfolio-attribution/calibrated/legs.json",
            ownLegVariance=True,
        ),
        "regimes": dict(
            view,
            kind="attribution-regimes",
            masks={k: v.astype(int).tolist() for k, v in masks.items()},
        ),
        "drawdowns": dict(
            view,
            kind="attribution-drawdowns",
            windows=[[a, b] for a, b, _ in windows],
            compareDefault=True,
        ),
    }
    gross = series(
        "gross", "Portfolio, gross", "strategy", daily["long_short_gross"].to_list()
    )
    rows = {item["id"]: item["values"] for item in [*all_rows["total"], *all_rows["long"], *all_rows["short"], gross]}
    charts["themes"]["intervals"] = chart_intervals(dates, rows, charts["themes"])
    if fit_evidence is not None:
        charts["themes"]["fitIntervals"] = fit_chart_intervals(
            fit_evidence, dates, charts["themes"]["intervals"]
        )
    write_chart(output / "styles.json", dates, [*all_rows["total"], gross], charts)
    write_chart(
        output / "legs.json", dates, [*all_rows["long"], *all_rows["short"]], {}
    )
    performance = []
    for key, label, col, sign in [
        ("long", "Longs", "long_gross", 1),
        ("short", "Shorts", "short_gross", -1),
        ("net", "Net", "long_short_net", 1),
    ]:
        performance.append(
            series(
                key,
                label,
                "strategy" if key == "net" else key,
                [0.0, *(sign * daily[col]).to_list()],
                additive=True,
            )
        )
    perf_dates = dates_with_opening_mark(days)
    write_chart(
        output / "performance.json",
        perf_dates,
        performance,
        {
            "performance": {
                "kind": "performance",
                "series": [s["id"] for s in performance],
                "additive": True,
                "controlsInline": True,
                "episodes": [[a, (first if b == first else b), c] for a, b, c in episodes],
                "statistics": False,
                "unit": "Cumulative P&L (points)",
            }
        },
    )


def render(output, daily, notes, labels, components, annualization):
    aggregates = json.loads((output / "styles.json").read_text())
    regimes = [
        (
            name,
            {
                k: notes["periods"][mode]["factors"][k]["total"]["annual_pp"]
                for k in labels
                if k != "book"
            }
            | {
                "book": annualization
                * notes["periods"][mode]["book"]["long_short_net"]
                / notes["periods"][mode]["sessions"]
            },
        )
        for name, mode in [("Declines", "declines"), ("Strong rallies", "rallies")]
    ]
    windows = sorted(notes["windows"])
    drawdowns = [
        (
            a[:4] + "–" + b[2:4],
            {
                k: notes["periods"][f"{a}/{b}"]["factors"][k]["total"]["total_pp"]
                for k in labels
            },
        )
        for a, b, _ in windows
    ]
    keys = [
        (k, lbl)
        for k, (lbl, _) in labels.items()
        if not any(k in comp for comp in components.values())
    ]
    styles = (("long", "Longs", "-"), ("short", "Shorts", "--"), ("net", "Net", "-"))
    for dark in (False, True):
        for mobile in (False, True):
            theme_overview(aggregates, dark=dark, mobile=mobile, output=output)
            paired_periods(
                regimes,
                [("book", "Portfolio, net"), *keys],
                "theme-regimes",
                "Gross P&L (% of capital per year)",
                dark=dark,
                mobile=mobile,
                output=output,
            )
            paired_periods(
                drawdowns,
                keys,
                "theme-drawdowns",
                "Gross P&L (points of capital)",
                dark=dark,
                mobile=mobile,
                output=output,
            )
            colors = palette(dark)
            with plt.rc_context(
                {"svg.fonttype": "none", "svg.hashsalt": "calibrated-attribution"}
            ):
                fig, axis = plt.subplots(figsize=(4.4 if mobile else 8.2, 2.7))
                fig.subplots_adjust(
                    left=0.11, right=0.80 if mobile else 0.875, bottom=0.16, top=0.87
                )
                history = {
                    "long": 100 * daily["long_gross"].cum_sum().to_numpy(),
                    "short": -100 * daily["short_gross"].cum_sum().to_numpy(),
                    "net": 100 * daily["long_short_net"].cum_sum().to_numpy(),
                }
                style_axis(axis, colors, "Cumulative P&L (points)", 9 if mobile else 10)
                plot_books(
                    axis,
                    daily["date"].to_list(),
                    history,
                    colors,
                    9 if mobile else 10,
                    styles,
                )
                axis.xaxis.set_major_locator(mdates.YearLocator(10 if mobile else 5))
                axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
                save_svg(
                    fig,
                    svg_path(output / "whole-history", mobile=mobile, dark=dark),
                    facecolor=colors["bg"],
                )


def export_history(output, daily, books, leg_path, labels, components):
    keys = [k for k in labels if not any(k in comp for comp in components.values())]
    names = {key: labels[key][0] for key in keys}
    names.update({k: labels[k][0] for k in ("residual_volatility", "beta")})
    names["market"] = "Market"
    # Keep the displayed subtotal next to its three inputs.
    order = [*names]
    for k in ("market", "beta", "residual_volatility"):
        order.remove(k)
    at = order.index("low_risk") + 1
    order[at:at] = ["market", "beta", "residual_volatility"]
    names = {k: names[k] for k in order}
    rolls = {}
    labels_by_side = {"total": "Combined", "long": "Long", "short": "Short"}
    raw = pl.read_parquet(leg_path).filter(pl.col("arm") == "usual")
    for side, frame in books.items():
        gross_column = {
            "total": "long_short_gross",
            "long": "long_gross",
            "short": "short_gross",
        }[side]
        gross = daily[gross_column] * (-1 if side == "short" else 1)
        data = frame.with_columns(gross.alias("gross"))
        for key, cols in components.items():
            data = data.with_columns(pl.sum_horizontal(cols).alias(key))
        data = data.with_columns(
            *[
                (
                    100
                    * pl.rolling_cov(k, "gross", window_size=252)
                    / pl.col("gross").rolling_var(252)
                ).alias(k + "_risk")
                for k in names
            ],
            *[(100 * pl.col(k).rolling_sum(252)).alias(k + "_pnl") for k in names],
        ).sort("date")
        if side != "total":
            expo = (
                raw.filter(
                    pl.col("view") == side,
                    pl.col("family").is_in(
                        [
                            "momentum",
                            "short_return",
                            "short_interest_ratio",
                            "size",
                            "liquidity",
                            "beta",
                            "residual_volatility",
                        ]
                    ),
                )
                .group_by("date", "family")
                .agg(
                    (
                        pl.col("capital_loading").mean()
                        * (-1 if side == "short" else 1)
                    ).alias("value")
                )
                .pivot(on="family", index="date", values="value")
                .sort("date")
            )
            expo = expo.select(
                "date", pl.exclude("date").rolling_mean(21).name.suffix("_exp")
            )
            data = data.join(expo, on="date", validate="1:1")
        cols = [c for c in data.columns if c.endswith(("_risk", "_pnl", "_exp"))]
        rolls[side] = (
            data.group_by_dynamic("date", every="1mo")
            .agg(pl.col("date").last().alias("as_of"), pl.col(cols).last())
            .drop("date")
        )
    dates = rolls["total"]["as_of"].cast(pl.String).to_list()
    measures = {
        "risk": "Realized variance share (%)",
        "pnl": "Gross P&L (points)",
        "exp": "Exposure by leg",
    }
    series_by_leg = {}
    for side, frame in rolls.items():
        if frame["as_of"].cast(pl.String).to_list() != dates:
            raise ValueError("Monthly chart calendars differ")
        series_by_leg[side] = {
            "label": labels_by_side[side],
            "values": {
                metric: {
                    k: frame[k + "_" + metric].round(4).to_list()
                    for k in names
                    if k + "_" + metric in frame.columns
                }
                for metric in measures
            },
        }
    config = {
        "kind": "family-history",
        "dates": dates,
        "dateBounds": [daily["date"][0].isoformat(), daily["date"][-1].isoformat()],
        "families": names,
        "components": components,
        "measures": measures,
        "books": series_by_leg,
        "defaultBook": "total",
        "compareExposureLegs": True,
    }
    (output / "style-history.json").write_text(
        json.dumps(
            {"version": 1, "charts": {"family-history": config}},
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    )
    fallback = [
        (k, v)
        for k, v in names.items()
        if not any(k in parts for parts in components.values())
    ]
    for dark in (False, True):
        for mobile in (False, True):
            draw_family_fallback(
                rolls["total"],
                fallback,
                svg_path(output / "style-history", mobile=mobile, dark=dark),
                mobile=mobile,
                dark=dark,
            )


def main(args, families, labels, components):
    daily, books, exposures = load_books(args.daily, args.factors, "usual", families)
    fit_evidence = None
    if args.fit_intervals:
        fit_evidence = json.loads(args.fit_intervals.read_text())
        for name, path in (("daily", args.daily), ("legs", args.factors)):
            with path.open("rb") as handle:
                source_hash = hashlib.file_digest(handle, "sha256").hexdigest()
            if fit_evidence["source_sha256"][name] != source_hash:
                raise ValueError(f"Fit interval evidence does not match {path}")
    masks, observations = classify(daily, args.episodes)
    windows = drawdown_windows(daily)
    notes = report(
        daily, books, exposures, masks, observations, windows, families, components, 252
    )
    args.summary.write_text(json.dumps(notes, indent=2, allow_nan=False) + "\n")
    export(args.output, daily, books, masks, windows, labels, components, fit_evidence)
    render(args.output, daily, notes, labels, components, 252)
    export_history(args.output, daily, books, args.factors, labels, components)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("daily", "factors", "episodes", "output", "summary"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--fit-intervals", type=Path, help="Reconciled daily fit interval evidence")
    args = parser.parse_args()
    styles = {
        "momentum": ("Momentum", "momentum"),
        "short_return": ("Short-term return", "reversal"),
        "short_interest_ratio": ("Short interest", "short_interest"),
        "size": ("Size", "size"),
        "liquidity": ("Liquidity", "liquidity"),
        "residual_volatility": ("Residual volatility", "low_volatility"),
        "beta": ("Beta style", "beta"),
    }
    rest = {
        "market": ("Market", "market"),
        "sectors": ("Sectors", "sector"),
        "remainder": ("Unexplained", "residual"),
    }
    components = {"low_risk": ["market", "beta", "residual_volatility"]}
    fields = {
        **{k: v for k, v in styles.items() if k not in components["low_risk"]},
        "low_risk": ("Market + risk styles", "low_risk"),
        **rest,
        **{k: styles[k] for k in ("beta", "residual_volatility")},
    }
    main(args, [*styles, *rest], fields, components)
