"""Evaluate frozen readouts against a separately transcribed visual reference."""

import argparse
from hashlib import md5
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from .mos2_recall import run
from .smbfo_rescue import interior


def visual_views(archive_path, annotations):
    if md5(Path(archive_path).read_bytes()).hexdigest() != annotations["archive_md5"]:
        raise ValueError("Unexpected MoS2 source archive.")
    prefix = "atomic defect recognition code/monolayer/"
    with ZipFile(archive_path) as archive:
        image = np.asarray(Image.open(io.BytesIO(archive.read(prefix + "example.tif"))))
        mask = np.asarray(Image.open(io.BytesIO(archive.read(prefix + "real_mask_cut.png"))))
    for crop in annotations["crops"]:
        x, y = crop["center_xy"]
        size = crop["size"]
        left, top = x - size // 2, y - size // 2
        roi = np.s_[top:top + size, left:left + size]
        if image[roi].shape != (size, size) or not np.all(mask[roi] == 255):
            raise ValueError("Crop falls outside the author's clear region.")
        yield f"{x}-{y}", image[roi], interior(crop["xy"], (size, size)), annotations["pixel_nm"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--annotations", type=Path, default=Path("results/mos2-visual-crops.json"))
    parser.add_argument("--weak-repair", action="store_true")
    parser.add_argument("--interior-repair", action="store_true")
    parser.add_argument("--screen-interior", action="store_true")
    parser.add_argument("--strict-screen", action="store_true")
    args = parser.parse_args()
    annotations = json.loads(args.annotations.read_text())
    repair = args.interior_repair or args.screen_interior or args.strict_screen
    run(visual_views(args.archive, annotations), args.out, anchor=True,
        weak_repair=args.weak_repair or repair, interior_repair=repair,
        screen_interior=args.screen_interior or args.strict_screen,
        strict_screen=args.strict_screen)


if __name__ == "__main__":
    main()
