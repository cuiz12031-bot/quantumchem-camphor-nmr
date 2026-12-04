# TMS reference calculations

**Date:** 2026-12-05  
**Status:** Optimization, frequencies, and three-basis GIAO NMR complete

**Owner:** Cui Zhihao

## Structure

- Molecule: tetramethylsilane, C4H12Si
- Source stereochemistry/connectivity: PubChem CID 6396,
  `C[Si](C)(C)C`, InChIKey `CZDYPVPMEAXLPK-UHFFFAOYSA-N`
- Initial 3D: RDKit ETKDGv3/MMFF94
- Atom numbering: Si1, C2-C5, H6-H17
- Equivalent reference groups: 13C = C2-C5; 1H = H6-H17

## Optimization and frequencies

| Item | Value |
|---|---|
| Optimization keywords | `B3LYP D3 def2-SVP Opt` |
| Frequency keywords | `B3LYP D3 def2-SVP Freq` |
| Optimization final energy | -448.842480261908 Ha |
| Frequency re-evaluation energy | -448.842721418248 Ha |
| Optimization wall time | 26.965 s |
| Frequency wall time | 40.070 s |
| Imaginary frequencies | 0 |
| Lowest real mode | 147.72 cm^-1 |
| Highest mode | 3109.03 cm^-1 |
| Modes reported | 51 |

The frequency job uses ORCA's larger default frequency grid, so its
re-evaluated energy differs from the optimization final energy. The
optimization energy remains the reported optimized-structure energy.

## First-pass basis references

All three GIAO calculations use the same B3LYP-D3(BJ)/def2-SVP optimized TMS
geometry. Re-optimizing at each NMR basis would mix geometry and basis effects;
the fixed-geometry single points isolate the basis effect for Task 1.5.

| Basis | 13C mean / ppm | 13C stdev / ppm | 1H mean / ppm | 1H stdev / ppm | NMR wall / s |
|---|---:|---:|---:|---:|---:|
| def2-SVP | 189.102250 | 0.006449 | 31.370750 | 0.001288 | 8.209 |
| def2-TZVP | 181.575750 | 0.008539 | 31.595000 | 0.000853 | 13.290 |
| pcSseg-2 | 178.783750 | 0.010046 | 31.336917 | 0.000996 | 18.318 |

The production reference remains the def2-TZVP value. See
`../basis_convergence/README.md` and `04_analysis/basis_convergence.csv` for the
shift comparison.

## Production def2-TZVP reference

| Nucleus | Mean sigma / ppm | Min / ppm | Max / ppm | Stdev / ppm | Equivalent atoms |
|---|---:|---:|---:|---:|---:|
| 13C | 181.575750 | 181.5640 | 181.5830 | 0.008539 | 4 |
| 1H | 31.595000 | 31.5940 | 31.5960 | 0.000853 | 12 |

The small spread confirms the expected tetrahedral symmetry. The mean values
are used in `delta = sigma(TMS) - sigma(sample)`. Silicon-29 is not used. The
machine-readable table for all three bases is
`02_calcs/tms_b3lyp/summary.csv`.

## Files

| Purpose | Path |
|---|---|
| Initial structure | `02_calcs/tms_b3lyp/tms.xyz` |
| Optimized structure | `02_calcs/tms_b3lyp/tms_opt.xyz` |
| Frequency table | `02_calcs/tms_b3lyp/tms_frequencies.csv` |
| Three-basis reference summary | `02_calcs/tms_b3lyp/summary.csv` |
| Job evidence | `02_calcs/tms_b3lyp/jobs/` |
| def2-SVP and pcSseg-2 job evidence | `02_calcs/basis_convergence/jobs/` |
| Full outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\` |

Full output SHA-256 values are in `02_calcs/EXTERNAL_DATA.md`.
