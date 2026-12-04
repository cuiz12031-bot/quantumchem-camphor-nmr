# B3LYP-D3(BJ)/def2-SVP optimization and frequencies

**Date:** 2026-12-05  
**Status:** Passed; zero imaginary frequencies  
**Owner:** Cui Zhihao

## Job summary

| Item | Optimization | Frequency |
|---|---|---|
| Job name | `camphor_opt_b3lyp_d3_svp_v1` | `camphor_freq_b3lyp_d3_svp_v1` |
| Keywords | `B3LYP D3 def2-SVP Opt` | `B3LYP D3 def2-SVP Freq` |
| Geometry input | `01_structure/camphor.xyz` | ORCA high-precision `camphor_opt_b3lyp_d3_svp_v1.xyz` |
| ORCA version | 6.1.1 | 6.1.1 |
| Parallel setting | 8 MPI processes, `%maxcore 1200` MB | 8 MPI processes, `%maxcore 1200` MB |
| Wall time | 154.069 s | 139.914 s |
| ORCA total | 2 min 34.037 s | 2 min 19.887 s |
| Final single-point energy | -465.332244144257 Ha | -465.332185239146 Ha |
| Termination | `ORCA TERMINATED NORMALLY` | `ORCA TERMINATED NORMALLY` |

The frequency job uses ORCA's larger default frequency grid. Its re-evaluated
single-point energy is 5.89e-5 Ha above the optimization final energy. The
optimization energy and frequency energy are therefore reported separately.

## Optimization checks

- Optimization converged (`THE OPTIMIZATION HAS CONVERGED`).
- All 27 atoms retained the same element order as `camphor.xyz`.
- Coordinate RMSD between the initial and optimized structures is 0.0521 A.
- RDKit bond perception from the optimized 3D coordinates gives CIP labels
  `R` at C1 and `R` at C4; the (1R,4R) stereochemistry is preserved.
- C2=O11 is 1.2060 A; C1-C2 is 1.5344 A; C1-C7 is 1.5679 A.

## Frequency checks

- 81 vibrational modes are reported for 27 atoms.
- Six modes are the expected near-zero translations/rotations.
- Imaginary frequencies: **0**.
- Lowest real vibrational mode: **107.95 cm^-1**.
- Highest vibrational mode: **3137.60 cm^-1**.
- Full mode list: `02_calcs/b3lyp_opt_freq/frequencies.csv`.

## Files

| Purpose | Path |
|---|---|
| Optimized geometry | `01_structure/camphor_opt.xyz` |
| Optimization input and metadata | `02_calcs/b3lyp_opt_freq/jobs/camphor_opt_b3lyp_d3_svp_v1/` |
| Frequency input and metadata | `02_calcs/b3lyp_opt_freq/jobs/camphor_freq_b3lyp_d3_svp_v1/` |
| Frequency table | `02_calcs/b3lyp_opt_freq/frequencies.csv` |
| Full ORCA outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\camphor_opt_b3lyp_d3_svp_v1` and `...\camphor_freq_b3lyp_d3_svp_v1` |

Output SHA-256 values are recorded in `02_calcs/EXTERNAL_DATA.md`.

## Commands

```text
C:\ORCA_6.1.1\orca.exe camphor_opt_b3lyp_d3_svp_v1.inp > camphor_opt_b3lyp_d3_svp_v1.out 2> camphor_opt_b3lyp_d3_svp_v1.err
C:\ORCA_6.1.1\orca.exe camphor_freq_b3lyp_d3_svp_v1.inp > camphor_freq_b3lyp_d3_svp_v1.out 2> camphor_freq_b3lyp_d3_svp_v1.err
```

The actual command text, input, geometry, selected output, and metadata are
stored in each job directory.
