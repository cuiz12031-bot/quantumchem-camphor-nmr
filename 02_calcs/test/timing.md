# Cheapest full-pipeline test and timing

**Date:** 2026-12-05  
**Status:** Passed  
**Owner:** Cui Zhihao

## Environment

| Item | Value |
|---|---|
| ORCA executable | `C:\ORCA_6.1.1\orca.exe` |
| ORCA version line | `Program Version 6.1.1  -  RELEASE   -` |
| Python | 3.12.16 (bundled Codex runtime) |
| ASE | 3.29.0 |
| Host | Intel Core i9-14900HX, 24 physical cores, 32 logical processors |
| Memory | 16 GB total |
| Parallel setting | 4 MPI processes, `%maxcore 2000` MB per process |
| Test molecule | H2O, neutral singlet |
| Full outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\test\` |

ASE reads the standard XYZ input, writes each job's local `geometry.xyz`, and
the repository driver renders the ORCA input from
`02_calcs/templates/orca_job.inp.tmpl`. ORCA runs in the external job directory.
Full `.out`, `.gbw`, `.densities`, and related files remain outside Git.

## Jobs and wall time

The wall time is measured around the complete ORCA process, including startup
and shutdown. The ORCA total is the value printed by ORCA itself.

| Job | Keywords | ORCA total | Wall time | Result |
|---|---|---:|---:|---|
| `water_opt_b3lyp_d3_svp_v3` | `B3LYP D3 def2-SVP Opt` | 8.179 s | 8.207 s | optimization converged; final energy -76.321844535498 Ha |
| `water_freq_b3lyp_d3_svp_v4` | `B3LYP D3 def2-SVP Freq` | 4.346 s | 4.377 s | 0 imaginary frequencies; frequencies 0, 0, 0, 0, 0, 0, 1637.34, 3787.36, 3881.78 cm^-1 |
| `water_nmr_b3lyp_def2svp_v3` | `B3LYP def2-SVP NMR` | 2.493 s | 2.517 s | 3 shielding rows; normal termination |
| `water_nmr_b3lyp_def2tzvp_v3` | `B3LYP def2-TZVP NMR` | 3.413 s | 3.447 s | 3 shielding rows; normal termination |
| `water_nmr_b3lyp_pcsseg2_v3` | `B3LYP pcSseg-2 NMR` | 3.564 s | 3.589 s | 3 shielding rows; normal termination |

The frequency job re-evaluates the single-point energy on ORCA's larger default
frequency grid. Its final energy is -76.321876148471 Ha, 3.16e-5 Ha below the
optimization final energy. This is a grid-setting difference between job types,
not a geometry-extraction failure. The optimization energy and frequency energy
are therefore reported separately.

## Exact command pattern

For each job:

```text
C:\ORCA_6.1.1\orca.exe <job>.inp > <job>.out 2> <job>.err
```

The exact command text is copied into each job folder as `command.txt`.

## Basis and GIAO checks

The actual outputs contain:

```text
Your calculation utilizes the basis: def2-SVP
Your calculation utilizes the basis: def2-TZVP
Your calculation utilizes the basis: pcSseg-2
```

The NMR outputs also contain:

```text
Choice of magnetic origin   ... GIAO
Calculating integrals       ... GIAO Right Hand Sides
Magnetic field perturbation (with GIAO) ... YES
```

All three calculations terminated with `ORCA TERMINATED NORMALLY`.

## Dispersion convention

The optimization output states:

```text
Your calculation utilizes the atom-pairwise dispersion correction
with the Becke-Johnson damping scheme (D3BJ)
```

The baseline's `D3` simple keyword therefore corresponds to D3BJ in this ORCA
version. This implementation detail is recorded in `00_admin/method_baseline.md`
and the repository README; no functional or basis change was made.

## Test shielding values

These water values only test parsing and are not chemical-shift references.

| Basis | Atom | sigma(1H) / ppm | sigma(17O) / ppm |
|---|---|---:|---:|
| def2-SVP | H2, H3 | 31.47 | 339.40 |
| def2-TZVP | H2, H3 | 31.59 | 328.18 |
| pcSseg-2 | H2, H3 | 30.85 | 323.52 |

## Production-time estimate

The water test is too small for a linear extrapolation. Before launching the
27-atom camphor jobs, the planning envelope is tens of minutes to a few hours
per production job, with the pcSseg-2 NMR jobs expected to be the most
expensive. Jobs are launched without a hard command timeout and monitored from
their `.out` files. This estimate is not a result.

## Warnings

- `WARNING: Geometry Optimization` in the optimization output is ORCA switching
  off AutoStart for the optimization; it is not a convergence failure.
- The molecule has six near-zero translational/rotational modes in the frequency
  output; no negative mode was found.
