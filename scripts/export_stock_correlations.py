"""Pack one anonymous matrix-YYYY.csv per year from residual_matrix_blocks.run.

Use the saved formation dates in cluster-persistence.csv, 20 names per bin
and 252 sessions per window. Each input must pass the study's pair checks.
"""

import argparse
import json
from itertools import pairwise
from pathlib import Path

import polars as pl


def pack_year(source: Path, year: int) -> dict:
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
        if any(
            (row["first"], row["last"]) != (rows[0]["first"], rows[0]["last"])
            for row in rows
        ):
            raise ValueError(f"{period} has inconsistent dates")
        if period == "formation" and int(rows[0]["last"][:4]) != year:
            raise ValueError("Formation date disagrees with the file name")
        count = sum(tile["distinct_ordered_pairs"] for tile in rows)
        if count != bins[-1][1] * (bins[-1][1] - 1):
            raise ValueError("Incomplete stock-pair grid")
        total = sum(
            tile["correlation"] * tile["distinct_ordered_pairs"] for tile in rows
        )
        within = [tile for tile in rows if tile["row_group"] == tile["col_group"]]
        within_count = sum(tile["distinct_ordered_pairs"] for tile in within)
        within_total = sum(
            tile["correlation"] * tile["distinct_ordered_pairs"] for tile in within
        )
        outside_mean = (total - within_total) / (count - within_count)
        values = [round(tile["correlation"], 6) for tile in rows]
        size = len(bins)
        triangle = []
        for i in range(size):
            for j in range(i + 1):
                value = values[i * size + j]
                if value != values[j * size + i] or not -1 <= value <= 1:
                    raise ValueError(f"Invalid symmetric tile at {i}, {j}")
                triangle.append(value)
        panels.append(
            {
                "label": label,
                "first": rows[0]["first"],
                "last": rows[0]["last"],
                "mean": round(total / count, 7),
                "gap": round(within_total / within_count - outside_mean, 7),
                "triangle": triangle,
            }
        )
    return {
        "year": year,
        "edges": [0, *[end for _, end, _ in order]],
        "groups": [i for i in range(1, len(order)) if order[i][2] != order[i - 1][2]],
        "panels": panels,
    }


def export(source: Path, destination: Path) -> None:
    years = [
        pack_year(path, int(path.stem.removeprefix("matrix-")))
        for path in sorted(source.glob("matrix-????.csv"))
    ]
    if not years or any(b["year"] != a["year"] + 1 for a, b in pairwise(years)):
        raise ValueError("Expected consecutive matrix-YYYY.csv inputs")
    example = 2021
    if not any(year["year"] == example for year in years):
        raise ValueError(f"Missing article example for {example}")
    chart = {
        "kind": "stock-correlations",
        "years": years,
        "example": example,
        "limit": 0.4,
        "colors": {
            "light": [
                "#b5391e",
                "#eb6241",
                "#fb8960",
                "#ffc9ae",
                "#faf9f7",
                "#bdd7ff",
                "#78a9fc",
                "#3e79df",
                "#104ba9",
            ],
            "dark": [
                "#ffb18e",
                "#f5895e",
                "#d3603a",
                "#823e30",
                "#161921",
                "#273f77",
                "#366ad0",
                "#669af9",
                "#afceff",
            ],
        },
    }
    payload = {"version": 1, "charts": {"correlations": chart}}
    destination.write_text(
        json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory of anonymous annual tiles")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    export(args.source, args.destination)
