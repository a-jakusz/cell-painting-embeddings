# Сell Painting Embeddings (GMUM - Interpretable Drug Discovery)

Comparing learned (CLOOME) and hand-crafted (CellProfiler) representations of
cell images from the [JUMP Cell Painting](https://broadinstitute.github.io/jump_hub/) dataset.

## Goal

Cells treated with a chemical compound change their appearance. This project
asks how well two different representations of that change capture it:

- **CLOOME**: image embeddings from a pretrained contrastive model
  ([paper](https://www.nature.com/articles/s41467-023-42328-w),
  [code](https://github.com/ml-jku/cloome))
- **CellProfiler**: classical morphological profiles supplied with JUMP

## Data

- 20 compounds from JUMP (U2OS cells), chosen to cover strong, weak and no
  expected phenotype, plus DMSO negative controls
- Both representations aggregated to one vector per well, matched by
  source, plate and well

## Pipeline

1. **Select and download**: find the compounds in JUMP, download 5-channel images
2. **Embed**: compute CLOOME image embeddings
3. **Visualise**: UMAP, one colour per compound, KDE for DMSO
4. **Compare**: same plots for CellProfiler profiles, matched per well
5. **Cluster**: cluster CellProfiler profiles and show example images per cluster

## Presentation
Small presentation about the project in Polish.
[![Presentation preview](graphics/presentation_preview.png)](graphics/compound_analysis.pdf)

## Stack

Python, managed with [uv](https://docs.astral.sh/uv/) (`uv sync`).
Data: polars · Images: jump-portrait, tifffile · Embeddings: CLOOME (PyTorch)
Analysis: umap-learn, scikit-learn, scipy · Plots: plotly

## Graphics

All the graphics can be found here:
[link](https://a-jakusz.github.io/cell-painting-embeddings/)

2D UMAP for CLOOME embeddings:
![cloome_umap](graphics/cloome_umap.png)

2D UMAP for CellProfiler vectors:
![profile_umap](graphics/profile_umap.png)

2D UMAP for CellProfiler clusters:
![cluster_umap](graphics/cluster_umap.png)


## Status

Work in progress.

Done so far:

- [x] Compound selection and well list (`data/selected_wells.csv`)
- [x] Image download: 5-channel TIFFs per well (`src/data_extraction/download_images.py`)
- [x] CellProfiler profile download and per-well matching (`download_profiles.py`, `retrieve_csv.py`)
- [x] CLOOME set-up (`third_party/cloome`), channel splitting and embedding run (`src/cloome_run`)
- [x] UMAP visualisation with per-compound colours and DMSO KDE (`src/umap`)
- [x] Sanity checks: image comparison against CLOOME example images (`image_comparison.py`) and CellProfiler data checks (`src/cellprofiler`)
- [x] UMAP for CellProfiler profiles, matched per well
- [x] Clustering of CellProfiler profiles with example images per cluster

In progress / open:
- [ ] Single `src/main.py` pipeline entry point (currently empty)
