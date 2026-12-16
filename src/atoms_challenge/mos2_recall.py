"""Evaluate geometry-aware peak finding against separately published MoS2 labels."""

import argparse
from hashlib import md5
import io
import json
import re
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree

from .metrics import localization_metrics, match_coordinates, pooled
from .run import write_csv
from .saet_transfer import PIXEL_NM, project_views
from .smbfo_rescue import interior
from .wei_grouped import detector

PREVIOUS = (.028, .16, .18, True)
REVISED = (.04, .16, .18, True)
EXPERIMENTS = ("036", "040", "041")
ARCHIVE_GROUPS = {
    "caa7634e5b533a7caf2d312e6fea5eaf": EXPERIMENTS,
    "f36c6939959546df2d57ba96e5078b33": None,
}


def convert_coordinates(records, source_scale, image_scale):
    points = np.asarray(records, dtype=float).reshape(-1, 3)
    if not np.isfinite(points).all() or source_scale <= 0 or image_scale <= 0:
        raise ValueError("Invalid annotation coordinates or pixel calibration.")
    return points[:, [1, 0]] * (source_scale / image_scale)


def external_views(path):
    digest = md5(Path(path).read_bytes()).hexdigest()
    if digest not in ARCHIVE_GROUPS:
        raise ValueError("External archive differs from the published release.")
    with ZipFile(path) as archive:
        groups = ARCHIVE_GROUPS[digest]
        if groups is None:
            prefix_by_group = {match[2]: match[1] for name in archive.namelist()
                               if (match := re.fullmatch(r"(Exports AE EELS/Exp-(\d+))-ADF-stack.ndata1", name))}
            if not prefix_by_group or set(prefix_by_group) & set(EXPERIMENTS):
                raise ValueError("Held-out archive has no groups or overlaps the development group IDs.")
        else:
            prefix_by_group = {group: f"exports/Exp-{group}" for group in groups}
        for group, prefix in sorted(prefix_by_group.items()):
            with ZipFile(io.BytesIO(archive.read(f"{prefix}-ADF-stack.ndata1"))) as adf:
                images = np.load(io.BytesIO(adf.read("data.npy")), allow_pickle=False)
                image_meta = json.loads(adf.read("metadata.json"))
            with ZipFile(io.BytesIO(archive.read(f"{prefix}-Label-stack.ndata1"))) as labels:
                label_meta = json.loads(labels.read("metadata.json"))
            image_scale, source_scale = (m["spatial_calibrations"][-2:] for m in (image_meta, label_meta))
            for axes in (image_scale, source_scale):
                if axes[0] != axes[1] or axes[0]["units"] != "nm":
                    raise ValueError("Unexpected spatial calibration.")
            if image_scale[0]["offset"] != source_scale[0]["offset"]:
                raise ValueError("Image and label origins differ.")
            labelled = label_meta["metadata"]
            if set(labelled) != set(image_meta["metadata"]) or any(int(i) >= len(images) for i in labelled):
                raise ValueError("Image and label frame indices differ.")
            for key in sorted(labelled, key=int):
                frame = int(key)
                image = images[frame]
                classes = labelled[key]["All coordinates"]
                points = convert_coordinates([point for coordinates in classes.values() for point in coordinates],
                                             source_scale[0]["scale"], image_scale[0]["scale"])
                yield f"Exp-{group}-{frame}", image, interior(points, image.shape), image_scale[0]["scale"]


def supported_additions(anchors, candidates, pixel_nm):
    """Return observed peaks bracketed by at least three established columns."""
    if len(anchors) < 3 or not len(candidates):
        return np.empty((0, 2))
    tree = cKDTree(anchors)
    nearest = tree.query(candidates)[0] * pixel_nm
    neighbors = tree.query_ball_point(candidates, .24 / pixel_nm)
    added = []
    for point, distance, indices in zip(candidates, nearest, neighbors, strict=True):
        if distance < .145 or len(indices) < 3:
            continue
        arms = anchors[indices] - point
        angles = np.sort(np.arctan2(arms[:, 1], arms[:, 0]))
        if np.max(np.diff(np.r_[angles, angles[0] + 2 * np.pi])) <= np.deg2rad(165):
            added.append(point)
    return np.asarray(added, dtype=float).reshape(-1, 2)


