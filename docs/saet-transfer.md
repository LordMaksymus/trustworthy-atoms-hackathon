# Transfer check on a Nion UltraSTEM 100

Tian et al. provide two separate Re-doped MoS₂ areas with 13 ADF-STEM tilt projections each, recorded at 60 kV on a Nion UltraSTEM 100. These areas are new to this project. They differ in material and acquisition from the FEI Titan SrTiO₃ and Sm-BFO validation. The same area contributes all projections within a series. [Acquisition and processing](https://www.physics.ucla.edu/research/imaging/Publications/pdf/sAET_2020.pdf) · [Data files](https://www.physics.ucla.edu/research/imaging/sAET/)

The comparison evaluates the published raw projections against approximate bright-column coordinates extracted from the corresponding author-denoised and deblurred projections. This processed-image reference shares the underlying measurement and can miss weak columns or reflect alterations introduced by processing. The downloaded files do not provide full independent 2D annotations for both fields. We use 0.03434 nm/pixel as the nominal sampling from the authors’ dataset-A MATLAB refinement script and also apply that scale to the second archive series. The 2 px match tolerance is defined in native pixels. We drop the raw stack’s additional fourteenth entry, align dimensions by trimming one raw pixel from each edge, and require central smoothed raw/processed correlation above 0.90. A fixed central 240×240 region and the usual 4 px boundary exclusion define the scored area.

Series 1 is development. Series 2 is held out as a whole. The published files and development split are pinned before scoring. The proposed material-specific change uses a hexagonal one-visible-column lattice with repeat 0.316 nm and a detector minimum peak separation of 0.16 nm. It keeps the existing 0.75–1.15 occupancy band and 5% cap on peaks within 0.19 nm of a neighbor. The holdout result measures that corrected configuration as a whole, including its effect on the detected coordinates.

```sh
PYTHONPATH=src python -m atoms_challenge.saet_transfer --source-dir data/raw/saet \
  --cohort 2 --correction results/saet-correction.json --out outputs/saet-holdout
```
