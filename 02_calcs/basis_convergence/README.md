# First basis-set convergence pass

**Date:** 2026-12-05  
**Status:** Complete; all six NMR jobs terminated normally  
**Owner:** Cui Zhihao  
**Task:** Stage 1.5

## Method

The B3LYP-D3(BJ)/def2-SVP optimized geometries from Tasks 1.3 and 1.4 are held
fixed. B3LYP GIAO NMR is then calculated at def2-SVP, def2-TZVP, and pcSseg-2
for both camphor and TMS. No geometry is re-optimized for the larger-basis NMR
single points, so the comparison isolates the basis-set effect.

The working interpretation of "TMS at the same level" is:

- TMS geometry: B3LYP-D3(BJ)/def2-SVP optimization, the same geometry level as
  camphor.
- TMS NMR: B3LYP GIAO single point at each NMR basis, with the same fixed
  optimized geometry, gas phase, and functional as camphor.
- Camphor NMR: the same three basis sets on the fixed Task 1.3 geometry.

This is a first convergence pass, not a claim that all observables are fully
converged. Chemical shifts use

```text
delta = mean[sigma(TMS)] - sigma(sample)
```

The TMS mean is over four equivalent 13C atoms and twelve equivalent 1H atoms.
The camphor table keeps every independent atom, including C8/C9 and all
hydrogens, so later equivalence averaging remains explicit.

## Jobs

| Basis | TMS job | Camphor job | Repository evidence |
|---|---|---|---|
| def2-SVP | `tms_nmr_b3lyp_def2svp_v1` | `camphor_nmr_b3lyp_def2svp_v1` | `jobs/` |
| def2-TZVP | `tms_nmr_b3lyp_def2tzvp_v1` | `camphor_nmr_b3lyp_def2tzvp_v1` | `../tms_b3lyp/jobs/` and `../nmr_b3lyp_tzvp/jobs/` |
| pcSseg-2 | `tms_nmr_b3lyp_pcsseg2_v1` | `camphor_nmr_b3lyp_pcsseg2_v1` | `jobs/` |

The def2-TZVP jobs are not duplicated here; they are the Task 1.4 production
jobs already archived in their original folders.

## NMR energies and timings

| Basis | TMS energy / Ha | Camphor energy / Ha | TMS wall / s | Camphor wall / s | Total wall / min | SCF cycles TMS/camphor |
|---|---:|---:|---:|---:|---:|---:|
| def2-SVP | -448.819247182772 | -465.278249188765 | 8.209 | 18.164 | 0.4395 | 8 / 10 |
| def2-TZVP | -449.106742603159 | -465.788391851935 | 13.290 | 42.822 | 0.9352 | 10 / 10 |
| pcSseg-2 | -449.120469464838 | -465.796625573361 | 18.318 | 67.366 | 1.4281 | 10 / 10 |

Energies are the final single-point energies of the NMR jobs on the fixed
optimized geometries. They are not new optimized energies.

## TMS reference values

| Basis | 13C mean / ppm | 13C stdev / ppm | 1H mean / ppm | 1H stdev / ppm |
|---|---:|---:|---:|---:|
| def2-SVP | 189.102250 | 0.006449 | 31.370750 | 0.001288 |
| def2-TZVP | 181.575750 | 0.008539 | 31.595000 | 0.000853 |
| pcSseg-2 | 178.783750 | 0.010046 | 31.336917 | 0.000996 |

The small spread over the four 13C and twelve 1H sites is consistent with the
expected TMS symmetry and supports using the means.

## Convergence statistics

The signed change is `delta(upper basis) - delta(lower basis)`. MAE, RMS, and
maximum use absolute values across the fixed atom set.

| Pair | Nucleus | N | MAE / ppm | RMS / ppm | Max / ppm | Max atom |
|---|---|---:|---:|---:|---:|---:|
| def2-SVP -> def2-TZVP | 13C | 10 | 3.3672 | 4.6128 | 11.8525 | C2 |
| def2-SVP -> def2-TZVP | 1H | 16 | 0.0940 | 0.1151 | 0.1983 | H12 |
| def2-TZVP -> pcSseg-2 | 13C | 10 | 1.7340 | 2.5916 | 7.4430 | C2 |
| def2-TZVP -> pcSseg-2 | 1H | 16 | 0.0232 | 0.0241 | 0.0329 | H17 |

## Interpretation

- The 1H shifts are close to basis convergence at def2-TZVP: the
  def2-TZVP -> pcSseg-2 MAE is 0.0232 ppm and the largest change is 0.0329 ppm.
- The 13C shifts are not fully converged at def2-TZVP: the remaining MAE is
  1.7340 ppm, and the carbonyl C2 shift changes by 7.4430 ppm. The other nine
  carbons change by at most 1.4441 ppm between these two bases.
- The production table remains B3LYP/def2-TZVP as fixed in the method baseline.
  No production value is replaced by a mixed-basis value, and this pass does
  not change the functional, geometry, solvent model, or reference convention.
- If the later report needs a tighter 13C convergence statement, the next
  controlled check should add one larger 13C-capable basis for both camphor and
  TMS on the same fixed geometry. That is future work, not part of Stage 1.

## Validation and warnings

- All six jobs contain `SCF CONVERGED`, eight to ten SCF cycles, and
  `ORCA TERMINATED NORMALLY`; every `.err` file is empty.
- The ORCA `WARNINGS` block is empty. Each NMR output prints the automatic RI
  notice `Assigning Def2/J (nothing to worry about!)`; this is ORCA's auxiliary
  J-basis assignment, not a calculation failure.
- The NMR final geometries differ from the fixed optimized structures by at
  most 5.0e-7 A on any Cartesian coordinate.
- `04_analysis/basis_convergence.csv` has 78 rows: three bases x 26 atoms
  (10 13C + 16 1H). Atom IDs follow `01_structure/atom_mapping.csv`.
- The validation script checks the row set, timings, and
  `delta = sigma(TMS) - sigma(sample)` for every row. It reports zero
  inconsistencies.

Current table SHA-256:

```text
3AAF804B7CBB811BC73E4F1C13ECEE8F897760F7731D3D427E6487683143B8B2
```

## Files and reproduction

| Purpose | Path |
|---|---|
| Machine-readable convergence table | `04_analysis/basis_convergence.csv` |
| TMS references for all bases | `02_calcs/tms_b3lyp/summary.csv` |
| New job evidence | `02_calcs/basis_convergence/jobs/` |
| def2-TZVP TMS evidence | `02_calcs/tms_b3lyp/jobs/tms_nmr_b3lyp_def2tzvp_v1/` |
| def2-TZVP camphor evidence | `02_calcs/nmr_b3lyp_tzvp/jobs/camphor_nmr_b3lyp_def2tzvp_v1/` |
| Table builder | `04_analysis/scripts/build_nmr_tables.py` |
| Validation and statistics | `04_analysis/scripts/summarize_basis_convergence.py` |
| Full ORCA outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\` |

```text
python 04_analysis/scripts/build_nmr_tables.py --external-root <production-folder> --write-convergence
python 04_analysis/scripts/summarize_basis_convergence.py
```

Full output locations and SHA-256 values are indexed in
`02_calcs/EXTERNAL_DATA.md`.
