# Stage 2A/2B keyword smoke test

**Date:** 2026-12-17
**Actual execution:** Cui Zhihao, independently on this computer
**Status:** PASS

## Purpose

Confirm in ORCA 6.1.1 that the exact Stage 2 keywords are accepted before the
production jobs:

- `PBE0`
- `TPSSh`
- `def2-TZVP`
- `CPCM(chloroform)`
- GIAO `NMR`

Water was used only as a three-atom fixed-geometry keyword test. Its geometry
was read from the Stage 1 smoke directory
`external_data/camphor_nmr/stage1/test/water_nmr_b3lyp_def2tzvp_v3/geometry.xyz`.
No water energy or shielding is used in camphor analysis.

## Environment

| Item | Value |
|---|---|
| ORCA executable | `C:\ORCA_6.1.1\orca.exe` |
| ORCA version in both outputs | `Program Version 6.1.1  -  RELEASE   -` |
| Python | 3.12.16 (Codex primary runtime) |
| ASE | 3.29.0 |
| RDKit | 2026.09.3 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| Resources | 4 MPI processes, `%maxcore 1000` MB per process |

## Jobs

| Job | Exact input keyword line | SCF cycles | Final energy / Ha | ORCA total | Process wall time |
|---|---|---:|---:|---:|---:|
| `water_pbe0_def2tzvp_cpcm_chloroform_nmr_v1` | `! PBE0 def2-TZVP CPCM(chloroform) NMR` | 8 | `-76.385807540983` | 19.176 s | 19.203 s |
| `water_tpssh_def2tzvp_cpcm_chloroform_nmr_v1` | `! TPSSh def2-TZVP CPCM(chloroform) NMR` | 8 | `-76.464079168480` | 3.757 s | 3.782 s |

The exact command recorded in each `command.txt` is:

```text
C:\ORCA_6.1.1\orca.exe <job>.inp > <job>.out 2> <job>.err
```

Both jobs returned code 0, ended with `ORCA TERMINATED NORMALLY`, produced an
empty `.err`, and returned three shielding rows.

Both outputs also print ORCA's standard automatic `Def2/J` auxiliary-basis
notice. The evidence CSV records that notice and the normal TPSSh meta-GGA
GIAO note separately; neither is an error or convergence failure.

## Actual-output checks

| Check | PBE0 job | TPSSh job |
|---|---|---|
| Exchange/correlation components | `PBE` / `PBE`, hybrid DFT on | `TPSS` / `TPSS`, hybrid DFT on |
| Actual basis line | `Your calculation utilizes the basis: def2-TZVP` | Same |
| Actual solvent block | CPCM, `Epsilon function type ... CPCM`, `Solvent: ... CHLOROFORM` | Same |
| Actual gauge origin | `Choice of magnetic origin ... GIAO` | Same |
| Meta-GGA GIAO note | Not applicable | `Magnetic properties with GIAOs requested for meta-GGA functional`; `Tau option ... Dobson` |

The meta-GGA message is confirmation that TPSSh GIAO ran, not an error.

## Evidence

- `task_evidence.csv`: energies, cycle counts, wall times, hashes, version, and
  exact keywords for both jobs.
- `jobs/<job>/`: input, fixed geometry, command, empty `.err`, runner metadata,
  selected output, and final geometry.
- Full `.out`, `.gbw`, and other ORCA files:
  `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage2\smoke\`.

The smoke test triggered no fallback: production used `def2-TZVP` for every
method, so conditional task 2B.4 is not applicable.
