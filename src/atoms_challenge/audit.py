"""Audit frozen refinement under stress or on a prepared held-out dataset."""

import argparse
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from .baseline import predict
from .data import read_manifest, read_sample
from .metrics import localization_metrics, pooled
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


QUALITY_FEATURES = ("agreement", "prominence", "roughness", "directionality", "spacing_mad")


def quality_features(view, points):
    """Measure noise, directional artifacts and irregularity without labels."""
    dx = np.diff(view, axis=1)
    dy = np.diff(view, axis=0)
    x_energy = np.mean(dx**2) if dx.size else 0.0
    y_energy = np.mean(dy**2) if dy.size else 0.0
    lo, hi = np.percentile(view, [1, 99])
    if len(points) >= 2:
        nearest = cKDTree(points).query(points, k=2)[0][:, 1]
        median = np.median(nearest)
        spacing_mad = np.median(np.abs(nearest - median)) / max(median, 1e-12)
    else:
        spacing_mad = 0.0
    return {
        "roughness": np.sqrt(x_energy + y_energy) / max(hi - lo, 1e-12),
        "directionality": abs(x_energy - y_energy) / max(x_energy + y_energy, 1e-12),
        "spacing_mad": spacing_mad,
    }


def crossfit_quality(rows, target_keys=("f1",)):
    """Rank by F1 predicted without labels from any variant of the scored scene."""
    groups = np.array([row["group_id"] for row in rows])
    if len(set(groups)) < 2:
        raise ValueError("Cross-fitting needs at least two independent scene groups.")
    inputs = np.array([[row[key] for key in QUALITY_FEATURES] for row in rows])
    targets = np.array([[row[key] for key in target_keys] for row in rows])
    scores = np.empty_like(targets)
    for group in sorted(set(groups)):
        held_out = groups == group
        train = inputs[~held_out]
        mean = train.mean(axis=0)
        scale = train.std(axis=0)
        scale[scale < 1e-12] = 1
        design = (train - mean) / scale
        target = targets[~held_out]
        # A fixed ridge penalty stabilizes fits to few source scenes.
        weights = np.linalg.solve(
            design.T @ design + 5 * np.eye(len(QUALITY_FEATURES)),
            design.T @ (target - target.mean(axis=0)),
        )
        scores[held_out] = target.mean(axis=0) + (inputs[held_out] - mean) / scale @ weights
    return np.clip(scores, 0, 1)


def risk_table(rows):
    """Report image failure risk relative to exact expected random selection."""
    total_failures = sum(row["f1"] < 0.8 for row in rows)
    result = []
    rankings = ["agreement", "prominence", "random"]
    if all("crossfit_quality" in row for row in rows):
        rankings.insert(0, "crossfit_quality")
    for target in (0.25, 0.5, 0.75, 0.8, 1.0):
        count = int(np.ceil(len(rows) * target))
        for ranking in rankings:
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


def run(dataset, out, stress=False, crossfit=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, columns = [], []
    gaussian_metrics, coordinate_pairs = [], []
    for index, entry in enumerate(read_manifest(dataset, "test")):
        image, truth = read_sample(dataset, entry)
        views = stress_views(image, 118 + index) if stress else [("original", image)]
        for condition, view in views:
            raw = predict(view)
            refined, _, agreement = refine_raw(view)
            if crossfit:
                smoothed = predict(view, sigma=1.0)
                gaussian_metrics.append(localization_metrics(smoothed["xy"], truth))
                coordinate_pairs.append((refined, smoothed["xy"]))
            tags = {
                "image_id": f'{entry["image_id"]}:{condition}',
                "group_id": entry["group_id"],
                "condition": condition,
                "noise_level": entry["noise_level"],
            }
            rows.append({
                **tags, "agreement": agreement, "prominence": raw["image_confidence"],
                **quality_features(view, refined),
                **localization_metrics(refined, truth),
            })
            paired = compare_columns(raw["xy"], refined, truth, 2.0)
            columns.append({**tags, **{
                key.replace("gaussian", "refined"): value
                for key, value in paired.items()
            }})
    if crossfit:
        for row, gaussian in zip(rows, gaussian_metrics):
            row["gaussian_f1"] = gaussian["f1"]
        scores = crossfit_quality(rows, ("f1", "gaussian_f1"))
        selected, predictions = [], []
        for row, gaussian, coordinates, (refined_score, gaussian_score) in zip(
            rows, gaussian_metrics, coordinate_pairs, scores
        ):
            row["crossfit_quality"] = refined_score
            use_gaussian = gaussian_score > refined_score
            row["adaptive_method"] = "gaussian" if use_gaussian else "refined"
            confidence = max(refined_score, gaussian_score)
            selected.append({
                **row,
                **(gaussian if use_gaussian else {}),
                "crossfit_quality": confidence,
            })
            points = coordinates[int(use_gaussian)]
            prefix = {"image_id": row["image_id"], "image_confidence": confidence}
            predictions.extend(
                [dict(prefix, x=x, y=y, confidence="") for x, y in points]
                or [dict(prefix, x="", y="", confidence="")]
            )
        write_csv(out / "adaptive_predictions.csv", predictions)
        write_csv(out / "adaptive_frames.csv", selected)
        write_csv(out / "adaptive_risk_coverage.csv", risk_table(selected))
        write_csv(out / "detection_summary.csv", [
            {"method": name, **pooled(metrics)}
            for name, metrics in (
                ("refined", rows), ("gaussian", gaussian_metrics), ("adaptive", selected)
            )
        ])
    write_csv(out / "frames.csv", rows)
    write_csv(out / "paired_columns.csv", columns)
    write_csv(out / "risk_coverage.csv", risk_table(rows))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stress", action="store_true")
    parser.add_argument("--crossfit", action="store_true")
    args = parser.parse_args()
    run(args.data, args.out, args.stress, args.crossfit)
