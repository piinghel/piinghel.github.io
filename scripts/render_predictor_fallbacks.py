"""Render the two default Ridge views directly from their interactive inputs."""

import json
from pathlib import Path
from textwrap import fill

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from figure_svg import save_svg, svg_path
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.dates import DateFormatter, YearLocator
from matplotlib.ticker import NullLocator, PercentFormatter


def portfolio_paths(folder: Path, *, mobile: bool, dark: bool) -> None:
    data = json.loads((folder / "performance.json").read_text())
    spec = data["charts"]["performance"]
    dates = np.array(data["dates"], dtype="datetime64[D]")
    fig, (growth, loss) = plt.subplots(
        2, 1, figsize=(5 if mobile else 9.3, 5.2), sharex=True, height_ratios=(2, 1)
    )
    fig.subplots_adjust(
        left=0.15 if mobile else 0.09,
        right=0.76 if mobile else 0.86,
        top=0.92,
        bottom=0.08,
        hspace=0.43,
    )
    colors = {
        "strategy": "#8cbed6" if dark else "#295e78",
        "comparison": "#98a6ae" if dark else "#697780",
    }
    for line in data["series"]:
        if line["id"] not in spec["series"] or line["role"] == "index":
            continue
        daily = np.array(line["values"]) / data["scale"]
        if daily[0] != 0:
            raise ValueError("The opening mark must have a zero return")
        level = 100 * np.cumprod(1 + daily)
        drawdown = level / np.maximum.accumulate(level) - 1
        color = colors[line["role"]]
        growth.plot(dates, level, color=color, linewidth=1.2)
        growth.annotate(
            line["label"],
            xy=(dates[-1], level[-1]),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            color=color,
            fontsize=10.5,
        )
        loss.plot(dates, drawdown, color=color, linewidth=0.9)
    growth.set_yscale("log")
    growth.set_yticks([100, 200, 500, 800], labels=["100", "200", "500", "800"])
    growth.yaxis.set_minor_locator(NullLocator())
    loss.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    loss.xaxis.set_major_locator(YearLocator(10 if mobile else 5))
    loss.xaxis.set_major_formatter(DateFormatter("%Y"))
    for axis, title in (
        (growth, "Growth from 100 (log scale)"),
        (loss, "Drawdown (%)"),
    ):
        axis.set_title(title, loc="left")
        axis.margins(x=0)
        axis.grid(axis="y", color="#29323a" if dark else "#e5e9e9")
        axis.axvline(
            np.datetime64(spec["marker"]), color=colors["comparison"], linestyle=":"
        )
    save_svg(fig, svg_path(folder / "portfolio-paths", mobile=mobile, dark=dark))


def weights(folder: Path, *, mobile: bool, dark: bool) -> None:
    spec = json.loads((folder / "coefficients.json").read_text())["charts"][
        "coefficients"
    ]
    values = np.asarray(spec["values"])
    bound = np.abs(values).max()
    colors = (
        ["#eca78d", "#865549", "#192126", "#336a77", "#80bfd1"]
        if dark
        else ["#a24a36", "#e4a998", "#f6f6f2", "#8fbdc9", "#256a84"]
    )
    fig, axis = plt.subplots(figsize=(5 if mobile else 9.3, 6 if mobile else 4.9))
    fig.subplots_adjust(
        left=0.38 if mobile else 0.30, right=0.96, top=0.99, bottom=0.23
    )
    n = spec["defaultCount"]
    labels = [fill(name, 19) if mobile else name for name in spec["rows"][:n]]
    heat = axis.pcolormesh(
        values[:n],
        cmap=LinearSegmentedColormap.from_list("weights", colors),
        vmin=-bound,
        vmax=bound,
        linewidth=0.7,
        edgecolors=fig.get_facecolor(),
    )
    axis.invert_yaxis()
    axis.set_yticks(np.arange(n) + 0.5, labels=labels)
    years = spec["columns"]
    ticks = [0, len(years) // 2, len(years) - 1] if mobile else range(len(years))
    axis.set_xticks(np.array(ticks) + 0.5, labels=[years[i] for i in ticks])
    bar = fig.colorbar(
        heat,
        cax=fig.add_axes((0.26, 0.075, 0.48, 0.021)),
        orientation="horizontal",
        ticks=[-bound, 0, bound],
        format="%.4g",
    )
    if bar.solids is not None:
        bar.solids.set_rasterized(False)
        bar.solids.set_edgecolor("face")
    bar.ax.set_title(spec["unit"])
    bar.ax.spines["outline"].set_visible(False)
    save_svg(fig, svg_path(folder / "refit-weights", mobile=mobile, dark=dark))


def render(folder: Path, *, dark: bool, mobile: bool) -> None:
    ink, canvas = ("#d5dadb", "#0d1117") if dark else ("#242725", "#ffffff")
    with mpl.rc_context(
        {
            "svg.fonttype": "none",
            "svg.hashsalt": "combining-predictors-static",
            "figure.facecolor": canvas,
            "axes.facecolor": canvas,
            "text.color": ink,
            "axes.edgecolor": "none",
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial"],
            "font.size": 11.5,
            "axes.titlesize": 12,
            "xtick.color": ink,
            "ytick.color": ink,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
        }
    ):
        portfolio_paths(folder, mobile=mobile, dark=dark)
        weights(folder, mobile=mobile, dark=dark)


if __name__ == "__main__":
    assets = Path(__file__).resolve().parents[1] / "assets" / "combining-predictors"
    for night in (False, True):
        for small in (False, True):
            render(assets, dark=night, mobile=small)
