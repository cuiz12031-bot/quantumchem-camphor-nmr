# B3LYP TMS reference calculations

This folder stores tetramethylsilane (TMS) reference calculations used to
convert absolute shieldings into chemical shifts.

## Completed Stage 1 run

The B3LYP-D3(BJ)/def2-SVP optimization and frequency job has zero imaginary
frequencies. The def2-TZVP GIAO reference for the production table is
13C = 181.575750 ppm and 1H = 31.595000 ppm, taken as means over the four
equivalent carbons and twelve equivalent hydrogens. See `summary.md` and
`summary.csv`; job inputs, selected outputs, and metadata are under `jobs/`.

## Required content

- One optimized TMS geometry.
- GIAO shielding calculations at every basis set used for the target molecule.
- A `summary.csv` with basis, nucleus, absolute shielding, and calculation time.
- Exact inputs and command lines.

## Rules

- Use the same functional, basis set, and solvent model as the corresponding
  target calculation.
- Do not reuse a TMS value calculated with a different method without recording
  the mismatch.
- Keep full large outputs outside Git and index them in `../EXTERNAL_DATA.md`.
