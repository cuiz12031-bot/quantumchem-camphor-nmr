# B3LYP/def2-TZVP GIAO NMR of camphor

**Date:** 2026-12-05  
**Status:** Complete; normal termination  
**Owner:** Cui Zhihao

## Calculation

| Item | Value |
|---|---|
| Job name | `camphor_nmr_b3lyp_def2tzvp_v1` |
| Keywords | `B3LYP def2-TZVP NMR` |
| Geometry | B3LYP-D3(BJ)/def2-SVP optimized camphor, `01_structure/camphor_opt.xyz` |
| Magnetic origin | GIAO |
| Solvent model | None (gas phase, as specified for Stage 1 production) |
| ORCA version | 6.1.1 |
| Parallel setting | 8 MPI processes, `%maxcore 1200` MB |
| Wall time | 42.822 s |
| Final single-point energy | -465.788391851935 Ha |
| Normal termination | Yes |
| Shielding rows | 27 (C1-C10, O11, H12-H27) |

TMS at the same B3LYP/def2-TZVP level provides the reference:

- 13C: 181.575750 ppm, mean of four equivalent methyl carbons
- 1H: 31.595000 ppm, mean of twelve equivalent methyl hydrogens

The production table uses:

```text
delta = sigma(TMS) - sigma(camphor)
```

## Production table

`04_analysis/nmr_b3lyp_tzvp.csv` contains all ten 13C atoms and all sixteen 1H
atoms. O11 is retained in the ORCA output but excluded from the 1H/13C table.
Atom IDs follow `01_structure/atom_mapping.csv`.

The raw shift ranges are 11.4338 to 223.8858 ppm for 13C and 0.4290 to
2.2760 ppm for 1H. These ranges are a sanity check only; signal assignment is
Stage 2/3 work.

## Warnings

The ORCA `WARNINGS` block is empty. The output contains ORCA's automatic
lower-case `Warning: RI is on but no J-basis has been assigned. Assigning
Def2/J (nothing to worry about!)` notice, but no substantive warning or
`ERROR` line. This notice is not a convergence or termination failure.

## Files

| Purpose | Path |
|---|---|
| Input and metadata | `02_calcs/nmr_b3lyp_tzvp/jobs/camphor_nmr_b3lyp_def2tzvp_v1/` |
| Production shielding/shift table | `04_analysis/nmr_b3lyp_tzvp.csv` |
| TMS reference table | `02_calcs/tms_b3lyp/summary.csv` |
| Full output | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\production\camphor_nmr_b3lyp_def2tzvp_v1` |
