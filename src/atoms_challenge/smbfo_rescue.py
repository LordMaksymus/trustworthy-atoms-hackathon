"""Rescue weak-column detections and evaluate a locked occupancy policy."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from .confidence_blind import NEW_BFO, views_bfo
from .data import read_manifest, read_sample
from .failure_audit import CANDIDATES
from .metrics import localization_metrics, pooled
from .run import write_csv
from .smbfo_occupancy import acceptance_score
from .smbfo_transfer import BORDER
from .wei_confidence import error_at_threshold
from .wei_grouped import detector
from .wei_transfer import check_wei_metadata


def interior(points, shape):
    points = np.asarray(points).reshape(-1, 2)
    return points[((points >= BORDER) & (points < np.asarray(shape[::-1]) - BORDER)).all(axis=1)]


def close_fraction(points, pixel_nm, distance_nm):
    if len(points) < 2:
        return 0.
    distances = cKDTree(points).query(points, k=2)[0][:, 1]
    return float(np.mean(distances * pixel_nm < distance_nm))


def evaluate_crop(image, pixel_nm, policy):
    if not np.isfinite(pixel_nm) or pixel_nm <= 0 or min(image.shape) <= 2 * BORDER:
        raise ValueError("A calibrated image with a nonempty interior is required.")
    area_nm2 = np.prod(np.asarray(image.shape) - 2 * BORDER) * pixel_nm**2
    expected = 2 * area_nm2 / policy["lattice_nm"]**2

    def detect(settings):
        return interior(detector(image, pixel_nm, settings), image.shape)

    base = detect(policy["base_detector"])
    base_occupancy = len(base) / expected
    base_score = acceptance_score(base_occupancy, policy["maximum_occupancy"])
    rescued = base_occupancy < policy["minimum_occupancy"]
    points = detect(policy["rescue_detector"]) if rescued else base
    fraction = len(points) / expected
    clustered = close_fraction(points, pixel_nm, policy["minimum_spacing_nm"])
    score = acceptance_score(fraction, policy["maximum_occupancy"])
    if rescued and clustered > policy["maximum_close_fraction"]:
        score = 0.
    return base, points, base_score, score, base_occupancy, fraction, clustered, rescued


def wei_views(directory, material):
    source = check_wei_metadata(directory)["records"]
    for row in read_manifest(directory, "test"):
        if source[row["image_id"]]["material"] == material:
            image, truth = read_sample(directory, row)
            yield row["image_id"], row["group_id"], image, truth, float(row["pixel_size_nm"])


def run(views, policy, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for identity, group, image, truth, pixel_nm in views:
        base, selected, base_score, score, base_occupancy, fraction, clustered, rescued = (
            evaluate_crop(image, pixel_nm, policy)
        )
        reference = interior(truth, image.shape)
        original = localization_metrics(base, reference, pixel_size_nm=pixel_nm)
        revised = localization_metrics(selected, reference, pixel_size_nm=pixel_nm) if rescued else original
        for method, value, ratio, metrics in (
            ("v4", base_score, base_occupancy, original),
            ("v5", score, fraction, revised),
        ):
            records.append({
                "image_id": identity, "group_id": group, "method": method,
                "score": value, "rescued": rescued and method == "v5",
                "occupancy": ratio,
                "close_fraction": clustered if method == "v5" else None,
                **metrics, "base_f1": original["f1"],
            })
    summaries = []
    cutoff = policy["minimum_occupancy"]
    for name in ("v4", "v5"):
        chosen = [r for r in records if r["method"] == name]
        summaries.append({
            "method": name, **error_at_threshold(chosen, cutoff),
            "successful_rejected": sum(r["f1"] >= .8 and r["score"] < cutoff for r in chosen),
            "failed_rejected": sum(r["f1"] < .8 and r["score"] < cutoff for r in chosen),
            "accepted_on_original_failures": sum(r["base_f1"] < .8 and r["score"] >= cutoff for r in chosen),
            "pooled_f1": pooled(chosen)["f1"],
        })
    write_csv(output / "frames.csv", records)
    write_csv(output / "threshold.csv", summaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--source", choices=("smbfo-v3", "smbfo-v4", "wei"), required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    policy = json.loads(Path("results/confidence-v5-rescue.json").read_text())
    if list(CANDIDATES["previous"]) != policy["base_detector"]:
        raise ValueError("Frozen base settings differ from the detector configuration.")
    sources = {"smbfo-v3": NEW_BFO,
               "smbfo-v4": json.loads(Path("results/confidence-v4-smbfo.json").read_text())["external_fields"]}
    views = (wei_views(args.source_dir, policy["external_material"]) if args.source == "wei"
             else views_bfo(args.source_dir, sources[args.source]))
    run(views, policy, args.out)


if __name__ == "__main__":
    main()
