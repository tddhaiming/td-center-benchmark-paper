# Tropical Depression Centre Localisation Benchmark

This repository contains the current paper draft, its LaTeX source, cited figures, tables, and a compiled PDF. The paper compares centre localisation methods on single-frame wide-field infrared images. The 30-epoch test results are the main benchmark; the 90-epoch train/validation runs are supplementary training-recipe diagnostics.

## Paper

- `main.pdf`: current compiled draft.
- `main.tex`, `preamble.tex`, `sections/`, `tables/`, `references.bib`: editable paper source.
- `figures/TD-Benchmark-Overview-v6.pdf` and the figures referenced by `sections/*.tex`: paper figures.

Compile from the repository root with `tectonic main.tex`. XeLaTeX also works. The checked-in `main.pdf` was compiled from these sources on 18 December 2026.

## Evidence and collaboration records

`writing_materials/`, `evidence/`, and `docs/` retain numerical sources, audit notes, and earlier team-writing instructions. They support review of the draft but are not manuscript sections. `writing_materials/shared/CURRENT_SCOPE.txt` records the accepted test/validation boundary. Some older instructions in `docs/` describe the pre-draft writing stage; the paper source above is the current manuscript.

Raw images, model checkpoints, and complete prediction bundles are not stored in this repository.
