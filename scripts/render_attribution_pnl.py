"""Plot the long, short and net attribution paths."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def palette(dark: bool) -> dict[str, str]:
    return {
        "bg": "#0d1117" if dark else "#ffffff",
        "ink": "#e4eaf0" if dark else "#263747",
        "grid": "#43505f" if dark else "#d6dfe5",
        "shade": "#1b232d" if dark else "#f1f4f6",
        "long": "#3987e5" if dark else "#2a78d6",
        "short": "#8b949e" if dark else "#6e7781",
        "net": "#c9d1d9" if dark else "#24292f",
    }


def style_axis(ax, colors, title, size):
    ax.set_facecolor(colors["bg"])
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color=colors["grid"], linewidth=0.5, alpha=0.8)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", color=colors["ink"], fontsize=size + 1, weight="semibold",
                 pad=8)
    ax.tick_params(colors=colors["ink"], labelsize=size, length=0, pad=5)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−")))


def plot_books(ax, dates, books, colors, size, book_styles):
    """Cumulative long/short/net lines, each named beside its last value.

    Call after the figure layout and y-limits are final: labels keep one line of
    text apart, and a short leader joins a label that had to move.
    """
    for key, _, dash in book_styles:
        ax.plot(dates, books[key], color=colors[key], linewidth=1.3, linestyle=dash)
    low, high = ax.get_ylim()
    box = ax.get_position()
    gap = 1.15 * size * (high - low) / (box.height * ax.figure.get_figheight() * 72)
    right = 1 + 6 / (box.width * ax.figure.get_figwidth() * 72)  # six points past the axis
    ends = sorted(((books[key][-1], key, label) for key, label, _ in book_styles), reverse=True)
    previous = None
    for value, key, label in ends:
        y = value if previous is None else min(value, previous - gap)
        previous = y
        ax.annotate(label, (dates[-1], value), xytext=(right, y),
                    textcoords=("axes fraction", "data"), va="center", ha="left",
                    fontsize=size, color=colors[key], annotation_clip=False,
                    arrowprops={"arrowstyle": "-", "color": colors[key], "linewidth": 0.7,
                                "shrinkA": 1, "shrinkB": 2})
