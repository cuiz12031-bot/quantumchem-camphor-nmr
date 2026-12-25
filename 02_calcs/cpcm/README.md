# CPCM(chloroform) GIAO NMR

## Status and attribution

**Nominal task owner:** Liu Yixiang (unchanged)
**Actual execution:** Cui Zhihao, 2026-12-17, independently on this computer
**Submission status:** Local Stage 2 result; no contact or submission from Liu
Yixiang occurred and no result was uploaded.

## Method

- Functional: `B3LYP`, as fixed in Word task 2B.3
- Basis: `def2-TZVP`
- Property: GIAO NMR
- Solvent model: CPCM, solvent chloroform
- Camphor geometry: fixed `01_structure/camphor_opt.xyz`
- TMS geometry: fixed `02_calcs/tms_b3lyp/tms_opt.xyz`
- ORCA simple keywords: `B3LYP def2-TZVP CPCM(chloroform) NMR`
- Resources: 8 MPI processes; `%maxcore 1200` for camphor and 1000 for TMS

The actual output contains `CPCM SOLVATION MODEL`, `Epsilon function type ...
CPCM`, `Solvent: ... CHLOROFORM`, B88/LYP exchange-correlation components with
hybrid DFT enabled, `def2-TZVP`, and GIAO. Both jobs used ORCA 6.1.1 and
terminated normally with empty `.err`.

The formal ORCA `WARNINGS` block is empty. Both outputs also print ORCA's
standard automatic `Def2/J` auxiliary-basis notice; the evidence CSV records
it explicitly.

| Job | Final SCF energy / Ha | SCF cycles | Process wall / s | Result |
|---|---:|---:|---:|---|
| `CUI_S2B_b3lyp_cpcm_chloroform_camphor_nmr_v1` | `-465.795363898703` | 10 | 55.308 | 27 shielding rows |
| `CUI_S2B_b3lyp_cpcm_chloroform_tms_nmr_v1` | `-449.108293228445` | 10 | 14.282 | 17 shielding rows |

TMS means over four 13C and twelve 1H atoms, calculated independently in the
same B3LYP/def2-TZVP/CPCM(chloroform) model:

| Nucleus | Mean shielding / ppm |
|---|---:|
| 13C | `182.570750` |
| 1H | `31.577000` |

The gas-phase TMS shielding was not reused.

## Evidence

- `summary.csv`: 10 carbon and 16 hydrogen rows with sigma, TMS mean, delta,
  energy, SCF cycles, and wall times.
- `jobs/`: both calculation folders with input, geometry, command, `.err`,
  metadata, selected output, and final geometry.
- Full `.out`, `.gbw`, and other large ORCA files: external stage 2
  `production/` directories indexed in `02_calcs/EXTERNAL_DATA.md`.
- Gas/CPCM rows: `04_analysis/solvent.csv`.

The full outputs were parsed independently by
`04_analysis/scripts/build_stage2_tables.py`; no Stage 1 file was overwritten.
