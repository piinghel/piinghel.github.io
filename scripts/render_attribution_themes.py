"""Render the factor P&L, variance share and episode comparisons."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if __package__:
    from .figure_svg import save_svg, svg_path
else:
    from figure_svg import save_svg, svg_path


def theme_overview(aggregates: dict, *, dark: bool, mobile: bool, output: Path) -> None:
    """Use the daily gross contributions for annual P&L and variance shares."""
    c = colors(dark)
    series = {item["id"]: item for item in aggregates["series"]}
    config = aggregates["charts"]["themes"]
    keys = config["series"]
    selected = [series["total_" + key] for key in keys]
    dates = aggregates["dates"]
    interval = config["intervals"][f"{dates[0]}/{dates[-1]}"]["total"]
    gross = series["gross"]["values"]
    gross_mean = sum(gross) / len(gross)
    centered = [value - gross_mean for value in gross]
    gross_sum_squares = sum(value * value for value in centered)
    annual = [sum(item["values"]) / len(gross) / aggregates["scale"] * aggregates["annualization"] * 100
              for item in selected]
    risk = [sum(v * g for v, g in zip(item["values"], centered, strict=True)) / gross_sum_squares * 100
            for item in selected]
    labels = [item["label"] for item in selected]
    with plt.rc_context({"font.family": "DejaVu Sans", "svg.fonttype": "none", "svg.hashsalt": "theme-overview"}):
        fig, axes = plt.subplots(1, 2, sharey=True, figsize=(4.75, 3.6) if mobile else (8, 3.9))
        fig.set_facecolor(c["bg"])
        panels = zip(axes, ("Gross P&L / year", "Variance share"), (annual, risk),
                     ("o", "D"), (c["pos"], c["neg"]), strict=True)
        for index, (axis, title, values, marker, hue) in enumerate(panels):
            axis.set_facecolor(c["bg"])
            axis.spines[:].set_visible(False)
            axis.set_title(title, loc="left", fontsize=10.5, color=c["ink"], pad=6)
            axis.axvline(0, color=c["muted"], lw=.7)
            axis.grid(axis="x", color=c["grid"], lw=.5)
            low, high = zip(*(interval[key][index] for key in keys), strict=True)
            axis.hlines(range(len(labels)), low, high, color=hue, linewidth=1.45)
            axis.plot(values, range(len(labels)), linestyle="none", marker=marker, color=hue, markersize=4.7)
            axis.tick_params(length=0, colors=c["ink"], labelsize=9)
            axis.xaxis.set_major_locator(plt.MaxNLocator(3))
            axis.xaxis.set_major_formatter(lambda value, _: f"{value:g}%")
            axis.margins(x=.12)
        axes[0].set_yticks(range(len(labels)), labels)
        axes[0].set_ylim(len(labels)-.4, -.6)
        fig.subplots_adjust(left=.32 if mobile else .24, right=.97, bottom=.09, top=.90, wspace=.36)
        target = svg_path(output / "theme-pnl", mobile=mobile, dark=dark)
        save_svg(fig, target)


def colors(dark: bool) -> dict:
    return {
        "bg": "#0d1117" if dark else "#ffffff",
        "ink": "#e4e7ea" if dark else "#25313a",
        "muted": "#9aa4ad" if dark else "#66737d",
        "grid": "#37414a" if dark else "#e2e6e9",
        "pos": "#89b5cc" if dark else "#426e89",
        "neg": "#a0acb4" if dark else "#606e77",
    }


def paired_periods(periods, rows, name, unit, *, dark, mobile, output: Path):
    """Compare the two periods on the same signed scale for each theme."""
    c = colors(dark)
    labels = [label for _, label in rows]
    with plt.rc_context({"font.family": "DejaVu Sans", "svg.fonttype": "none", "svg.hashsalt": name}):
        fig, axis = plt.subplots(figsize=(4.75 if mobile else 7.4, 1.05 + 0.32 * len(rows)))
        fig.patch.set_facecolor(c["bg"])
        axis.set_facecolor(c["bg"])
        axis.spines[:].set_visible(False)
        for i, (key, _) in enumerate(rows):
            axis.plot([values[key] for _, values in periods], [i - .1, i + .1],
                      color=c["muted"], linewidth=.7, zorder=1)
        for (label, values), offset, symbol, fill, edge in zip(
            periods, (-.1, .1), ("o", "D"), (c["bg"], c["pos"]), (c["neg"], c["pos"]), strict=True
        ):
            axis.plot([values[key] for key, _ in rows], [i + offset for i in range(len(rows))],
                      linestyle="none", marker=symbol, markersize=5, markerfacecolor=fill,
                      markeredgecolor=edge, markeredgewidth=1.2, label=label)
        axis.axvline(0, color=c["muted"], linewidth=.65, zorder=0)
        axis.grid(axis="x", color=c["grid"], linewidth=.5)
        axis.set_axisbelow(True)
        axis.set_yticks(range(len(rows)), labels)
        axis.set_ylim(len(rows) - .5, -.5)
        axis.xaxis.set_major_locator(plt.MaxNLocator(4 if mobile else 6))
        axis.tick_params(length=0, colors=c["ink"], labelsize=9)
        axis.set_xlabel(unit, color=c["muted"], fontsize=9.5)
        axis.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2,
                    labelcolor=c["ink"], fontsize=9.5, handletextpad=.3, borderaxespad=0)
        fig.subplots_adjust(left=.37 if mobile else .27, right=.97, top=.82 if len(rows)<5 else .91,
                            bottom=.22 if len(rows)<5 else .14)
        target = svg_path(output / name, mobile=mobile, dark=dark)
        save_svg(fig, target, facecolor=c["bg"])
