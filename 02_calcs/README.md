# 02_calcs

ORCA calculation inputs, scripts, and selected small outputs.

## Stage 2 local status

On 2026-12-17 Cui Zhihao independently completed the Stage 2B calculations on
this computer. This was not a Liu Yixiang submission, and nothing was pushed.
Task ownership, method settings, and the 30% / 50% / 20% shares remain
unchanged.

| Folder | Completed method | Rows / evidence |
|---|---|---|
| `pbe0/` | PBE0/def2-TZVP gas-phase GIAO NMR for camphor and separately calculated TMS | `summary.csv`, 26 atom rows; two small job-evidence directories |
| `tpssh/` | TPSSh/def2-TZVP gas-phase GIAO NMR for camphor and separately calculated TMS | `summary.csv`, 26 atom rows; two small job-evidence directories |
| `cpcm/` | B3LYP/def2-TZVP GIAO NMR for camphor and TMS with CPCM(chloroform) | `summary.csv`, 26 atom rows; two small job-evidence directories |

All six production jobs used ORCA 6.1.1, fixed Stage 1 geometries, returned
code 0, ended normally, and had empty `.err`. `stage2_evidence.csv` records
their actual keywords, energies, SCF cycles, wall times, hashes, and evidence
paths. Conditional task 2B.4 is **N/A**: the required `def2-TZVP` calculations
completed without a fallback.

All eight Stage 2 production and smoke outputs print ORCA's standard
automatic `Def2/J` auxiliary-basis notice. The formal ORCA `WARNINGS` block is
empty for PBE0 and B3LYP; for TPSSh it contains only the normal meta-GGA GIAO
note that sets `%eprnmr tau = Dobson`. These notices are recorded per job in
the two evidence CSV files; they are not errors or convergence failures.
The production outputs also report the ORCA statement
`RIJCOSX used in SCF. Same chosen for GIAO calculation.` This is ORCA's default
already present in the Stage 1 NMR outputs; no separate RI keyword or new
approximation setting was introduced.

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
