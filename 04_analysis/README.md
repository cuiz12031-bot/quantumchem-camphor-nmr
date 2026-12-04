# 04_analysis

Derived data, analysis scripts, and figures.

## Completed in Stage 1

- `nmr_b3lyp_tzvp.csv` — 10 carbon and 16 hydrogen shieldings/shifts.
- `basis_convergence.csv` — 78 rows for three bases x 26 C/H atoms, with
  shieldings, shifts, and NMR timings.
- `scripts/build_nmr_tables.py` — reproducible table builder from ORCA
  metadata and the fixed atom mapping.
- `scripts/summarize_basis_convergence.py` — validates the fixed atom set and
  shift convention, then reports adjacent-basis MAE, RMS, and maximum changes.

## Expected files

- `nmr_b3lyp_tzvp.csv` — atom, element, sigma, delta.
- `basis_convergence.csv` — basis, nucleus, atom, sigma, delta, timing.
- `functional.csv` — functional, nucleus, atom, sigma, delta.
- `solvent.csv` — gas/CPCM, nucleus, atom, sigma, delta.
- `assignment_1H.csv` — peak/atom, delta_calc, delta_exp, deviation, confidence.
- `assignment_13C.csv` — peak/atom, delta_calc, delta_exp, deviation, confidence.
- `mae.csv` — nucleus, MAE, maximum deviation, before/after correction.
- `linear_fit.csv` — nucleus, a, b, R2, notes.
- `plot_*.png` — comparison and convergence figures.

## Rules

- Keep analysis scripts in this folder or a `scripts/` subfolder.
- Do not edit original submission files; read them from `submissions/liu/`.
- Every figure in the report must have a generating script or a documented
  source table.
