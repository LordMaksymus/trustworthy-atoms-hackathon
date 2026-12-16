# Follow-up on microscope transfer and MoS₂ misses

## Nion UltraSTEM 100

The earlier hexagonal detector used a square maximum-filter window. The
new comparison holds the lattice repeat, occupancy band and crowding cap
fixed, switches to the geometry-aware peak finder, and scores the
0.040 nm smoothing branch. A separate experimental review policy also
requires at least 0.80 agreement with the 0.028 nm branch. Agreement is
the Dice fraction of one-to-one matches within 0.040 nm, computed from the
images alone. No target-series annotations were used to adjust these
settings in this run. Both sAET series were previously used in this
project, and the published processed-image references are approximate.
The projections within a series are dependent.

| Set | Method | Pooled F1 | Accepted successes | Accepted failures |
| --- | --- | ---: | ---: | ---: |
| Nion series 1, 13 originals | Earlier hexagonal | 0.920 | 11 | 0 |
| Nion series 1, 13 originals | Geometry with occupancy | 0.986 | 10 | 0 |
| Nion series 2, 13 originals | Earlier hexagonal | 0.911 | 11 | 1 |
| Nion series 2, 13 originals | Geometry with occupancy | 0.984 | 11 | 0 |
| Nion series 2, originals and stress, 117 views | Geometry with occupancy | 0.892 | 69 | 1 |
| Nion series 2, originals and stress, 117 views | Geometry with occupancy and agreement | 0.892 | 69 | 1 |

On series 2 originals, the earlier and geometry-aware detectors accept 12 and 11 projections,
respectively. The geometry-aware detector reduces missed references from
1,602 to 164 while increasing unmatched detections from 97 to 165. None of
the 13 original projections fail with the geometry-aware detector, so this
panel supports transfer of the detector and does not establish a failure
rejection rate for the threshold. In the stress replay, one of 70 accepted
views fails, and the 0.80 agreement gate adds no rejection on either series.
Keep the gate experimental. The noise, stripe and blur variants are derived
from the same source projections, which limits the independence of this
test. [Source and approximate references](saet-transfer.md)

```bash
PYTHONPATH=src python -m atoms_challenge.saet_transfer \
  --source-dir /path/to/saet --cohort 2 --correction results/saet-correction.json \
  --agreement-gate --stress --out outputs/saet-agreement-series2
```

## Subset of 97 remaining MoS₂ recoveries

The optional `--inner-ring-screen` adds a 0.065 nm ring rule requiring
normalized contrast at least 0.40, quartile-minus-mean ring spread at
most 0.08, nearest-anchor distance at least 0.15 nm, and wide-ring contrast
at least −0.10. The common geometry and sampling constraints still apply.
Thresholds were selected on the core-loss panel, and the other panels
were run without threshold changes.

| Evaluation | Matches before → after | Unmatched before → after |
| --- | ---: | ---: |
| Core-loss, 68 frames | 31,349 → 31,358 | 1,477 → 1,477 |
| Low-loss, 18 frames | 10,597 → 10,597 | 930 → 930 |
| Wu frame 1, two newly scored raw HAADF-STEM crops | 11 → 11 | 0 → 0 |

The core-loss gain covers eight frames. No frame accumulated unmatched
predictions. Of the 97 audited candidates, nine were recovered and 88
remain excluded. The Wu crops had two missed prominent centers with
either mode. They were transcribed before inference and are an incomplete
visual proxy. Frame 1 had not been scored, but frame 0 of the same acquisition
had been used previously. The Wu authors' hand-labeled sites are a classifier
support set. No fresh exhaustive expert annotation was verified. The Wei
benchmark with manually seeded positions and the ParticleLocSeg experimental
panel had already been used. [Wu data](https://github.com/zijiewu3/MoS_NW_AFC) ·
[Wei annotation method](https://arxiv.org/abs/2207.10173) ·
[Candidate audit](../results/mos2-inner-ring-candidate-audit.csv)

To reproduce the Wu comparison, use the Python example in
[the preceding MoS₂ report](mos2-recall.md), change the annotation file to
`results/mos2-wu-frame1-visual.json`, and pass `inner_ring_screen=True` to
`run`.

## Updated judge rating

**82/100**, up from [80/100](judge-audit.md). Localization and failure analysis
rises from 17 to 18 out of 20 for the reproduced Nion geometry improvement
and audited MoS₂ recovery. Confidence and transfer rises from 14 to 15 out
of 20 for the scoped Nion comparison and the explicit same-detector threshold
control. The three other categories remain at 23/25, 13/20 and 13/15.
The current evidence does not establish either a broadly transferable
threshold or a MoS₂ recall gain on fresh expert-labeled images.
