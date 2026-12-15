"""Audit frozen refinement under stress or on a prepared held-out dataset."""

import argparse
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from .baseline import predict
from .data import read_manifest, read_sample
from .metrics import localization_metrics
from .run import compare_columns, write_csv
from .stability import refine_raw


def stress_views(image, seed):
    """Produce deterministic perturbations while preserving the reference grid."""
    lo, hi = np.percentile(image, [1, 99])
    image = (image - lo) / max(hi - lo, 1e-12)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(image.shape)
    stripes = rng.standard_normal((image.shape[0], 1))
    yield "original", image
    for level in (0.1, 0.25, 0.5):
        yield f"noise-{level}", image + level * noise
        yield f"stripes-{level}", image + level * stripes
    for sigma in (1.0, 2.0):
        yield f"blur-{sigma}", gaussian_filter(image, sigma)


def risk_table(rows):
    """Report image failure risk relative to exact expected random selection."""
    total_failures = sum(row["f1"] < 0.8 for row in rows)
    result = []
    for target in (0.25, 0.5, 0.75, 0.8, 1.0):
        count = int(np.ceil(len(rows) * target))
        for ranking in ("agreement", "prominence", "random"):
            if ranking == "random":
                failed = count * total_failures / len(rows)
            else:
                ordered = sorted(rows, key=lambda row: (-row[ranking], row["image_id"]))
                failed = sum(row["f1"] < 0.8 for row in ordered[:count])
            result.append({
                "ranking": ranking, "target_coverage": target,
                "actual_coverage": count / len(rows), "accepted": count,
                "accepted_failures": failed, "accepted_failure_rate": failed / count,
                "total_failures": total_failures,
            })
    return result


def run(dataset, out, stress=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, columns = [], []
    for index, entry in enumerate(read_manifest(dataset, "test")):
        image, truth = read_sample(dataset, entry)
        views = stress_views(image, 118 + index) if stress else [("original", image)]
        for condition, view in views:
            raw = predict(view)
            refined, _, agreement = refine_raw(view)
            tags = {
                "image_id": f'{entry["image_id"]}:{condition}',
                "group_id": entry["group_id"],
                "condition": condition,
                "noise_level": entry["noise_level"],
            }
            rows.append({
                **tags, "agreement": agreement, "prominence": raw["image_confidence"],
                **localization_metrics(refined, truth),
            })
            paired = compare_columns(raw["xy"], refined, truth, 2.0)
            columns.append({**tags, **{
                key.replace("gaussian", "refined"): value
                for key, value in paired.items()
            }})
    write_csv(out / "frames.csv", rows)
    write_csv(out / "paired_columns.csv", columns)
    write_csv(out / "risk_coverage.csv", risk_table(rows))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    run(args.data, args.out, args.stress)
