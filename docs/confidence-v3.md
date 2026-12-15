# Confidence transfer to experimental STEM

The detector and two-pixel matching tolerance are fixed. A crop is successful when its localization F1 is at least 0.8. Both predictions and references use a four-pixel exclusion band. Confidence is a review score, with no probability-calibration guarantee.

Development used the audited Wei experimental snapshot and only the previously examined Sm-BFO acquisitions `Sm_0_1` and `Sm_20_0`. The adaptation clips standardized features symmetrically at ±1.5 and uses fitted Sm-BFO reference columns as training anchors. Each Sm-BFO field has half the training weight of a Wei reference group. Wei checks exclude the held-out material family and shared reference groups. The old Sm-BFO fields are evaluated by holding out one full field at a time. Candidate selection prioritizes meeting the Wei empirical failure budget of 10% with at least 15 accepted crops. The previous Wei policy is retained for comparison.

## External data protocol

- [Ghosh et al., Sm-BFO experimental archive](https://zenodo.org/records/4555979). Two new acquisitions from the same publication, `Sm_7_2` and `Sm_13_0`, use the authors’ fitted atomic-column coordinates. The four HDF5 files are verified against the archive’s MD5 checksums. There are 16 prescribed 256-pixel crops at interior grid points on each field. Crops can share acquisition conditions and do not count as independent acquisitions.
- [Ziatdinov et al., graphene archive](https://zenodo.org/records/4279127) and [acquisition and annotation method](https://pmc.ncbi.nlm.nih.gov/articles/PMC11426202/). The separate graphene/Si experiment uses a Nion UltraSTEM 200. Frames 0, 7, 14, 21, 28, 35, 42 and 49 were specified before evaluation. Each frame contributes four quadrants with no image resampling. References are connected-component centroids from published C/Si/background model maps, using the most probable class at each pixel. This measures agreement with model-generated references across one movie. It does not establish accuracy against independently adjudicated atom coordinates. The selected slices were downloaded with validated HTTP byte ranges and are pinned by SHA-256.

From the repository root, place the named Ghosh HDF5 pairs in `data/raw/smbfo-new` and run the following with the project's `wei` extra installed.

```sh
PYTHONPATH=src python -m atoms_challenge.confidence_blind --format smbfo \
  --source-dir data/raw/smbfo-new --artifact results/confidence-v3.json \
  --out outputs/confidence-v3-smbfo
PYTHONPATH=src python -m atoms_challenge.confidence_blind --format graphene \
  --source-dir data/raw/graphene-blind --fetch-graphene \
  --artifact results/confidence-v3.json --out outputs/confidence-v3-graphene
```
