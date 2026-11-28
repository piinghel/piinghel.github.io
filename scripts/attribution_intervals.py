"""Date-block intervals from the daily attribution series used in the chart."""

from bisect import bisect_left, bisect_right

import numpy as np


def block_intervals(components, gross, annualization, *, block_size, draws, seed):
    """Resample common dates and recalculate mean P&L and covariance shares."""
    count = len(gross)
    full_blocks, remainder = divmod(count, block_size)
    rng = np.random.default_rng(seed)
    daily = np.column_stack((components, components * gross[:, None], gross, gross**2))
    prefix = np.vstack((np.zeros((1, daily.shape[1])), np.cumsum(np.tile(daily, (2, 1)), axis=0)))
    full = prefix[block_size : block_size + count] - prefix[:count]
    tail = prefix[remainder : remainder + count] - prefix[:count]
    samples = np.empty((draws, 2, components.shape[1]))
    for start in range(0, draws, 100):
        stop = min(start + 100, draws)
        indices = rng.integers(count, size=(stop - start, full_blocks + bool(remainder)))
        totals = full[indices[:, :full_blocks]].sum(axis=1)
        if remainder:
            totals += tail[indices[:, -1]]
        mean, cross, gross_mean, gross_square = np.split(
            totals / count, [components.shape[1], 2 * components.shape[1], daily.shape[1] - 1], axis=1
        )
        samples[start:stop, 0] = 100 * annualization * mean
        samples[start:stop, 1] = 100 * (cross - mean * gross_mean) / (gross_square - gross_mean**2)
    return np.quantile(samples, [0.025, 0.975], axis=0).transpose(1, 2, 0)


def chart_intervals(dates, rows, config, *, annualization=252, block_size=21, draws=8000, seed=20261128):
    """Index intervals by the actual first and last session of each preset."""
    windows = [(dates[0], dates[-1]), *((start, end) for _, start, end in config["episodes"])]
    keys = [*config["series"], *(key for children in config["components"].values() for key in children)]
    by_window = {}
    for window_start, window_end in windows:
        start, stop = bisect_left(dates, window_start), bisect_right(dates, window_end)
        if stop - start < block_size * 2:
            raise ValueError(f"Attribution window is too short: {window_start} to {window_end}")
        by_leg = {}
        for leg in ("total", "long", "short"):
            series_ids = [f"{leg}_{key}" for key in keys]
            gross_id = "gross" if leg == "total" else f"{leg}_gross"
            components = np.column_stack([rows[series_id][start:stop] for series_id in series_ids])
            gross = np.asarray(rows[gross_id][start:stop])
            pnl, risk = block_intervals(
                components, gross, annualization, block_size=block_size, draws=draws, seed=seed
            )
            by_leg[leg] = {
                key: [bounds.round(5).tolist() for bounds in (pnl[index], risk[index])]
                for index, key in enumerate(keys)
            }
        by_window[f"{dates[start]}/{dates[stop - 1]}"] = by_leg
    return by_window


def fit_chart_intervals(evidence, dates, date_intervals):
    """Keep only charted normal intervals from the reconciled fit evidence."""
    fit = evidence["windows"]
    if evidence["sessions"] != len(dates) or fit.keys() != date_intervals.keys():
        raise ValueError("Fit intervals and chart windows must use the same trading sessions")
    return {
        window: {
            leg: {
                key: [[round(value, 5) for value in pair] for pair in fit[window][leg][key]["bounds"]]
                for key in factors
            }
            for leg, factors in legs.items()
        }
        for window, legs in date_intervals.items()
    }
