# 02_calcs

ORCA calculation inputs, scripts, and selected small outputs.

## Planned subfolders

| Folder | Content |
|---|---|
| `test/` | Cheapest full-pipeline test and timing record |
| `b3lyp_opt_freq/` | B3LYP-D3/def2-SVP optimization and frequency |
| `tms_b3lyp/` | TMS at the B3LYP level |
| `nmr_b3lyp_tzvp/` | B3LYP/def2-TZVP GIAO NMR |
| `basis_convergence/` | First B3LYP GIAO basis-set convergence pass |
| `pbe0/` | PBE0 single-point GIAO NMR and TMS |
| `tpssh/` | TPSSh single-point GIAO NMR and TMS |
| `cpcm/` | CPCM(chloroform) NMR and TMS |
| `selected_outputs/` | Deliberately selected small output excerpts for evidence |

## Rules

- Each calculation gets its own folder and a short `README.md`.
- Commit input files, scripts, command lines, and small selected outputs.
- Do not commit `*.gbw`, `*.densities`, `*.traj`, or full large `*.out` files.
- Index large files in `EXTERNAL_DATA.md`.
- Use names such as `CUI_S1_opt_v1.inp` and `LIU_S2B_pbe0_nmr_v1.out`.