def weak_peak_repair(anchors, candidates, corroborated, shape, pixel_nm):
    """Keep finer peaks near the border after independent scale corroboration."""
    if len(anchors) < 2 or not len(candidates):
        return np.empty((0, 2))
    nearby = cKDTree(anchors)
    pairs, _ = match_coordinates(candidates, corroborated, tolerance=1.5)
    candidates = candidates[pairs[:, 0]]
    distances = nearby.query(candidates)[0] * pixel_nm
    additions = []
    for point, distance in zip(candidates, distances, strict=True):
        edge = np.min(np.r_[point - 4, np.asarray(shape[::-1]) - 4 - point])
        if distance < .145 or edge * pixel_nm >= .10:
            continue
        arms = anchors[nearby.query_ball_point(point, .21 / pixel_nm)] - point
        if len(arms) == 2 and np.dot(*arms) < 0:
            additions.append(point)
    return interior(np.asarray(additions).reshape(-1, 2), shape)


def run(views, output, *, anchor=False, weak_repair=False):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for identity, image, truth, pixel_nm in views:
        old = detector(image, pixel_nm, PREVIOUS)
        fine = detector(image, pixel_nm, PREVIOUS, euclidean_candidates=True)
        coarse = detector(image, pixel_nm, REVISED, euclidean_candidates=True)
        fine, coarse = (interior(points, image.shape) for points in (fine, coarse))
        pairs, _ = match_coordinates(fine, coarse, tolerance=1.)
        agree = (fine[pairs[:, 0]] + coarse[pairs[:, 1]]) / 2
        methods = [("hexagonal", old), ("geometry", coarse), ("consensus", agree)]
        if anchor:
            retained = coarse[pairs[:, 1]]
            methods.append(("coarse_anchor", retained))
            weak = [
                interior(detector(image, pixel_nm, (sigma, .16, .18, True),
                                  euclidean_candidates=True), image.shape)
                for sigma in (.022, .034)
            ]
            pairs, _ = match_coordinates(*weak, tolerance=.75)
            candidates = weak[1][pairs[:, 1]]
            added = supported_additions(retained, candidates, pixel_nm)
            repaired = np.vstack((retained, added))
            methods.append(("local_repair", repaired))
            if weak_repair:
                fine_candidates = interior(detector(image, pixel_nm, (.012, .16, .18, True),
                                                    euclidean_candidates=True), image.shape)
                extra = weak_peak_repair(repaired, fine_candidates, weak[0], image.shape, pixel_nm)
                methods.append(("weak_repair", np.vstack((repaired, extra))))
        for name, points in methods:
            records.append({
                "image_id": identity, "method": name,
                **localization_metrics(interior(points, image.shape), truth, pixel_size_nm=pixel_nm),
            })
    write_csv(output / "frames.csv", records)
    write_csv(output / "summary.csv", [
        {"method": method, **pooled([row for row in records if row["method"] == method])}
        for method in dict.fromkeys(row["method"] for row in records)
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive")
    source.add_argument("--saet-dir")
    parser.add_argument("--out", required=True)
    parser.add_argument("--anchor", action="store_true")
    parser.add_argument("--weak-repair", action="store_true")
    args = parser.parse_args()
    if args.archive:
        views = external_views(args.archive)
    else:
        checksums = {name: digest for digest, name in
                     (line.split() for line in Path("results/saet-source.sha256").read_text().splitlines())}
        views = ((str(frame), image, truth, PIXEL_NM)
                 for frame, image, truth in project_views(args.saet_dir, 2, checksums))
    run(views, args.out, anchor=args.anchor or args.weak_repair, weak_repair=args.weak_repair)


if __name__ == "__main__":
    main()
