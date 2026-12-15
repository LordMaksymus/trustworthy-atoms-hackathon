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
