# 04_analysis

Derived data, analysis scripts, and figures.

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
