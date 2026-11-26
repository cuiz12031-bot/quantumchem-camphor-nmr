# B3LYP TMS reference calculations

This folder stores tetramethylsilane (TMS) reference calculations used to
convert absolute shieldings into chemical shifts.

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
