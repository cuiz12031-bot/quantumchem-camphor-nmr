# Stage 1 handover / Передача этапа 1

**Prepared by:** Cui Zhihao  
**Date:** YYYY-MM-DD  
**Git commit:** `<commit hash>`  
**Status:** Draft / Ready for Stage 2

## Completed

- [ ] Camphor structure and atom numbering checked.
- [ ] B3LYP-D3/def2-SVP optimization terminated normally.
- [ ] Frequency calculation has zero imaginary frequencies.
- [ ] TMS reference calculated at the required level.
- [ ] B3LYP/def2-TZVP GIAO NMR completed.
- [ ] First basis-set convergence pass completed.

## Files handed over

| Purpose | Path | Notes |
|---|---|---|
| Optimized geometry | `01_structure/...` | |
| Optimization output | `02_calcs/b3lyp_opt_freq/...` | |
| Frequency summary | `02_calcs/selected_outputs/...` | |
| TMS reference | `02_calcs/tms_b3lyp/...` | |
| Production NMR | `02_calcs/nmr_b3lyp_tzvp/...` | |
| Shift table | `04_analysis/...` | |
| Convergence table | `04_analysis/basis_convergence.csv` | |

## Checks and warnings

- Final SCF energy:
- Number of imaginary frequencies:
- Software and ORCA version:
- Known issue or unresolved question:

## What the next stage must reuse

- Geometry file:
- TMS reference values:
- Atom-numbering convention:
- Fixed method settings:
