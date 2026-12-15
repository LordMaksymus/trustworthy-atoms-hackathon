import numpy as np
import pytest

from atoms_challenge.audit import (
    QUALITY_FEATURES,
    crossfit_quality,
    quality_matrix,
    risk_table,
    score_quality,
    train_for_transfer,
)


def test_crossfit_excludes_all_labels_from_scored_scene():
    rows = [
        {
            **dict.fromkeys(QUALITY_FEATURES, value),
            "group_id": scene,
            "f1": value,
            "gaussian_f1": 1 - value,
        }
        for scene, values in (("a", (0.3, 0.5)), ("b", (0.1, 0.8)), ("c", (0.2, 0.9)))
        for value in values
    ]
    objectives = ("f1", "gaussian_f1")
    original = crossfit_quality(rows, objectives)
    for row in rows[:2]:
        row.update(f1=1.0, gaussian_f1=0.0)
    updated = crossfit_quality(rows, objectives)

    np.testing.assert_allclose(original[:2], updated[:2])
    assert not np.allclose(original[2:], updated[2:])


def test_risk_table_compares_rankings_at_identical_coverage():
    rows = [
        {"image_id": "pass", "f1": 0.8, "agreement": 1, "prominence": 0},
        {"image_id": "fail", "f1": 0.79, "agreement": 0, "prominence": 1},
    ]
    agreement, prominence, random = risk_table(rows)[:3]
    assert [row["accepted"] for row in (agreement, prominence, random)] == [1, 1, 1]
    assert [row["accepted_failures"] for row in (agreement, prominence, random)] == [0, 1, 0.5]


def test_transfer_scores_unlabeled_scenes_and_rejects_overlap():
    training = [
        {**dict.fromkeys(QUALITY_FEATURES, str(value)),
         "group_id": group, "f1": str(value), "gaussian_f1": str(1 - value)}
        for group, value in (("train-a", 0.3), ("train-b", 0.7))
    ]
    evaluation = [{**dict.fromkeys(QUALITY_FEATURES, 0.6), "group_id": "unseen"}]
    scores, model = train_for_transfer(training, evaluation)
    assert scores.shape == (1, 2)
    np.testing.assert_allclose(scores, score_quality(quality_matrix(evaluation), model))
    evaluation[0]["group_id"] = "train-b"
    with pytest.raises(ValueError, match="overlapping"):
        train_for_transfer(training, evaluation)
