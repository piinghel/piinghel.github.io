"""Plot monthly variance shares on a common scale for the attribution article."""

import math

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from figure_svg import save_svg
from matplotlib.ticker import FuncFormatter, MaxNLocator


def draw(frame, families, dest, *, mobile, dark):
    columns = [key + "_risk" for key, _ in families]
    original = frame.drop_nulls(subset=columns).sort("as_of")
    dates = original["as_of"].to_list()
    ncol = 1 if mobile else 2
    nrow = math.ceil(len(families) / ncol)
    fig, axes = plt.subplots(
        nrow,
        ncol,
        sharex=True,
        sharey=True,
        squeeze=False,
        figsize=(4.2 if mobile else 10.2, nrow * (1.18 if mobile else 1.38)),
    )
    fig.subplots_adjust(
        left=0.14 if mobile else 0.07,
        right=0.98,
        top=0.975,
        bottom=0.035 if mobile else 0.055,
        hspace=0.42,
        wspace=0.15,
    )
    ink, line, pos, neg, grid = (
        ("#d8dbe0", "#aac8ff", "#2a436b", "#67483f", "#303844")
        if dark
        else ("#272d36", "#24599d", "#c3d6f1", "#e2b9a7", "#dce2eb")
    )
    vals = original.select(columns).to_numpy()
    lower, upper = np.nanmin(vals), np.nanmax(vals)
    span = upper - lower or 1.0
    for axis, (_, label), y in zip(
        axes.flat[: len(families)], families, vals.T, strict=True
    ):
        axis.fill_between(dates, 0, y, where=y >= 0, interpolate=True, color=pos, lw=0)
        axis.fill_between(dates, 0, y, where=y <= 0, interpolate=True, color=neg, lw=0)
        axis.plot(dates, y, lw=1.05, color=line)
        axis.axhline(0, color="#778497" if dark else "#929daa", lw=0.65)
        axis.spines[:].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color=grid, lw=0.5)
        axis.tick_params(length=0, pad=4, colors=ink, labelsize=9)
        axis.set_title(
            label, loc="left", fontweight="bold", fontsize=10.5, color=ink, pad=3
        )
        axis.set_xlim(dates[0], dates[-1])
        axis.set_ylim(lower - span * 0.055, upper + span * 0.055)
        if lower >= -58 and upper <= 85:
            axis.set_yticks([-40, 0, 40] if lower < -20 else [0, 20, 40])
        else:
            axis.yaxis.set_major_locator(MaxNLocator(nbins=3))
        axis.yaxis.set_major_formatter(FuncFormatter(lambda v, i: f"{v:g}%"))
        axis.xaxis.set_major_locator(mdates.YearLocator(5))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for unused in axes.flat[len(families) :]:
        unused.set_visible(False)
    with plt.rc_context({"svg.hashsalt": "ridge-style-areas"}):
        save_svg(fig, dest, transparent=True)
