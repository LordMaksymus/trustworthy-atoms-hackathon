# Raw-seeded refinement on ParticleLocSeg

Download and prepare the experimental images using the data guide, then run:

```bash
python -m atoms_challenge.cli demo
python -m atoms_challenge.cli baseline --data data/prepared/experimental --out outputs/experimental
python -m atoms_challenge.stability --validation-data data/prepared/demo --test-data data/prepared/experimental --out outputs/stability-experimental
```

The refinement starts from the official raw detector. It replaces a raw
coordinate with the coordinate from Gaussian sigma 1 px when the two detections
match one-to-one within 1 px and refinement does not crowd another seed. The
coordinate count is preserved. The final score uses the official 2 px matching
radius. The method uses no external training data or models.

| Method | Detections matched / extra / missed | F1 | Mean matched error (px) |
|---|---:|---:|---:|
| Raw | 677 / 56 / 25 | 0.9436 | 0.4103 |
| Gaussian | 651 / 51 / 51 | 0.9274 | 0.2609 |
| Raw-seeded refinement | 677 / 56 / 25 | 0.9436 | 0.2808 |
| Gaussian tuned on the procedural demo | 437 / 36 / 265 | 0.7438 | 0.2137 |

These are exploratory results on the ten released experimental images. Detector
settings for the exploratory tuned Gaussian were selected on two procedural
demo scenes, which are a software fixture and are separate from the experimental
images. The tuned model's low localization error accompanies poor recall.
An independent experimental cohort is needed to confirm the refinement gain.

The confidence score summarizes how many raw detections have nearby Gaussian
counterparts and how far the counterparts moved. It measures agreement and has
not been calibrated as a probability. All ten refined images exceed the
official image-failure threshold of F1 0.8. Therefore the experimental run
cannot show whether confidence identifies failures at that threshold.
The report includes the coverage curves, and the worst-image figure marks
missed and extra detections relative to the approximate reference.

## Frozen readout audit

Run both checks with the same version of the readout:

```bash
python -m atoms_challenge.audit --data data/prepared/experimental --out outputs/audit-experimental
python -m atoms_challenge.audit --data data/prepared/experimental --out outputs/audit-stress --stress
```

On the ten original images, raw and refined coordinates match exactly the
same 677 reference columns at the 2 px tolerance. None enters or leaves the
matching set and 25 are missed by both. On those shared columns, mean error
drops from 0.4103 to 0.2808 px. The mean coordinate movement is 0.2445 px.
See the [per-image table](../results/experimental-paired-columns.csv).

The stress audit applies eight deterministic perturbations per original
image, in addition to the original view. It uses additive Gaussian noise,
row-wise offsets and blur, without moving the reference grid. The 90 views
represent ten source images and do not represent 90 independent acquisitions
or a calibrated STEM noise model. The refinement rule stays fixed.

At F1 < 0.8, 59 of 90 stress views fail. At 80% coverage the agreement score
and the raw detector's local prominence score both accept 41 failures out of
72 views (56.9%). Uniform random selection is expected to accept 47.2
failures (65.6%). At 50% coverage both scores accept 14 failures out of 45
views (31.1%). These results show value over random selection in this stress
test, without an observed advantage over prominence. The random row is an
exact expectation, not a draw. See the [coverage table](../results/stress-risk-coverage.csv).
