# TMS reference calculations

**Date:** 2026-12-05  
**Status:** Optimization, frequencies, and def2-TZVP GIAO NMR complete  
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

## def2-TZVP GIAO reference

| Nucleus | Mean sigma / ppm | Min / ppm | Max / ppm | Stdev / ppm | Equivalent atoms |
|---|---:|---:|---:|---:|---:|
| 13C | 181.575750 | 181.5640 | 181.5830 | 0.008539 | 4 |
| 1H | 31.595000 | 31.5940 | 31.5960 | 0.000853 | 12 |

The small spread confirms the expected tetrahedral symmetry. The mean values
are used in `delta = sigma(TMS) - sigma(sample)`. Silicon-29 is not used. The
machine-readable table is `02_calcs/tms_b3lyp/summary.csv`.

## Files

| Purpose | Path |
|---|---|
| Initial structure | `02_calcs/tms_b3lyp/tms.xyz` |
| Optimized structure | `02_calcs/tms_b3lyp/tms_opt.xyz` |
| Frequency table | `02_calcs/tms_b3lyp/tms_frequencies.csv` |
| def2-TZVP reference summary | `02_calcs/tms_b3lyp/summary.csv` |
| Job evidence | `02_calcs/tms_b3lyp/jobs/` |
| Full outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\` |

Full output SHA-256 values are in `02_calcs/EXTERNAL_DATA.md`.
