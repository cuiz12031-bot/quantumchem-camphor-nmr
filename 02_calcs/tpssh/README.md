# TPSSh GIAO NMR

## Status and attribution

**Nominal task owner:** Liu Yixiang (unchanged)
**Actual execution:** Cui Zhihao, 2026-12-17, independently on this computer
**Submission status:** Local Stage 2 result; no contact or submission from Liu
Yixiang occurred and no result was uploaded.

## Method

- Functional: `TPSSh`
- Basis: `def2-TZVP`
- Property: GIAO NMR
- Phase: gas phase
- Camphor geometry: fixed `01_structure/camphor_opt.xyz`
- TMS geometry: fixed `02_calcs/tms_b3lyp/tms_opt.xyz`
- ORCA simple keywords: `TPSSh def2-TZVP NMR`
- Resources: 8 MPI processes; `%maxcore 1200` for camphor and 1000 for TMS

The actual output identifies TPSS exchange/correlation meta-GGA with hybrid DFT
enabled, `def2-TZVP`, GIAO, and no CPCM block. Both jobs used ORCA 6.1.1 and
terminated normally with empty `.err`.

The formal ORCA `WARNINGS` block contains only the normal meta-GGA GIAO note
that sets `%eprnmr tau = Dobson`; this is not an error. Both outputs also print
ORCA's standard automatic `Def2/J` auxiliary-basis notice. The evidence CSV
records both notices explicitly.

| Job | Final SCF energy / Ha | SCF cycles | Process wall / s | Result |
|---|---:|---:|---:|---|
| `CUI_S2B_tpssh_camphor_nmr_v1` | `-466.126678314034` | 10 | 53.488 | 27 shielding rows |
| `CUI_S2B_tpssh_tms_nmr_v1` | `-449.293756942720` | 10 | 16.570 | 17 shielding rows |

TMS means over four 13C and twelve 1H atoms:

| Nucleus | Mean shielding / ppm |
|---|---:|
| 13C | `185.966750` |
| 1H | `31.658917` |

The shift conversion is `delta = mean[sigma(TMS)] - sigma(sample)`.

## Evidence

- `summary.csv`: 10 carbon and 16 hydrogen rows with sigma, TMS mean, delta,
  energy, SCF cycles, and wall times.
- `jobs/`: both calculation folders with input, geometry, command, `.err`,
  metadata, selected output, and final geometry.
- Full `.out`, `.gbw`, and other large ORCA files: external stage 2
  `production/` directories indexed in `02_calcs/EXTERNAL_DATA.md`.
- Cross-method rows: `04_analysis/functional.csv`.

The full outputs were parsed independently by
`04_analysis/scripts/build_stage2_tables.py`; no Stage 1 file was overwritten.
