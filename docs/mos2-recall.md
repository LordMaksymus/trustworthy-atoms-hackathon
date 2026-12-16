# Recovering diagonal atomic columns in MoS₂

On sAET series 2, projection 8, the earlier MoS₂ detector missed 273 of 828 processed-image reference columns. Its 0.16 nm separation rounded to five pixels. The initial local-maximum scan used an 11×11 square, so strong peaks suppressed weaker diagonal neighbors even when the Euclidean separation exceeded five pixels. Holding smoothing, background subtraction and the five-pixel spacing fixed while reducing the candidate radius from five to three recovered 264 matched points, with one additional false detection. Using 0.040 nm smoothing with that geometry reduced false detections to three, with ten missed columns in the old projection. The established detector retains its default window.

The experimental two-scale path independently generates candidates with 0.028 and 0.040 nm smoothing. It finds one-to-one correspondences within one native pixel, then averages the agreed coordinates. The maximum-window half width is the largest integer no greater than the minimum Euclidean separation divided by √2, with a radius of at least one pixel. The final Euclidean separation test remains in force in each candidate pass.

## Experimental validation

The external archive contains experimental ADF-STEM V:MoS₂ on a Nion MACSTEM at 60 kV. We use the authors’ exported model-generated `All coordinates` as an independent scoring reference in the sense that it was produced by a separate detection pipeline. It can contain missing or misplaced labels. There was no manual adjudication. Exported coordinates are row and column in the label grid. Convert them to native ADF x,y using the ratio of the two published pixel scales and check their stated origins. The four-pixel image exclusion and two-pixel matching radius are fixed. Views from the same experiment are dependent. [Archive](https://zenodo.org/records/10798656) · [Acquisition and annotation method](https://pmc.ncbi.nlm.nih.gov/articles/PMC466940/)

The single-scale geometry variant was frozen before the low-loss panel was scored. It increased recall there and also increased unmatched predictions. The low-loss experiments then served as development for the two-scale rule. The rule was committed before scoring the separate core-loss archive. Both archives are pinned to their published MD5 sums.

```sh
PYTHONPATH=src python -m atoms_challenge.mos2_recall \
  --archive data/raw/MoS2-V-AE-defects_coreloss.zip --out outputs/mos2-geometry-holdout
```

## Results

| Panel and method | Matched | Unmatched predictions | Missed references | Recall |
| --- | ---: | ---: | ---: | ---: |
| sAET projection 8, previous | 555 | 6 | 273 | 67.03% |
| sAET projection 8, geometry | 818 | 3 | 10 | 98.79% |
| sAET projection 8, two scales | 812 | 3 | 16 | 98.07% |
| Low-loss development, previous | 9,641 | 880 | 12,910 | 42.75% |
| Low-loss development, geometry | 10,397 | 1,345 | 12,154 | 46.10% |
| Low-loss development, two scales | 10,261 | 853 | 12,290 | 45.50% |
| Core-loss holdout, previous | 30,577 | 2,157 | 37,117 | 45.17% |
| Core-loss holdout, geometry | 32,699 | 2,068 | 34,995 | 48.30% |
| Core-loss holdout, two scales | 30,777 | 1,534 | 36,917 | 45.46% |

The holdout contains 68 labelled views across eight experiments. Array slices without matching metadata are padding and excluded. Both revised methods improve pooled holdout recall and reduce unmatched predictions. The two-scale method is the conservative MoS₂ candidate: it reduces unmatched predictions in all eight held-out experiments, with increases on two individual views. The geometry variant improves the number of matches in each experiment and increases unmatched predictions in two experiments. Its development-panel unmatched count also rises. The two-scale method's higher pooled recall coexists with lower recall in five holdout experiments. Results bound what can be claimed from this reference and do not establish a per-frame guarantee.

## Strong contrast on three rings

Of the 227 candidates accepted by the original screen and rejected by the
balanced screen, 210 matched a released reference coordinate with unrestricted
interior recovery. Among those 210, 157 exceeded 130° while meeting both the
nearest-anchor and outer-ring thresholds, 23 missed only the distance threshold
among these three checks, six missed only the outer contrast threshold, 17
missed both angle and distance, and seven missed both angle and outer contrast.
The candidate-level audit is in
[mos2-contrast-rejected-candidates.csv](../results/mos2-contrast-rejected-candidates.csv).
Its match flag is from the unrestricted run. Final metrics use a fresh one-to-one
assignment for each method and image.

The optional contrast branch retains the original geometric limits, including
the 135° maximum angle and 0.015 nm maximum neighbor-distance standard deviation.
It requires normalized contrasts of at least 0.50, 0.28 and 0.05 at radii of
0.065, 0.09 and 0.115 nm, respectively, and at least 0.147 nm to the nearest
anchor. The thresholds were selected on the 68 previously seen core-loss frames.
On those frames, matched predictions rose from 31,236 to 31,252 across 13 frames.
The unmatched count remained 1,477 overall and was unchanged on every frame.
Of the 210 matching candidates, 194 remain excluded. The released coordinates
are model-generated and can miss or misplace real columns.

For a separate frozen check, experimental panels d and e from the
[Hong et al. ADF-STEM figure](https://commons.wikimedia.org/wiki/File:MoS2_antisites.jpg)
were scored with visible centers transcribed before running the detector. Other
panels from the publication had already been used. Both rules scored 25 matches,
zero unmatched predictions and 18 misses. These two crops supplied no evidence
of transferred recall gain, and the visual transcription has no expert
adjudication. The open [Javed et al. archive](https://doi.org/10.5281/zenodo.19482837)
provides real ADF-STEM TIFFs and pore measurements. The published annotation
description covers pore measurements and does not establish a complete
column-by-column reference. No suitable public expert reference was verified.

```bash
PYTHONPATH=src python -m atoms_challenge.mos2_recall --contrast-screen \
  --archive /path/to/coreloss.zip --out outputs/mos2-contrast-core
PYTHONPATH=src python -m atoms_challenge.mos2_visual --contrast-screen \
  --figure /path/to/MoS2_antisites.jpg --annotations results/mos2-antisites-de-visual.json \
  --out outputs/mos2-contrast-fresh
```
