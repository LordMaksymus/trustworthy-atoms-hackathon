# Spatial confidence for projected perovskite columns

The three missed FEI Titan failures `wei-0000`, `wei-0001` and `wei-0002` share a reference group. Their estimated occupancy was 0.923, 0.949 and 1.060. The count was plausible despite 212, 298 and 464 unmatched detections and 130, 196 and 274 missed columns. The fractions of detections with a nearest neighbor below 0.19 nm were 10.3%, 16.3% and 34.6%. V5 checked this geometry only when rerunning the detector in sparse crops. All three used the primary detector and bypassed that check.

V6 retains the calibrated 0.75–1.15 occupancy band and checks the same 0.19 nm spacing on both detector paths. A base detection is sent to review if more than 5% of its peaks have a neighbor within that distance. The 5% tolerance was chosen on existing data to sit above ordinary base variation while rejecting the three diagnosed failures. The more permissive rescue detector retains its earlier 2% limit. No prediction coordinates are moved. This criterion applies to projected perovskite cation lattices with calibrated scale.

## Fixed external protocol

Three previously unscored Sm-BFO fields from different compositions were selected before evaluation. Sm_0_0, Sm_7_4 and Sm_13_1 are pinned by published MD5 sums. The protocol uses the same sixteen 256-pixel crops per field, four-pixel boundary exclusion, two-pixel matching tolerance and success criterion F1 ≥ 0.8. Crops share field-level dependencies. The archive comprises real HAADF-STEM with author-fitted cation coordinates. Fitted coordinates define the labeled crop region and are used for evaluation.

Sources: [experimental Sm-BFO fields](https://zenodo.org/records/4555979), [acquisition and reference method](https://www.nature.com/articles/s41524-021-00613-6), and [Wei instrument and benchmark](https://arxiv.org/abs/2207.10173).

```sh
PYTHONPATH=src python -m atoms_challenge.smbfo_rescue --source smbfo-v6 \
  --policy results/confidence-v6-spacing.json --source-dir data/raw/smbfo-v6 \
  --out outputs/confidence-v6-unseen
```

## Replay of the diagnosed failures

| FEI Titan view | Peaks with close neighbors | Of these, unmatched to reference | F1 | V6 decision |
| --- | ---: | ---: | ---: | --- |
| wei-0000 | 75 | 52 | 0.751 | Review |
| wei-0001 | 122 | 93 | 0.646 | Review |
| wei-0002 | 290 | 222 | 0.503 | Review |

The reference is the same across these views and has zero columns with a neighbor below 0.19 nm. The increasingly crowded detections were mostly unmatched. Occupancy stayed plausible because false detections offset missing columns. On all 37 FEI Titan replay views, V6 retained all 26 successful results and routed all 11 failures to review. V5 had accepted those 26 successes and three failures. On the 48 previously evaluated Sm-BFO crops, decisions were identical to V5, with 42 successful results accepted and two failures routed to review. These replays were development checks.

## Scope of the extension

The initial held-out panel contained 48 crops, with six base-detector failures. Weak-column recovery corrected all six, leaving no selected-detector failures for testing the spatial veto in this panel. Its results are retained. The next panel keeps the frozen V6 policy and adds two previously unscored acquisitions, Sm_0_2 and Sm_7_3. It tests a prescribed 6×6 interior grid on each to sample more of the labeled acquisition, including areas nearer its edges. The extension records its field hashes and grid separately from the scoring policy. The cutoff and thresholds are identical across both panels.
