import csv
import json

from atoms_challenge.cli import main


def test_offline_submission_exports_complete_rescorable_predictions(tmp_path):
    dataset = tmp_path / "demo"
    output = tmp_path / "submission"
    main(["demo", "--out", str(dataset)])
    main(["submission", "--data", str(dataset), "--out", str(output)])
    with (dataset / "manifest.csv").open() as stream:
        images = {row["image_id"] for row in csv.DictReader(stream) if row["split"] == "test"}
    with (output / "predictions.csv").open() as stream:
        assert {row["image_id"] for row in csv.DictReader(stream)} == images
    refined = json.loads((output / "refined" / "summary.json").read_text())
    assert refined["methods"]["raw_refined"]["all_images"]["n_images"] == len(images)
    for artifact in ("worst_refined_image.png", "baseline/predictions.csv", "refined/selective.csv",
                     "stress/risk_coverage.csv", "paired_columns.csv"):
        assert (output / artifact).stat().st_size > 0
    report = (output / "index.html").read_text()
    assert "NON-SCIENTIFIC DEMO FIXTURE" in report
    assert "Raw" in report and "refined/selective.csv" in report
