"""Pack the anonymous output of residual_matrix_blocks.py for the three heatmaps."""

import argparse
import json
from pathlib import Path

import polars as pl


def export(source: Path, destination: Path) -> None:
    tiles = pl.scan_csv(source).sort("period", "row_start", "col_start").collect()
    panels = []
    order = []
    for period, label in (
        ("raw", "Stock returns"),
        ("formation", "After factors"),
        ("forward", "One year later"),
    ):
        rows = [
            tile for tile in tiles.iter_rows(named=True) if tile["period"] == period
        ]
        bins = [
            (tile["row_start"], tile["row_end"], tile["row_group"])
            for tile in rows
            if tile["col_start"] == 0
        ]
        if not bins or (order and bins != order):
            raise ValueError(f"{period} must use the same frozen stock order")
        order = bins
        if [start for start, _, _ in bins] != [0, *[end for _, end, _ in bins[:-1]]]:
            raise ValueError("Non-contiguous stock bins")
        pairs = ((row, col) for row in bins for col in bins)
        for tile, (row, col) in zip(rows, pairs, strict=True):
            for axis, bounds in (("row", row), ("col", col)):
                if (
                    tuple(tile[f"{axis}_{key}"] for key in ("start", "end", "group"))
                    != bounds
                ):
                    raise ValueError("The tile boundaries must match on both axes")
        count = sum(tile["distinct_ordered_pairs"] for tile in rows)
        if count != bins[-1][1] * (bins[-1][1] - 1):
            raise ValueError("Incomplete stock-pair grid")
        total = sum(
            tile["correlation"] * tile["distinct_ordered_pairs"] for tile in rows
        )
        panels.append(
            {
                "label": label,
                "first": rows[0]["first"],
                "last": rows[0]["last"],
                "mean": round(total / count, 7),
                "values": [round(tile["correlation"], 6) for tile in rows],
            }
        )
    chart = {
        "kind": "stock-correlations",
        "edges": [0, *[end for _, end, _ in order]],
        "groups": [i for i in range(1, len(order)) if order[i][2] != order[i - 1][2]],
        "panels": panels,
    }
    payload = {"version": 1, "charts": {"correlations": chart}}
    destination.write_text(
        json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    export(args.source, args.destination)
